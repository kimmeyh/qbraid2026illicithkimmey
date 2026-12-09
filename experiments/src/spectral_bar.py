"""Phase features, Fourier Wall substrates and the complete classical bar
(master plan F27, F28 and F30; Sprint 2 Tasks K, L and N).

Source: Mancilla and Tagliani 2026, "The Fourier Wall", arXiv:2607.15815
(EDB paper `mancilla-2026-fourier-wall-spectra`). Page references are to
that paper. Everything here is a RECONSTRUCTION from its text; the authors'
own SPECTRA code is proprietary (p. 14) and was not used.

- Phases (p. 8, Section 6.4): a rank phase 2*pi*(rank - 1/2)/n - pi per
  field; where near-independence is wanted, the block is PCA-whitened and
  each component re-ranked to a phase.
- Substrates on the SPECTRA Energy covariates (p. 8, Section 6.4): the
  real peak-regime target, the sparse pocket of Eq. 6 and the dense
  substrate (a 7-site disordered Heisenberg chain, Eq. 7).
- The complete classical bar (p. 3, Section 3): logistic regression on the
  phases; trained-frequency GAM (per-feature cosines and sines at
  frequencies found by a coarse-to-fine supervised periodogram scan, three
  per feature); trained-frequency GA2M (GAM plus all pairwise products of
  per-feature harmonics); gradient-boosted trees (HGB); and the
  order-matched JOINT twin (GA2M plus up to six explicit 3-way joint terms
  cos(sum f_j phi_j + b), each found by a 3-D periodogram scan). Each is
  tuned on a validation slice. The numbers of frequencies and joint terms
  are ours where the paper gives none (it gives a term budget of 6, p. 8).
- `joint_int`: JOINT with every frequency rounded to an integer, the
  integer-grid surrogate F28's off-grid gate compares against.

The chain dynamics are simulated exactly with numpy statevectors; nothing
here reaches a device.
"""
from __future__ import annotations

import hashlib
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ENERGY = ROOT / "data" / "raw" / "spectra" / "spectra_energy_steel.csv"
ENERGY_SHA256 = ("b07007b5db6b619b31073e46ea802dc575f6eb617d71a048a2775ad"
                 "481020142")  # data/MANIFEST.md
DAY_S = 86400
BAR = ("logreg", "gam", "ga2m", "hgb", "joint")
C_GRID = (0.01, 0.1, 1.0, 10.0)
HGB_GRID = tuple((leaves, rate) for leaves in (15, 31, 63)
                 for rate in (0.05, 0.1))
FREQS_PER_FEATURE = 3
JOINT_TERMS = 6
JOINT_ORDER = 3
F_MAX = 8.0


# ---------------------------------------------------------------- data

def load_energy(path: Path = ENERGY) -> pd.DataFrame:
    """The SPECTRA Energy release, refused unless its SHA-256 is the one
    data/MANIFEST.md records."""
    if not path.exists():
        raise SystemExit(f"REFUSING: {path} is absent; see data/MANIFEST.md")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != ENERGY_SHA256:
        raise SystemExit(f"REFUSING: {path.name} has SHA-256 {digest}, not "
                         "the one data/MANIFEST.md records")
    return pd.read_csv(path)


def rank_phase(v) -> np.ndarray:
    """2*pi*(rank - 1/2)/n - pi, average ranks for ties (p. 8)."""
    r = pd.Series(np.asarray(v, float)).rank(method="average").to_numpy()
    return 2 * np.pi * (r - 0.5) / len(r) - np.pi


def whiten(P) -> np.ndarray:
    """PCA-whiten a phase block, then re-rank each component to a phase
    (p. 8). Uses covariates only, never labels."""
    X = np.asarray(P, float)
    X = X - X.mean(axis=0)
    _, vecs = np.linalg.eigh(np.cov(X, rowvar=False))
    Z = X @ vecs
    return np.column_stack([rank_phase(Z[:, j]) for j in range(Z.shape[1])])


def max_abs_spearman(P) -> float:
    """The largest absolute rank correlation between two columns (C3)."""
    R = pd.DataFrame(np.asarray(P)).corr(method="spearman").to_numpy(
        copy=True)
    np.fill_diagonal(R, 0.0)
    return float(np.abs(R).max())


# ---------------------------------------------------------- substrates

def sample(df: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return df.iloc[np.sort(rng.choice(len(df), size=n, replace=False))]


def real_target(df: pd.DataFrame):
    """Five native phases and the plant's own regime label (p. 8): time of
    day, load magnitude, reactive power, season, day of week. Calendar
    fields map their cycle; magnitudes are rank phases."""
    P = np.column_stack([
        2 * np.pi * df["NSM"].to_numpy(float) / DAY_S - np.pi,
        rank_phase(np.log1p(df["Usage_kWh"])),
        rank_phase(np.log1p(df["Lagging_Current_Reactive.Power_kVarh"])),
        2 * np.pi * df["day_of_year"].to_numpy(float) / 365 - np.pi,
        2 * np.pi * df["dow_num"].to_numpy(float) / 7 - np.pi])
    return P, df["target_real"].to_numpy(np.int8)


def sparse_pocket(df: pd.DataFrame, seed: int):
    """Eq. 6: three whitened continuous phases, an order-3 label on the
    joint coordinate, f = (3.7, 5.1, 6.8), w = 0.25, gain 6, tau the median
    of z, 1% label noise (p. 8)."""
    rng = np.random.default_rng(seed)
    P = whiten(np.column_stack([
        2 * np.pi * df["NSM"].to_numpy(float) / DAY_S - np.pi,
        rank_phase(np.log1p(df["Usage_kWh"])),
        rank_phase(np.log1p(df["Lagging_Current_Reactive.Power_kVarh"]))]))
    f = np.array([3.7, 5.1, 6.8])
    off = rng.uniform(-np.pi, np.pi, size=4)
    z = 0.25 * sum(np.cos(f[j] * P[:, j] + off[j]) for j in range(3)) \
        + np.cos(P @ f + off[3])
    p = 1 / (1 + np.exp(-6 * (z - np.median(z))))
    y = (rng.random(len(p)) < p).astype(np.int8)
    flip = rng.random(len(y)) < 0.01
    y[flip] = 1 - y[flip]
    return P, y


DENSE_FIELDS = ("NSM", "Usage_kWh", "Lagging_Current_Reactive.Power_kVarh",
                "day_of_year", "Leading_Current_Reactive_Power_kVarh",
                "Lagging_Current_Power_Factor", "Leading_Current_Power_Factor")


def dense_phases(df: pd.DataFrame) -> np.ndarray:
    """The seven continuous fields as rank phases (magnitudes logged
    first), whitened (p. 8)."""
    cols = []
    for c in DENSE_FIELDS:
        v = df[c].to_numpy(float)
        cols.append(rank_phase(np.log1p(v) if "kW" in c or "kVarh" in c
                               else v))
    return whiten(np.column_stack(cols))


def chain_states(P, J, t: float, steps: int = 3) -> np.ndarray:
    """Exact statevectors of a disordered Heisenberg chain,
    H = sum_k J_k (XX + YY + ZZ)_(k,k+1) + sum_i phi_i Z_i, from |+>^n,
    evolved for time t in `steps` first-order Trotter steps (fields, then
    bonds k = 1..n-1; the order is ours, the paper gives none). Uses
    XX + YY + ZZ = 2 SWAP - I, so each bond gate is
    exp(-i a (2 SWAP - I)) = e^(i a) (cos 2a I - i sin 2a SWAP)."""
    P = np.asarray(P, float)
    n_rows, n = P.shape
    J = np.asarray(J, float)
    dt = t / steps
    bits = (np.arange(2 ** n)[:, None] >> np.arange(n - 1, -1, -1)) & 1
    z = 1 - 2 * bits  # Z eigenvalue of qubit i in each basis state
    field = np.exp(-1j * dt * (P @ z.T))  # (rows, 2^n)
    psi = np.full((n_rows, 2 ** n), 2 ** (-n / 2), complex)
    for _ in range(steps):
        psi = psi * field
        for k, Jk in enumerate(J):
            a = dt * Jk
            T = psi.reshape((n_rows,) + (2,) * n)
            swapped = np.swapaxes(T, k + 1, k + 2).reshape(n_rows, -1)
            psi = np.exp(1j * a) * (np.cos(2 * a) * psi
                                    - 1j * np.sin(2 * a) * swapped)
    return psi


def zz_chain_observable(psi, n: int) -> np.ndarray:
    """<sum_i Z_i Z_(i+1)> for each state (Eq. 7)."""
    bits = (np.arange(2 ** n)[:, None] >> np.arange(n - 1, -1, -1)) & 1
    z = 1 - 2 * bits
    o = (z[:, :-1] * z[:, 1:]).sum(axis=1)
    return (np.abs(psi) ** 2) @ o


def dense_substrate(df: pd.DataFrame, seed: int, t: float = 3.0):
    """Eq. 7: the chain's local fields are the whitened phases, couplings
    J_k ~ U[0.5, 1.5] drawn once at `seed`, label = observable above its
    median (balanced by construction)."""
    P = dense_phases(df)
    J = np.random.default_rng(seed).uniform(0.5, 1.5, P.shape[1] - 1)
    obs = zz_chain_observable(chain_states(P, J, t), P.shape[1])
    return P, (obs > np.median(obs)).astype(np.int8)


def stratified_split(y, fractions, seed):
    """Row indices per part, stratified on y; parts in the given order."""
    rng = np.random.default_rng(seed)
    parts = [[] for _ in fractions]
    for cls in np.unique(y):
        idx = rng.permutation(np.flatnonzero(y == cls))
        cuts = np.round(np.cumsum(fractions)[:-1] * len(idx)).astype(int)
        for part, chunk in zip(parts, np.split(idx, cuts)):
            part.extend(chunk.tolist())
    return [np.sort(np.array(p, int)) for p in parts]


# ----------------------------------------------------- frequency search

def _power(E, r):
    """|mean(r * E)|^2 per row of E (one frequency per row)."""
    return np.abs(E @ r / len(r)) ** 2


def scan_1d(phi, r, k: int = FREQS_PER_FEATURE):
    """The k strongest frequencies of r along one phase: a coarse scan
    (step 0.1 over [0.5, F_MAX]), refined (step 0.01 within 0.1), each
    peak's neighborhood (0.5) excluded before the next."""
    coarse = np.arange(0.5, F_MAX + 1e-9, 0.1)
    pw = _power(np.exp(-1j * np.outer(coarse, phi)), r)
    out = []
    for _ in range(k):
        i = int(np.argmax(pw))
        if pw[i] <= 0:
            break
        fine = np.arange(coarse[i] - 0.1, coarse[i] + 0.1 + 1e-9, 0.01)
        fp = _power(np.exp(-1j * np.outer(fine, phi)), r)
        out.append(float(fine[int(np.argmax(fp))]))
        pw[np.abs(coarse - coarse[i]) < 0.5] = -1.0
    return out


def scan_joint(P3, r):
    """The strongest joint frequency (f1 > 0, f2 and f3 of either sign) of
    r over three phases, and its power: a coarse 3-D scan (step 0.25),
    refined (step 0.05 within 0.25)."""
    pos = np.arange(0.5, F_MAX + 1e-9, 0.25)
    both = np.concatenate([-pos[::-1], pos])

    def grid(f1s, f2s, f3s):
        E1 = np.exp(-1j * np.outer(f1s, P3[:, 0])) * r
        E2 = np.exp(-1j * np.outer(f2s, P3[:, 1]))
        E3 = np.exp(-1j * np.outer(f3s, P3[:, 2]))
        out = np.empty((len(f1s), len(f2s), len(f3s)))
        for a in range(len(f1s)):
            out[a] = np.abs((E1[a] * E2) @ E3.T / len(r)) ** 2
        return out

    g = grid(pos, both, both)
    a, b, c = np.unravel_index(int(np.argmax(g)), g.shape)
    f0 = np.array([pos[a], both[b], both[c]])
    steps = np.arange(-0.25, 0.25 + 1e-9, 0.05)
    g2 = grid(f0[0] + steps, f0[1] + steps, f0[2] + steps)
    a, b, c = np.unravel_index(int(np.argmax(g2)), g2.shape)
    f = f0 + steps[[a, b, c]]
    return [float(v) for v in f], float(g2[a, b, c])


# ------------------------------------------------------------ the bar

class Fourier:
    """The basis of a trained-frequency model, found on the fit rows:
    `freqs[j]` per feature, and for JOINT `joint` = [(subset, freqs)]."""

    def __init__(self, kind: str, P, y, integer: bool = False):
        r = np.asarray(y, float) - np.mean(y)
        self.kind = kind
        self.freqs = [scan_1d(P[:, j], r) for j in range(P.shape[1])]
        self.joint = []
        if kind == "joint":
            found = []
            for S in itertools.combinations(range(P.shape[1]), JOINT_ORDER):
                f, pw = scan_joint(P[:, S], r)
                found.append((pw, S, f))
            found.sort(key=lambda x: -x[0])
            self.joint = [(S, f) for _, S, f in found[:JOINT_TERMS]]
        if integer:
            self.freqs = [[max(1.0, float(round(v))) for v in fs]
                          for fs in self.freqs]
            self.joint = [(S, [float(round(v)) or 1.0 for v in f])
                          for S, f in self.joint]

    def transform(self, P) -> np.ndarray:
        per = []
        for j, fs in enumerate(self.freqs):
            cols = [g(f * P[:, j]) for f in fs for g in (np.cos, np.sin)]
            per.append(np.column_stack(cols) if cols
                       else np.zeros((len(P), 0)))
        blocks = list(per)
        if self.kind in ("ga2m", "joint"):
            for a, b in itertools.combinations(range(len(per)), 2):
                if per[a].shape[1] and per[b].shape[1]:
                    blocks.append((per[a][:, :, None] * per[b][:, None, :])
                                  .reshape(len(P), -1))
        for S, f in self.joint:
            u = P[:, list(S)] @ np.asarray(f)
            blocks.append(np.column_stack([np.cos(u), np.sin(u)]))
        return np.hstack(blocks)


def _logreg(C, seed):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(),
                         LogisticRegression(C=C, max_iter=5000,
                                            random_state=seed))


class Member:
    """One bar member with a chosen setting, fitted; `score(P)` gives a
    ranking score."""

    def __init__(self, name, model, basis, setting):
        self.name, self.model, self.basis = name, model, basis
        self.setting = setting

    def score(self, P) -> np.ndarray:
        X = self.basis.transform(P) if self.basis else P
        return self.model.predict_proba(X)[:, 1]


def _candidates(name, seed):
    if name == "hgb":
        from sklearn.ensemble import HistGradientBoostingClassifier
        return [((leaves, rate), HistGradientBoostingClassifier(
                    max_leaf_nodes=leaves, learning_rate=rate, max_iter=300,
                    random_state=seed))
                for leaves, rate in HGB_GRID]
    return [(C, _logreg(C, seed)) for C in C_GRID]


def tune(name, P_tr, y_tr, P_va, y_va, seed, metric):
    """Fit `name` on the train rows at each setting of its grid and keep
    the one with the best `metric(y_va, score)`."""
    if name not in BAR + ("joint_int",):
        raise ValueError(f"unknown bar member {name!r}; one of {BAR}")
    basis = None
    if name in ("gam", "ga2m", "joint", "joint_int"):
        basis = Fourier("joint" if name == "joint_int" else name, P_tr,
                        y_tr, integer=name == "joint_int")
    X_tr = basis.transform(P_tr) if basis else P_tr
    best = None
    for setting, model in _candidates(name, seed):
        model.fit(X_tr, y_tr)
        m = Member(name, model, basis, setting)
        value = metric(y_va, m.score(P_va))
        if best is None or value > best[0]:
            best = (value, m)
    return best[1]


def fit_selected(name, P, y, seed, metric, holdout: float = 0.25):
    """Choose the setting on a stratified holdout of the fit rows, then
    refit on all of them at that setting (the frequency scan included)."""
    tr, va = stratified_split(y, (1 - holdout, holdout), seed)
    chosen = tune(name, P[tr], y[tr], P[va], y[va], seed, metric)
    return refit(chosen, P, y, seed)


def refit(member, P, y, seed):
    """`member`'s setting, refitted on (P, y)."""
    name = member.name
    basis = None
    if name in ("gam", "ga2m", "joint", "joint_int"):
        basis = Fourier("joint" if name == "joint_int" else name, P, y,
                        integer=name == "joint_int")
    X = basis.transform(P) if basis else P
    model = dict(_candidates(name, seed))[member.setting]
    model.fit(X, y)
    return Member(name, model, basis, member.setting)


# ------------------------------------------------------- the bootstrap

def paired_auc_draws(y, scores: dict, reps: int, seed: int, metric):
    """Each lane's metric on `reps` stratified bootstrap resamples of the
    test rows, the same resample for every lane (paired)."""
    rng = np.random.default_rng(seed)
    pos, neg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    draws = {k: np.empty(reps) for k in scores}
    for i in range(reps):
        idx = np.concatenate([rng.choice(pos, len(pos)),
                              rng.choice(neg, len(neg))])
        for k, s in scores.items():
            draws[k][i] = metric(y[idx], s[idx])
    return draws


def lower_upper(d, level: float = 0.95):
    lo, hi = np.quantile(d, [(1 - level) / 2, (1 + level) / 2])
    return float(lo), float(hi)

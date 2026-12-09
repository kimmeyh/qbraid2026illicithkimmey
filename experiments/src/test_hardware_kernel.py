"""Tests for the F25 hardware kernel check (Sprint 2 Task P). No device is
called: the device path needs --run and the typed-back counts, and that
refusal is proven red by `test_each_refusal_can_fail`."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
sys.path.insert(0, str(SRC))
import hardware_kernel as hk  # noqa: E402
import quantum_kernel as qk  # noqa: E402


def _points(k=hk.K, seed=0):
    X = np.random.default_rng(seed).uniform(0, np.pi, (k, qk.QUBITS))
    X = X * hk.SCALE
    S = qk.statevectors(X)
    return {"angles": X.tolist(), "exact_kernel":
            qk.fidelity_kernel(S, S).tolist(), "rows": list(range(k)),
            "scale": hk.SCALE, "k": k}


def test_the_local_feature_map_is_the_f17_map():
    """`run` builds its own map so qBraid Lab needs no pipeline module; it
    must be the same map as quantum_kernel's."""
    from qiskit.quantum_info import Statevector
    assert (hk.QUBITS, hk.REPS) == (qk.QUBITS, qk.REPS)
    x = np.linspace(0.01, 0.15, qk.QUBITS)
    assert np.allclose(Statevector(hk.feature_map(x)).data,
                       Statevector(qk.feature_map(x)).data)


def test_the_run_step_does_not_import_the_pipeline():
    src = (SRC / "hardware_kernel.py").read_text(encoding="utf-8")
    top = src.split("\ndef ", 1)[0]
    assert "import quantum_kernel" not in top
    assert "import baseline" not in top and "import pandas" not in top


def test_the_plan_is_ten_tasks_and_ten_thousand_shots():
    p = hk.plan(_points())
    assert p["tasks"] == 10 and p["shots"] == 10_000
    assert p["pairs"][:4] == [(0, 0), (1, 1), (2, 2), (3, 3)]


def test_a_device_run_without_run_is_refused():
    p = {"tasks": 10, "shots": 10_000}
    with pytest.raises(SystemExit, match="DRY RUN"):
        hk.check_confirmation(p, False, 10, 10_000)


def test_a_device_run_with_wrong_counts_is_refused():
    p = {"tasks": 10, "shots": 10_000}
    with pytest.raises(SystemExit, match="REFUSING"):
        hk.check_confirmation(p, True, 10, 1_000)
    with pytest.raises(SystemExit, match="REFUSING"):
        hk.check_confirmation(p, True, None, None)
    hk.check_confirmation(p, True, 10, 10_000)


def test_each_job_has_its_own_hash_and_the_store_refuses_a_resend(
        tmp_path):
    import device_store as ds
    p = hk.plan(_points())
    hashes = hk.job_hashes(p["circuits"], hk.SHOTS, "dev")
    assert len(set(hashes)) == p["tasks"]
    assert hashes != hk.job_hashes(p["circuits"], hk.SHOTS, "other")
    ds.begin("F25", "pair00", "dev", hashes[0], tmp_path)
    with pytest.raises(ValueError, match="already sent"):
        ds.begin("F25", "pair00", "dev", hashes[0], tmp_path)


def test_a_qbraid_run_without_a_device_is_refused(tmp_path):
    import json
    pts = tmp_path / "points.json"
    pts.write_text(json.dumps(_points()), encoding="utf-8")
    with pytest.raises(SystemExit, match="--device is required"):
        hk.main(["run", "--points", str(pts)])


def test_sent_names_a_known_unit_and_a_job_id():
    """--sent records a job sent before ids were recorded (Task Z, #36)."""
    pairs_ = hk.plan(_points())["pairs"]
    assert hk.parse_sent(["pair00=a:b-qjob-1"], pairs_) == {
        "pair00": "a:b-qjob-1"}
    assert hk.parse_sent(None, pairs_) == {}
    for bad in ("pair99=x", "pair00", "pair00="):
        with pytest.raises(SystemExit, match="REFUSING"):
            hk.parse_sent([bad], pairs_)


def _device(task, shot, minute, simulator=True):
    from types import SimpleNamespace as NS
    return NS(id="dev", profile=NS(simulator=simulator, pricing=NS(
        perTask=task, perShot=shot, perMinute=minute)))


def test_require_free_refuses_a_qpu_listed_at_zero(tmp_path):
    """openquantum: QPUs are listed at 0 credits (catalog, 2026-12-04);
    that is trusted only after the probe measured a 0-cost job (D12)."""
    import json
    probe = tmp_path / "probe.json"
    with pytest.raises(SystemExit, match="not a simulator"):
        hk.check_free(_device(0, 0, 0, simulator=False), probe)
    # No probe path given: the default file, and the refusal (not a
    # TypeError) when that file does not list the device.
    with pytest.raises(SystemExit, match="qbraid_free_probe.json"):
        hk.check_free(_device(0, 0, 0, simulator=False))
    probe.write_text(json.dumps({"devices": {
        "dev": {"status": "COMPLETED", "cost": 0.0}}}), encoding="utf-8")
    hk.check_free(_device(0, 0, 0, simulator=False), probe)
    for entry in ({"status": "COMPLETED", "cost": 0.3},
                  {"status": "SENT"}, {"status": "COMPLETED"}):
        probe.write_text(json.dumps({"devices": {"dev": entry}}),
                         encoding="utf-8")
        with pytest.raises(SystemExit, match="not a simulator"):
            hk.check_free(_device(0, 0, 0, simulator=False), probe)


def test_require_free_refuses_any_device_with_a_price():
    """Claude may run only 0-credit devices (team lead, 2026-12-04)."""
    hk.check_free(_device(0, 0, 0))
    for prices in ((30, 0.145, 0), (0, 0, 12000), (0, None, 0)):
        with pytest.raises(SystemExit, match="REFUSING"):
            hk.check_free(_device(*prices))
    from types import SimpleNamespace as NS
    with pytest.raises(SystemExit, match="REFUSING"):
        hk.check_free(NS(id="dev", profile=NS()))


def test_a_simulator_never_takes_the_device_result_file():
    assert hk.output_for("aws_iqm_qpu_garnet") == hk.OUT
    for sim in ("aer", "qbraid_qbraid_sim_qir-sv", "aws_aws_sim_sv1",
                "fake_garnet"):
        assert hk.output_for(sim) != hk.OUT
    assert hk.output_for("qbraid_qbraid_sim_qir-sv").name == (
        "hardware_kernel_f25_qbraid_qbraid_sim_qir-sv.json")


def test_the_exact_kernel_at_two_repetitions_is_the_f17_kernel():
    """F34 computes its exact values itself; at reps 2 they must equal
    quantum_kernel's, which F25's points file holds."""
    pts = _points()
    assert np.allclose(hk.exact_kernel(pts["angles"], hk.REPS),
                       pts["exact_kernel"], atol=1e-9)


def test_f34_is_the_one_repetition_map_and_halves_the_depth():
    p25, p34 = hk.plan(_points()), hk.plan(_points(), 1)
    assert (p25["card"], p34["card"]) == ("F25", "F34")
    assert p34["tasks"] == 10 and p34["shots"] == 10_000
    assert p34["circuits"][4].depth() < p25["circuits"][4].depth()


def test_f34_is_judged_on_the_off_diagonal_entries_only():
    """Perfect diagonals and noise-level off-diagonals: F25's rule can pass,
    F34's must not (D14)."""
    points = _points()
    p = hk.plan(points, 1)
    E = hk.exact_kernel(points["angles"], 1)
    counts = []
    for i, j in p["pairs"]:
        if i == j:
            counts.append({"00000000": 1000})
        else:
            counts.append({"11111111": 1000})  # P(zeros) 0, below 1/256
    doc = hk.score_doc(points, {"backend": "x", "shots": 1000, "card": "F34",
                                "reps": 1, "pairs": p["pairs"],
                                "counts": counts})
    assert doc["verdict"] == "noise dominates"
    off = [n for n, (i, j) in enumerate(p["pairs"]) if i != j]
    assert doc["entries"][off[0]]["exact"] == round(
        float(E[p["pairs"][off[0]]]), 6)
    assert hk.output_for("fake_garnet", "F34").name == (
        "hardware_kernel_f34_fake_garnet.json")


def test_the_f34_falsifier_passes_on_the_noiseless_simulator():
    points = _points()
    p = hk.plan(points, 1)
    counts = hk.run_aer(p["circuits"], hk.SHOTS)
    doc = hk.score_doc(points, {"backend": "aer", "shots": hk.SHOTS,
                                "card": "F34", "reps": 1,
                                "pairs": p["pairs"], "counts": counts})
    assert doc["verdict"] == "signal survives"
    assert doc["mad"] < hk.FALSIFIER_MAD


def test_zero_probability_reads_each_key_format():
    assert hk.zero_probability({"00000000": 3, "00000001": 1}) == 0.75
    assert hk.zero_probability({"0x0": 1, "0x5": 1}) == 0.5
    assert hk.zero_probability({"0000 0000": 2, "1000 0000": 2}) == 0.5


def test_the_verdict_separates_signal_from_depolarized_noise():
    exact = [1, 1, 0.3, 0.6]
    assert hk.verdict(exact, exact)["verdict"] == "signal survives"
    flat = [hk.DEPOLARIZED] * 4
    assert hk.verdict(flat, exact)["verdict"] == "noise dominates"


def test_the_falsifier_passes_on_the_noiseless_simulator():
    points = _points()
    p = hk.plan(points)
    counts = hk.run_aer(p["circuits"], hk.SHOTS)
    doc = hk.score_doc(points, {"backend": "aer", "shots": hk.SHOTS,
                                "pairs": p["pairs"], "counts": counts})
    assert doc["verdict"] == "signal survives"
    assert doc["mad"] < hk.FALSIFIER_MAD
    assert doc["diagonal_mean"] == 1.0


def test_every_job_is_sent_before_the_first_result_is_read(tmp_path):
    """D16: the jobs join the queue together; a job already sent is fetched
    by its recorded id and never sent again."""
    from types import SimpleNamespace as NS
    import device_store as ds
    events = []

    def job(jid):
        def result():
            events.append(("result", jid))
            return NS(data=NS(get_counts=lambda: {"00000000": 1}))
        return NS(id=jid, result=result)

    def send(c, shots):
        events.append(("send", f"j{len(events)}"))
        return job(events[-1][1])

    p = hk.plan(_points(), 1)
    hashes = hk.job_hashes(p["circuits"], 1000, "dev")
    ds.begin("F34", "pair00", "dev", hashes[0], tmp_path)
    ds.mark_sent(hashes[0], "old-0", tmp_path)
    out = hk.send_then_collect(NS(run=send), "dev", job, p["circuits"],
                               1000, hashes, p["pairs"], "F34", tmp_path)
    kinds = [k for k, _ in events]
    assert kinds == ["send"] * 9 + ["result"] * 10
    assert events[9] == ("result", "old-0") and len(out) == 10


def test_each_refusal_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    src = SRC / "hardware_kernel.py"

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("    if not run:\n", "    if False:\n",
             "test_a_device_run_without_run_is_refused"),
            ("    if tasks != p[\"tasks\"] or shots != p[\"shots\"]:\n",
             "    if False:\n",
             "test_a_device_run_with_wrong_counts_is_refused"),
            ("        if not sep or not job_id or unit not in units(pairs_):\n",
             "        if False:\n",
             "test_sent_names_a_known_unit_and_a_job_id"),
            ("    if not getattr(device.profile, \"simulator\", False) and (\n",
             "    if False and (\n",
             "test_require_free_refuses_a_qpu_listed_at_zero"),
            ("    return entry.get(\"status\") == \"COMPLETED\" and "
             "entry.get(\"cost\") == 0\n",
             "    return True\n",
             "test_require_free_refuses_a_qpu_listed_at_zero"),
            ("    if any(p is None or float(p) != 0 for p in prices):\n",
             "    if False:\n",
             "test_require_free_refuses_any_device_with_a_price"),
            ("        v = verdict([measured[n] for n in off], "
             "[exact[n] for n in off])\n",
             "        pass\n",
             "test_f34_is_judged_on_the_off_diagonal_entries_only"),
            ("        jobs.append((unit, h, job))\n",
             "        jobs.append((unit, h, job)); job.result()\n",
             "test_every_job_is_sent_before_the_first_result_is_read"),
            ("        if sent_id:\n            job = load_job(sent_id)\n",
             "        if False:\n            job = load_job(sent_id)\n",
             "test_every_job_is_sent_before_the_first_result_is_read"),
            ("\"signal survives\" if mad < ref else",
             "\"signal survives\" if True else",
             "test_the_verdict_separates_signal_from_depolarized_noise")]:
        assert_can_fail([Mutation(src, old, new, expect_occurrences=1)],
                        test(target), target)

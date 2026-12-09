"""What a result was made with, so it can be reproduced (master plan F12).

PORTED 2026-11-30 from hsbc-qfraud-phase2 `experiments/phase2/src/provenance.py`
(Sprint 28 D4 part 3 and IMP-6 there), cut to the part this sprint needs.
Kept: the `provenance` block (generator, its commit, whether the generator
file matched that commit, seeds, library versions), the run id, the refusal
to replace another run's result unless the call states why, and the
read-back check before the result takes its place. Ported 2026-12-02 (F6
part 2, Sprint 2 Task G): `start`, `run_id_for` and resumable runs, which
record the number of resumes and any later commit. The field names are the
source's. ADR-0015 records the store's shape.

Added here (standing rule, CLAUDE.md): a result that holds a test score
carries its confusion counts at the stated operating points. `write_result`
refuses a document with `test_metrics` unless `confusion` holds integer
counts at both operating points (`POINTS`) on both test sets (`TEST_SETS`),
as docs/PROTOCOL_SPLIT.md section 4 requires (F15, Sprint 2).

Use:
    rid = provenance.new_run_id()
    provenance.write_result(path, doc, __file__, seeds=[7], run_id=rid)
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIREMENTS = ROOT / "experiments" / "requirements.txt"
RUN_ID = re.compile(r"[0-9a-f]{32}")
REQUIRED = ("generator", "generator_commit", "generator_clean", "seeds",
            "versions", "written_utc", "run_id")
COUNTS = ("tp", "fp", "tn", "fn")
# docs/PROTOCOL_SPLIT.md section 4: every scored result carries its counts
# at both operating points on both test sets (master plan F15, Sprint 2
# Task B). `confusion` maps each test set to each operating point.
TEST_SETS = ("test", "test_without_tail")
POINTS = ("t=0.5", "t=validation")


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()


def packages() -> list[str]:
    """The names in experiments/requirements.txt, in file order."""
    if not REQUIREMENTS.exists():
        return []
    out = []
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        m = re.match(r"[A-Za-z0-9][A-Za-z0-9._-]*", line)
        if m:
            out.append(m.group(0))
    return out


def versions() -> dict:
    """Python's version and each required package's; a package that is
    not installed is left out, not faked."""
    out = {"python": sys.version.split()[0]}
    for name in packages():
        try:
            out[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            continue
    return out


def record(generator, seeds) -> dict:
    """The block. `generator_clean` is False when the generator file
    differs from the commit, so a reader knows the commit alone does not
    reproduce it."""
    seeds = [int(s) for s in seeds]
    if not seeds:
        raise ValueError("a result records the seeds it used; none given")
    rel = Path(generator).resolve().relative_to(ROOT).as_posix()
    block = {}
    block["generator"] = rel
    block["generator_commit"] = _git("rev-parse", "HEAD")
    block["generator_clean"] = _git("status", "--porcelain", "--", rel) == ""
    block["seeds"] = seeds
    block["versions"] = versions()
    block["written_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return block


# Ids this process made. `write_result` lets a run rewrite its own file
# only with one of these, so an id copied out of a recorded result cannot
# replace it (source F165).
_ISSUED: set[str] = set()


def new_run_id() -> str:
    """One per run, made when the run starts; every write of that run
    passes the same id."""
    rid = uuid.uuid4().hex
    _ISSUED.add(rid)
    return rid


def sidecar(path) -> Path:
    """Where `run_id_for` keeps a result's run id: `<result>.run_id`,
    gitignored, plain text (the id, then one line per resume)."""
    path = Path(path)
    return path.with_name(path.name + ".run_id")


def run_id_for(path, resume: bool = False) -> str:
    """The run's id for the result at `path`, kept in its sidecar so a
    resume in a new process is the same run. A start makes a new id and
    writes the sidecar before any result exists; a resume reads it back,
    refusing when there is no sidecar, and adds a line."""
    side = sidecar(path)
    if not resume:
        rid = new_run_id()
        side.parent.mkdir(parents=True, exist_ok=True)
        side.write_text(rid + "\n", encoding="utf-8", newline="\n")
        return rid
    if not side.exists():
        raise FileNotFoundError(f"{side.name} not found: no started run to "
                                "resume; start with resume=False")
    lines = side.read_text(encoding="utf-8").splitlines()
    rid = lines[0].strip() if lines else ""
    if not RUN_ID.fullmatch(rid):
        raise ValueError(f"{side.name} does not start with a run id")
    with side.open("a", encoding="utf-8", newline="\n") as f:
        f.write("resumed\n")
    _ISSUED.add(rid)
    return rid


def _first_line(path: Path) -> str | None:
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[0].strip() if lines else ""


def start(path, resumable: bool = True,
          replace: str | None = None) -> tuple[str, bool]:
    """A run's id and whether it resumes, decided before any work.

    No result at `path`: a new run (sidecar written when `resumable`). A
    result there resumes only when it is not `complete` and its recorded
    run id is the sidecar's. Any other result there is refused now, with
    nothing computed. `replace`, a stated reason, starts a new run over a
    recorded result; the same reason must then go to `write_result`."""
    path = Path(path)
    if replace is not None:
        if not str(replace).strip():
            raise ValueError("replace must state why the recorded result goes")
        return new_run_id(), False
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            old = None
        old_run = (old.get("provenance") or {}).get("run_id") \
            if isinstance(old, dict) else None
        complete = isinstance(old, dict) and old.get("complete") is True
        if resumable and not complete and old_run \
                and _first_line(sidecar(path)) == old_run:
            return run_id_for(path, resume=True), True
        state = "a complete result" if complete else "a recorded result"
        raise FileExistsError(
            f"{path.name} holds {state} from run {old_run or '(no run id)'} "
            "that this run cannot resume; nothing was computed. Write to "
            "another path, or replace it deliberately (replace=)")
    if resumable:
        return run_id_for(path), False
    return new_run_id(), False


def _resumes(path, run_id: str) -> int:
    side = sidecar(path)
    if not side.exists():
        return 0
    lines = side.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != run_id:
        return 0
    return sum(1 for ln in lines[1:] if ln.strip() == "resumed")


def confusion_problems(doc: dict, test_sets=TEST_SETS) -> list[str]:
    """Why a scored document lacks its confusion counts; empty when it
    has them or holds no test score. `test_sets` is the protocol's own
    list; the default is the AML protocol's."""
    if "test_metrics" not in doc:
        return []
    conf = doc.get("confusion")
    if not isinstance(conf, dict) or not conf:
        return ["test_metrics without a confusion block (per test set, "
                "per operating point)"]
    out = []
    for name in test_sets:
        if not isinstance(conf.get(name), dict):
            out.append(f"confusion lacks test set {name!r}")
    for name, points in conf.items():
        if not isinstance(points, dict):
            continue
        for point in POINTS:
            if point not in points:
                out.append(f"confusion[{name!r}] lacks operating point "
                           f"{point!r}")
        for point, counts in points.items():
            if not isinstance(counts, dict) or any(
                    not isinstance(counts.get(k), int) for k in COUNTS):
                out.append(f"confusion[{name!r}][{point!r}] lacks integer "
                           "tp, fp, tn, fn")
    return out


def _plain(value):
    """numpy scalars and arrays as plain JSON values."""
    if hasattr(value, "tolist"):
        return value.tolist()
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def write_result(path, doc: dict, generator, seeds, run_id: str,
                 replace: str | None = None,
                 test_sets=TEST_SETS) -> dict:
    """Write `doc` with its provenance block to `path`; return what was
    written. `test_sets` names the protocol's test sets: the default is the
    AML protocol's (docs/PROTOCOL_SPLIT.md); a result on other data (F27,
    F28) names its own, and the block records them. Refuses, with nothing
    written:
      - an empty `test_sets`;
      - a run id that is not 32 hex characters;
      - a blank `replace` reason;
      - a scored document (`test_metrics`) without its confusion counts;
      - a file there from another run, unless `replace` states why (the
        reason and the replaced run's id are recorded in the block);
      - a file there from this id when this process did not make the id;
      - a file that does not read back equal to what was meant."""
    path = Path(path)
    if not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id):
        raise ValueError("write_result needs the run's id from new_run_id() "
                         "(32 hex characters)")
    if replace is not None and not str(replace).strip():
        raise ValueError("replace must state why the recorded result goes")
    if not test_sets:
        raise ValueError("test_sets must name at least one test set")
    missing = confusion_problems(doc, test_sets)
    if missing:
        raise ValueError("REFUSING to write a scored result: "
                         + "; ".join(missing))
    block = record(generator, seeds)
    block["run_id"] = run_id
    if tuple(test_sets) != TEST_SETS:
        block["test_sets"] = list(test_sets)
    resumes = _resumes(path, run_id)
    if resumes:
        block["resumed"] = resumes
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            old = None
        old_run = (old.get("provenance") or {}).get("run_id") \
            if isinstance(old, dict) else None
        if old_run != run_id:
            if replace is None:
                raise FileExistsError(
                    f"{path.name} holds a recorded result from another run "
                    f"({old_run or 'no run id'}); pass replace='<why>' to "
                    "replace it")
            block["replaces"] = {"reason": str(replace),
                                 "previous_run_id": old_run}
        else:
            if run_id not in _ISSUED:
                raise FileExistsError(
                    f"{path.name} holds run {run_id}, and this process did "
                    "not make or resume that id; resume a run with "
                    "run_id_for(path, resume=True)")
            prior = old.get("provenance") or {}
            if "replaces" in prior:
                block["replaces"] = prior["replaces"]
            # The run's first commit stays the block's commit; a resume at
            # another commit is added to `later_commits`, so a result built
            # under two commits says so.
            later = list(prior.get("later_commits", []))
            now_at = {"generator_commit": block["generator_commit"],
                      "generator_clean": block["generator_clean"]}
            if "generator_commit" in prior:
                first = {"generator_commit": prior["generator_commit"],
                         "generator_clean": prior.get("generator_clean")}
                if now_at != first and now_at not in later:
                    later.append(now_at)
                block.update(first)
            if later:
                block["later_commits"] = later
    out = {**doc, "provenance": block}
    text = json.dumps(out, indent=1, default=_plain) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    try:
        back = json.loads(tmp.read_text(encoding="utf-8"))
        if back != json.loads(text):
            raise OSError(f"{tmp.name} did not read back as written")
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return out


def problems(block) -> list[str]:
    """What a `provenance` block is missing or has malformed."""
    if not isinstance(block, dict):
        return ["no provenance block"]
    out = [f"missing {k}" for k in REQUIRED if k not in block]
    c = block.get("generator_commit")
    if "generator_commit" in block and not (
            isinstance(c, str) and len(c) == 40
            and all(ch in "0123456789abcdef" for ch in c)):
        out.append("generator_commit is not a full commit hash")
    if "generator_clean" in block and not isinstance(block["generator_clean"], bool):
        out.append("generator_clean is not true or false")
    s = block.get("seeds")
    if "seeds" in block and not (isinstance(s, list) and s
                                 and all(isinstance(x, int) for x in s)):
        out.append("seeds is not a non-empty list of integers")
    v = block.get("versions")
    if "versions" in block and not (isinstance(v, dict) and "python" in v):
        out.append("versions lacks python")
    r = block.get("run_id")
    if "run_id" in block and not (isinstance(r, str) and RUN_ID.fullmatch(r)):
        out.append("run_id is not 32 hex characters")
    return out

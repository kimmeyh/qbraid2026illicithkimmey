"""The test suite may not change committed evidence; and the proof and serial
markers for the suite.

PORTED from hsbc-qfraud-phase2's root conftest.py: the markers on
2026-11-24, and the evidence guard on 2026-12-02 (master plan F3, Sprint 2
Task F), once this repository had committed evidence. Sprint, IMP and
finding numbers below are that repository's.

THE EVIDENCE GUARD (IMP-3, Sprint 22 there). Every file under
`experiments/results/`, and `data/MANIFEST.md`, that git tracks, PLUS every
untracked file there that the root `.gitignore` does not ignore, is hashed
when the pytest session starts and again when it ends. If any file changed,
appeared, disappeared or changed the case of its name, the session fails
and names it. A generator run OUTSIDE pytest (`write_result`) is not
affected; one run while a pytest session is open fails that session, which
is the point.

WHY A SESSION CHECK, NOT ANOTHER TEST. There, a test ran a report generator
that rewrote a committed report and never restored it. It was invisible
while the rewrite produced identical bytes; when the data grew, the test
silently rewrote the evidence mid-suite and other tests flickered. A
per-test fix protects one test; this protects the evidence from all of
them, including tests not yet written. A test that regenerates and RESTORES
leaves the bytes unchanged and passes.

WHY AT THE REPOSITORY ROOT. pytest calls `pytest_sessionstart` only for an
"initial" conftest: one in or above a path on the command line. Beside
`pytest.ini` it is initial for every invocation inside the repository, and
a session that ends with no snapshot FAILS.

HARDENED THERE AFTER TWO SECURITY REVIEWS (2026-10-06 and 2026-10-07):
  - git unable to list the files, or a listing without the anchor file
    (a wrong repository, index or root): the run FAILS. Inherited
    `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_OBJECT_DIRECTORY`
    are removed before git runs;
  - untracked, non-ignored files are in the snapshot, judged by the ROOT
    `.gitignore` only, so a test cannot hide a new file by writing a nested
    `.gitignore`;
  - file names are read with `-z` as UTF-8, so names git would quote are
    hashed, not recorded as missing;
  - a symlink is hashed as its target path, not its target's bytes;
  - a case-only rename is a change, even on a case-insensitive disk;
  - any non-failing exit status becomes a failure when a change is found;
  - the failure is also written to stderr from `pytest_sessionfinish`, so it
    shows under `--no-summary`;
  - evidence that was ALREADY modified when the run started is named in a
    warning: the snapshot is the disk, not the commit.

KNOWN LIMITS, covered by CI rather than here. CI's clean-tree step runs
`git status --porcelain` after pytest exits, which no pytest flag can skip.
It covers `--noconftest`, writes that land after the session ends, and a
run killed mid-test. Ignored files (the per-row scores under
`data/processed/`) are out of scope by design.
"""
from __future__ import annotations

import ast
import hashlib
import inspect
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
EVIDENCE_PATHS = ("experiments/results", "data/MANIFEST.md")
ANCHOR = "experiments/results/data_profile.json"
_GIT_ENV_DROP = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                 "GIT_OBJECT_DIRECTORY")
FAILING = (pytest.ExitCode.TESTS_FAILED, pytest.ExitCode.INTERRUPTED,
           pytest.ExitCode.INTERNAL_ERROR, pytest.ExitCode.USAGE_ERROR)

# Set by pytest_sessionstart; the liveness test reads it. If it is False when
# the suite runs, the guard was bypassed (for example with --noconftest).
GUARD_ACTIVE = False

_BEFORE: dict[str, str] | None = None
_UNCHECKED_REASON: str | None = None
_CHANGED: list[str] = []
_DIRTY_AT_START: list[str] = []


def _git(*args: str) -> str | None:
    """stdout of a git command in ROOT, or None if git could not run."""
    env = {k: v for k, v in os.environ.items() if k not in _GIT_ENV_DROP}
    try:
        out = subprocess.run(["git", "-C", str(ROOT), *args],
                             capture_output=True, env=env, timeout=30)
    except Exception:                                   # noqa: BLE001
        return None
    if out.returncode != 0:
        return None
    return out.stdout.decode("utf-8", errors="surrogateescape")


def _evidence_files() -> list[str] | None:
    """Tracked files plus untracked files the root .gitignore does not
    ignore, in the evidence paths. NUL-separated, so no name is quoted."""
    files: set[str] = set()
    for extra in ((), ("--others", "--exclude-from=.gitignore")):
        out = _git("ls-files", "-z", *extra, "--", *EVIDENCE_PATHS)
        if out is None:
            return None
        files.update(n for n in out.split("\0") if n)
    return sorted(files)


def _dirty_at_start() -> list[str]:
    """Evidence paths already modified, added or deleted at session start.
    With -z, a rename or copy entry is followed by its ORIGINAL path as a
    separate field, which is skipped."""
    out = _git("status", "--porcelain", "-z", "--untracked-files=all", "--",
               *EVIDENCE_PATHS)
    fields = iter((out or "").split("\0"))
    dirty = []
    for entry in fields:
        if len(entry) < 4:
            continue
        dirty.append(entry[3:])
        if entry[0] in "RC":
            next(fields, None)
    return sorted(dirty)


def _case_mismatch(p: Path, listings: dict[Path, set[str]]) -> bool:
    """True if `p` exists but its directory holds it under a name that
    differs only in case (a case-insensitive disk opens it anyway)."""
    parent = p.parent
    if parent not in listings:
        try:
            listings[parent] = set(os.listdir(parent))
        except OSError:
            listings[parent] = set()
    return p.name not in listings[parent]


def _hashes(paths) -> dict[str, str]:
    result: dict[str, str] = {}
    listings: dict[Path, set[str]] = {}
    for rel in paths:
        p = ROOT / rel
        if p.is_symlink():
            result[rel] = "link:" + os.readlink(p)
        elif not p.is_file():
            result[rel] = "<missing>"
        elif _case_mismatch(p, listings):
            result[rel] = "<name case changed>"
        else:
            result[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def pytest_sessionstart(session):
    global _BEFORE, _UNCHECKED_REASON, GUARD_ACTIVE
    GUARD_ACTIVE = True
    paths = _evidence_files()
    if paths is None:
        _UNCHECKED_REASON = ("git could not list the evidence files, so the "
                             "suite could NOT be checked for changes to "
                             "committed evidence. That is not a pass.")
        return
    if ANCHOR not in paths:
        _UNCHECKED_REASON = (f"git listed {len(paths)} evidence files without "
                             f"{ANCHOR}, so it was looking at the wrong tree "
                             "or index. The suite was NOT checked. That is "
                             "not a pass.")
        return
    _DIRTY_AT_START[:] = _dirty_at_start()
    _BEFORE = _hashes(paths)


def _fail(session) -> None:
    if session.exitstatus not in FAILING:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED


def pytest_sessionfinish(session, exitstatus):
    global _UNCHECKED_REASON
    if _BEFORE is None and not _UNCHECKED_REASON:
        _UNCHECKED_REASON = ("the evidence guard took no snapshot: "
                             "pytest_sessionstart never ran for it. The suite "
                             "was NOT checked. That is not a pass.")
    if _UNCHECKED_REASON:
        _fail(session)
        sys.stderr.write(f"\nEVIDENCE NOT CHECKED -- RUN FAILED: "
                         f"{_UNCHECKED_REASON}\n")
        return
    after_paths = _evidence_files()
    if after_paths is None:
        _CHANGED[:] = ["<git could not list the evidence files at session end>"]
    else:
        after = _hashes(sorted(set(_BEFORE) | set(after_paths)))
        _CHANGED[:] = [rel for rel in sorted(after)
                       if _BEFORE.get(rel, "<absent>") != after[rel]]
    if _CHANGED:
        _fail(session)
        sys.stderr.write("\nTHE SUITE CHANGED COMMITTED EVIDENCE: "
                         + ", ".join(_CHANGED[:10]) + "\n")


# A red proof breaks a guarded file and runs the guard's test in a nested
# pytest, so each costs a process start and most of the suite's time.
# Marked here from the test's own source, in one place, so a new proof is
# marked with nothing to remember. The per-push CI job runs
# `-m "not proof and not slow"`; the full CI job (ready for review) and the
# local Phase 5 full suite run every proof (Sprint 30 Task L, D9).
# Calls are read from the syntax tree, not by substring: a substring test
# matched the helper `_fails(` inside `def test_the_wrong_endpoint_fails():`
# and took a regular guard out of the push job (PR 74 review).
PROOF_CALLS = frozenset({"assert_can_fail", "run_pytest"})
_PROOF_CALLS_BY_MODULE: dict[str, frozenset[str]] = {}


def _called(fn) -> set[str]:
    """The names `fn`'s body calls (`f(...)` and `x.f(...)`); empty when
    its source cannot be read, so the test stays in the push job."""
    try:
        tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    except (OSError, TypeError, SyntaxError):
        return set()
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name):
                out.add(f.id)
            elif isinstance(f, ast.Attribute):
                out.add(f.attr)
    return out


def _proof_calls(module) -> frozenset[str]:
    """PROOF_CALLS plus each of the module's own helpers that makes one,
    such as `_proof(...)`, followed through helpers of helpers."""
    name = getattr(module, "__name__", "")
    if name not in _PROOF_CALLS_BY_MODULE:
        helpers = {n: _called(f) for n, f in inspect.getmembers(
                       module, inspect.isfunction)
                   if f.__module__ == name and not n.startswith("test")}
        calls = set(PROOF_CALLS)
        grew = True
        while grew:
            grew = False
            for n, called in helpers.items():
                if n not in calls and called & calls:
                    calls.add(n)
                    grew = True
        _PROOF_CALLS_BY_MODULE[name] = frozenset(calls)
    return _PROOF_CALLS_BY_MODULE[name]


def is_proof(item) -> bool:
    fn = getattr(item, "function", None)
    if fn is None:
        return False
    return bool(_called(fn) & _proof_calls(inspect.getmodule(fn)))


# Test files that cannot share the machine with other test files, so the
# parallel local run (F177 change d, `-n auto --dist loadfile`) leaves them
# out and they run after it, alone (`-m serial`). Each writes a file inside
# the repository, or reads state another file writes there: a token a hook
# reads, an evidence file it restores in a `finally`, a hook or guard file
# it edits and restores. Chosen on the safe side from a search for writes
# outside `tmp_path` and restores (Sprint 31 Task C); a file leaves this
# list only with the reason it is safe.
# PORTED 2026-11-24: trimmed to the listed files that exist in this
# repository. The source list also named that repository's evidence,
# hardware and paper tests, which were not ported.
SERIAL_FILES = frozenset({
    "test_ci_status.py", "test_cross_repo_write_guard.py",
    "test_pre_commit_hook.py",
    # Ported 2026-11-28 (D4 option 1); serial in the source list too.
    "test_confidentiality_scan.py", "test_guard_discipline.py",
    "test_injection.py",
})


def pytest_collection_modifyitems(config, items):
    for item in items:
        if is_proof(item):
            item.add_marker(pytest.mark.proof)
        if Path(str(item.fspath)).name in SERIAL_FILES:
            item.add_marker(pytest.mark.serial)


# A red proof mutates a tracked file and restores it from the bytes it read
# first. Two proofs on the same file in two xdist workers interleave: the
# second reads the first's mutation as the original and restores it. That
# left a mutated figure in a learning document, committed in dfb1694 and
# caught by CI (Sprint 31 Task N). So a proof in an xdist worker fails at
# setup, before its body mutates anything. Only selected proofs reach setup,
# so `-m "not proof" -n auto` still runs.
PROOFS_UNDER_XDIST = ("red proof refused inside xdist worker {w}: a proof "
                      "mutates and restores a tracked file, and two workers "
                      "on one file leave a mutation behind. Run proofs "
                      "without -n (pytest -m proof).")


def proof_under_xdist(item, worker: str | None) -> str | None:
    """The refusal for a proof item set up in an xdist worker, or None."""
    if worker and item.get_closest_marker("proof"):
        return PROOFS_UNDER_XDIST.format(w=worker)
    return None


def pytest_runtest_setup(item):
    why = proof_under_xdist(item, os.environ.get("PYTEST_XDIST_WORKER"))
    if why:
        pytest.fail(why, pytrace=False)


def pytest_terminal_summary(terminalreporter):
    if _DIRTY_AT_START:
        terminalreporter.write_sep(
            "!", "EVIDENCE WAS ALREADY MODIFIED WHEN THIS RUN STARTED")
        for rel in _DIRTY_AT_START[:20]:
            terminalreporter.write_line(f"  modified before the run: {rel}")
        terminalreporter.write_line(
            "This run compared against those modified files, not the commit. "
            "If no generator run or deliberate edit explains them, a killed "
            "test may have left them: `git diff -- experiments/results`.")
    if _UNCHECKED_REASON:
        terminalreporter.write_sep("!", "EVIDENCE NOT CHECKED -- RUN FAILED")
        terminalreporter.write_line(_UNCHECKED_REASON)
    if _CHANGED:
        terminalreporter.write_sep(
            "!", "THE SUITE CHANGED COMMITTED EVIDENCE")
        for rel in _CHANGED:
            terminalreporter.write_line(f"  changed: {rel}")
        terminalreporter.write_line(
            "A test wrote, created or deleted a file in an evidence path "
            "and did not restore it. Restore it (`git checkout -- <file>`, or "
            "delete a created file) and fix the test to clean up in a "
            "`finally`.")

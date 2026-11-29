"""Proof and serial markers for the test suite.

PORTED 2026-11-24 from hsbc-qfraud-phase2. That repository's conftest.py
began with an evidence-immutability session guard (IMP-3, Sprint 22): it
hashed every file under its results folders when the pytest session started
and again when it ended, and failed the run if any file changed. This
repository has no committed evidence yet, so the guard was LEFT BEHIND,
together with its terminal summary, which reported only on that guard. When
this repository first commits evidence, re-add the guard from the source
conftest.py, pointed at this repository's results folders and at an anchor
file that always exists there.

What remains: the `proof` and `serial` markers applied at collection, and the
refusal to run a red proof inside an xdist worker.
"""
from __future__ import annotations

import ast
import inspect
import os
import textwrap
from pathlib import Path

import pytest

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

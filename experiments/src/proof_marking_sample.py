"""Sample functions for `test_ci_workflow.py`'s proof-marking cases.

PORTED 2026-11-28. In hsbc-qfraud-phase2 those cases imported that
repository's own test modules (`test_f166_docs`, `test_outcome_record_required`,
`test_phase2_figures_resolve`), which are not ported. This module holds the
same shapes. Nothing here runs: `conftest.is_proof` reads the source only.
The file name does not start with `test_`, so pytest does not collect it.
"""
from __future__ import annotations

from injection import Mutation, assert_can_fail, run_pytest  # noqa: F401


def _proof(label: str) -> None:
    """A module helper that makes a proof call."""
    assert_can_fail([], lambda: run_pytest("x", "."), label)


def _fails(node: str) -> None:
    """A helper whose name a test name can contain (PR 74 review)."""
    assert_can_fail([], lambda: run_pytest(node, "."), "fails")


def test_direct_proof():
    assert_can_fail([], lambda: run_pytest("x", "."), "direct")


def test_proof_through_a_helper():
    _proof("through a helper")


def test_plain_guard():
    assert 1 + 1 == 2


def test_the_wrong_endpoint_fails():
    """Named like the `_fails` helper and calls no proof: not a proof."""
    assert "endpoint" in "the wrong endpoint"


def test_the_pool_can_fail():
    _fails("pool")

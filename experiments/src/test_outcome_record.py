"""Every committed scored result records its per-row scores with their
SHA-256, and its provenance block is whole (master plan F6, Sprint 2 Task
G; the source's test_outcome_record_required.py, adapted). Committed
results are checked, never rewritten. Each rule is proven red by
`test_each_rule_can_fail`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
OR = SRC / "outcome_record.py"
RESULTS = ROOT / "experiments" / "results"
sys.path.insert(0, str(SRC))
import outcome_record as orec  # noqa: E402
import provenance  # noqa: E402

COMMITTED = sorted(RESULTS.glob("*.json"))
SHA = "a" * 64


def test_there_are_scored_results_to_check():
    """A guard over no files is vacuous."""
    scored = [p for p in COMMITTED
              if "test_metrics" in json.loads(p.read_text(encoding="utf-8"))]
    assert len(scored) >= 3, [p.name for p in scored]


@pytest.mark.parametrize("path", COMMITTED, ids=lambda p: p.name)
def test_every_committed_result_records_its_outcomes(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert orec.problems(doc) == []
    assert provenance.problems(doc.get("provenance")) == []
    # A result on other data names its own test sets in its block, which
    # write_result checked (Sprint 2 Task K, F27); the AML default otherwise.
    sets = doc["provenance"].get("test_sets", provenance.TEST_SETS)
    assert provenance.confusion_problems(doc, sets) == []


@pytest.mark.parametrize("path", COMMITTED, ids=lambda p: p.name)
def test_no_recorded_score_file_has_changed(path):
    assert orec.stale(json.loads(path.read_text(encoding="utf-8"))) == []


def test_a_scored_result_without_its_scores_is_refused():
    assert orec.problems({"test_metrics": {}}) != []
    assert orec.problems({"test_metrics": {}, "sources": {"f15": "x"}}) != []
    assert orec.problems({"test_metrics": {}, "per_row_scores": {"path": "p"}})


def test_a_malformed_hash_is_refused():
    doc = {"test_metrics": {}, "per_row_scores": {"path": "p", "sha256": "x"}}
    assert orec.problems(doc) != []


def test_well_formed_blocks_pass():
    assert orec.problems({"test_metrics": {}, "per_row_scores":
                          {"path": "p", "sha256": SHA}}) == []
    assert orec.problems({"test_metrics": {}, "sources":
                          {"f15_scores_sha256": SHA}}) == []
    assert orec.problems({"rows": 3}) == []


def test_a_changed_score_file_is_named_and_an_absent_one_is_not(tmp_path,
                                                                 monkeypatch):
    monkeypatch.setattr(orec, "ROOT", tmp_path)
    p = tmp_path / "s.parquet"
    pd.DataFrame({"a": [1, 2]}).to_parquet(p)
    block = orec.scores_block(p)
    assert block["n_rows"] == 2 and block["path"] == "s.parquet"
    doc = {"per_row_scores": block}
    assert orec.stale(doc) == []
    pd.DataFrame({"a": [1, 3]}).to_parquet(p)
    assert orec.stale(doc) == ["s.parquet"]
    p.unlink()
    assert orec.stale(doc) == []


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ('    return [f"a scored result without {SCORES_KEY} or sources '
             "naming its \"\n",
             '    return [] and [f"a scored result without {SCORES_KEY} or '
             "sources naming its \"\n",
             "test_a_scored_result_without_its_scores_is_refused"),
            ("        if not isinstance(block[\"sha256\"], str) or "
             "len(block[\"sha256\"]) != 64:\n",
             "        if False:\n",
             "test_a_malformed_hash_is_refused"),
            ("        if p.exists() and sha256_of(p) != digest:\n",
             "        if False:\n",
             "test_a_changed_score_file_is_named_and_an_absent_one_is_not"),
            ("        if p.exists() and sha256_of(p) != digest:\n",
             "        if sha256_of(p) != digest:\n",
             "test_a_changed_score_file_is_named_and_an_absent_one_is_not")]:
        assert_can_fail([Mutation(OR, old, new, expect_occurrences=1)],
                        test(target), target)

"""Every result carries what it was made with, and a scored result carries
its confusion counts (master plan F12, Sprint 1 Task E).

Each required field has a test in which only that field is missing, and each
refusal has a test of its own; `test_each_field_and_refusal_can_fail` breaks
the writer one line at a time and shows the matching test go red
(`docs/SPRINT_PLANNING.md`, one test per term, each proven red).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
PROV = SRC / "provenance.py"
sys.path.insert(0, str(SRC))
import provenance as pv  # noqa: E402

COUNTS = {"tp": 3, "fp": 1, "tn": 90, "fn": 6}


def _full():
    """A complete confusion block: both test sets, both operating points.
    Literal names, not pv.TEST_SETS or pv.POINTS, so a proof that edits
    those constants changes the check and not this fixture."""
    return {s: {p: dict(COUNTS) for p in ("t=0.5", "t=validation")}
            for s in ("test", "test_without_tail")}


def _scored(conf):
    return {"test_metrics": {"f1": 0.5}, "confusion": conf}


@pytest.fixture
def no_replace(monkeypatch):
    """A refusal test must not reach the write it refuses: the final
    `os.replace` fails at once, so a removed refusal shows as a wrong error,
    not as a written file."""
    def _fail(*_a, **_k):
        raise AssertionError("the refused write was attempted")
    monkeypatch.setattr(pv.os, "replace", _fail)


def _write(path, doc=None, **kw):
    kw.setdefault("run_id", pv.new_run_id())
    return pv.write_result(path, doc or {"value": 1}, THIS, [7], **kw)


def test_a_written_result_carries_every_required_field(tmp_path):
    out = _write(tmp_path / "r.json")
    on_disk = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert on_disk == out
    block = on_disk["provenance"]
    for field in pv.REQUIRED:
        assert field in block, f"the writer left out {field}"
    assert pv.problems(block) == []
    assert block["generator"] == THIS.relative_to(ROOT).as_posix()
    assert block["seeds"] == [7]
    assert block["versions"]["python"] == sys.version.split()[0]


@pytest.mark.parametrize("field", pv.REQUIRED)
def test_a_block_missing_one_field_is_reported(tmp_path, field):
    block = dict(_write(tmp_path / "r.json")["provenance"])
    del block[field]
    assert pv.problems(block) == [f"missing {field}"]


def test_a_result_needs_its_seeds(tmp_path):
    with pytest.raises(ValueError, match="seeds"):
        pv.write_result(tmp_path / "r.json", {}, THIS, [],
                        run_id=pv.new_run_id())
    assert not (tmp_path / "r.json").exists()


def test_a_scored_result_without_confusion_is_refused(tmp_path, no_replace):
    with pytest.raises(ValueError, match="REFUSING"):
        _write(tmp_path / "r.json", {"test_metrics": {"f1": 0.5}})
    assert not (tmp_path / "r.json").exists()


def test_a_confusion_entry_missing_a_count_is_refused(tmp_path, no_replace):
    conf = _full()
    del conf["test"]["t=0.5"]["fn"]
    with pytest.raises(ValueError, match="tp, fp, tn, fn"):
        _write(tmp_path / "r.json", _scored(conf))


# One test per required test set and per required operating point, in each
# of which only that one is missing (Sprint 2 Task B, F15).
@pytest.mark.parametrize("name", ["test", "test_without_tail"])
def test_a_missing_test_set_is_refused(tmp_path, no_replace, name):
    conf = _full()
    del conf[name]
    with pytest.raises(ValueError, match=f"lacks test set '{name}'"):
        _write(tmp_path / "r.json", _scored(conf))
    assert not (tmp_path / "r.json").exists()


@pytest.mark.parametrize("point", ["t=0.5", "t=validation"])
def test_a_missing_operating_point_is_refused(tmp_path, no_replace, point):
    conf = _full()
    del conf["test_without_tail"][point]
    with pytest.raises(ValueError, match=f"lacks operating point '{point}'"):
        _write(tmp_path / "r.json", _scored(conf))
    assert not (tmp_path / "r.json").exists()


def test_a_scored_result_with_its_counts_is_written(tmp_path):
    out = _write(tmp_path / "r.json", _scored(_full()))
    assert out["confusion"] == _full()


# Sprint 2 Task K (F27): a result on other data names its own test sets.
def _one_set():
    return {"test": {p: dict(COUNTS) for p in ("t=0.5", "t=validation")}}


def test_a_protocols_own_test_sets_are_accepted_and_recorded(tmp_path):
    out = _write(tmp_path / "r.json", _scored(_one_set()),
                 test_sets=("test",))
    assert out["provenance"]["test_sets"] == ["test"]


def test_a_protocols_own_test_set_is_still_required(tmp_path, no_replace):
    conf = {"holdout": _one_set()["test"]}
    with pytest.raises(ValueError, match="lacks test set 'test'"):
        _write(tmp_path / "r.json", _scored(conf), test_sets=("test",))
    assert not (tmp_path / "r.json").exists()


def test_an_empty_test_set_list_is_refused(tmp_path, no_replace):
    with pytest.raises(ValueError, match="at least one test set"):
        _write(tmp_path / "r.json", _scored(_full()), test_sets=())
    assert not (tmp_path / "r.json").exists()


def test_another_runs_result_is_refused_without_a_reason(tmp_path, monkeypatch):
    _write(tmp_path / "r.json")
    def _fail(*_a, **_k):
        raise AssertionError("the refused write was attempted")
    monkeypatch.setattr(pv.os, "replace", _fail)
    with pytest.raises(FileExistsError, match="another run"):
        _write(tmp_path / "r.json")


def test_a_stated_reason_replaces_and_is_recorded(tmp_path):
    first = _write(tmp_path / "r.json")["provenance"]["run_id"]
    out = _write(tmp_path / "r.json", replace="protocol fixed")
    assert out["provenance"]["replaces"] == {"reason": "protocol fixed",
                                             "previous_run_id": first}


def test_a_blank_reason_is_refused(tmp_path, no_replace):
    with pytest.raises(ValueError, match="why"):
        _write(tmp_path / "r.json", replace="  ")


def test_a_copied_run_id_is_refused(tmp_path, monkeypatch):
    rid = _write(tmp_path / "r.json")["provenance"]["run_id"]
    monkeypatch.setattr(pv, "_ISSUED", set())
    def _fail(*_a, **_k):
        raise AssertionError("the refused write was attempted")
    monkeypatch.setattr(pv.os, "replace", _fail)
    with pytest.raises(FileExistsError, match="did not make"):
        _write(tmp_path / "r.json", run_id=rid)


def test_a_malformed_run_id_is_refused(tmp_path, no_replace):
    with pytest.raises(ValueError, match="32 hex"):
        _write(tmp_path / "r.json", run_id="run-1")


def test_a_value_json_cannot_hold_is_refused(tmp_path, no_replace):
    """Added 2026-11-30 (PR 8 review): CI's diff-coverage gate found this
    refusal untested."""
    with pytest.raises(TypeError, match="not JSON serializable"):
        _write(tmp_path / "r.json", {"value": object()})
    assert not (tmp_path / "r.json").exists()


def test_a_file_that_reads_back_wrong_is_refused(tmp_path, monkeypatch):
    """The temporary file is read back before it takes the result's place;
    a mismatch leaves no result and no temporary file. Added 2026-11-30
    (PR 8 review), as above."""
    real = pv.Path.read_text

    def _garbled(self, *a, **k):
        return "{}" if self.name.endswith(".tmp") else real(self, *a, **k)
    monkeypatch.setattr(pv.Path, "read_text", _garbled)
    with pytest.raises(OSError, match="did not read back"):
        _write(tmp_path / "r.json")
    assert not (tmp_path / "r.json").exists()
    assert not (tmp_path / "r.json.tmp").exists()


def test_the_same_run_may_rewrite_its_result(tmp_path):
    rid = pv.new_run_id()
    _write(tmp_path / "r.json", {"value": 1}, run_id=rid)
    assert _write(tmp_path / "r.json", {"value": 2}, run_id=rid)["value"] == 2


def test_each_field_and_refusal_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    written = "test_a_written_result_carries_every_required_field"
    for line, label in [
            ('    block["generator"] = rel\n', "generator"),
            ('    block["generator_commit"] = _git("rev-parse", "HEAD")\n',
             "generator_commit"),
            ('    block["generator_clean"] = _git("status", "--porcelain", '
             '"--", rel) == ""\n', "generator_clean"),
            ('    block["seeds"] = seeds\n', "seeds"),
            ('    block["versions"] = versions()\n', "versions"),
            ('    block["written_utc"] = datetime.now(timezone.utc)'
             '.isoformat(timespec="seconds")\n', "written_utc"),
            ('    block["run_id"] = run_id\n', "run_id")]:
        assert_can_fail([Mutation(PROV, line, "", expect_occurrences=1)],
                        test(written), f"the writer leaves out {label}")
    assert_can_fail([Mutation(PROV, "    out = [f\"missing {k}\" for k in "
                              "REQUIRED if k not in block]\n",
                              "    out = []\n", expect_occurrences=1)],
                    test("test_a_block_missing_one_field_is_reported"),
                    "problems() ignores a missing field")
    assert_can_fail([Mutation(PROV, "    if not seeds:\n",
                              "    if False:\n", expect_occurrences=1)],
                    test("test_a_result_needs_its_seeds"),
                    "a result with no seeds")
    assert_can_fail([Mutation(PROV, "    if missing:\n", "    if False:\n",
                              expect_occurrences=1)],
                    test("test_a_scored_result_without_confusion_is_refused"),
                    "a scored result with no confusion counts")
    assert_can_fail([Mutation(PROV, "                    not isinstance("
                              "counts.get(k), int) for k in COUNTS):\n",
                              "                    False for k in COUNTS):\n",
                              expect_occurrences=1)],
                    test("test_a_confusion_entry_missing_a_count_is_refused"),
                    "a confusion entry missing a count")
    # Each required test set and operating point, one at a time (F15).
    for line, new, target in [
            ('TEST_SETS = ("test", "test_without_tail")\n',
             'TEST_SETS = ("test_without_tail",)\n',
             "test_a_missing_test_set_is_refused[test]"),
            ('TEST_SETS = ("test", "test_without_tail")\n',
             'TEST_SETS = ("test",)\n',
             "test_a_missing_test_set_is_refused[test_without_tail]"),
            ('POINTS = ("t=0.5", "t=validation")\n',
             'POINTS = ("t=validation",)\n',
             "test_a_missing_operating_point_is_refused[t=0.5]"),
            ('POINTS = ("t=0.5", "t=validation")\n',
             'POINTS = ("t=0.5",)\n',
             "test_a_missing_operating_point_is_refused[t=validation]")]:
        assert_can_fail([Mutation(PROV, line, new, expect_occurrences=1)],
                        test(target), f"{target} not checked")
    # A protocol's own test sets (Sprint 2 Task K, F27).
    own = "test_a_protocols_own_test_sets_are_accepted_and_recorded"
    for line, new in [
            ("    for name in test_sets:\n", "    for name in TEST_SETS:\n"),
            ("    missing = confusion_problems(doc, test_sets)\n",
             "    missing = confusion_problems(doc)\n"),
            ('        block["test_sets"] = list(test_sets)\n', "")]:
        assert_can_fail([Mutation(PROV, line, new, expect_occurrences=1)],
                        test(own), "a protocol's own test sets ignored")
    assert_can_fail([Mutation(PROV, "    if not test_sets:\n",
                              "    if False:\n", expect_occurrences=1)],
                    test("test_an_empty_test_set_list_is_refused"),
                    "an empty test set list")
    assert_can_fail([Mutation(PROV, "        if not isinstance(conf.get(name)"
                              ", dict):\n", "        if False:\n",
                              expect_occurrences=1)],
                    test("test_a_protocols_own_test_set_is_still_required"),
                    "a protocol's own test set not required")
    assert_can_fail([Mutation(PROV, "            if replace is None:\n",
                              "            if False:\n",
                              expect_occurrences=1)],
                    test("test_another_runs_result_is_refused_without_a_reason"),
                    "another run's result replaced with no reason")
    assert_can_fail([Mutation(PROV, "            if run_id not in _ISSUED:\n",
                              "            if False:\n", expect_occurrences=1)],
                    test("test_a_copied_run_id_is_refused"),
                    "a copied run id")
    assert_can_fail([Mutation(PROV, "    if replace is not None and not "
                              "str(replace).strip():\n",
                              "    if False:\n", expect_occurrences=1)],
                    test("test_a_blank_reason_is_refused"),
                    "a blank replace reason")
    assert_can_fail([Mutation(PROV, "    raise TypeError(f\"{type(value)"
                              ".__name__} is not JSON serializable\")\n",
                              "    return str(value)\n",
                              expect_occurrences=1)],
                    test("test_a_value_json_cannot_hold_is_refused"),
                    "a value JSON cannot hold written as text")
    assert_can_fail([Mutation(PROV, "        if back != json.loads(text):\n",
                              "        if False:\n", expect_occurrences=1)],
                    test("test_a_file_that_reads_back_wrong_is_refused"),
                    "a garbled temporary file put in place")
    # PR 8 review: this refusal had a test but no proof.
    assert_can_fail([Mutation(PROV, "    if not isinstance(run_id, str) or "
                              "not RUN_ID.fullmatch(run_id):\n",
                              "    if False:\n", expect_occurrences=1)],
                    test("test_a_malformed_run_id_is_refused"),
                    "a malformed run id")

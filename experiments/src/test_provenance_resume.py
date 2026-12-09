"""A stopped run resumes into its own result, and nothing else does
(master plan F6, Sprint 2 Task G; `provenance.start` and `run_id_for`,
ported from hsbc-qfraud-phase2, where F165 and the PR 63 and PR 74
reviews set these rules). Each rule is proven red by
`test_each_rule_can_fail`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
PV = SRC / "provenance.py"
sys.path.insert(0, str(SRC))
import provenance as pv  # noqa: E402

GEN = SRC / "provenance.py"  # any tracked file serves as the generator


def _write(path, rid, doc=None, **kw):
    return pv.write_result(path, doc or {"rows": 1}, GEN, seeds=[0],
                           run_id=rid, **kw)


def test_a_new_run_writes_its_sidecar_before_any_result(tmp_path):
    path = tmp_path / "r.json"
    rid, resumed = pv.start(path)
    assert not resumed and not path.exists()
    assert pv.sidecar(path).read_text(encoding="utf-8").strip() == rid


def test_an_incomplete_result_of_the_same_run_resumes(tmp_path):
    path = tmp_path / "r.json"
    rid, _ = pv.start(path)
    _write(path, rid)
    pv._ISSUED.discard(rid)  # a new process: the id is not in memory
    rid2, resumed = pv.start(path)
    assert resumed and rid2 == rid
    out = _write(path, rid2)
    assert out["provenance"]["resumed"] == 1


def test_a_complete_result_is_never_resumed(tmp_path):
    path = tmp_path / "r.json"
    rid, _ = pv.start(path)
    _write(path, rid, {"rows": 1, "complete": True})
    with pytest.raises(FileExistsError, match="complete result"):
        pv.start(path)


def test_another_runs_result_is_refused_before_any_work(tmp_path):
    path = tmp_path / "r.json"
    _write(path, pv.new_run_id())  # no sidecar: not resumable
    with pytest.raises(FileExistsError, match="cannot resume"):
        pv.start(path)


def test_a_resume_without_a_sidecar_is_refused(tmp_path):
    with pytest.raises(FileNotFoundError, match="no started run"):
        pv.run_id_for(tmp_path / "r.json", resume=True)


def test_a_stated_replace_starts_a_new_run(tmp_path):
    path = tmp_path / "r.json"
    old = pv.new_run_id()
    _write(path, old)
    rid, resumed = pv.start(path, replace="a recorded reason")
    assert not resumed and rid != old
    with pytest.raises(ValueError, match="state why"):
        pv.start(path, replace="  ")


def test_a_resume_at_a_later_commit_keeps_the_first_commit(tmp_path,
                                                           monkeypatch):
    path = tmp_path / "r.json"
    rid, _ = pv.start(path)
    first = _write(path, rid)["provenance"]["generator_commit"]
    real = pv.record

    def later(generator, seeds):
        block = real(generator, seeds)
        block["generator_commit"] = "f" * 40
        return block

    monkeypatch.setattr(pv, "record", later)
    out = _write(path, rid)["provenance"]
    assert out["generator_commit"] == first
    assert out["later_commits"][0]["generator_commit"] == "f" * 40


def test_the_sidecar_is_ignored_by_git():
    import subprocess
    probe = "experiments/results/example.json.run_id"
    out = subprocess.run(["git", "check-ignore", "-q", probe], cwd=ROOT)
    assert out.returncode == 0, f"{probe} is not gitignored"


def test_a_sidecar_without_a_run_id_is_refused(tmp_path):
    path = tmp_path / "r.json"
    pv.sidecar(path).write_text("not a run id\n", encoding="utf-8")
    with pytest.raises(ValueError, match="does not start with a run id"):
        pv.run_id_for(path, resume=True)
    # Refused before the resume line is added.
    assert pv.sidecar(path).read_text(encoding="utf-8") == "not a run id\n"


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target in [
            ("        if resumable and not complete and old_run \\\n",
             "        if resumable and old_run \\\n",
             "test_a_complete_result_is_never_resumed"),
            ("                and _first_line(sidecar(path)) == old_run:\n",
             "                and True:\n",
             "test_another_runs_result_is_refused_before_any_work"),
            ("    if not side.exists():\n        raise FileNotFoundError(",
             "    if False:\n        raise FileNotFoundError(",
             "test_a_resume_without_a_sidecar_is_refused"),
            ("    if not RUN_ID.fullmatch(rid):\n",
             "    if not rid:\n",
             "test_a_sidecar_without_a_run_id_is_refused"),
            ("    _ISSUED.add(rid)\n    return rid\n\n\ndef _first_line",
             "    return rid\n\n\ndef _first_line",
             "test_an_incomplete_result_of_the_same_run_resumes"),
            ("                block.update(first)\n",
             "                pass\n",
             "test_a_resume_at_a_later_commit_keeps_the_first_commit")]:
        assert_can_fail([Mutation(PV, old, new, expect_occurrences=1)],
                        test(target), target)

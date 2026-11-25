"""verify_claim must surface the file that already answered the question.

PORTED 2026-11-24 from hsbc-qfraud-phase2 (F88, Sprint 18 Task F there). The
source tests asserted against that repository's own records (its Sprint 12
summary, amendment A32, device_resolution.json). Those records do not exist
here, so each case is rebuilt in a small git repository under tmp_path with
the same SHAPE as the two false findings it guards against:

  1. A figure called "unreconciled" that a sprint SUMMARY already settled.
  2. A figure called "unrecorded" that an amendment had already corrected,
     and that a results file carries below its summary block.

The tool does not judge a claim. It answers "who has already spoken about this
figure?".
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "verify_claim.py"

sys.path.insert(0, str(ROOT / "scripts"))
import verify_claim as vc  # noqa: E402

FILES = {
    "experiments/PREREGISTRATION.md": (
        "# Preregistration\n\n## Amendment log\n\n"
        "- 2026-01-01 linear span recorded as 16.0; appendix says 28.0 (A31)\n"
        "- 2026-01-02 linear span corrected to 28.0, per_pool figures (A32)\n"),
    "experiments/results/resolution.json": (
        '{"summary": {"pools": 2}, "per_pool": [{"span": 28.0}]}\n'),
    "docs/sprints/SPRINT_2_SUMMARY.md": (
        "# Sprint 2 Summary\n\nThe 1,141 metered seconds reconcile exactly:"
        " count measured_seconds, not billed_s.\n"),
    "docs/notes.md": "Working note: 1,141 seconds total.\n",
    "CHANGELOG.md": "# Changelog\n",
}


@pytest.fixture
def repo(tmp_path, monkeypatch) -> Path:
    for rel, text in FILES.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    monkeypatch.setattr(vc, "ROOT", tmp_path)
    return tmp_path


def _report(capsys, *args, **kw) -> str:
    rc = vc.report(*args, **kw)
    assert rc == 0, f"exited {rc}"
    return capsys.readouterr().out


def test_the_script_exists():
    assert SCRIPT.exists()


# ------------------------------------------------ instance 1 shape

def test_a_settled_figure_surfaces_the_summary_that_settled_it(repo, capsys):
    out = _report(capsys, "1,141")
    assert "SPRINT_2_SUMMARY.md" in out, (
        "the file recording the figure being settled was not surfaced")
    assert "AUTHORITATIVE" in out


def test_authoritative_files_are_listed_before_the_others(repo, capsys):
    """Ordering is the affordance: the sprint record comes first."""
    out = _report(capsys, "1,141")
    assert out.index("AUTHORITATIVE") < out.index("other file(s)")
    assert out.index("SPRINT_2_SUMMARY.md") < out.index("docs/notes.md")


# ------------------------------------------------ instance 2 shape

def test_a_corrected_figure_surfaces_the_amendment_that_corrected_it(
        repo, capsys):
    out = _report(capsys, "28.0")
    assert "A32" in out, "the correcting amendment was not surfaced"
    assert "AMENDMENTS naming this figure" in out


def test_a_figure_surfaces_the_results_file_claimed_to_be_missing(
        repo, capsys):
    out = _report(capsys, "28.0")
    assert "experiments/results/resolution.json" in out


def test_naming_a_superseded_amendment_is_flagged(repo, capsys):
    out = _report(capsys, "28.0", "A31")
    assert "A31 is not the last word" in out
    assert "A32" in out


def test_the_preregistration_is_listed_as_a_file_not_only_scanned(
        repo, capsys):
    """The amendment log must appear in the FILE LIST, not only be read by
    `amendments_mentioning` (source F89 finding: dropping it from
    SEARCH_PATHS broke no test)."""
    out = _report(capsys, "28.0")
    listed = out.split("AMENDMENTS naming this figure")[0]
    assert "PREREGISTRATION.md" in listed


def test_the_amendment_scan_actually_finds_amendments(repo):
    """Negative assertions would all pass on a blind scanner."""
    found = vc.amendments_mentioning("28.0")
    assert found == ["A31", "A32"]


# ------------------------------------------------ honest behavior

def test_an_unmentioned_figure_says_nothing_has_answered_it(repo, capsys):
    out = _report(capsys, "99999999.12345")
    assert "No tracked file mentions it" in out
    assert "NOT that a claim about it is correct" in " ".join(out.split())


def test_the_tool_disclaims_judging_the_claim(repo, capsys):
    assert "does not judge the claim" in _report(capsys, "1,141")


def test_a_regex_metacharacter_is_treated_literally(repo, capsys):
    """Searches use -F. 1.141 must not match 1,141 as a pattern would."""
    out = _report(capsys, "1.141")
    assert "No tracked file mentions it" in out


def test_the_cli_never_exits_nonzero_on_a_figure_with_no_hits():
    """Runs the real script against this repository."""
    r = subprocess.run([sys.executable, str(SCRIPT), "zzz-no-such-figure"],
                       cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:300]
    assert "No tracked file mentions it" in r.stdout


# ------------------------------------------------ a failed search

def test_a_failed_search_is_not_reported_as_nothing_found(repo, monkeypatch):
    """A wrong "nobody" invites contradicting a settled number. A git failure
    must return 2, not an empty list (source PR #139 review)."""

    class Failed:
        returncode = 128
        stdout = ""
        stderr = "fatal: not a git repository"

    monkeypatch.setattr(vc.subprocess, "run", lambda *a, **k: Failed())
    assert vc.report("0.0245") == 2


def test_missing_search_paths_are_not_reported_as_nothing_found(
        repo, monkeypatch):
    monkeypatch.setattr(vc, "SEARCH_PATHS", ("no/such/dir",))
    assert vc.report("0.0245") == 2


def test_a_figure_nobody_mentions_is_still_distinguishable(repo):
    """"Searched and found nothing" stays a DIFFERENT outcome (0) from
    "could not search" (2)."""
    assert vc.report("0.31415926535") == 0

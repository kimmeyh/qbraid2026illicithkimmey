"""The confidentiality scan catches what it claims to catch.

F78, Sprint 16, converting `scripts/confidentiality-scan.ps1` to Python.

A BUG WAS FOUND IN THE POWERSHELL ORIGINAL WHILE BASELINING THIS CONVERSION.
On a SINGLE-LINE file, `Get-Content` returns a String rather than an array, so
`$lines[0]` yields the first CHARACTER instead of the first line. Every rule
then tests one character and matches nothing, and the script reports
"0 HIGH, 0 REVIEW" on a file containing a HIGH finding or an API token.

Demonstrated: a single-line file holding a HIGH finding scanned clean, while
the same content through the Python version returns 1 HIGH and exit 1. (The
original fixture used an employer name; that rule was retired on 2026-12-04,
Sprint 2 D11, and the cases now carry the runtime-assembled token below.)

The real submission was NOT affected: proposal.md, appendix.md and
qci_cover.md are 104, 102 and 216 lines, and a multi-line read returns an
array. The bug bites only single-line files, which is exactly the shape a
hastily written cover note or a one-line addendum would take.

This is the class the repository keeps paying for: a check that reports success
while checking nothing. `splitlines()` cannot reproduce it, but the regression
case stays so a future rewrite cannot reintroduce it.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "confidentiality_scan.py"

HIGH, CLEAN = 1, 0

# Assembled at runtime. A literal token here is itself flagged by the
# pre-commit confidentiality hook, which blocked this file on first commit
# -- correctly, since a fixture that matches the real pattern is
# indistinguishable from the thing it imitates.
TOKEN = "QCI_" + "TOKEN=" + "a" * 20

CASES = [
    # --- single line: the exact shape that defeated the PowerShell ---------
    ("single-line api token", HIGH, TOKEN),
    ("single-line dotenv", HIGH, "QCI_" + "API_URL=https://example.invalid"),
    ("single-line clean", CLEAN, "An ordinary sentence about fraud detection."),

    # --- multi-line, which the original handled correctly ------------------
    ("multi-line api token", HIGH, "Intro line.\n" + TOKEN + "\nOutro line."),
    ("multi-line clean", CLEAN, "Line one.\nLine two.\nLine three."),

    # --- REVIEW findings do not block ---------------------------------------
    ("absolute path is REVIEW not HIGH", CLEAN,
     "See D:\\Data\\Harold\\x.md for details."),
    ("personal email is REVIEW not HIGH", CLEAN,
     "Contact someone@aol.com for access."),

    # --- the retired rule must STAY retired ---------------------------------
    # F37 made the repository public, so citing its URL is REQUIRED by
    # Appendix C rather than forbidden. Re-adding the rule would block every
    # correct document.
    ("public repo URL is allowed", CLEAN,
     # Assembled, so this file does not name the Phase 1 repository (F132).
     "The repository is at github.com/kimmeyh/hsbc-quantum-fraud" + "-2026"
     " and is public."),
    # Sprint 2 D11 (#35) retired the employer-name rule: this entry is a
    # personal submission from Kimmey Consulting, LLC, named on the title
    # slide. A rule that flags the entrant's own name must not come back.
    ("entrant company name is allowed", CLEAN,
     "Harold Kimmey · Kimmey Consulting, LLC"),
]


def _run(content: str, tmp_path: Path) -> int:
    f = tmp_path / "sample.md"
    f.write_text(content, encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), str(f)],
                          capture_output=True, text=True).returncode


def test_the_script_exists():
    assert SCRIPT.exists(), "the confidentiality scan is missing"


@pytest.mark.parametrize("name,expected,content", CASES,
                         ids=[c[0] for c in CASES])
def test_scan_exit_code(name, expected, content, tmp_path):
    rc = _run(content, tmp_path)
    verb = "BLOCK (exit 1)" if expected == HIGH else "PASS (exit 0)"
    assert rc == expected, f"expected {verb} for {name!r}, got exit {rc}"


def test_the_outward_documents_still_scan_clean(tmp_path):
    """The repository's outward documents must still return 0.

    PORTED 2026-11-28. In hsbc-qfraud-phase2 this scanned the two SUBMITTED
    documents. No submission exists here yet. `docs/EDB_PROPOSALS.md` is the
    outward file: its items are pasted into EvidenceBasedDB, a PUBLIC
    repository. Add each submitted document here when one is filed.

    If this ever fails, either a document changed or a rule did, and both are
    worth stopping for.
    """
    docs = [ROOT / "README.md", ROOT / "docs" / "EDB_PROPOSALS.md",
            # The deck text and its title slide (Sprint 2 D11, #35).
            ROOT / "docs" / "slides" / "DECK.md",
            ROOT / "docs" / "slides" / "deck_source" / "slides"
            / "cover.html"]
    for d in docs:
        assert d.exists(), f"{d} is missing"
    r = subprocess.run([sys.executable, str(SCRIPT), *[str(d) for d in docs]],
                       capture_output=True, text=True)
    assert r.returncode == 0, (
        f"the outward documents no longer scan clean:\n{r.stdout[-800:]}")
    assert "0 HIGH" in r.stdout


def test_a_missing_file_BLOCKS(tmp_path):
    """A gate that cannot read its input must not pass it.

    THIS TEST PASSED WHILE THE GATE WAS OPEN. It asserted the word "MISSING"
    appeared in stdout and never checked the exit code, so a missing file
    printed MISSING, scanned nothing, and returned 0 -- and the test was green.
    Its own docstring said "silently skipping an unreadable file would make the
    gate vacuous", which is exactly what happened. Found by the PR #120 review.
    """
    r = subprocess.run([sys.executable, str(SCRIPT),
                        str(tmp_path / "does-not-exist.md")],
                       capture_output=True, text=True)
    assert r.returncode == 1, (
        "a missing file must BLOCK. A pre-publication gate that scans zero "
        "files and reports success has certified nothing. stdout: " + r.stdout)
    assert "MISSING" in r.stdout
    assert "UNSCANNABLE" in r.stdout


def test_an_undecodable_file_BLOCKS(tmp_path):
    """A file the scanner cannot read is not a file with nothing in it.

    UTF-16 is what PowerShell's `>` redirection and Notepad's older "Unicode"
    option produce. Read with errors="replace" it became replacement characters
    matching no rule, so a file holding two HIGH findings, one an API token,
    scanned as "0 HIGH, 0 REVIEW" -- the PowerShell single-line bug in new
    clothes.
    """
    f = tmp_path / "utf16.md"
    f.write_text(TOKEN, encoding="utf-16")
    r = subprocess.run([sys.executable, str(SCRIPT), str(f)],
                       capture_output=True, text=True)
    assert r.returncode == 1, (
        "a UTF-16 file with a HIGH finding must BLOCK. stdout: " + r.stdout)


def test_a_directory_BLOCKS(tmp_path):
    """Passing a directory used to raise an unhandled PermissionError.

    Exit 1 by traceback is not a verdict: a caller testing `rc != 0` cannot
    distinguish "HIGH finding" from "you passed a directory".
    """
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path)],
                       capture_output=True, text=True)
    assert r.returncode == 1
    assert "NOT A FILE" in r.stdout, (
        "expected a verdict naming the problem, got: " + r.stdout + r.stderr)


def test_the_entrant_name_case_can_fail():
    """Re-adding a rule that matches the entrant's company turns the
    "entrant company name is allowed" case red (Sprint 2 D11, #35)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from injection import Mutation, assert_can_fail, run_pytest
    target = (f"{Path(__file__).resolve()}::test_scan_exit_code"
              "[entrant company name is allowed]")
    assert_can_fail(
        [Mutation(SCRIPT, "    (\"Employer repo/remote\",",
                  "    (\"Employer name\", r\"(?i)kimmey\\s+consulting\"),\n"
                  "    (\"Employer repo or remote\",",
                  expect_occurrences=1)],
        lambda: run_pytest(target, ROOT), "entrant company name")

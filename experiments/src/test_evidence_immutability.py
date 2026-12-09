"""The session-level evidence guard works, tested by BEHAVIOR (master plan
F3, Sprint 2 Task F; ported from hsbc-qfraud-phase2's
test_evidence_immutability.py, whose finding numbers these are).

The guard is the repository-root `conftest.py`. These tests load a private
copy of it, drive its hooks with a stand-in session, and point it at scratch
git repositories, so no test touches real evidence. One test runs a real
nested pytest session in a scratch repository whose test rewrites a result
file, and one shows a generator run outside pytest is not affected.

WHY BEHAVIOR, NOT SOURCE TEXT. There, the first version asserted that a
line appeared in the source. It appeared twice, once in a different branch,
so deleting the change-detection branch left the test green. Each rule here
is proven red by `test_each_rule_can_fail`.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
CONFTEST = REPO / "conftest.py"
THIS = Path(__file__).resolve()
OK = pytest.ExitCode.OK
FAILED = pytest.ExitCode.TESTS_FAILED

needs_git = pytest.mark.skipif(shutil.which("git") is None,
                               reason="git is not installed")


class _Session:
    def __init__(self, status=OK):
        self.exitstatus = status


@pytest.fixture
def guard():
    """A fresh, private copy of the guard module: its globals are its own,
    so the live session's guard is untouched."""
    spec = importlib.util.spec_from_file_location("_guard_copy", CONFTEST)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git(root, *a):
    subprocess.run(["git", "-C", str(root), *a], check=True,
                   capture_output=True)


def _scratch_repo(root: Path) -> Path:
    """A scratch git repository holding the anchor file and the manifest."""
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "t@example.invalid")
    _git(root, "config", "user.name", "t")
    _git(root, "config", "commit.gpgsign", "false")
    (root / ".gitignore").write_text("*.parquet\n", encoding="utf-8")
    res = root / "experiments" / "results"
    res.mkdir(parents=True)
    (res / "data_profile.json").write_text("{}", encoding="utf-8")
    (root / "data").mkdir()
    (root / "data" / "MANIFEST.md").write_text("m", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "x")
    return root


@pytest.fixture
def scratch(tmp_path, guard):
    guard.ROOT = _scratch_repo(tmp_path)
    return tmp_path


# ---- where it lives and what it covers ------------------------------------

def test_the_guard_is_at_the_repository_root():
    """Beside pytest.ini it is an initial conftest for every invocation, so
    pytest_sessionstart always runs (finding 1)."""
    assert CONFTEST.exists(), "the root conftest.py (evidence guard) is gone"
    assert (REPO / "pytest.ini").exists()
    assert not (REPO / "experiments" / "src" / "conftest.py").exists(), (
        "a conftest under experiments/src is not initial for "
        "`pytest experiments -k x`; the guard must stay at the root")


def test_it_covers_the_results_and_the_data_manifest(guard):
    assert set(guard.EVIDENCE_PATHS) == {"experiments/results",
                                         "data/MANIFEST.md"}
    assert guard.ANCHOR == "experiments/results/data_profile.json"


def test_the_guard_ran_this_session(request):
    """`--noconftest` skips the guard; this test then fails. Locally it
    only catches a bypass when selected; CI's clean-tree step catches the
    rest."""
    live = [p for p in request.config.pluginmanager.get_plugins()
            if getattr(p, "__file__", None)
            and Path(p.__file__).resolve() == CONFTEST]
    assert live, ("the evidence guard is not loaded this session (was "
                  "--noconftest passed?). Committed evidence was not "
                  "protected.")
    assert live[0].GUARD_ACTIVE and live[0]._BEFORE is not None


# ---- what fails the session -----------------------------------------------

def _finish(guard, before, after, status=OK):
    guard._BEFORE = before
    guard._evidence_files = lambda: sorted(after)
    guard._hashes = lambda paths: {p: after.get(p, "<missing>") for p in paths}
    s = _Session(status)
    guard.pytest_sessionfinish(s, status)
    return s


def test_a_changed_file_fails_the_session(guard):
    s = _finish(guard, {"a.json": "1"}, {"a.json": "2"})
    assert s.exitstatus == FAILED
    assert guard._CHANGED == ["a.json"]


def test_an_unchanged_tree_passes(guard):
    s = _finish(guard, {"a.json": "1"}, {"a.json": "1"})
    assert s.exitstatus == OK and guard._CHANGED == []


def test_a_created_file_fails_the_session(guard):
    s = _finish(guard, {"a.json": "1"}, {"a.json": "1", "new.json": "9"})
    assert s.exitstatus == FAILED and guard._CHANGED == ["new.json"]


def test_a_change_overrides_any_non_failing_exit_status(guard):
    s = _finish(guard, {"a.json": "1"}, {"a.json": "2"},
                status=pytest.ExitCode.NO_TESTS_COLLECTED)
    assert s.exitstatus == FAILED


def test_a_change_is_also_written_to_stderr(guard, capsys):
    """Shown even under --no-summary (finding 11)."""
    _finish(guard, {"a.json": "1"}, {"a.json": "2"})
    assert "a.json" in capsys.readouterr().err


def test_no_snapshot_fails_the_session(guard):
    """The finding-1 path: sessionstart never ran for the guard."""
    guard._BEFORE = None
    s = _Session()
    guard.pytest_sessionfinish(s, OK)
    assert s.exitstatus == FAILED
    assert "no snapshot" in guard._UNCHECKED_REASON


def test_git_unavailable_at_start_fails_the_session(guard):
    guard._evidence_files = lambda: None
    s = _Session()
    guard.pytest_sessionstart(s)
    guard.pytest_sessionfinish(s, OK)
    assert s.exitstatus == FAILED


def test_a_listing_without_the_anchor_fails_the_session(guard):
    """A wrong tree or index lists files that are not ours (finding 6)."""
    guard._evidence_files = lambda: ["experiments/results/other.json"]
    s = _Session()
    guard.pytest_sessionstart(s)
    guard.pytest_sessionfinish(s, OK)
    assert s.exitstatus == FAILED
    assert "data_profile.json" in guard._UNCHECKED_REASON


# ---- what it sees, on a real git repository -------------------------------

@needs_git
def test_the_data_manifest_is_listed(scratch, guard):
    assert "data/MANIFEST.md" in guard._evidence_files()


@needs_git
def test_a_name_git_would_quote_is_listed(scratch, guard):
    """Without -z, git prints this name C-quoted and the guard hashed a path
    that does not exist (finding 5)."""
    (scratch / "experiments" / "results" / "café.json").write_text(
        "x", encoding="utf-8")
    assert "experiments/results/café.json" in guard._evidence_files()


@needs_git
def test_a_nested_gitignore_cannot_hide_a_new_file(scratch, guard):
    """Only the root .gitignore decides what is out of scope (finding 8)."""
    res = scratch / "experiments" / "results"
    (res / ".gitignore").write_text("*\n", encoding="utf-8")
    (res / "new.json").write_text("x", encoding="utf-8")
    assert "experiments/results/new.json" in guard._evidence_files()


@needs_git
def test_root_ignored_files_stay_out_of_scope(scratch, guard):
    (scratch / "experiments" / "results" / "scores.parquet").write_bytes(b"x")
    assert "experiments/results/scores.parquet" not in guard._evidence_files()


@needs_git
def test_an_inherited_git_dir_does_not_redirect_it(scratch, guard,
                                                   monkeypatch,
                                                   tmp_path_factory):
    """Launched from a git hook, GIT_DIR points elsewhere (finding 6)."""
    monkeypatch.setenv("GIT_DIR", str(tmp_path_factory.mktemp("elsewhere")))
    assert "experiments/results/data_profile.json" in guard._evidence_files()


@needs_git
def test_evidence_already_modified_at_start_is_named(scratch, guard):
    """The baseline is the disk; a file a killed run left modified is
    reported, not silently adopted (finding 4)."""
    (scratch / "experiments" / "results" / "data_profile.json").write_text(
        "{changed}", encoding="utf-8")
    assert guard._dirty_at_start() == ["experiments/results/data_profile.json"]


def test_a_symlink_is_hashed_as_its_target_path(tmp_path, guard):
    """Replacing a file with a link to identical bytes is a change
    (finding 9)."""
    real = tmp_path / "real.json"
    real.write_text("same", encoding="utf-8")
    link = tmp_path / "link.json"
    try:
        os.symlink(real, link)
    except (OSError, NotImplementedError):
        pytest.skip("this machine cannot create symlinks")
    guard.ROOT = tmp_path
    h = guard._hashes(["link.json"])["link.json"]
    assert h.startswith("link:")
    assert h != hashlib.sha256(b"same").hexdigest()


def test_a_case_only_rename_is_a_change(tmp_path, guard):
    """On a case-insensitive disk the old name still opens the renamed file
    (finding 10). On a case-sensitive one it is simply missing. Either way
    the hash must differ from the content's."""
    (tmp_path / "Data_Profile.json").write_text("x", encoding="utf-8")
    guard.ROOT = tmp_path
    h = guard._hashes(["data_profile.json"])["data_profile.json"]
    assert h in ("<name case changed>", "<missing>")


# ---- end to end: a real nested session -------------------------------------

REWRITES = ("from pathlib import Path\n\n"
            "def test_rewrites_a_result():\n"
            "    p = Path(__file__).parent / 'experiments' / 'results' / "
            "'data_profile.json'\n"
            "    p.write_text('{\"rewritten\": 1}', encoding='utf-8')\n")
LEAVES = "def test_touches_nothing():\n    assert True\n"


def _nested(root: Path, body: str) -> subprocess.CompletedProcess:
    shutil.copyfile(CONFTEST, root / "conftest.py")
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    (root / "test_x.py").write_text(body, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "y")
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTEST_", "GIT_"))}
    return subprocess.run([sys.executable, "-m", "pytest", "-q",
                           "-p", "no:cacheprovider", "test_x.py"],
                          cwd=root, capture_output=True, text=True, env=env,
                          timeout=120)


@needs_git
def test_a_session_whose_test_rewrites_a_result_fails(tmp_path):
    out = _nested(_scratch_repo(tmp_path), REWRITES)
    assert out.returncode != 0, out.stdout + out.stderr
    assert "THE SUITE CHANGED COMMITTED EVIDENCE" in out.stdout + out.stderr


@needs_git
def test_a_session_that_leaves_evidence_alone_passes(tmp_path):
    out = _nested(_scratch_repo(tmp_path), LEAVES)
    assert out.returncode == 0, out.stdout + out.stderr


def test_a_generator_run_outside_pytest_is_not_affected(tmp_path):
    """The guard is a pytest hook only: a plain Python process that writes a
    result file is never intercepted."""
    target = tmp_path / "result.json"
    out = subprocess.run(
        [sys.executable, "-c",
         f"open({str(target)!r}, 'w').write('{{}}')"],
        cwd=REPO, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0 and target.read_text() == "{}"


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", REPO)

    for old, new, target in [
            ("    if _CHANGED:\n        _fail(session)\n",
             "    if _CHANGED:\n        pass\n",
             "test_a_changed_file_fails_the_session"),
            ("            result[rel] = hashlib.sha256(p.read_bytes())"
             ".hexdigest()\n",
             "            result[rel] = \"same\"\n",
             "test_a_session_whose_test_rewrites_a_result_fails"),
            ("    if ANCHOR not in paths:\n", "    if False:\n",
             "test_a_listing_without_the_anchor_fails_the_session"),
            ("    if _BEFORE is None and not _UNCHECKED_REASON:\n",
             "    if False:\n", "test_no_snapshot_fails_the_session"),
            ('    for extra in ((), ("--others", "--exclude-from=.gitignore")):\n',
             '    for extra in ((), ("--others", "--exclude-standard")):\n',
             "test_a_nested_gitignore_cannot_hide_a_new_file"),
            ("if k not in _GIT_ENV_DROP}\n", "if True}\n",
             "test_an_inherited_git_dir_does_not_redirect_it"),
            ('EVIDENCE_PATHS = ("experiments/results", "data/MANIFEST.md")\n',
             'EVIDENCE_PATHS = ("experiments/results",)\n',
             "test_the_data_manifest_is_listed")]:
        assert_can_fail([Mutation(CONFTEST, old, new, expect_occurrences=1)],
                        test(target), target)

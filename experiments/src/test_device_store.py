"""A metered device call is never resent, its response is stored before it
is read, and a module that imports a device SDK uses the store (master plan
F6, Sprint 2 Task G; ported from hsbc-qfraud-phase2's test_device_store.py
and test_device_store_required.py, cut to the vendor-neutral core).

Each rule is proven red by `test_each_rule_can_fail`.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
DS = SRC / "device_store.py"
sys.path.insert(0, str(SRC))
import device_store as ds  # noqa: E402

H = ds.job_sha256("OPENQASM 3; qubit[2] q; shots=100")


def test_a_first_send_writes_its_intent_before_the_send(tmp_path):
    intent = ds.begin("F25", "u1", "sim", H, tmp_path)
    assert intent.exists()
    assert ds.lookup(H, tmp_path)["intents"] == [intent]


def test_a_second_send_of_the_same_job_is_refused(tmp_path):
    ds.begin("F25", "u1", "sim", H, tmp_path)
    with pytest.raises(ValueError, match="already sent"):
        ds.begin("F25", "u2", "sim", H, tmp_path)


def test_a_stored_response_also_blocks_a_resend(tmp_path):
    ds.save_response("F25", "u1", "sim", H, "job7", {"counts": {"00": 100}},
                     tmp_path)
    with pytest.raises(ValueError, match="already sent"):
        ds.begin("F25", "u1", "sim", H, tmp_path)


def test_an_unreadable_response_blocks_every_send(tmp_path):
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="unreadable"):
        ds.begin("F25", "u1", "sim", H, tmp_path)


def test_a_malformed_job_hash_is_refused(tmp_path):
    with pytest.raises(ValueError, match="SHA-256"):
        ds.begin("F25", "u1", "sim", "abc", tmp_path)


def test_a_response_never_replaces_another(tmp_path):
    a = ds.save_response("F25", "u1", "sim", H, "job7", {"n": 1}, tmp_path)
    b = ds.save_response("F25", "u1", "sim", H, "job7", {"n": 2}, tmp_path)
    assert a != b and a.exists() and b.exists()


def test_require_saved_refuses_a_missing_response(tmp_path):
    with pytest.raises(RuntimeError, match="not stored"):
        ds.require_saved(tmp_path / "absent.json")
    p = ds.save_response("F25", "u1", "sim", H, "job7", {}, tmp_path)
    assert ds.require_saved(p) == p


QBRAID_ID = "qbraid:qbraid:sim:qir-sv-9162-qjob-6b12de6ecfa2bca91202cc7c"


def test_a_job_id_with_colons_is_stored_under_a_safe_name(tmp_path):
    """Sprint 2 Task Z (#36): a qBraid job id holds colons, which Windows
    refuses in a file name; the team lead's first qBraid run failed on it."""
    p = ds.save_response("F25", "pair00", "sim", H, QBRAID_ID, {}, tmp_path)
    assert p.exists() and ":" not in p.name
    assert '"job_id": "' + QBRAID_ID in p.read_text(encoding="utf-8")


def test_a_sent_job_is_fetched_by_its_id_not_sent_again(tmp_path):
    ds.begin("F25", "pair00", "sim", H, tmp_path)
    assert ds.sent_job_id(H, tmp_path) is None
    ds.mark_sent(H, QBRAID_ID, tmp_path)
    assert ds.sent_job_id(H, tmp_path) == QBRAID_ID
    ds.save_response("F25", "pair00", "sim", H, QBRAID_ID, {}, tmp_path)
    assert ds.sent_job_id(H, tmp_path) is None


def test_an_id_is_recorded_only_against_one_intent(tmp_path):
    with pytest.raises(ValueError, match="exactly one"):
        ds.mark_sent(H, QBRAID_ID, tmp_path)


def test_unhashed_lists_what_lookup_cannot_match(tmp_path):
    (tmp_path / "old.json").write_text('{"job_id": "1"}', encoding="utf-8")
    assert [p.name for p in ds.unhashed(tmp_path)] == ["old.json"]


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module.split(".")[0])
    return out


def test_every_module_that_imports_a_device_sdk_uses_the_store():
    """A module that can reach a device must call `begin` and
    `require_saved` (the source's test_device_store_required.py)."""
    bad = []
    for path in sorted(SRC.glob("*.py")):
        if path.name.startswith("test_") or path == DS:
            continue
        if not _imports(path) & set(ds.DEVICE_SDKS):
            continue
        text = path.read_text(encoding="utf-8")
        if "device_store.begin(" not in text or "require_saved(" not in text:
            bad.append(path.name)
    assert not bad, (f"{bad} import a device SDK without "
                     "device_store.begin and require_saved")


def test_each_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for path, old, new, target in [
            (DS, '    if found["responses"] or found["intents"]:\n',
             "    if False:\n",
             "test_a_second_send_of_the_same_job_is_refused"),
            (DS, '    intents = sorted((out / INTENTS).glob(f"{job_hash}_*.json"))\n',
             "    intents = []\n",
             "test_a_second_send_of_the_same_job_is_refused"),
            (DS, '        if isinstance(doc, dict) and doc.get("job_sha256") == '
             'job_hash:\n',
             "        if False:\n",
             "test_a_stored_response_also_blocks_a_resend"),
            (DS, '    if found["unreadable"]:\n', "    if False:\n",
             "test_an_unreadable_response_blocks_every_send"),
            (DS, "    if path.exists():\n        path = out / f\"{stem}_",
             "    if False:\n        path = out / f\"{stem}_",
             "test_a_response_never_replaces_another"),
            (DS, "    if not path or not Path(path).exists():\n",
             "    if False:\n",
             "test_require_saved_refuses_a_missing_response"),
            (DS, "    return _UNSAFE.sub(\"_\", str(text))\n",
             "    return str(text)\n",
             "test_a_job_id_with_colons_is_stored_under_a_safe_name"),
            (DS, "    if found[\"responses\"]:\n        return None\n",
             "    if False:\n        return None\n",
             "test_a_sent_job_is_fetched_by_its_id_not_sent_again"),
            (DS, "    if len(intents) != 1:\n", "    if False:\n",
             "test_an_id_is_recorded_only_against_one_intent"),
            (SRC / "quantum_kernel.py", "import pandas as pd\n",
             "import qbraid as pd  # noqa: F401\n",
             "test_every_module_that_imports_a_device_sdk_uses_the_store")]:
        assert_can_fail([Mutation(path, old, new, expect_occurrences=1)],
                        test(target), target)

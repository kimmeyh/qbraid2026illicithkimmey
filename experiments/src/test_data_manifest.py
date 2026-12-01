"""Every raw data file is the one data/MANIFEST.md says it is (F11, Sprint 1
Task D).

The data is gitignored and absent on CI, so the hash checks skip there with
the reason; the manifest's own shape is checked everywhere. Proven red by
`test_a_changed_hash_can_fail`, which changes one recorded hash and shows
the check fail (runs only where the data is present).
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data" / "MANIFEST.md"
RAW = ROOT / "data" / "raw" / "ibm_aml"
THIS = Path(__file__).resolve()
ROW = re.compile(r"^\| (\S+) \| (\d+) \| ([0-9a-f]{64}) \|$", re.M)


def _rows() -> list[tuple[str, int, str]]:
    return [(n, int(b), h) for n, b, h in
            ROW.findall(MANIFEST.read_text(encoding="utf-8"))]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def test_the_manifest_lists_the_hi_small_files():
    names = [n for n, _, _ in _rows()]
    assert names == ["HI-Small_Trans.csv", "HI-Small_accounts.csv",
                     "HI-Small_Patterns.txt"]
    text = MANIFEST.read_text(encoding="utf-8")
    assert "CDLA-Sharing-1.0" in text, "the manifest must state the license"
    assert "ealtman2019/ibm-transactions-for-anti-money-laundering-aml" in text


def test_the_raw_data_is_ignored():
    """The files must never be committed: 476 MB, and redistributed only
    under the dataset's license terms."""
    text = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/raw/*" in text.splitlines()


DATA_PRESENT = all((RAW / n).exists() for n, _, _ in _rows())


@pytest.mark.skipif(not DATA_PRESENT,
                    reason="the IBM AML files are gitignored and absent "
                           "here (CI); see data/MANIFEST.md to download them")
def test_each_file_matches_its_recorded_size_and_hash():
    for name, size, digest in _rows():
        path = RAW / name
        assert path.stat().st_size == size, f"{name}: size differs"
        assert _sha256(path) == digest, f"{name}: SHA-256 differs"


@pytest.mark.skipif(not DATA_PRESENT,
                    reason="the IBM AML files are gitignored and absent "
                           "here (CI); the hash check cannot run without them")
def test_a_changed_hash_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    name, _, digest = _rows()[2]
    assert_can_fail(
        [Mutation(MANIFEST, digest, "0" * 64, expect_occurrences=1)],
        lambda: run_pytest(
            f"{THIS}::test_each_file_matches_its_recorded_size_and_hash", ROOT),
        f"a changed SHA-256 for {name}")

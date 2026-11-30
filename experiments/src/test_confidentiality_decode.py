"""confidentiality_scan must decode a file the way a reader would see it.

Added 2026-11-25 after an automated security review of the seed commit. The
decoder tried utf-8-sig, then "utf-16", then latin-1, all through
Path.read_text.

What was MEASURED against the pre-fix scanner (scratchpad comparison,
2026-11-25):
- BOM-less UTF-16 (LE or BE) holding an API key: 0 HIGH findings. The
  "utf-16" codec took the platform byte order or failed, and latin-1 then
  read every other byte as NUL, so no rule matched. This is the red proof:
  the two BOM-less cases below fail on the old code.
- cp1252 holding the same key: 2 HIGH, caught. The review's described path
  (BOM-less "utf-16" turning cp1252 into gibberish) did not reproduce through
  read_text for this fixture, although bytes.decode("utf-16") does return
  gibberish for it. The test stays so the fix cannot regress it, and the new
  decoder no longer depends on read_text happening to reject it.

UTF-16 is now chosen only on a BOM, or on the NUL-byte pattern that UTF-16
text makes; everything else is strict UTF-8, then cp1252, then latin-1.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import confidentiality_scan as cs  # noqa: E402

TOKEN_LINE = "café note\nMY_API_KEY=abcdef0123456789abcdef\n"


def _high(tmp_path: Path, data: bytes) -> list[str]:
    p = tmp_path / "note.txt"
    p.write_bytes(data)
    return cs.scan_file(p)[0]


def _even(b: bytes) -> bytes:
    return b if len(b) % 2 == 0 else b + b"\n"


@pytest.mark.parametrize("encoding", ["cp1252", "latin-1"])
def test_a_non_utf8_single_byte_file_is_read_as_text(tmp_path, encoding):
    data = _even(TOKEN_LINE.encode(encoding))
    assert b"\xe9" in data, "the fixture must be invalid UTF-8"
    # The fixture must be one the old decoder misread: BOM-less "utf-16"
    # decodes it without error, into text that no longer holds the token.
    assert "MY_API_KEY" not in data.decode("utf-16")
    assert _high(tmp_path, data), (
        "a token in a cp1252 file was not found: the file was decoded as "
        "something other than what it says")


@pytest.mark.parametrize("encoding", ["utf-16", "utf-16-le", "utf-16-be"])
def test_a_utf16_file_with_or_without_bom_is_read(tmp_path, encoding):
    assert _high(tmp_path, TOKEN_LINE.encode(encoding))


def test_a_utf8_file_is_read(tmp_path):
    assert _high(tmp_path, TOKEN_LINE.encode("utf-8"))


def test_a_clean_file_has_no_high_finding(tmp_path):
    """The companion: the fixes above must not make every file a finding."""
    assert not _high(tmp_path, "café menu\n".encode("cp1252"))


def test_an_unreadable_file_blocks(tmp_path):
    """A path that cannot be read blocks the gate; it is never certified
    as clean. A directory raises OSError on read on Windows and on Linux.
    Added 2026-11-30 (PR 8 review): CI's diff-coverage gate found this
    refusal untested. Proven red by `test_the_unreadable_refusal_can_fail`."""
    with pytest.raises(SystemExit, match="UNREADABLE"):
        cs.read_scannable(tmp_path)


def test_the_unreadable_refusal_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    script = ROOT / "scripts" / "confidentiality_scan.py"
    this = Path(__file__).resolve()
    assert_can_fail(
        [Mutation(script, "    except OSError as exc:\n        raise SystemExit(\n",
                  "    except OSError as exc:\n        return \"\"\n"
                  "        raise SystemExit(\n", expect_occurrences=1)],
        lambda: run_pytest(f"{this}::test_an_unreadable_file_blocks", ROOT),
        "an unreadable file read as empty")

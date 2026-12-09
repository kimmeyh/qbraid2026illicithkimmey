"""Every scored result records its outcomes: confusion counts and the
per-row scores with their SHA-256 (master plan F6, Sprint 2 Task G).

PORTED 2026-12-02 from hsbc-qfraud-phase2 `experiments/phase2/src/
outcome_record.py` (F154, the team lead's standing rule there, 2026-10-22),
adapted to this repository's shape. There, a block carried counts at
alert budgets. Here the counts are already enforced by
`provenance.write_result` at both operating points on both test sets
(docs/PROTOCOL_SPLIT.md section 4), so this module keeps the other half:
the per-row scores, written once, named with their SHA-256, so any two
models can be compared case by case later.

- `scores_block(path)` is the block a result carries as `per_row_scores`:
  the path relative to the repository, the SHA-256 and the row count.
- `problems(doc)` says what a committed result lacks: a scored result
  (`test_metrics`) needs `per_row_scores`, or, when it scores files another
  result wrote, a `sources` block naming each file's SHA-256.
- `stale(doc)` names a recorded hash that no longer matches the file on
  disk. The score files are gitignored, so a clone without them is not
  stale; the check runs where the files exist.

`test_outcome_record.py` runs `problems` over every committed result, so
B's and D's results are checked, not rewritten (a scored result is
evidence).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SCORES_KEY = "per_row_scores"


def sha256_of(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scores_block(path) -> dict:
    """The `per_row_scores` block for a per-row scores file."""
    p = Path(path)
    return {"path": p.resolve().relative_to(ROOT).as_posix(),
            "sha256": sha256_of(p),
            "n_rows": int(len(pd.read_parquet(p)))}


def _hashes(doc: dict) -> dict[str, str]:
    """The score file this result wrote, and its hash. A result that only
    names other results' score hashes (`sources`) is covered by those
    results' own check."""
    out = {}
    block = doc.get(SCORES_KEY)
    if isinstance(block, dict) and "path" in block:
        out[block["path"]] = block.get("sha256")
    return out


def problems(doc: dict) -> list[str]:
    """What a result lacks; empty when it holds no test score."""
    if "test_metrics" not in doc:
        return []
    block = doc.get(SCORES_KEY)
    if isinstance(block, dict):
        if not {"path", "sha256"} <= set(block):
            return [f"{SCORES_KEY} lacks path or sha256"]
        if not isinstance(block["sha256"], str) or len(block["sha256"]) != 64:
            return [f"{SCORES_KEY}.sha256 is not a SHA-256 hex digest"]
        return []
    sources = doc.get("sources")
    if isinstance(sources, dict):
        named = [k for k in sources if k.endswith("_scores_sha256")]
        if named and all(isinstance(sources[k], str) and len(sources[k]) == 64
                         for k in named):
            return []
    return [f"a scored result without {SCORES_KEY} or sources naming its "
            "score files' SHA-256"]


def stale(doc: dict) -> list[str]:
    """Recorded score files whose bytes no longer match their hash; a file
    that is absent (gitignored, not on this clone) is not stale."""
    out = []
    for rel, digest in _hashes(doc).items():
        p = ROOT / rel
        if p.exists() and sha256_of(p) != digest:
            out.append(rel)
    return out

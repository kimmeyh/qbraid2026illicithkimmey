"""Decimal figures in prose, and whether a result file supports them
(master plan F7, Sprint 2 Task H).

PORTED 2026-12-02 from hsbc-qfraud-phase2
`experiments/src/test_phase2_figures_resolve.py` (F164 and the PR 63
review there): the extraction and resolution rules only, without that
repository's per-document registry, which this one does not need yet.

RULES.
- A figure is a decimal outside code, with a thousands comma kept
  ("2,553.5" is 2553.5). Not figures: dotted versions ("0.21.0"), arXiv
  identifiers, and section or table numbers ("section 5.3").
- A figure resolves when a value rounds to it at its quoted places, half up
  or as Python formats it. A figure written with "%" also resolves when
  figure / 100 does. A figure written with a minus sign resolves only to a
  negative value; an unsigned one to either sign (prose states magnitudes).
- Timing keys are not evidence (`TIMING_KEYS`).
"""
from __future__ import annotations

import functools
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

TIMING_KEYS = {"elapsed_s", "elapsed_sec", "timing", "timing_seconds",
               "runtime_seconds", "written_utc"}
NUMBER = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{3})+|\d+)\.(\d+)(?![\d])")
NOT_FIGURES = (
    re.compile(r"\d+\.\d+\.\d+"),                          # versions
    re.compile(r"arXiv:\s*\d+\.\d+(?:v\d+)?", re.I),        # identifiers
    re.compile(r"\b(?:sections?|tables?)\s+\d+\.\d+", re.I),
)


@functools.lru_cache(maxsize=None)
def values(path: Path) -> tuple[float, ...]:
    """Every number in a JSON file, outside the timing keys."""
    vals: list[float] = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in TIMING_KEYS:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            if abs(float(o)) < 1e12:
                vals.append(float(o))
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except ValueError as exc:
        raise AssertionError(f"{path} is not valid JSON: {exc}") from exc
    walk(doc)
    return tuple(vals)


def _prose(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    for rule in NOT_FIGURES:
        text = rule.sub(" ", text)
    return text


def _negative(prose: str, start: int) -> bool:
    """A minus sign right before the figure, itself after a space, the
    start or an opening mark; a hyphen after anything else joins words or
    a range ("0.683-0.828")."""
    return (start > 0 and prose[start - 1] in "-−"
            and (start == 1 or prose[start - 2].isspace()
                 or prose[start - 2] in "([=:,/"))


def figures(text: str) -> dict[str, bool]:
    """Each figure, as written without its comma, and whether it is ever
    written with "%"."""
    out: dict[str, bool] = {}
    prose = _prose(text)
    for m in NUMBER.finditer(prose):
        sign = "-" if _negative(prose, m.start()) else ""
        fig = f"{sign}{m.group(1).replace(',', '')}.{m.group(2)}"
        pct = prose[m.end():m.end() + 2].lstrip().startswith("%")
        out[fig] = out.get(fig, False) or pct
    return out


def _rounds_to(v: float, fig: str) -> bool:
    places = len(fig.split(".")[1])
    return (Decimal(repr(v)).quantize(Decimal(1).scaleb(-places),
                                      ROUND_HALF_UP) == Decimal(fig)
            or f"{v:.{places}f}" == fig)


def resolves(fig: str, pct: bool, pool) -> bool:
    neg = fig.startswith("-")
    mag = fig.lstrip("-")
    vals = [-v for v in pool if v < 0] if neg else [abs(v) for v in pool]
    if any(_rounds_to(v, mag) for v in vals):
        return True
    if pct:
        places = len(mag.split(".")[1]) + 2
        frac = f"{Decimal(mag) / 100:.{places}f}"
        return any(_rounds_to(v, frac) for v in vals)
    return False

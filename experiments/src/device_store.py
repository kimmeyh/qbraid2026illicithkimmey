"""Never resend a metered device call, and store every response before
anything reads it (master plan F6, Sprint 2 Task G).

PORTED 2026-12-02 from hsbc-qfraud-phase2 `experiments/phase2/src/
device_store.py` (Sprint 28 D4 and F168 part 3 there), cut to its
vendor-neutral core. The source wrapped QCi's eqc-models solver classes;
this repository has no device runner yet (a qBraid hardware run is master
plan F25, on HOLD, and needs the team lead's per-block approval, Criterion
H). What is kept is the rule a runner must follow:

- `begin(...)` refuses, before anything is sent, a job whose hash already
  has an intent or a response in the store (`lookup`), or a store holding a
  response file it cannot read (it may be this job's). Then it writes an
  intent record, `intents/<hash>_<card>_<unit>.json`, BEFORE the send:
  the response is saved only after the job returns, so a process stopped
  between the two would otherwise leave no trace of a job that was sent.
- `save_response(...)` writes the full response with the job hash; a write
  failure raises, it is never swallowed.
- `require_saved(path)` raises when a job returned and nothing was saved.
- `unhashed()` lists response files with no job hash, which `lookup`
  cannot match, so the lookup says what it cannot cover.

A refused block is re-approved by the team lead with its count and cost
(Criterion H), after the vendor's job list shows whether it ran.
`test_device_store.py` fails a module under `experiments/src/` that
imports a device SDK (`DEVICE_SDKS`) without calling `begin` and
`require_saved`.

Zero metered calls; nothing here talks to a device.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Under the results folder, so the evidence guard (root conftest.py) and
# CI's clean-tree step protect metered responses like any result.
STORE_DIR = ROOT / "experiments" / "results" / "device_store"
INTENTS = "intents"
DEVICE_SDKS = ("qbraid", "qiskit_ibm_runtime", "braket", "eqc_models")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_UNSAFE = re.compile(r"[^A-Za-z0-9._-]")


def safe_name(text: str) -> str:
    """A file-name part every OS accepts. Vendor job ids hold colons
    (qBraid: "qbraid:qbraid:sim:qir-sv-9162-qjob-..."), which Windows
    refuses in a file name (Sprint 2 Task Z, #36)."""
    return _UNSAFE.sub("_", str(text))


def job_sha256(payload) -> str:
    """The job's identity: the SHA-256 of what is sent (for a circuit, its
    QASM text and the shot count, joined by the caller)."""
    data = payload.encode("utf-8") if isinstance(payload, str) else bytes(payload)
    return hashlib.sha256(data).hexdigest()


def _store(path: Path, doc: dict) -> None:
    """One store record, atomically: a temporary file, then a replace."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    tmp.replace(path)


def lookup(job_hash: str, store_dir: Path | None = None) -> dict:
    """Every record of `job_hash`: {"responses", "intents", "unreadable"}.
    An intent with no response is a job that may have been sent and whose
    process stopped before it returned."""
    out = Path(store_dir or STORE_DIR)
    responses, unreadable = [], []
    for path in sorted(out.glob("*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            unreadable.append(path)
            continue
        if isinstance(doc, dict) and doc.get("job_sha256") == job_hash:
            responses.append(path)
    intents = sorted((out / INTENTS).glob(f"{job_hash}_*.json"))
    return {"responses": responses, "intents": intents,
            "unreadable": unreadable}


def unhashed(store_dir: Path | None = None) -> list[Path]:
    """Response files with no job hash, which `lookup` cannot match."""
    out = Path(store_dir or STORE_DIR)
    found = []
    for path in sorted(out.glob("*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            found.append(path)
            continue
        if not (isinstance(doc, dict)
                and _SHA.match(str(doc.get("job_sha256", "")))):
            found.append(path)
    return found


def begin(card: str, unit: str, device: str, job_hash: str,
          store_dir: Path | None = None) -> Path:
    """Refuse a resend; else write the intent record and return its path.
    Call it immediately before the send, after every other check."""
    if not isinstance(job_hash, str) or not _SHA.match(job_hash):
        raise ValueError("job_hash must be a SHA-256 hex digest")
    out = Path(store_dir or STORE_DIR)
    found = lookup(job_hash, out)
    if found["unreadable"]:
        raise ValueError(
            f"the store holds unreadable response files "
            f"({[p.name for p in found['unreadable']]}); one may be this "
            "job's, so a send cannot be shown to be the first. Repair or "
            "move them, then retry")
    if found["responses"] or found["intents"]:
        names = [p.name for p in found["responses"] + found["intents"]]
        raise ValueError(
            f"job {job_hash[:12]} was already sent ({names}); a resume never "
            "repeats a metered call. Check the vendor's job list, then ask "
            "the team lead to re-approve the block with its count and cost "
            "(Criterion H)")
    intent = out / INTENTS / f"{job_hash}_{card.lower()}_{unit}.json"
    intent.parent.mkdir(parents=True, exist_ok=True)
    _store(intent, {"job_sha256": job_hash, "card": card, "unit": unit,
                    "device": device,
                    "sending": time.strftime("%Y-%m-%dT%H:%M:%S")})
    return intent


def mark_sent(job_hash: str, job_id: str,
              store_dir: Path | None = None) -> Path:
    """Record the vendor's job id in the job's intent, right after the send,
    so a stopped run can fetch the result instead of sending again."""
    out = Path(store_dir or STORE_DIR)
    intents = lookup(job_hash, out)["intents"]
    if len(intents) != 1:
        raise ValueError(f"job {job_hash[:12]} has {len(intents)} intent "
                         "records; exactly one is needed to record its id")
    doc = json.loads(intents[0].read_text(encoding="utf-8"))
    doc.update({"job_id": str(job_id),
                "sent": time.strftime("%Y-%m-%dT%H:%M:%S")})
    _store(intents[0], doc)
    return intents[0]


def sent_job_id(job_hash: str, store_dir: Path | None = None) -> str | None:
    """The job id of a job that was sent and has no stored response, else
    None. A run fetches such a job by its id; it never sends it again."""
    found = lookup(job_hash, store_dir)
    if found["responses"]:
        return None
    for path in found["intents"]:
        job_id = json.loads(path.read_text(encoding="utf-8")).get("job_id")
        if job_id:
            return str(job_id)
    return None


def save_response(card: str, unit: str, device: str, job_hash: str,
                  job_id: str, response: dict,
                  store_dir: Path | None = None) -> Path:
    """Write the full response beside its job hash; never replaces a file."""
    out = Path(store_dir or STORE_DIR)
    out.mkdir(parents=True, exist_ok=True)
    stem = safe_name(f"{card.lower()}_{unit}_{job_id}")
    path = out / f"{stem}.json"
    if path.exists():
        path = out / f"{stem}_{time.strftime('%Y%m%dT%H%M%S')}.json"
    _store(path, {"job_id": str(job_id), "device": device, "card": card,
                  "unit": unit, "job_sha256": job_hash,
                  "saved": time.strftime("%Y-%m-%dT%H:%M:%S"),
                  "response": response})
    return path


def require_saved(path) -> Path:
    """Raise when a job returned and its response is not on disk."""
    if not path or not Path(path).exists():
        raise RuntimeError("device job returned but its response was not "
                           "stored; do not score it")
    return Path(path)

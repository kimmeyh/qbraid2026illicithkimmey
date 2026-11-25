"""Refuse git operations that would rewrite published history or move the
frozen tags. F68, team lead 2026-09-12.

Converted from PowerShell 2026-09-17 (F78, Sprint 16).

PORTED 2026-11-24 from hsbc-qfraud-phase2. There, two commits were cited by
hash in submitted and judged documents (the preregistration freeze, tag
`prereg-freeze`, and the submission commit), and the repository was public, so
a rewrite broke a citation in a document that could not be corrected. This
repository has no frozen tag yet. The force-push and rewrite blocks apply from
the first push; the tag blocks are built from PROTECTED_TAGS and stay inactive
while it is empty.

WHY A REWRITE IS REFUSED HERE TOO: a commit that has been pushed may already be
cited (in a PR, an issue, a sprint record, a submission) or checked out by
someone else. A rewrite silently breaks every such reference.

BLOCKS: force-pushes, history-rewriting commands (filter-branch, filter-repo,
hard reset against a remote ref), and any attempt to move, delete or re-point
a tag named in PROTECTED_TAGS.

DOES NOT BLOCK: ordinary commits, merges, new tags, branch deletes, and local
rebases. Growing the repository forward is what a live project looks like.

If a rewrite is genuinely needed it almost certainly is not. A committed secret
is answered by rotation plus a forward commit, not a rewrite. If the team lead
nevertheless directs one, record it at `.claude/.history-rewrite-approved`.
Creating that file to unblock yourself is the evasion this hook exists to
prevent, and unlike most such evasions it is not recoverable.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hooklib  # noqa: E402

APPROVAL_TOKEN = ".claude/.history-rewrite-approved"

# Tags that must never move or be deleted. Empty for now: add a tag here when
# this repository freezes a preregistration or files a submission, and name in
# a comment the commit and the document that cites it.
PROTECTED_TAGS: tuple[str, ...] = ()

PATTERNS = [
    ("force push",
     r"git\s+push\b[^|;&]*(--force\b|--force-with-lease\b|\s-f\b)"),
    ("filter-branch", r"git\s+filter-branch\b"),
    ("filter-repo", r"git\s+filter-repo\b"),
    ("hard reset to a remote ref", r"git\s+reset\s+--hard\s+origin/"),
]

if PROTECTED_TAGS:
    _TAGS = "|".join(re.escape(t) for t in PROTECTED_TAGS)
    PATTERNS += [
        # Flag and tag name in either order (PR #134 review: `git tag <tag> -f
        # HEAD` passed). The flag must start a word, so a "-f" inside a tag
        # name such as "prereg-filed" is not read as one.
        ("move or delete a protected tag",
         r"git\s+tag\b(?=[^|;&]*\s(?:-d|-f|--delete|--force)\b)"
         rf"(?=[^|;&]*(?:{_TAGS}))"),
        # `push --delete`, `push -d`, a bare `:<tag>` or `:refs/tags/<tag>`
        # refspec, and a forced `+<tag>` refspec (PR #134 review).
        ("delete or force a protected tag on the remote",
         r"git\s+push\b(?=[^|;&]*(?:\s--delete\b|\s-d\b|\s:|\s\+))"
         rf"(?=[^|;&]*(?:{_TAGS}))"),
        ("delete or move a protected tag's ref",
         rf"git\s+update-ref\b[^|;&]*refs/tags/(?:{_TAGS})"),
    ]

COMPILED = [(name, re.compile(p, re.IGNORECASE)) for name, p in PATTERNS]


def message(what: str) -> str:
    return f"""[BLOCKED] This command would {what}.

Published commits are referenced from outside the repository: in PRs, issues,
sprint records and any submission. A rewrite breaks those citations and every
clone that already holds the old commits.

If a secret was committed, the answer is ROTATION plus a forward commit, not a
rewrite. Growing the repository forward is always available.

If the team lead has directed a rewrite, record the approval at
{APPROVAL_TOKEN} with the reason. Creating that file to unblock
yourself is the evasion this hook exists to prevent."""


def main() -> int:
    payload = hooklib.read_payload()
    cmd = hooklib.command_of(payload)
    if not cmd:
        return hooklib.ALLOW

    collapsed = re.sub(r"\s+", " ", cmd)

    hit = None
    for name, pattern in COMPILED:
        if pattern.search(collapsed):
            hit = name
            break
    if not hit:
        return hooklib.ALLOW

    if hooklib.repo_file(*APPROVAL_TOKEN.split("/")).exists():
        return hooklib.ALLOW

    return hooklib.block(message(hit))


if __name__ == "__main__":
    sys.exit(main())

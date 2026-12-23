"""How trials are counted for new ideas (Nil, Dec 23 2026: "Yes, start fresh").

Rules: knowledge-base/rules/trial-count.md. New ideas, each written down before its test, are counted in their own
file from Dec 23 2026; every version of a new idea counts. The old count (trials.jsonl, 3,552 on Dec 23) stays on
record and is quoted beside every new result. Nothing that already failed is re-scored, and a small change to a
failed rule is not a new idea. All other checks are unchanged.
"""

from __future__ import annotations

FRESH_FROM = "2026-12-23"
NEW_FILE = "knowledge-base/research/patterns/trials-new.jsonl"
OLD_FILE = "knowledge-base/research/patterns/trials.jsonl"
OLD_COUNT_AT_RESET = 3552


def _count(files, path) -> int:
    try:
        text = files.read(path) if files is not None else open(path).read()
    except OSError:
        text = ""
    return sum(1 for ln in (text or "").splitlines() if ln.strip())


def n_new(files=None) -> int:
    """Trials of new ideas logged so far (since FRESH_FROM)."""
    return _count(files, NEW_FILE)


def n_old(files=None) -> int:
    """The old count, kept on record and quoted beside every new result."""
    return _count(files, OLD_FILE)

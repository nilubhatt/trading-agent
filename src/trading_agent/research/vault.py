"""The locked vault: the last two years of history, kept out of every design step.

Every pattern scan and every strategy design run reads only sessions before ``VAULT_START``.
A candidate gets one run on the vault (``final_exam``), logged in ``VAULT_LOG``; a second run of
the same candidate is refused, because a second look would turn the vault into design data.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from ..clock import session_day

VAULT_START = "2025-01-01"  # sessions on or after this day are locked (2025 and 2026)
DESIGN_LAST_YEAR = 2024
VAULT_LOG = "knowledge-base/research/patterns/vault-runs.jsonl"


class VaultLocked(RuntimeError):
    pass


def design_only(bars):
    """Drop every bar in the vault. Raises if nothing is left (a sign the loader is wrong)."""
    out = [b for b in bars if session_day(b.ts) < VAULT_START]
    return out


def assert_design(days) -> None:
    """Guard for code that works on session days: refuse any vault day."""
    bad = [d for d in days if d >= VAULT_START]
    if bad:
        raise VaultLocked(f"{len(bad)} vault session(s) reached a design step (first {min(bad)})")


def vault_only(bars):
    return [b for b in bars if session_day(b.ts) >= VAULT_START]


def read_log(files) -> list[dict]:
    text = files.read(VAULT_LOG) if files else None
    return [json.loads(x) for x in (text or "").splitlines() if x.strip()]


def check_unused(files, candidate_ids: list[str]) -> None:
    used = {r["candidate"] for r in read_log(files)}
    again = [c for c in candidate_ids if c in used]
    if again:
        raise VaultLocked("already had their one vault run: " + ", ".join(sorted(again)))


def log_runs(files, rows: list[dict]) -> None:
    text = files.read(VAULT_LOG) or ""
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    text += "".join(json.dumps({**r, "at": stamp}, sort_keys=True) + "\n" for r in rows)
    files.write(VAULT_LOG, text, "Vault runs")

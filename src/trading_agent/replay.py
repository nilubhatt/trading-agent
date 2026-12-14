"""Replay check: proves that the day's trading decisions came only from the logged inputs.

The live runner copies the engine right after the morning setup and journals every call into it
(bars, fills, guard checks, the morning bias). After the close this module loads that copy, feeds
it the same calls in the same order, and compares every result with what happened live. Identical
means the decisions are reproducible from the log; any difference is a mismatch that blocks rule
changes that night and is shown in the evening report."""

from __future__ import annotations

import base64
import pickle

from .engine import normalize


def check(snapshot: bytes, events: list[dict], limit: int = 20) -> dict:
    engine = pickle.loads(snapshot)
    engine.journal = None
    mismatches: list[dict] = []
    actions = 0
    for i, ev in enumerate(events):
        try:
            out = getattr(engine, ev["m"])(*ev["a"], **ev["k"])
            got = normalize(out)
        except Exception as e:  # a crash on replay is a mismatch, not a reason to stop checking
            got = f"error: {type(e).__name__}: {e}"
        if isinstance(out if not got.startswith("error:") else None, list):
            actions += len(out)
        if got != ev["o"] and len(mismatches) < limit:
            mismatches.append({"i": i, "call": ev["m"], "live": ev["o"][:300], "replay": got[:300]})
        elif got != ev["o"]:
            mismatches.append({"i": i, "call": ev["m"]})
    return {"identical": not mismatches, "events": len(events), "actions": actions,
            "mismatches": mismatches}


def _path(day: str) -> str:
    return f"replay/{day}/session.b64"


def save(files, day: str, snapshot: bytes, events: list[dict], meta: dict | None = None) -> str:
    blob = pickle.dumps({"snapshot": snapshot, "events": events, "meta": meta or {}})
    path = _path(day)
    files.write(path, base64.b64encode(blob).decode("ascii"), f"replay journal {day}")
    return path


def load(files, day: str):
    data = pickle.loads(base64.b64decode(files.read(_path(day))))
    return data["snapshot"], data["events"], data["meta"]

"""Recheck of the crash-hold report's 10:00 split, measured from the 10:00 price instead of the open.

The first report measured "open to 15:55" for bad mornings split by whether the price at 10:00 was above the open, so a
fund already above the open had a head start built in. This measures 10:00 to 15:55 on the same mornings (every bad
morning of each fund, and the bad nights the $5,000 hold was in). Not a new rule and not a counted trial.
Run with ``research cand --rules crash_hold_recheck``.
"""

from __future__ import annotations

import statistics

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401  (the cand handler reads tt.TRIALS_FILE as a fallback)
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "crash-hold-recheck"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Crash hold: the 10:00 split, measured from the 10:00 price"
S1000, S1555 = ch.S1000, ch.S1555


def _case(rows, k) -> dict | None:
    d, o = rows[k]["d"], rows[k]["o"]
    p10, p1555 = d.o[S1000], d.o[S1555]
    if p10 is None or p1555 is None:
        return None
    return {"day": rows[k]["day"], "up_at_10": p10 >= o, "from_open": p1555 / o - 1, "from_10": p1555 / p10 - 1,
            "fell_from_10": p1555 < p10}


def _sum(xs) -> dict:
    return {"n": len(xs), "from_open": ch._mean([x["from_open"] for x in xs]),
            "from_10": ch._mean([x["from_10"] for x in xs]),
            "median_from_10": round(statistics.median([x["from_10"] for x in xs]), 5) if xs else None,
            "fell_from_10": ch._share([x["fell_from_10"] for x in xs]),
            "up_share_from_10": ch._share([x["from_10"] > 0 for x in xs])}


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    out = {"all": {}, "held": {}}
    held_cases = []
    for sym in ch.SYMS:
        rows = ser.get(sym, [])
        cases = [c for k in range(2, len(rows) - 1) if ch.is_bad(rows, k) and (c := _case(rows, k))]
        out["all"][sym] = {side: _sum([c for c in cases if c["up_at_10"] == (side == "above")]) for side in ("above", "below")}
        for i in range(1, len(rows) - 2):
            r = rows[i]
            if r.get("ok") and sw.trend(r) == 1 and ch.is_bad(rows, i + 1):
                c = _case(rows, i + 1)
                if c:
                    held_cases.append({**c, "sym": sym})
    out["held"] = {side: _sum([c for c in held_cases if c["up_at_10"] == (side == "above")]) for side in ("above", "below")}
    out["held_n"] = len(held_cases)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # a recheck of a reported split, not a new trial


def report(r: dict, stamp: str) -> str:
    p, s = ch._pct, ch._sh
    L = [f"# {TITLE} ({stamp})", "", "Design years 2016-2024; 2025-2026 locked. Not a counted trial.", "",
         "| Mornings | Price at 10:00 | Cases | Open to 15:55 (as first reported) | 10:00 to 15:55 | Median 10:00 to 15:55 | Rose after 10:00 | Fell after 10:00 |",
         "|---|---|---|---|---|---|---|---|"]
    rowsets = [(f"{sym} every bad morning", v) for sym, v in r["all"].items()]
    rowsets.append((f"Bad nights the hold was in (all three, {r['held_n']})", r["held"]))
    for name, v in rowsets:
        for side in ("above", "below"):
            x = v[side]
            L.append(f"| {name} | {side} the open | {x['n']} | {p(x['from_open'])} | {p(x['from_10'])} | "
                     f"{p(x['median_from_10'])} | {s(x['up_share_from_10'])} | {s(x['fell_from_10'])} |")
    return "\n".join(L) + "\n"

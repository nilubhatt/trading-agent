"""Reporting only (no new version, no trial): how often a night-loss review limit would have fired for the overnight
hold at the two sizes Nil is choosing between, and how big the QQQ pair's trades get at larger risk. 2016-2024."""

from __future__ import annotations

from datetime import date

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import sizes_stops_test as ss
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "night-limits"
TRIALS_FILE = tc.NEW_FILE
SIZES = [9_700.0, 33_333.0]
LIMITS = [500.0, 1_000.0, 1_500.0, 2_000.0]


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    out = {"sizes": {}}
    for s in SIZES:
        tr = ons.on_trades(ser, s)
        per_fund = [t["net"] for t in tr]
        night: dict = {}
        for t in tr:
            night[t["exit_day"]] = night.get(t["exit_day"], 0.0) + t["net"]
        out["sizes"][int(s)] = {
            "nights": len(night), "fund_nights": len(per_fund),
            "worst_night": round(min(night.values()), 2), "worst_fund_night": round(min(per_fund), 2),
            "nights_over": {int(L): sum(v < -L for v in night.values()) for L in LIMITS},
            "fund_nights_over": {int(L): sum(v < -L for v in per_fund) for L in LIMITS},
            "worst_5": sorted(((d, round(v, 2)) for d, v in night.items()), key=lambda x: x[1])[:5]}
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], base)
    ns = [t["notional"] for t in ptr]
    out["pair"] = {"trades": len(ns), "at_100_over_50k": round(sum(x * 2 > 50_000 for x in ns) / len(ns), 3),
                   "at_100_over_100k": round(sum(x * 2 > 100_000 for x in ns) / len(ns), 3),
                   "at_200_over_50k": round(sum(x * 4 > 50_000 for x in ns) / len(ns), 3),
                   "at_200_over_100k": round(sum(x * 4 > 100_000 for x in ns) / len(ns), 3),
                   "at_50_over_50k": round(sum(x > 50_000 for x in ns) / len(ns), 3)}
    hol = []
    for sym, rows in ser.items():
        for i in range(1, len(rows) - 1):
            a, b = date.fromisoformat(rows[i]["day"]), date.fromisoformat(rows[i + 1]["day"])
            if rows[i]["day"][5:] == "12-31" and (b - a).days > 1:
                hol.append((sym, rows[i]["day"], rows[i + 1]["day"]))
    out["new_year_holds_possible"] = len(hol)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # reporting only: nothing new was tried


def report(r: dict, stamp: str) -> str:
    import json
    return f"# Night-loss limits and pair size (reporting only, {stamp})\n\n```\n{json.dumps(r, indent=1)}\n```\n"

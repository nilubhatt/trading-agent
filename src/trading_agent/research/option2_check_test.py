"""Reporting only (no new version, no trial): option 2 exactly as it would run on paper, 2016-2024. Overnight hold
$33,333 a fund; QQQ pair $200 a trade; 1% day stop that leaves out the hold's night; 15% total stop. The pair trimmed at
a $100,000 and at a $50,000 per-trade notional cap, and untrimmed (as quoted). Each part alone too."""

from __future__ import annotations

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import pair_trim_test as pt
from . import sizes_stops_test as ss
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "option2-check"
TRIALS_FILE = tc.NEW_FILE
KEEP = ("per_month", "net", "worst_drop", "worst_night", "worst_night_day", "worst_day", "years_up", "green_days",
        "day_stops", "halted_on", "by_year")


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ss.STOPS["O2"] = (0.01, 0.15, False)
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    on_unit = ons.on_trades(ser, 5_000.0)
    for t in on_unit:
        t["notional"] = 5_000.0
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], base)
    om = 33_333.0 / 5_000.0
    out = {}
    for cap in (None, 100_000.0, 50_000.0):
        p = pt.trimmed(ptr, 200.0, cap)
        name = "untrimmed" if cap is None else f"trimmed at ${int(cap):,}"
        for label, on_t, pr, m in (("together", on_unit, p, om), ("pair alone", [], p, 0.0)):
            free = ss.simulate(days, on_t, pr, m, 1.0, "N")["daily"]
            for stop in ("O2", "T"):
                st = ss.stats(ss.simulate(days, on_t, pr, m, 1.0, stop), days, years, free)
                out[f"{label}, {name}, {'option 2 stops' if stop == 'O2' else 'today stops'}"] = {k: st[k] for k in KEEP}
    free = ss.simulate(days, on_unit, [], om, 0.0, "N")["daily"]
    st = ss.stats(ss.simulate(days, on_unit, [], om, 0.0, "O2"), days, years, free)
    out["hold alone, option 2 stops"] = {k: st[k] for k in KEEP}
    return {"cases": out}


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # reporting only


def report(r: dict, stamp: str) -> str:
    import json
    return f"# Option 2 exactly as it would run on paper (reporting only, {stamp})\n\n```\n{json.dumps(r, indent=1)}\n```\n"

"""Reporting only (no new version, no trial): the QQQ pair at $100 and $200 risk with trades trimmed at a per-trade
notional cap, beside the untrimmed figures quoted to Nil (sizes_stops, which scaled trades without any cap). Alone and
with the overnight hold at $9,700 and $33,333 a fund, today's stops (1% day, night counted; 10% total). 2016-2024."""

from __future__ import annotations

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list1_test as fl
from . import overnight_sizing_test as ons
from . import sizes_stops_test as ss
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "pair-trim"
TRIALS_FILE = tc.NEW_FILE
CASES = [(100.0, None), (100.0, 50_000.0), (100.0, 100_000.0), (200.0, None), (200.0, 50_000.0), (200.0, 100_000.0)]


def trimmed(ptr, risk: float, cap: float | None) -> list[dict]:
    k = risk / 50.0
    out = []
    for t in ptr:
        m = k if cap is None or t["notional"] * k <= cap else cap / t["notional"]
        out.append({**t, "net": t["net"] * m, "notional": t["notional"] * m})
    return out


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = fl._ser(bars)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    years = sorted({d[:4] for d in days})
    on_unit = ons.on_trades(ser, 5_000.0)
    for t in on_unit:
        t["notional"] = 5_000.0
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], base)
    out = {}
    for risk, cap in CASES:
        pt = trimmed(ptr, risk, cap)
        key = f"pair ${int(risk)} cap {'none' if cap is None else '$' + format(int(cap), ',')}"
        free = ss.simulate(days, [], pt, 0.0, 1.0, "N")["daily"]
        row = {"trimmed_share": round(sum(t["notional"] * risk / 50.0 > (cap or 1e18) for t in ptr) / len(ptr), 3)}
        row["alone"] = {k: v for k, v in ss.stats(ss.simulate(days, [], pt, 0.0, 1.0, "T"), days, years, free).items()
                        if k in ("per_month", "worst_drop", "years_up", "halted_on")}
        for s in (9_700.0, 33_333.0):
            sim = ss.simulate(days, on_unit, pt, s / 5_000.0, 1.0, "T")
            fr = ss.simulate(days, on_unit, pt, s / 5_000.0, 1.0, "N")["daily"]
            row[f"with hold ${int(s):,}"] = {k: v for k, v in ss.stats(sim, days, years, fr).items()
                                             if k in ("per_month", "worst_drop", "years_up", "day_stops", "halted_on")}
        out[key] = row
    return {"cases": out}


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # reporting only


def report(r: dict, stamp: str) -> str:
    import json
    return f"# QQQ pair at larger risk, trimmed at a notional cap (reporting only, {stamp})\n\n```\n{json.dumps(r, indent=1)}\n```\n"

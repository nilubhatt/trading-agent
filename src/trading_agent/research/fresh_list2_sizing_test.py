"""Reporting only (no new version, no trial): corrects the sizing tables of the Dec 28 fresh list 2 run, whose QQQ pair
trades were already $200 trades (Nil's signed v12 share) before being scaled as $50 ones. The DW1/DW2 verdicts don't
use the pair and stand as run. 2016-2024. Run with ``research cand --rules fresh_list2_sizing``."""

from __future__ import annotations

import json

from ..clock import session_day
from . import fresh_list2_test as f2
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "fresh-list2-sizing"
TRIALS_FILE = tc.NEW_FILE


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in f2.ALL_SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, f2.ALL_SYMS)
    days = sorted({r["day"] for s in f2.SYMS for r in ser.get(s, [])})
    years = sorted({d[:4] for d in days})
    res = {k: f2.run_idea(k, ser) for k in f2.IDEAS}
    res["DW1+DW2"] = res["DW1"] + res["DW2"]
    o2, ptr = f2.option2_daily(bars, base, days)
    out = {"option2_alone": f2.stats(o2, days, years), "with_option2": {}}
    for k, trades in res.items():
        dl = f2.daily_list(trades, days)
        out["with_option2"][k] = f2.stats([a + b for a, b in zip(dl, o2)], days, years)
    out["pair_sizes"] = f2.pair_sizes(ptr, days, years)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # reporting only


def report(r: dict, stamp: str) -> str:
    u = f2.sw._usd
    o = r["option2_alone"]
    L = [f"# Fresh list 2, corrected sizing tables (reporting only, {stamp})", "",
         "The Dec 28 run's pair trades were already $200 trades (v12) before being scaled as $50 ones; this corrects the "
         "option 2 lines and the pair-size table. The DW1/DW2 verdicts stand as run.", "",
         f"Option 2 alone (no stops applied): {u(o['per_day'])} a day, {u(o['per_month'])} a month, worst drop "
         f"{u(o['worst_drop'])}, worst day {u(o['worst_day'])}, {o['years_up']} years up.", ""]
    for k, w in r["with_option2"].items():
        L.append(f"- {k} + option 2: {u(w['per_day'])} a day, {u(w['per_month'])} a month, worst drop {u(w['worst_drop'])}, "
                 f"worst day {u(w['worst_day'])}, days losing over $1,000: {w['days_over_1000_loss']}, {w['years_up']} years up.")
    L += ["", "| QQQ pair | $ a month | $ a day | Worst drop | Worst day | Days losing over $1,000 | Money per trade vs $50 | Share trimmed |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in r["pair_sizes"].items():
        L.append(f"| {k} | {u(v['per_month'])} | {u(v['per_day'])} | {u(v['worst_drop'])} | {u(v['worst_day'])} | "
                 f"{v['days_over_1000_loss']} | {v['money_per_trade_vs_50']:.2f}x | {v['share_trimmed']:.0%} |")
    L += ["", "```", json.dumps(r, indent=1, default=str)[:15000], "```"]
    return "\n".join(L) + "\n"

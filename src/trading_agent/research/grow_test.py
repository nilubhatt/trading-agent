"""Option 2 with sizes that grow with the account (Nil, Dec 28 2026: "We should let it grow"). Written down first:
knowledge-base/strategies/grow_with_account/README.md. Sizing of pieces already tested, design years only.
Run with ``research cand --rules grow``.
"""

from __future__ import annotations

import json
import math

from ..clock import session_day
from . import crash_hold_test as ch
from . import fresh_list2_test as f2
from . import overnight_sizing_test as ons
from . import sizes_stops_test as ss
from . import swing_trend_test as sw
from . import trend_test as tt  # noqa: F401
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "grow"
TRIALS_FILE = tc.NEW_FILE
START = 100_000.0
UNIT = 5_000.0
DAY_STOP, TOTAL_STOP, NIGHT_STOP = 0.01, 0.15, 0.035
FIXED_HOLD, FIXED_RISK, FIXED_CAP = 33_333.0, 200.0, 100_000.0


def sizes(version: str, eq: float) -> tuple[float, float, float]:
    """(hold notional a fund, pair risk a trade, pair notional cap) from the equity at the prior close."""
    if version == "F":
        return FIXED_HOLD, FIXED_RISK, FIXED_CAP
    g = (eq / 3, 0.002 * eq, eq)
    if version == "G2":
        return min(g[0], FIXED_HOLD), min(g[1], FIXED_RISK), min(g[2], FIXED_CAP)
    return g


def simulate(days, on_unit, ptr, version: str) -> dict:
    on_by_entry: dict = {}
    for t in on_unit:
        on_by_entry.setdefault(t["day"], []).append(t)
    pair_by_day: dict = {}
    for t in ptr:
        pair_by_day.setdefault(t["day"], []).append(t)
    eq = peak = START
    worst_pct = 0.0
    held: list[dict] = []
    daily, eqs = [], []
    day_stops = night_stops = 0
    halted_on = None
    for d in days:
        if halted_on:
            daily.append(0.0)
            eqs.append(eq)
            continue
        start = eq
        hold_n, risk, cap = sizes(version, start)
        out = [t for t in held if t["exit_day"] == d]
        held = [t for t in held if t["exit_day"] != d]
        n = sum(t["net"] * t["m"] for t in out)
        held_notional = sum(UNIT * t["m"] for t in out)
        if out and n < -NIGHT_STOP * held_notional:
            night_stops += 1
        lim = DAY_STOP * start
        loss, p, stopped = 0.0, 0.0, False
        for t in pair_by_day.get(d, []):
            if stopped:
                break
            k = risk / 50.0
            m = k if t["notional"] * k <= cap else cap / t["notional"]
            v = t["net"] * m
            p += v
            loss += v
            if loss <= -lim:
                stopped = True
        day_stops += stopped
        eq += n + p
        peak = max(peak, eq)
        worst_pct = min(worst_pct, eq / peak - 1)
        daily.append(n + p)
        eqs.append(eq)
        if eq <= peak * (1 - TOTAL_STOP):
            halted_on = d
            continue
        if not stopped:
            held += [{**t, "m": hold_n / UNIT} for t in on_by_entry.get(d, [])]
    return {"daily": daily, "equity": eqs, "day_stops": day_stops, "night_stops": night_stops,
            "halted_on": halted_on, "worst_pct": round(worst_pct * 100, 2)}


def summary(sim, days) -> dict:
    dl = sim["daily"]
    def part(years):
        v = [x for d, x in zip(days, dl) if d[:4] in years]
        n_months = len({d[:7] for d in days if d[:4] in years}) or 1
        return {"per_day": round(sum(v) / max(1, len(v)), 2), "per_month": round(sum(v) / n_months, 2)}
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(x for d, x in zip(days, dl) if d[:4] == y), 2) for y in years}
    return {"end_balance": round(sim["equity"][-1], 2) if sim["equity"] else START,
            "early_2016_2018": part(("2016", "2017", "2018")), "late_2022_2024": part(("2022", "2023", "2024")),
            "all": part(tuple(years)), "worst_drop_usd": sw.drop(dl), "worst_drop_pct": sim["worst_pct"],
            "years_up": sum(1 for v in by_year.values() if v > 0), "by_year": by_year,
            "day_stops": sim["day_stops"], "night_stops": sim["night_stops"], "halted_on": sim["halted_on"],
            "worst_day": round(min(dl), 2) if dl else 0.0}


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, ch.SYMS)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    on_unit = ons.on_trades(ser, UNIT)
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], f2.half_share(base))
    out = {"n_new": tc.n_new(files) + 2, "n_old": tc.n_old(files) + 2, "versions": {}}
    for v in ("F", "G1", "G2"):
        out["versions"][v] = summary(simulate(days, on_unit, ptr, v), days)
    f = out["versions"]["F"]
    yr_ret = (f["all"]["per_day"] * 252) / START if f["all"]["per_day"] > 0 else 0.0
    out["years_to_250_a_day_by_growth"] = round(math.log(250.0 / f["all"]["per_day"]) / math.log(1 + yr_ret), 1) \
        if yr_ret > 0 and f["all"]["per_day"] < 250 else None
    out["fixed_return_a_year_pct"] = round(yr_ret * 100, 2)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"GROW|{k}", "run": stamp, "stage": "grow-with-account",
                               "net_usd": round(v["end_balance"] - START, 2), "passed": False}, sort_keys=True) + "\n"
                   for k, v in r["versions"].items() if k != "F")


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    names = {"F": "Fixed dollars (now)", "G1": "Grow both ways", "G2": "Shrink only"}
    L = [f"# Option 2 with sizes that grow with the account ({stamp})", "",
         "Rules written first: knowledge-base/strategies/grow_with_account/README.md. 2016-2024, $100,000 start. "
         "Sizing only.", "", f"Fresh count: {r['n_new']} (old count on record: {r['n_old']}).", "",
         "| | End balance | $ a day 2016-18 | $ a month 2016-18 | $ a day 2022-24 | $ a month 2022-24 | Worst drop | Worst drop % | Worst day | Years up | 1% stop days | Night stops | 15% stop |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["versions"].items():
        L.append(f"| {names[k]} | {u(v['end_balance'])} | {u(v['early_2016_2018']['per_day'])} | {u(v['early_2016_2018']['per_month'])} | "
                 f"{u(v['late_2022_2024']['per_day'])} | {u(v['late_2022_2024']['per_month'])} | {u(v['worst_drop_usd'])} | "
                 f"{v['worst_drop_pct']}% | {u(v['worst_day'])} | {v['years_up']}/9 | {v['day_stops']} | {v['night_stops']} | "
                 f"{v['halted_on'] or 'never'} |")
    L += ["", f"Fixed dollars made {r['fixed_return_a_year_pct']}% a year on $100,000. At that rate, growth alone takes "
              f"{r['years_to_250_a_day_by_growth']} years to reach $250 a day.", "", "```",
          json.dumps(r, indent=1, default=str)[:10000], "```"]
    return "\n".join(L) + "\n"

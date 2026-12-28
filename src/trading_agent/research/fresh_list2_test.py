"""Fresh list 2: daytime rules that put the idle money to work, judged on the full $100,000 (Nil, Dec 28 2026).

Written down before this test: knowledge-base/strategies/fresh_list_2/README.md. Nothing here changes it. Counted
under the fresh test count (research/trial_count.py); the old count is quoted beside every result. Also reports, as
sizing and capacity only (no trials): $100,000 held in each daytime window every day, and the QQQ pair at larger risk.
Run with ``research cand --rules fresh_list2``.
"""

from __future__ import annotations

import json
import random
import statistics

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import crash_hold_test as ch
from . import overnight_sizing_test as ons
from . import pair_trim_test as pt
from . import sizes_stops_test as ss
from . import swing_trend_test as sw
from . import trend_test as tt
from . import trial_count as tc
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "fresh-list2"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Fresh list 2: daytime rules on the full $100,000"
EQUITY = 100_000.0
FLOOR_DAY = 250.0
MIN_TRADES = 300
SYMS = ["SPY", "QQQ", "XLK", "XLF"]
ALL_SYMS = ["SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "GLD", "UNG"]
NOTIONAL = 25_000.0
# 5-minute slots from 09:30: 09:30=0, 10:00=6, 12:00=30, 14:00=54, 15:30=72, 15:55=77
IDEAS = {"DW1": (0, 6), "DW2": (54, 72)}
WINDOWS = {"09:30-10:00": (0, 6), "10:00-12:00": (6, 30), "12:00-14:00": (30, 54), "14:00-15:30": (54, 72),
           "15:30-15:55": (72, 77), "09:30-15:55": (0, 77)}


def _ser(bars, syms) -> dict:
    ser = sw.series(build_days([b for b in bars if b.symbol in syms]))
    for rows in ser.values():
        sw._indicators(rows)
    return ser


def window_trade(sym, r, a, b, notional) -> dict | None:
    """Long from the open of slot a to the open of slot b of the same session, after spread and fees."""
    pa, pb = r["d"].o[a], r["d"].o[b]
    if pa is None or pb is None:
        return None
    c = costs_for(sym)
    pin, pout = pa + c.half_spread, pb - c.half_spread
    qty = int(notional // pin)
    if qty <= 0:
        return None
    net = (pout - pin) * qty - sell_fees(pout, qty)
    return {"sym": sym, "day": r["day"], "year": r["day"][:4], "side": 1, "net": round(net, 2)}


def condition(idea, rows, i) -> bool:
    r, prev = rows[i], rows[i - 1]
    if not prev.get("ok") or sw.trend(prev) != 1:
        return False
    if idea == "DW2":
        p14, p0 = r["d"].o[54], r["d"].o[0]
        return p14 is not None and p0 is not None and p14 > p0
    return True


def run_idea(idea, ser) -> list[dict]:
    a, b = IDEAS[idea]
    out = []
    for sym in SYMS:
        rows = ser.get(sym, [])
        for i in range(1, len(rows)):
            if condition(idea, rows, i):
                t = window_trade(sym, rows[i], a, b, NOTIONAL)
                if t:
                    out.append({**t, "idea": idea, "i": i})
    return out


def random_draws(trades, ser, runs: int = tt.RANDOM_RUNS, seed: int = 71) -> dict:
    """Same fund, same window, a random day of the same year, with no up-trend or price condition."""
    cand = round(sum(t["net"] for t in trades), 2)
    if not trades:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    pools: dict = {}
    for t in trades:
        key = (t["sym"], t["year"])
        if key not in pools:
            pools[key] = [r for r in ser[t["sym"]][1:] if r["day"][:4] == t["year"]]
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            r = rng.choice(pools[(t["sym"], t["year"])])
            x = window_trade(t["sym"], r, *IDEAS[t["idea"]], NOTIONAL)
            tot += x["net"] if x else 0.0
        nets.append(tot)
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand) / runs, 3), "candidate_net": cand,
            "random_median": round(statistics.median(nets), 2)}


def daily_list(trades, days) -> list[float]:
    d = dict.fromkeys(days, 0.0)
    for t in trades:
        if t["day"] in d:
            d[t["day"]] += t["net"]
    return [d[k] for k in days]


def stats(dl, days, years, trades=None) -> dict:
    by_year = {y: round(sum(v for k, v in zip(days, dl) if k[:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    active = [v for v in dl if v != 0]
    sd = statistics.pstdev(dl) if dl else 0.0
    net = round(sum(dl), 2)
    out = {"net": net, "per_day": round(net / max(1, len(days)), 2), "per_month": round(net / max(1, len(years) * 12), 2),
           "by_year": by_year, "up": up, "years_up": f"{up}/{len(years)}",
           "green_days": round(sum(1 for v in active if v > 0) / len(active), 3) if active else 0.0,
           "worst_drop": sw.drop(dl), "worst_day": round(min(dl), 2) if dl else 0.0,
           "days_over_1000_loss": sum(1 for v in dl if v < -1_000),
           "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0}
    if trades is not None:
        out["trades"] = len(trades)
        out["win_rate"] = round(sum(1 for t in trades if t["net"] > 0) / len(trades), 3) if trades else None
    return out


def half_share(base: dict) -> dict:
    """The research pair trades are scaled from $50 (risk_share 0.5). Nil's v12 signs 2.0 for QQQ, which would make
    them $200 trades before scaling: pin 0.5 here. (The Dec 28 run missed this; its sizing tables were corrected by
    research/fresh_list2_sizing_test.py.)"""
    import copy
    b = copy.deepcopy(base)
    q = b.get("symbols", {}).get("QQQ", {}).get("strategies", {}).get("qqq_pair", {})
    if "params" in q:
        q["params"]["risk_share"] = 0.5
    return b


def option2_daily(bars, base, days) -> list[float]:
    """Option 2 as it runs now: overnight hold $33,333 a fund, QQQ pair $200 trimmed at $100,000, no stops applied."""
    oser = _ser([b for b in bars if b.symbol in ch.SYMS], ch.SYMS)
    odays = sorted({r["day"] for rows in oser.values() for r in rows})
    on_unit = ons.on_trades(oser, 5_000.0)
    for t in on_unit:
        t["notional"] = 5_000.0
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], half_share(base))
    p = pt.trimmed(ptr, 200.0, 100_000.0)
    dl = ss.simulate(odays, on_unit, p, 33_333.0 / 5_000.0, 1.0, "N")["daily"]
    m = dict(zip(odays, dl))
    return [m.get(d, 0.0) for d in days], ptr


def capacity(ser, days, years) -> dict:
    out = {}
    for sym in ALL_SYMS:
        rows = ser.get(sym, [])
        if not rows:
            continue
        row = {}
        for name, (a, b) in WINDOWS.items():
            tr = [x for x in (window_trade(sym, r, a, b, EQUITY) for r in rows) if x]
            row[name] = round(sum(t["net"] for t in tr) / max(1, len(days)), 2)
        out[sym] = row
    return out


def pair_sizes(ptr, days, years) -> dict:
    out = {}
    base_notional = statistics.mean(t["notional"] for t in ptr) if ptr else 0.0
    for risk in (50.0, 200.0, 500.0, 1_000.0):
        for cap in (None, 100_000.0):
            p = pt.trimmed(ptr, risk, cap)
            dl = ss.simulate(days, [], p, 0.0, 1.0, "N")["daily"]
            s = stats(dl, days, years)
            out[f"${int(risk)} {'untrimmed' if cap is None else 'trimmed at $100,000'}"] = {
                "per_month": s["per_month"], "per_day": s["per_day"], "worst_drop": s["worst_drop"],
                "worst_day": s["worst_day"], "days_over_1000_loss": s["days_over_1000_loss"],
                "money_per_trade_vs_50": round(statistics.mean(t["notional"] for t in p) / base_notional, 2) if p else 0,
                "share_trimmed": round(sum(1 for t in ptr if cap and t["notional"] * risk / 50.0 > cap) / len(ptr), 3)}
    return out


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ALL_SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = _ser(bars, ALL_SYMS)
    days = sorted({r["day"] for s in SYMS for r in ser.get(s, [])})
    years = sorted({d[:4] for d in days})
    res = {k: run_idea(k, ser) for k in IDEAS}
    res["DW1+DW2"] = res["DW1"] + res["DW2"]
    n_new = tc.n_new(files) + len(res)
    n_old = tc.n_old(files) + len(res)
    daily = {k: daily_list(v, days) for k, v in res.items()}
    p_val = pbo(list(daily.values()))
    o2, ptr = option2_daily(bars, base, days)
    out = {"years": years, "days": len(days), "n_new": n_new, "n_old": n_old, "pbo": round(p_val, 3),
           "option2_alone": stats(o2, days, years), "configs": {}}
    for k, trades in res.items():
        s = stats(daily[k], days, years, trades)
        rnd = random_draws(trades, ser)
        r = [x / EQUITY for x in daily[k]]
        dsr_new = deflated_sharpe(r, n_new) if trades else 0.0
        dsr_old = deflated_sharpe(r, n_old) if trades else 0.0
        checks = {"net": s["net"] > 0, "years": s["up"] / len(years) >= WF_MIN_WIN,
                  "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
                  "deflated_sharpe": dsr_new >= DSR_MIN, "pbo": p_val < PBO_MAX, "min_trades": s["trades"] >= MIN_TRADES}
        both = [a + b for a, b in zip(daily[k], o2)]
        out["configs"][k] = {**s, "random": rnd, "dsr_fresh": round(dsr_new, 3), "dsr_old_count": round(dsr_old, 3),
                             "with_option2": stats(both, days, years), "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    out["capacity_per_day_100k"] = capacity(ser, days, years)
    out["pair_sizes"] = pair_sizes(ptr, days, years)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"FL2|{k}", "run": stamp, "stage": "fresh-list-2", "n": v["trades"],
                               "net_usd": v["net"], "passed": v["passed"]}, sort_keys=True) + "\n"
                   for k, v in r["configs"].items())


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    names = {"DW1": "Opening half hour in an up-trend", "DW2": "Afternoon window in an up-trend",
             "DW1+DW2": "Both together"}
    L = [f"# {TITLE} ({stamp})", "",
         "Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/fresh_list_2/"
         "README.md. SPY, QQQ, XLK and XLF at $25,000 each; spread and fees. History only. Both ideas come from the Dec 23"
         " diagnosis, so these years are not unseen for them.", "",
         "## Verdict", "", ("PASSED: " + ", ".join(names[k] for k in r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Fresh count: {r['n_new']} trials (old count on record: {r['n_old']}). PBO across the three {r['pbo']:.2f}. "
         f"Nil's floor: ${FLOOR_DAY:,.0f} a day.", "",
         "| | $ a day | $ a month | Trades | Years up | Green days | Worst drop | Worst day | Days losing over $1,000 | Sharpe | Beat random | Deflated Sharpe (fresh) | Passed |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["configs"].items():
        rb = v["random"]["beat"]
        L.append(f"| {names[k]} | {u(v['per_day'])} | {u(v['per_month'])} | {v['trades']} | {v['years_up']} | {v['green_days']:.0%} | "
                 f"{u(v['worst_drop'])} | {u(v['worst_day'])} | {v['days_over_1000_loss']} | {v['sharpe']:.2f} | "
                 f"{'-' if rb is None else format(rb, '.0%')} | {v['dsr_fresh']:.2f} | {'yes' if v['passed'] else 'no'} |")
    o = r["option2_alone"]
    L += ["", "Failed checks: " + "; ".join(f"{names[k]}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                           for k, v in r["configs"].items()), "",
          "## With option 2 as it runs now (no stops applied)", "",
          f"Option 2 alone: {u(o['per_day'])} a day, {u(o['per_month'])} a month, worst drop {u(o['worst_drop'])}, "
          f"worst day {u(o['worst_day'])}, {o['years_up']} years up.", ""]
    for k, v in r["configs"].items():
        w = v["with_option2"]
        L.append(f"- {names[k]} + option 2: {u(w['per_day'])} a day, {u(w['per_month'])} a month, worst drop {u(w['worst_drop'])}, "
                 f"worst day {u(w['worst_day'])}, days losing over $1,000: {w['days_over_1000_loss']}, {w['years_up']} years up.")
    L += ["", "## Ceiling: $100,000 held long in each window every day, $ a day after costs (sizing only, not a trial)", "",
          "| Fund | " + " | ".join(WINDOWS) + " |", "|---|" + "---|" * len(WINDOWS)]
    for sym, row in r["capacity_per_day_100k"].items():
        L.append(f"| {sym} | " + " | ".join(u(row[w]) for w in WINDOWS) + " |")
    L += ["", "## QQQ pair at larger risk (sizing only, not a trial, no stops applied)", "",
          "| | $ a month | $ a day | Worst drop | Worst day | Days losing over $1,000 | Money per trade vs $50 | Share trimmed |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in r["pair_sizes"].items():
        L.append(f"| {k} | {u(v['per_month'])} | {u(v['per_day'])} | {u(v['worst_drop'])} | {u(v['worst_day'])} | "
                 f"{v['days_over_1000_loss']} | {v['money_per_trade_vs_50']:.2f}x | {v['share_trimmed']:.0%} |")
    L += ["", "```", json.dumps({k: v for k, v in r.items() if k != "configs"}, indent=1, default=str)[:20000], "```"]
    return "\n".join(L) + "\n"

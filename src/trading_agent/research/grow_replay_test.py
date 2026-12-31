"""Replay check for growing sizes (Nil, Dec 28 2026: "Build it"). Reporting only, no new idea and no trial: the live
code (engine, risk gate, overnight caps) with grow_with_account = 1 is driven day by day with the sizing value the
Dec 28 sizing test used (the account at the prior close), and its result is set beside the test's G1.
Run with ``research cand --rules grow-replay``. Design years only.
"""

from __future__ import annotations

import copy

from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..lab import lab_params
from ..live import overnight as on
from . import crash_hold_test as ch
from . import early_extreme_test as et
from . import fresh_list2_test as f2
from . import grow_test as gt
from . import overnight_sizing_test as ons
from . import sizes_stops_test as ss
from . import trend_test as tt
from . import trial_count as tc
from .vault import assert_design

FILE_PREFIX = "grow-replay"
TRIALS_FILE = tc.NEW_FILE   # a replay of code, not a new idea: trial_lines adds nothing


def live_params(base: dict, grow: int) -> dict:
    """Option 2 as signed (v12): the pair at risk share 2.0 on a $100 budget, $100,000 cap; hold on for 3 funds."""
    p = lab_params(base, tt.GROUP, "qqq_pair", exits=et.EXITS, overrides={"risk_share": 2.0, "grow_with_account": grow})
    p["account"] = {**p["account"], **et.ACCOUNT, "risk_per_trade_usd": 100, "max_notional_per_trade": 100_000}
    q = p.setdefault("symbols", {}).setdefault("QQQ", {}).setdefault("strategies", {}).setdefault("qqq_pair", {})
    q["params"] = {**q.get("params", {}), "risk_share": 2.0, "grow_with_account": grow}
    for s in ("SPY", "QQQ", "IWM"):
        h = p["symbols"].setdefault(s, {}).setdefault("strategies", {}).setdefault(on.STRATEGY, {})
        h["params"] = {**h.get("params", {}), "grow_with_account": grow}
    return p


def signed_like(base: dict, grow: int) -> dict:
    """The live settings as they would be once signed: v12 with grow_with_account set on the pair and the 3 holds.
    (lab_params keeps only the pair, so the hold's caps are read from these.)"""
    from .. import params as pm
    q = copy.deepcopy(base)
    v = 1 if grow else 0   # set either way: since v16 the live file has growth on
    q = pm.set_by_human(q, "symbols.QQQ.strategies.qqq_pair.params.grow_with_account", v)
    for s in ("SPY", "QQQ", "IWM"):
        q = pm.set_by_human(q, f"symbols.{s}.strategies.overnight_hold.params.grow_with_account", v)
    return q


def live_pair(qbars, p: dict, sizing: dict[str, float]) -> list[dict]:
    """The pair through the live engine, its sizing value set each morning as the runner does. Live, the 1% day
    stop is worked from the whole account; here the engine only sees the pair's own results, so each year starts at
    that year's first sizing value and the stop is worked from the engine's own account from there (Dec 29). Setting
    the day's start to the sizing value instead read the hold's missing gains as a loss and stopped most days."""
    def start(engine, day):
        engine.set_sizing_equity(sizing.get(day, gt.START))
    out = []
    for _, yb in sorted(tt._by_year(qbars).items()):
        first = min(session_day(b.ts) for b in yb)
        eq0 = sizing.get(first, gt.START) if sizing else gt.START
        for t in run_backtest(yb, p, start_equity=eq0, symbols=["QQQ"], on_day_start=start).trades:
            day = session_day(tt._ts(t.entry_ts))
            out.append({"day": day, "ts": str(t.entry_ts), "net": float(t.net_pnl), "qty": t.qty,
                        "risk": float(t.initial_risk_usd), "notional": abs(t.qty * t.entry_price),
                        "sizing": sizing.get(day, gt.START)})
    return sorted(out, key=lambda t: (t["day"], t["ts"]))


def pair_alone(qbars, base: dict, ptr: list[dict]) -> dict:
    """The clean code check: the pair alone through the live engine, its sizing value each morning being its own
    account at the prior close (as the runner reads it), set beside the test's way of sizing the same pair (its $50
    trades times 0.2% of the account over $50, notional capped at the account) on that test path's own account."""
    p = live_params(copy.deepcopy(base), 1)
    def start(engine, day):
        engine.set_sizing_equity(engine.guard.state.day_start_equity or gt.START)
    live = run_backtest(qbars, p, start_equity=gt.START, symbols=["QQQ"], on_day_start=start).trades
    live_net = sum(float(t.net_pnl) for t in live)
    eq = gt.START
    by_day: dict = {}
    for t in ptr:
        by_day.setdefault(t["day"], []).append(t)
    n_test = 0
    for d in sorted(by_day):
        start_eq, loss = eq, 0.0
        for t in by_day[d]:
            k = 0.002 * start_eq / 50.0
            m = k if t["notional"] * k <= start_eq else start_eq / t["notional"]
            eq += t["net"] * m
            loss += t["net"] * m
            n_test += 1
            if loss <= -gt.DAY_STOP * start_eq:
                break
    return {"live_end": round(gt.START + live_net, 2), "live_trades": len(live),
            "test_end": round(eq, 2), "test_trades": n_test,
            "diff_pct": round(((gt.START + live_net) / eq - 1) * 100, 2)}


def combined(days, on_unit, pair, p: dict) -> dict:
    """grow_test.simulate's path, with the pair's live trades as sized and the hold at the live overnight caps."""
    on_by_entry: dict = {}
    for t in on_unit:
        on_by_entry.setdefault(t["day"], []).append(t)
    pair_by_day: dict = {}
    for t in pair:
        pair_by_day.setdefault(t["day"], []).append(t)
    eq = peak = gt.START
    worst = 0.0
    held, daily, eqs = [], [], []
    for d in days:
        start = eq
        out = [t for t in held if t["exit_day"] == d]
        held = [t for t in held if t["exit_day"] != d]
        n = sum(t["net"] * t["m"] for t in out)
        loss, pp, stopped = 0.0, 0.0, False
        for t in pair_by_day.get(d, []):
            if stopped:
                break
            pp += t["net"]
            loss += t["net"]
            if loss <= -gt.DAY_STOP * start:
                stopped = True
        eq += n + pp
        peak = max(peak, eq)
        worst = min(worst, eq / peak - 1)
        daily.append(n + pp)
        eqs.append(eq)
        if not stopped:
            c = on.sizing_caps(p, list(on.TESTED_SYMBOLS), start)
            held += [{**t, "m": c["per_fund"][t["sym"]] / gt.UNIT} for t in on_by_entry.get(d, [])]
    return {"daily": daily, "equity": eqs, "worst_pct": round(worst * 100, 2)}


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in ch.SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = f2._ser(bars, ch.SYMS)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    on_unit = ons.on_trades(ser, gt.UNIT)
    ptr = ss.pair_trades([b for b in bars if b.symbol == "QQQ"], f2.half_share(base))
    test = gt.simulate(days, on_unit, ptr, "G1")
    test_fixed = gt.simulate(days, on_unit, ptr, "F")
    sizing = {d: (test["equity"][i - 1] if i else gt.START) for i, d in enumerate(days)}
    qbars = [b for b in bars if b.symbol == "QQQ"]
    out = {"test_G1_end": round(test["equity"][-1], 2), "test_F_end": round(test_fixed["equity"][-1], 2)}
    for grow in (0, 1):
        p = live_params(copy.deepcopy(base), grow)
        pair = live_pair(qbars, p, sizing if grow else {})
        sim = combined(days, on_unit, pair, signed_like(base, grow))
        by_year = {}
        for d, x in zip(days, sim["daily"]):
            by_year[d[:4]] = round(by_year.get(d[:4], 0.0) + x, 2)
        over = [t for t in pair if t["risk"] > 0.0021 * t["sizing"] + 0.01]
        out["live_grow" if grow else "live_fixed"] = {
            "end_balance": round(sim["equity"][-1], 2), "worst_drop_pct": sim["worst_pct"], "by_year": by_year,
            "pair_trades": len(pair), "pair_net": round(sum(t["net"] for t in pair), 2),
            "pair_risk_max_share_of_sizing": round(max((t["risk"] / t["sizing"] for t in pair), default=0.0), 5),
            "pair_notional_max_share_of_sizing": round(max((t["notional"] / t["sizing"] for t in pair), default=0.0), 4),
            "pair_trades_over_the_lock": len(over)}
    out["pair_alone"] = pair_alone(qbars, base, ptr)
    g, f = out["live_grow"]["end_balance"], out["live_fixed"]["end_balance"]
    out["live_vs_test_grow_pct"] = round((g / out["test_G1_end"] - 1) * 100, 2)
    out["live_vs_test_fixed_pct"] = round((f / out["test_F_end"] - 1) * 100, 2)
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # nothing counted


def report(r: dict, stamp: str) -> str:
    lg, lf = r["live_grow"], r["live_fixed"]
    lines = [f"# Growing sizes: replay of the live code against the sizing test ({stamp})", "",
             "Reporting only, design years 2016-2024; no trial counted. Sizing value each morning = the account at the "
             "prior close in the sizing test's G1.", "",
             "| | sizing test | live code | difference |", "|---|---|---|---|",
             f"| grows (G1) | ${r['test_G1_end']:,.0f} | ${lg['end_balance']:,.0f} | {r['live_vs_test_grow_pct']}% |",
             f"| fixed (option 2) | ${r['test_F_end']:,.0f} | ${lf['end_balance']:,.0f} | {r['live_vs_test_fixed_pct']}% |",
             "", "The clean check, the QQQ pair alone sized from its own account each morning: live code "
             f"${r['pair_alone']['live_end']:,.0f} ({r['pair_alone']['live_trades']} trades) vs the test's sizing "
             f"${r['pair_alone']['test_end']:,.0f} ({r['pair_alone']['test_trades']} trades), "
             f"{r['pair_alone']['diff_pct']}%.", "",
             "In the combined rows each year starts at that year's sizing value; within a year the engine's 1% day "
             "stop is worked from the pair's own results only, so it is close to live but not the same.",
             "", f"Live, growing: worst drop {lg['worst_drop_pct']}%, pair {lg['pair_trades']} trades, "
             f"net ${lg['pair_net']:,.0f}; largest pair risk {lg['pair_risk_max_share_of_sizing'] * 100:.3f}% of the "
             f"sizing value (lock 0.21%), largest notional {lg['pair_notional_max_share_of_sizing'] * 100:.1f}% "
             f"(lock 100%); trades over the lock: {lg['pair_trades_over_the_lock']}.",
             f"Live, fixed: pair {lf['pair_trades']} trades, net ${lf['pair_net']:,.0f}.", "",
             "By year, live growing: " + ", ".join(f"{y} ${v:,.0f}" for y, v in lg["by_year"].items())]
    return "\n".join(lines) + "\n"

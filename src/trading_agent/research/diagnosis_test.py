"""Diagnosis: where the funds' money is made, and where our closest rules lose it (design years only).

Not a new rule and not a trial (nothing is judged, no trial is logged). Nil, Dec 23: "Then we need to find out
what is" (the missing piece). Four parts:
1. Each fund's move split into overnight and regular hours, time of day, up-trend vs down-trend days, calm vs
   volatile days.
2. Our closest rules (noise-band, Brooks hourly, the QQQ pair, the swing breakout) split into the edge before costs,
   spread, stop slippage, fees and borrow, what the stop did, the fund's own move over the same windows, and how
   much of the account was in the market.
3. The gap to SPY buy-and-hold at equal exposure and at equal worst drop.
4. What size of edge the pass checks can detect with the trials counted so far.
Run with ``research cand --rules diagnosis``.
"""

from __future__ import annotations

import contextlib
import math
import random
import statistics

from ..clock import session_day
from ..review.ladder import DSR_MIN, deflated_sharpe
from ..universe import SymbolCosts
from . import exits_round_test as xr
from . import qqq_pair_test as qp
from . import swing_trend_test as sw
from . import trend_test as tt
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "diagnosis"
SYMS = sw.SYMS
EQUITY = 100_000.0
BUCKETS = [("09:30-10:00", 5), ("10:00-12:00", 29), ("12:00-14:00", 53), ("14:00-15:30", 71), ("15:30-16:00", 77)]
NO_STOP = (None, None, False, None)


# ---------- 1. where the funds move ------------------------------------------------------------------
def fund_moves(ser) -> dict:
    out = {}
    for sym, rows in ser.items():
        acc = {"overnight": 0.0, "day": 0.0, **{b: 0.0 for b, _ in BUCKETS},
               "up_trend": 0.0, "down_trend": 0.0, "no_trend": 0.0, "calm": 0.0, "volatile": 0.0,
               "n_up": 0, "n_down": 0, "n_none": 0, "n_calm": 0, "n_vol": 0}
        atrp: list[float] = []
        for i in range(1, len(rows)):
            r, pr = rows[i], rows[i - 1]
            d = r["d"]
            on = math.log(r["o"] / pr["c"])
            dy = math.log(r["c"] / r["o"])
            acc["overnight"] += on
            acc["day"] += dy
            base = r["o"]
            for name, end in BUCKETS:
                e = d.close_upto(end)
                if e and base:
                    acc[name] += math.log(e / base)
                    base = e
            tot = on + dy
            if pr.get("ok"):
                t = sw.trend(pr)
                k = {1: "up_trend", -1: "down_trend", 0: "no_trend"}[t]
                acc[k] += tot
                acc[{1: "n_up", -1: "n_down", 0: "n_none"}[t]] += 1
            if r.get("atr") and pr.get("p"):
                x = r["atr"] / pr["c"]
                if len(atrp) >= 60:
                    med = statistics.median(atrp[-250:])
                    acc["volatile" if x > med else "calm"] += tot
                    acc["n_vol" if x > med else "n_calm"] += 1
                atrp.append(x)
        out[sym] = {k: (round((math.exp(v) - 1) * 100, 1) if isinstance(v, float) else v) for k, v in acc.items()}
    return out


# ---------- 2. our closest rules, taken apart ----------------------------------------------------------
@contextlib.contextmanager
def costs(spread=True, slip=True, fees=True):
    """Switch cost pieces off inside the research simulators (nothing else is touched)."""
    saved = (xr.costs_for, xr.sell_fees, sw.costs_for, sw.sell_fees, dict(sw.BORROW), sw.BORROW_DEFAULT)
    real = xr.costs_for

    def cf(sym):
        c = real(sym)
        return SymbolCosts(half_spread=c.half_spread if spread else 0.0,
                           stop_slippage_bps=c.stop_slippage_bps if slip else 0.0)
    fee = saved[1] if fees else (lambda price, qty: 0.0)
    xr.costs_for = sw.costs_for = cf
    xr.sell_fees = sw.sell_fees = fee
    if not fees:
        sw.BORROW.clear()
        sw.BORROW_DEFAULT = 0.0
    try:
        yield
    finally:
        xr.costs_for, xr.sell_fees, sw.costs_for, sw.sell_fees = saved[:4]
        sw.BORROW.clear()
        sw.BORROW.update(saved[4])
        sw.BORROW_DEFAULT = saved[5]


def _intraday(entries, idx, exit_pair) -> list[dict]:
    out = []
    for e in entries:
        d = idx.get((e["sym"], e["day"]))
        if d is None:
            continue
        r = xr.simulate(d, e["slot"], e["side"], e["R"], exit_pair)
        if r:
            px = d.o[e["slot"]]
            out.append({"day": e["day"], "net": r["net"], "why": r["why"],
                        "notional_min": r["qty"] * px * 5 * r["bars"]})
    return out


def _drift(entries, idx) -> float:
    """The fund's own move over the same windows: long, no stop, held to 15:55, same size, no costs."""
    tot = 0.0
    for e in entries:
        d = idx.get((e["sym"], e["day"]))
        r = xr.simulate(d, e["slot"], 1, e["R"], NO_STOP) if d is not None else None
        tot += r["net"] if r else 0.0
    return round(tot, 2)


def _levels(fn) -> dict:
    """Run ``fn`` (returns a list of trades) with costs added one piece at a time."""
    with costs(False, False, False):
        t0 = fn()
    with costs(True, False, False):
        t1 = fn()
    with costs(True, True, False):
        t2 = fn()
    t3 = fn()
    s = lambda ts: round(sum(t["net"] for t in ts), 2)  # noqa: E731
    return {"before_costs": s(t0), "spread": round(s(t1) - s(t0), 2), "stop_slippage": round(s(t2) - s(t1), 2),
            "fees_and_borrow": round(s(t3) - s(t2), 2), "net": s(t3), "trades": t3}


def rules_apart(bars, base, ser, days_by_sym, idx, all_days) -> dict:
    from . import early_extreme_test as et
    nb = xr.engine_entries(bars, base, "noise_band_breakout", ["SPY", "QQQ"], et.EXITS, et.ACCOUNT)
    bh = xr.b9a_entries(days_by_sym, "QQQ")
    nbq = [dict(e, part="NB") for e in nb if e["sym"] == "QQQ"]
    bhp = [dict(e, part="BH") for e in bh]
    minutes = len(all_days) * 390
    out = {}

    def pack(name, fn, nostop_fn, entries, exposure_fn):
        lv = _levels(fn)
        with costs(False, False, False):
            nostop = round(sum(t["net"] for t in nostop_fn()), 2) if nostop_fn else None
        trades = lv.pop("trades")
        daily = dict.fromkeys(all_days, 0.0)
        for t in trades:
            k = t.get("exit_day") or t["day"]
            if k in daily:
                daily[k] += t["net"]
        dl = list(daily.values())
        sd = statistics.pstdev(dl)
        with costs(False, False, False):
            drift = _drift(entries, idx) if entries is not None else None
        out[name] = {**lv, "n": len(trades), "stop_effect": (round(lv["before_costs"] - nostop, 2) if nostop is not None else None),
                     "fund_move_same_windows": drift, "exposure": round(exposure_fn(trades), 4),
                     "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0,
                     "worst_drop": sw.drop(dl)}

    intra_expo = lambda ts: sum(t.get("notional_min", 0.0) for t in ts) / (EQUITY * minutes)  # noqa: E731
    pack("Noise-band (SPY, QQQ)", lambda: _intraday(nb, idx, xr.PAIRS["E3"]), lambda: _intraday(nb, idx, NO_STOP), nb, intra_expo)
    pack("Brooks hourly (QQQ)", lambda: _intraday(bh, idx, xr.B9A_OWN), None, bh, intra_expo)

    def pair_run(nostop=False):
        saved = qp.NB_EXIT
        if nostop:
            qp.NB_EXIT = NO_STOP
        try:
            trades, _ = qp.combine(nbq, bhp, idx)
        finally:
            qp.NB_EXIT = saved
        for t in trades:
            px = idx[("QQQ", t["exit_day"])].o[t["slot"]]
            t["notional_min"] = min(xr.RISK_USD / (t["R_pct"] * px), xr.NOTIONAL_CAP / px) * px * 5 * max(1, t["end"] - t["slot"])
        return trades
    pack("QQQ pair", pair_run, lambda: pair_run(True), None, intra_expo)

    def swing(stop_mult=None):
        saved = {k: dict(v) for k, v in sw.STRATS.items()}
        if stop_mult:
            for v in sw.STRATS.values():
                v["stop"] = stop_mult
        try:
            return sw.run_strategy(ser, "B", "plan")
        finally:
            sw.STRATS.clear()
            sw.STRATS.update(saved)
    days_n = len(all_days)
    pack("Swing breakout (8 funds)", swing, None, None,
         lambda ts: sum(t["qty"] * t["entry"] * max(1, t["hold_days"]) for t in ts) / (EQUITY * days_n))
    out["Swing breakout (8 funds)"]["fund_move_same_windows"] = None
    return out


# ---------- 3 and 4 -----------------------------------------------------------------------------------
def spy_hold(ser, all_days) -> dict:
    rows = {r["day"]: r for r in ser["SPY"]}
    dl, prev, qty = [], None, 0
    for d in all_days:
        r = rows.get(d)
        if r is None:
            dl.append(0.0)
            continue
        if prev is None:
            qty = int(EQUITY // r["o"])
            dl.append((r["c"] - r["o"]) * qty)
        else:
            dl.append((r["c"] - prev) * qty)
        prev = r["c"]
    sd = statistics.pstdev(dl)
    return {"net": round(sum(dl), 2), "worst_drop": sw.drop(dl),
            "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0}


def min_sharpe(T: int, n_trials: int) -> float:
    """Smallest yearly Sharpe whose daily series passes deflated Sharpe 0.95 (normal days, T of them)."""
    if T < 30:
        return float("nan")
    rng = random.Random(7)
    z = [rng.gauss(0, 1) for _ in range(T)]
    m, s = statistics.mean(z), statistics.pstdev(z)
    z = [(x - m) / s for x in z]
    lo, hi = 0.0, 6.0
    for _ in range(40):
        mid = (lo + hi) / 2
        r = [x + mid / 252 ** 0.5 for x in z]
        if deflated_sharpe(r, n_trials) >= DSR_MIN:
            hi = mid
        else:
            lo = mid
    return round(hi, 2)


def run(bars, base: dict, files=None) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    all_days = sorted({session_day(b.ts) for b in bars})
    assert_design(all_days)
    days_by_sym = build_days(bars)
    idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    ser = sw.series(days_by_sym)
    for rows in ser.values():
        sw._indicators(rows)
    n_trials = tt._n_trials(files)
    rules = rules_apart(bars, base, ser, days_by_sym, idx, all_days)
    spy = spy_hold(ser, all_days)
    for v in rules.values():
        v["spy_at_same_exposure"] = round(spy["net"] * v["exposure"], 2)
        v["at_spy_worst_drop"] = round(v["net"] * spy["worst_drop"] / v["worst_drop"], 2) if v["worst_drop"] else None
    T9, T6 = len(all_days), len([d for d in all_days if d >= "2019"])
    detect = {"days_9y": T9, "days_6y": T6,
              "min_sharpe": {str(n): {"9y": min_sharpe(T9, n), "6y": min_sharpe(T6, n)} for n in (1, 10, 100, 1000, n_trials)}}
    return {"years": sorted({d[:4] for d in all_days}), "n_trials": n_trials, "funds": fund_moves(ser), "rules": rules,
            "spy": spy, "detect": detect}


def trial_lines(r: dict, stamp: str) -> str:
    return ""   # a diagnosis, not a trial


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    L = [f"# Diagnosis: where the money is made and where ours is lost ({stamp})", "",
         "Design years 2016-2024 only (2025-2026 locked). Not a test of a new rule and not a trial. Everything here is "
         "a pattern in years we have already looked at.", "",
         "## 1. Where each fund moved (total growth from each part, 2016-2024)", "",
         "| Fund | Overnight | Regular hours | " + " | ".join(b for b, _ in BUCKETS) + " | Up-trend days | Down-trend days | No-trend days | Calm days | Volatile days |",
         "|---|---|---|" + "---|" * len(BUCKETS) + "---|---|---|---|---|"]
    for sym, v in r["funds"].items():
        L.append(f"| {sym} | {v['overnight']}% | {v['day']}% | " + " | ".join(f"{v[b]}%" for b, _ in BUCKETS)
                 + f" | {v['up_trend']}% ({v['n_up']}) | {v['down_trend']}% ({v['n_down']}) | {v['no_trend']}% ({v['n_none']}) | "
                 f"{v['calm']}% ({v['n_calm']}) | {v['volatile']}% ({v['n_vol']}) |")
    L += ["", "Days in brackets. Trend is the 100-day rule of the swing test, read at the prior day's 15:55; calm vs volatile is the "
          "prior 14-day range against its own 250-day median.", "",
          "## 2. Our closest rules, taken apart (2016-2024, $50 risk a trade)", "",
          "| Rule | Trades | Before costs | Spread | Stop slippage | Fees and borrow | Net | What the stop did (before costs) | The fund's own move, same windows, long | Share of the account in the market | Sharpe (a year) | Worst drop |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, v in r["rules"].items():
        se = "-" if v["stop_effect"] is None else u(v["stop_effect"])
        fm = "-" if v["fund_move_same_windows"] is None else u(v["fund_move_same_windows"])
        L.append(f"| {name} | {v['n']} | {u(v['before_costs'])} | {u(v['spread'])} | {u(v['stop_slippage'])} | {u(v['fees_and_borrow'])} | "
                 f"{u(v['net'])} | {se} | {fm} | {v['exposure']:.2%} | {v['sharpe']:.2f} | {u(v['worst_drop'])} |")
    sp = r["spy"]
    L += ["", "## 3. Against SPY bought and held, on equal terms", "",
          f"SPY bought and held with $100,000: {u(sp['net'])}, worst drop {u(sp['worst_drop'])}, Sharpe {sp['sharpe']:.2f} a year.", "",
          "| Rule | Net | SPY at the same share of money in the market | The rule scaled to SPY's worst drop |", "|---|---|---|---|"]
    for name, v in r["rules"].items():
        L.append(f"| {name} | {u(v['net'])} | {u(v['spy_at_same_exposure'])} | {'-' if v['at_spy_worst_drop'] is None else u(v['at_spy_worst_drop'])} |")
    d = r["detect"]
    L += ["", "## 4. What edge the deflated Sharpe check can see", "",
          f"Smallest yearly Sharpe that passes deflated Sharpe 0.95, for {d['days_9y']} days (9 years) and {d['days_6y']} days (6 years):", "",
          "| Trials counted | 9 years | 6 years |", "|---|---|---|"]
    for n, v in d["min_sharpe"].items():
        L.append(f"| {n} | {v['9y']:.2f} | {v['6y']:.2f} |")
    L += ["", f"Trials counted now: {r['n_trials']}. For scale: SPY bought and held had a yearly Sharpe of {sp['sharpe']:.2f} "
          "over these years, and a good, real trading edge is often 0.5 to 1.0."]
    return "\n".join(L) + "\n"

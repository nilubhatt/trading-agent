"""Fresh list 1: intraday momentum, overnight in an up-trend, turn of the month, and the three together.

Written down before this test: knowledge-base/strategies/fresh_list_1/README.md. Nothing here changes it. Counted
under the fresh test count (research/trial_count.py); the old count is quoted beside every result.
Run with ``research cand --rules fresh_list1``.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import swing_trend_test as sw
from . import trend_test as tt
from . import trial_count as tc
from .chop_test import vol_shock_walk
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "fresh-list1"
TRIALS_FILE = tc.NEW_FILE
TITLE = "Fresh list 1: intraday momentum, overnight in an up-trend, turn of the month"
IDEAS = {"IM": {"syms": ["SPY", "IWM"], "notional": 25_000.0},
         "ON": {"syms": ["SPY", "QQQ", "IWM"], "notional": 15_000.0},
         "TOM": {"syms": ["SPY", "QQQ", "IWM"], "notional": 15_000.0}}
SYMS = ["SPY", "QQQ", "IWM"]
EQUITY = 100_000.0
BORROW = 0.003
MIN_TRADES = 300
S1530, S1555 = 72, 77


def _ser(bars) -> dict:
    ser = sw.series(build_days([b for b in bars if b.symbol in SYMS]))
    for rows in ser.values():
        sw._indicators(rows)
    return ser


def trade(idea, sym, rows, i, side, j, notional) -> dict | None:
    """Entry at i (IM: the 15:30 open; else the 15:55 open); exit at j (IM: 15:55 open of i; ON: first open of j;
    TOM: 15:55 open of j). Daily P&L marked close to close."""
    c = costs_for(sym)
    r = rows[i]
    entry = r["d"].o[S1530] if idea == "IM" else r["p"]
    if entry is None:
        return None
    if idea == "IM":
        exit_ = r["d"].o[S1555]
    elif idea == "ON":
        exit_ = rows[j]["o"]
    else:
        exit_ = rows[j]["p"]
    if exit_ is None:
        return None
    pin, pout = entry + side * c.half_spread, exit_ - side * c.half_spread
    qty = int(notional // pin)
    if qty <= 0:
        return None
    fees = sell_fees(pout if side > 0 else pin, qty)
    days = (date.fromisoformat(rows[j]["day"]) - date.fromisoformat(r["day"])).days
    borrow = pin * qty * BORROW * days / 365 if side < 0 else 0.0
    daily = {}
    if j == i:
        daily[r["day"]] = (pout - pin) * side * qty
    else:
        prev = pin
        for k in range(i, j):
            daily[rows[k]["day"]] = (rows[k]["c"] - prev) * side * qty
            prev = rows[k]["c"]
        daily[rows[j]["day"]] = (pout - prev) * side * qty
    daily[rows[j]["day"]] -= fees + borrow
    net = (pout - pin) * side * qty - fees - borrow
    return {"idea": idea, "sym": sym, "i": i, "j": j, "day": r["day"], "exit_day": rows[j]["day"], "year": r["day"][:4],
            "side": side, "net": round(net, 2), "daily": daily}


def signals(idea, sym, rows) -> list[tuple[int, int, int]]:
    out = []
    for i in range(1, len(rows) - 3):
        r = rows[i]
        if idea == "IM":
            p10 = r["d"].close_upto(5)
            if not p10 or r["d"].o[S1530] is None or r["d"].o[S1555] is None:
                continue
            ret = p10 / rows[i - 1]["c"] - 1
            if ret != 0:
                out.append((i, 1 if ret > 0 else -1, i))
        elif idea == "ON":
            if r.get("ok") and sw.trend(r) == 1:
                out.append((i, 1, i + 1))
        elif idea == "TOM":
            if r["day"][:7] != rows[i + 1]["day"][:7]:
                out.append((i, 1, i + 3))
    return out


def run_idea(idea, ser) -> list[dict]:
    cfg = IDEAS[idea]
    out = []
    for sym in cfg["syms"]:
        rows = ser.get(sym, [])
        for i, side, j in signals(idea, sym, rows):
            t = trade(idea, sym, rows, i, side, j, cfg["notional"])
            if t:
                out.append(t)
    return out


def _random_total(trades, ser, rng) -> float:
    tot = 0.0
    pools: dict = {}
    for t in trades:
        rows = ser[t["sym"]]
        key = (t["idea"], t["sym"], t["year"])
        if key not in pools:
            hold = t["j"] - t["i"]
            pools[key] = [i for i, r in enumerate(rows) if r["day"][:4] == t["year"] and 1 <= i < len(rows) - 3
                          and (t["idea"] != "ON" or r.get("ok"))]
        if not pools[key]:
            continue
        i = rng.choice(pools[key])
        side = rng.choice((1, -1)) if t["idea"] == "IM" else 1
        x = trade(t["idea"], t["sym"], rows, i, side, i + (t["j"] - t["i"]), IDEAS[t["idea"]]["notional"])
        tot += x["net"] if x else 0.0
    return tot


def random_draws(trades, ser, runs: int = tt.RANDOM_RUNS, seed: int = 61) -> dict:
    cand = round(sum(t["net"] for t in trades), 2)
    if not trades:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = [_random_total(trades, ser, rng) for _ in range(runs)]
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand) / runs, 3), "candidate_net": cand,
            "random_median": round(statistics.median(nets), 2)}


def daily_list(trades, days) -> list[float]:
    d = dict.fromkeys(days, 0.0)
    for t in trades:
        for k, v in t["daily"].items():
            if k in d:
                d[k] += v
    return [d[k] for k in days]


def summary(trades, days, years) -> dict:
    dl = daily_list(trades, days)
    by_year = {y: round(sum(v for k, v in zip(days, dl) if k[:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    active = [v for v in dl if v != 0]
    sd = statistics.pstdev(dl) if dl else 0.0
    net = round(sum(dl), 2)
    sides = {}
    for s, nm in ((1, "long"), (-1, "short")):
        ts = [t for t in trades if t["side"] == s]
        sides[nm] = {"trades": len(ts), "net": round(sum(t["net"] for t in ts), 2)}
    return {"trades": len(trades), "net": net, "per_year": round(net / max(1, len(years)), 2), "by_year": by_year,
            "up": up, "years_up": f"{up}/{len(years)}",
            "green_days": round(sum(1 for v in active if v > 0) / len(active), 3) if active else 0.0,
            "worst_drop": sw.drop(dl), "sharpe": round(statistics.mean(dl) / sd * 252 ** 0.5, 2) if sd else 0.0,
            "win_rate": round(sum(1 for t in trades if t["net"] > 0) / len(trades), 3) if trades else None, **sides}


def _corr(a, b) -> float | None:
    if len(a) < 3 or statistics.pstdev(a) == 0 or statistics.pstdev(b) == 0:
        return None
    ma, mb = statistics.mean(a), statistics.mean(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / len(a)
    return round(cov / (statistics.pstdev(a) * statistics.pstdev(b)), 3)


def _all(bars):
    ser = _ser(bars)
    res = {k: run_idea(k, ser) for k in IDEAS}
    res["ALL"] = [t for k in IDEAS for t in res[k]]
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    return ser, res, days


def run(bars, base: dict, files=None, rw_days: int = 900, with_pair: bool = True) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser, res, days = _all(bars)
    years = sorted({d[:4] for d in days})
    n_new = tc.n_new(files) + len(res)
    n_old = tc.n_old(files) + len(res)
    daily = {k: daily_list(v, days) for k, v in res.items()}
    p_val = pbo(list(daily.values()))
    rw = vol_shock_walk(SYMS, date(2001, 1, 2), rw_days)
    rw_ser, rw_res, _ = _all(rw)
    rw_rnd = random_draws(rw_res["ALL"], rw_ser)
    gate_ok = not (rw_rnd["beat"] is not None and rw_rnd["beat"] >= RANDOM_MIN_BEAT)
    pair_daily = None
    if with_pair:
        from . import qqq_pair_test as qp
        _, pair, _, _, _ = qp._all([b for b in bars if b.symbol == "QQQ"], base)
        pd = dict.fromkeys(days, 0.0)
        for t in pair:
            if t["exit_day"] in pd:
                pd[t["exit_day"]] += t["net"]
        pair_daily = list(pd.values())
    out = {"years": years, "n_new": n_new, "n_old": n_old, "pbo": round(p_val, 3),
           "random_walk": {"trades": len(rw_res["ALL"]), "random": rw_rnd, "ok": gate_ok}, "configs": {}}
    for k, trades in res.items():
        s = summary(trades, days, years)
        rnd = random_draws(trades, ser)
        r = [x / EQUITY for x in daily[k]]
        dsr_new = deflated_sharpe(r, n_new) if trades else 0.0
        dsr_old = deflated_sharpe(r, n_old) if trades else 0.0
        checks = {"net": s["net"] > 0, "years": s["up"] / len(years) >= WF_MIN_WIN,
                  "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
                  "deflated_sharpe": dsr_new >= DSR_MIN, "pbo": p_val < PBO_MAX, "random_walk_gate": gate_ok,
                  "min_trades": s["trades"] >= MIN_TRADES}
        out["configs"][k] = {**s, "random": rnd, "dsr_fresh": round(dsr_new, 3), "dsr_old_count": round(dsr_old, 3),
                             "corr_with_pair": _corr(daily[k], pair_daily) if pair_daily else None,
                             "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"FL1|{k}", "run": stamp, "stage": "fresh-list-1", "n": v["trades"],
                               "net_usd": v["net"], "passed": v["passed"]}, sort_keys=True) + "\n"
                   for k, v in r["configs"].items())


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    names = {"IM": "Intraday momentum (SPY, IWM)", "ON": "Overnight in an up-trend (SPY, QQQ, IWM)",
             "TOM": "Turn of the month (SPY, QQQ, IWM)", "ALL": "All three together"}
    L = [f"# {TITLE} ({stamp})", "",
         "Design years 2016-2024 only (2025-2026 locked). Rules written first: knowledge-base/strategies/fresh_list_1/"
         "README.md. Sizes: IM $25,000 a fund, ON and TOM $15,000 a fund; spread, fees and short borrow. History only.", "",
         "## Verdict", "", ("PASSED: " + ", ".join(names[k] for k in r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Fresh count: {r['n_new']} trials (old count on record: {r['n_old']}). PBO across the four {r['pbo']:.2f}. "
         f"Random-walk gate: {'ok' if r['random_walk']['ok'] else 'FAIL'}.", "",
         "| | $ a year | Net | Trades | Years up | Green days | Worst drop | Sharpe (a year) | Beat random | Deflated Sharpe (fresh) | Under the old count | Correlation with the QQQ pair | Passed |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r["configs"].items():
        rb = v["random"]["beat"]
        cp = "-" if v["corr_with_pair"] is None else f"{v['corr_with_pair']:.2f}"
        L.append(f"| {names[k]} | {u(v['per_year'])} | {u(v['net'])} | {v['trades']} | {v['years_up']} | {v['green_days']:.0%} | "
                 f"{u(v['worst_drop'])} | {v['sharpe']:.2f} | {'-' if rb is None else format(rb, '.0%')} | {v['dsr_fresh']:.2f} | "
                 f"{v['dsr_old_count']:.2f} | {cp} | {'yes' if v['passed'] else 'no'} |")
    L += ["", "Failed checks: " + "; ".join(f"{names[k]}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                           for k, v in r["configs"].items()),
          "", f"Intraday momentum, long {u(r['configs']['IM']['long']['net'])} on {r['configs']['IM']['long']['trades']} trades, "
          f"short {u(r['configs']['IM']['short']['net'])} on {r['configs']['IM']['short']['trades']}.", "",
          "| Year | " + " | ".join(names[k] for k in r["configs"]) + " |", "|---|" + "---|" * len(r["configs"])]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(u(v["by_year"][y]) for v in r["configs"].values()) + " |")
    return "\n".join(L) + "\n"

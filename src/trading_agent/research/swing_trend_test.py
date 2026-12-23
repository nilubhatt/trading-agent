"""Swing holds with the bigger trend: 2-5 day holds, three modest strategies side by side (design years only).

Pre-registered before this test: knowledge-base/strategies/swing_trend/README.md. Nothing here changes it.
All eight ETFs, 5-minute bars (split and dividend adjusted), 2016-2024. A signal reads completed sessions plus
today's 15:55 price; entries fill at the 15:55 open. Stops are checked on every 5-minute bar; a session that opens
beyond the stop exits at that open (the overnight gap). Run with ``research cand --rules swing_trend``.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "swing-trend"
TITLE = "Swing holds with the bigger trend (2-5 days, three strategies)"
SYMS = ["SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "GLD", "UNG"]
EQUITY, RISK, NOTIONAL = 100_000.0, 50.0, 50_000.0
ENTRY_SLOT = 77                      # the 15:55 bar: signal on its open price, fill at that open
BORROW = {"GLD": 0.005, "UNG": 0.02}  # a year, on short notional; 0.3% for the rest
BORROW_DEFAULT = 0.003
STRATS = {"A": {"stop": 2.5, "hold": 5, "sma_exit": True},
          "B": {"stop": 2.0, "hold": 5, "sma_exit": False},
          "C": {"stop": 2.0, "hold": 3, "sma_exit": False}}
SIZES = ("plan", "gap")
MIN_TRADES = 300
WARM = 121


# ---------- daily series ---------------------------------------------------------------------------
def series(days_by_sym: dict) -> dict:
    """Symbol -> list of sessions with daily values (complete sessions with a 15:55 bar only)."""
    out = {}
    for sym, ds in days_by_sym.items():
        rows = []
        for d in ds:
            if not d.complete() or d.o[ENTRY_SLOT] is None:
                continue
            hs = [x for x in d.h if x is not None]
            ls = [x for x in d.l if x is not None]
            h_to = [x for x in d.h[:ENTRY_SLOT] if x is not None]
            l_to = [x for x in d.l[:ENTRY_SLOT] if x is not None]
            rows.append({"day": d.day, "o": d.first_open, "h": max(hs), "l": min(ls), "c": d.close_upto(77),
                         "p": d.o[ENTRY_SLOT], "rng_to": max(h_to) - min(l_to), "d": d})
        out[sym] = rows
    return out


def _indicators(rows: list[dict]) -> None:
    """Adds sma100, sma100_prev, atr, rsi2 (with today's 15:55 price), hi20, lo20, sma5, nr7, gap95."""
    ag = al = None
    gaps: list[float] = []
    for i, r in enumerate(rows):
        r["ok"] = False
        if i >= 1:
            ch = r["p"] - rows[i - 1]["c"]
            if ag is not None:
                r["rsi2"] = _rsi(ag, al, ch)
            gaps.append(abs(r["o"] / rows[i - 1]["c"] - 1))
        if i >= WARM:
            closes = [x["c"] for x in rows[i - 100:i]]
            r["sma100"] = (sum(closes[1:]) + r["p"]) / 100
            r["sma100_prev"] = sum(x["c"] for x in rows[i - 120:i - 20]) / 100
            trs = [max(rows[j]["h"], rows[j - 1]["c"]) - min(rows[j]["l"], rows[j - 1]["c"]) for j in range(i - 14, i)]
            r["atr"] = sum(trs) / 14
            r["hi20"] = max(x["c"] for x in rows[i - 20:i])
            r["lo20"] = min(x["c"] for x in rows[i - 20:i])
            r["nr7"] = r["rng_to"] < min(x["h"] - x["l"] for x in rows[i - 6:i])
            g = sorted(gaps[-251:-1])
            r["gap95"] = g[int(0.95 * (len(g) - 1))] if g else 0.0
            r["ok"] = "rsi2" in r
        # Wilder RSI(2) state over completed closes
        if i >= 1:
            chc = r["c"] - rows[i - 1]["c"]
            gn, ls = max(chc, 0.0), max(-chc, 0.0)
            if ag is None:
                ag, al = gn, ls
            else:
                ag, al = (ag + gn) / 2, (al + ls) / 2


def _rsi(ag, al, ch) -> float:
    a = (ag + max(ch, 0.0)) / 2
    b = (al + max(-ch, 0.0)) / 2
    return 100.0 if b == 0 else 100 - 100 / (1 + a / b)


def _sma5(rows, i) -> float:
    return (sum(x["c"] for x in rows[i - 4:i]) + rows[i]["p"]) / 5


def trend(r) -> int:
    if r["p"] > r["sma100"] and r["sma100"] > r["sma100_prev"]:
        return 1
    if r["p"] < r["sma100"] and r["sma100"] < r["sma100_prev"]:
        return -1
    return 0


def signal(strat: str, rows, i) -> int:
    r = rows[i]
    if not r.get("ok"):
        return 0
    t = trend(r)
    if t == 0:
        return 0
    if strat == "A":
        return 1 if (t > 0 and r["rsi2"] < 10) else (-1 if (t < 0 and r["rsi2"] > 90) else 0)
    if strat == "B":
        return 1 if (t > 0 and r["p"] > r["hi20"]) else (-1 if (t < 0 and r["p"] < r["lo20"]) else 0)
    return t if r["nr7"] else 0


# ---------- one trade ------------------------------------------------------------------------------
def simulate(sym: str, rows, i: int, side: int, strat: str, size: str = "plan") -> dict | None:
    cfg = STRATS[strat]
    r = rows[i]
    c = costs_for(sym)
    px = r["p"] + side * c.half_spread
    sd = cfg["stop"] * r["atr"]
    if sd <= 0:
        return None
    stop = px - side * sd
    room = sd + (r["gap95"] * px if size == "gap" else 0.0)
    qty = int(min(RISK / room, NOTIONAL / px))
    if qty <= 0:
        return None
    planned = qty * sd
    last = min(i + cfg["hold"], len(rows) - 1)
    exit_px = why = None
    j_exit = last
    # the entry bar itself (15:55-16:00)
    d = r["d"]
    if d.l[ENTRY_SLOT] is not None and _hit(side, d.h[ENTRY_SLOT], d.l[ENTRY_SLOT], stop):
        exit_px, why, j_exit = _stop_fill(side, stop, None, px, c), "stop", i
    j = i + 1
    while exit_px is None and j <= last:
        rj = rows[j]
        dj = rj["d"]
        upto = ENTRY_SLOT   # stops on the bars before 15:55; exits are taken at the 15:55 open
        sma_out = cfg["sma_exit"] and j >= i + 2 and ((rj["p"] - _sma5(rows, j)) * side > 0)
        # quick skip: no stop touch all day before 15:55
        if side > 0 and min(rj["o"], min(x for x in dj.l[:upto] if x is not None)) > stop or \
           side < 0 and max(rj["o"], max(x for x in dj.h[:upto] if x is not None)) < stop:
            if j == last or sma_out:
                exit_px, why, j_exit = rj["p"] - side * c.half_spread, ("time" if j == last and not sma_out else "back to average"), j
                break
            j += 1
            continue
        for s in range(upto):
            if dj.o[s] is None:
                continue
            if s == 0 and (dj.o[0] - stop) * side <= 0:
                exit_px, why, j_exit = _stop_fill(side, stop, dj.o[0], px, c), "gap", j
                break
            if _hit(side, dj.h[s], dj.l[s], stop):
                exit_px, why, j_exit = _stop_fill(side, stop, dj.o[s] if (dj.o[s] - stop) * side <= 0 else None, px, c), "stop", j
                break
        if exit_px is None and (j == last or sma_out):
            exit_px, why, j_exit = rj["p"] - side * c.half_spread, ("time" if not sma_out else "back to average"), j
        j += 1
    if exit_px is None:
        return None
    gross = (exit_px - px) * side * qty
    sell_px = exit_px if side > 0 else px
    fees = sell_fees(sell_px, qty)
    cal_days = (date.fromisoformat(rows[j_exit]["day"]) - date.fromisoformat(r["day"])).days
    borrow = px * qty * BORROW.get(sym, BORROW_DEFAULT) * cal_days / 365 if side < 0 else 0.0
    net = gross - fees - borrow
    # daily P&L: close-to-close marks from the fill, the exit price on the exit day, costs on the exit day
    daily, prev = {}, px
    for k in range(i, j_exit + 1):
        mark = exit_px if k == j_exit else rows[k]["c"]
        daily[rows[k]["day"]] = (mark - prev) * side * qty
        prev = mark
    daily[rows[j_exit]["day"]] -= fees + borrow
    plan_exit = rows[last]["p"]
    return {"sym": sym, "strat": strat, "size": size, "day": r["day"], "exit_day": rows[j_exit]["day"],
            "year": r["day"][:4], "side": side, "qty": qty, "entry": round(px, 4), "exit": round(exit_px, 4),
            "why": why, "net": round(net, 2), "planned_risk": round(planned, 2), "r": round(net / planned, 3) if planned else 0.0,
            "borrow": round(borrow, 2), "right": (plan_exit - px) * side > 0, "hold_days": j_exit - i,
            "same_days_long": round((exit_px - px) * qty if side < 0 else gross, 2), "daily": daily}


def _hit(side, h, lo, stop) -> bool:
    return (lo is not None and lo <= stop) if side > 0 else (h is not None and h >= stop)


def _stop_fill(side, stop, open_px, px, c) -> float:
    if open_px is not None:          # opened beyond the stop: out at that open
        return open_px - side * c.half_spread
    slip = stop * c.stop_slippage_bps / 10_000
    return stop - side * (slip + c.half_spread)


# ---------- running a strategy ---------------------------------------------------------------------
def run_strategy(ser: dict, strat: str, size: str) -> list[dict]:
    out = []
    for sym, rows in ser.items():
        busy = -1
        for i in range(len(rows)):
            if i <= busy:
                continue
            side = signal(strat, rows, i)
            if not side:
                continue
            t = simulate(sym, rows, i, side, strat, size)
            if t:
                out.append(t)
                busy = i + t["hold_days"]
    return out


def daily_series(trades, days) -> list[float]:
    d = dict.fromkeys(days, 0.0)
    for t in trades:
        for k, v in t["daily"].items():
            if k in d:
                d[k] += v
    return [d[k] for k in days]


def drop(daily) -> float:
    run = peak = worst = 0.0
    for v in daily:
        run += v
        peak = max(peak, run)
        worst = min(worst, run - peak)
    return round(worst, 2)


def summary(trades, days, years) -> dict:
    dl = daily_series(trades, days)
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    held = set()
    for t in trades:
        held |= set(t["daily"])
    held_vals = [v for k, v in zip(days, dl) if k in held]
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    stops = [t for t in trades if t["why"] in ("stop", "gap")]
    gaps = [t for t in trades if t["why"] == "gap"]
    net = round(sum(t["net"] for t in trades), 2)

    def side(sd):
        ts = [t for t in trades if t["side"] == sd]
        return {"trades": len(ts), "net": round(sum(t["net"] for t in ts), 2),
                "right": round(sum(1 for t in ts if t["right"]) / len(ts), 3) if ts else None,
                "win_rate": round(sum(1 for t in ts if t["net"] > 0) / len(ts), 3) if ts else None,
                "same_days_long": round(sum(t["same_days_long"] for t in ts), 2)}
    return {"trades": len(trades), "net": net, "per_year": round(net / max(1, len(years)), 2), "by_year": by_year,
            "up": up, "years_up": f"{up}/{len(years)}",
            "green_days": round(sum(1 for v in held_vals if v > 0) / len(held_vals), 3) if held_vals else 0.0,
            "worst_drop": drop(dl), "daily_sd": round(statistics.pstdev(dl), 2) if dl else 0.0,
            "right": round(sum(1 for t in trades if t["right"]) / len(trades), 3) if trades else None,
            "win_rate": round(len(wins) / len(trades), 3) if trades else None,
            "avg_win": round(statistics.mean(wins), 2) if wins else 0.0,
            "avg_loss": round(statistics.mean(losses), 2) if losses else 0.0,
            "stops": len(stops), "gap_fills": len(gaps),
            "worst_r": min((t["r"] for t in trades), default=0.0),
            "worst_loss": min((t["net"] for t in trades), default=0.0),
            "worst_gap_r": min((t["r"] for t in gaps), default=0.0),
            "borrow": round(sum(t["borrow"] for t in trades), 2),
            "same_days_long": round(sum(t["same_days_long"] for t in trades), 2),
            "long": side(1), "short": side(-1)}


def random_draws(trades, ser, runs: int = tt.RANDOM_RUNS, seed: int = 41) -> dict:
    cand = round(sum(t["net"] for t in trades), 2)
    if not trades:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    pool = {}
    for sym, rows in ser.items():
        for i, r in enumerate(rows):
            if r.get("ok") and i < len(rows) - 6:
                pool.setdefault((sym, r["day"][:4]), []).append(i)
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            idx = pool.get((t["sym"], t["year"]))
            if not idx:
                continue
            x = simulate(t["sym"], ser[t["sym"]], rng.choice(idx), t["side"], t["strat"], t["size"])
            tot += x["net"] if x else 0.0
        nets.append(tot)
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand) / runs, 3), "candidate_net": cand,
            "random_median": round(statistics.median(nets), 2)}


def _all(bars) -> tuple[dict, list[str], dict]:
    ser = series(build_days(bars))
    for rows in ser.values():
        _indicators(rows)
    days = sorted({r["day"] for rows in ser.values() for r in rows})
    res = {}
    for s in STRATS:
        for z in SIZES:
            res[(s, z)] = run_strategy(ser, s, z)
    for z in SIZES:
        res[("together", z)] = [t for s in STRATS for t in res[(s, z)]]
    return ser, days, res


def spy_hold(ser, days, years) -> dict:
    rows = ser.get("SPY") or []
    if not rows:
        return {}
    first = {}
    for r in rows:
        first.setdefault(r["day"][:4], r)
    out = {}
    for y in years:
        ys = [r for r in rows if r["day"][:4] == y]
        if ys:
            out[y] = round(EQUITY * (ys[-1]["c"] / ys[0]["o"] - 1), 2)
    ys = [r for r in rows if r["day"][:4] in years]
    return {"by_year": out, "net": round(EQUITY * (ys[-1]["c"] / ys[0]["o"] - 1), 2) if ys else 0.0}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    all_days = sorted({session_day(b.ts) for b in bars})
    assert_design(all_days)
    ser, days, res = _all(bars)
    years = sorted({r["day"][:4] for rows in ser.values() for r in rows if r.get("ok")})
    n_trials = tt._n_trials(files) + len(res)
    keys = list(res)
    daily = {k: daily_series(res[k], days) for k in keys}
    p_val = pbo([daily[k] for k in keys])
    out = {"years": years, "n_trials": n_trials, "pbo": round(p_val, 3), "configs": {}, "spy": spy_hold(ser, days, years)}
    # random-walk gate on the plan-size trades of all three together
    rw = vol_shock_walk(SYMS, date(2001, 1, 2), rw_days)
    rw_ser, _, rw_res = _all(rw)
    rw_rnd = random_draws(rw_res[("together", "plan")], rw_ser)
    gate_ok = not (rw_rnd["beat"] is not None and rw_rnd["beat"] >= RANDOM_MIN_BEAT)
    out["random_walk"] = {"trades": len(rw_res[("together", "plan")]),
                          "net": round(sum(t["net"] for t in rw_res[("together", "plan")]), 2), "random": rw_rnd, "ok": gate_ok}
    for k in keys:
        s = summary(res[k], days, years)
        judged = k[1] == "plan"
        rnd = random_draws(res[k], ser) if judged else {"runs": 0, "beat": None}
        dsr = deflated_sharpe([x / EQUITY for x in daily[k]], n_trials) if res[k] else 0.0
        checks = {"net": s["net"] > 0, "years": bool(years) and s["up"] / len(years) >= WF_MIN_WIN,
                  "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
                  "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX, "random_walk_gate": gate_ok,
                  "min_trades": s["trades"] >= MIN_TRADES} if judged else {}
        out["configs"][f"{k[0]}|{k[1]}"] = {**s, "random": rnd, "deflated_sharpe": round(dsr, 3), "checks": checks,
                                            "passed": bool(checks) and all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"SWT|{k}", "run": stamp, "stage": "swing", "n": v["trades"],
                               "net_usd": v["net"], "passed": v["passed"]}, sort_keys=True) + "\n"
                   for k, v in r["configs"].items())


def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def report(r: dict, stamp: str) -> str:
    u = _usd
    names = {"A": "A pullback", "B": "B breakout", "C": "C quiet day", "together": "All three together"}
    L = [f"# {TITLE} ({stamp})", "",
         "All eight ETFs, 5-minute bars (split and dividend adjusted), design years only (2025-2026 locked, not read). "
         "Rules written first: knowledge-base/strategies/swing_trend/README.md. Entries at the 15:55 open; stops on every "
         "5-minute bar; a session that opens beyond the stop exits at that open. Risk $50 (0.05% of $100,000) per trade, "
         "$50,000 notional cap, spread, fees, stop slippage and short borrow. History only: nothing live changes.", "",
         "## Verdict", ""]
    L.append(("PASSED: " + ", ".join(r["passed_any"])) if r["passed_any"] else "Nothing passed.")
    L += ["", f"Deflated Sharpe counts {r['n_trials']} trials; PBO across the 8 configurations {r['pbo']:.2f} (needs under 0.2). "
          f"Random-walk gate: {'ok' if r['random_walk']['ok'] else 'FAIL'} (beat random "
          f"{'-' if r['random_walk']['random']['beat'] is None else format(r['random_walk']['random']['beat'], '.0%')}).", "",
          "| Plan size | $ a year | Net | Trades | Years up | Green days | Worst drop | Right over the hold | Avg win / loss | Beat random | Deflated Sharpe | Passed |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("A", "B", "C", "together"):
        v = r["configs"][f"{k}|plan"]
        rb = v["random"]["beat"]
        L.append(f"| {names[k]} | {u(v['per_year'])} | {u(v['net'])} | {v['trades']} | {v['years_up']} | {v['green_days']:.0%} | "
                 f"{u(v['worst_drop'])} | {'-' if v['right'] is None else format(v['right'], '.0%')} | {u(v['avg_win'])} / {u(v['avg_loss'])} | "
                 f"{'-' if rb is None else format(rb, '.0%')} | {v['deflated_sharpe']:.2f} | {'yes' if v['passed'] else 'no'} |")
    L += ["", "Failed checks: " + "; ".join(f"{names[k]}: " + ", ".join(c for c, ok in r['configs'][f'{k}|plan']['checks'].items() if not ok)
                                           for k in ("A", "B", "C", "together")), "",
          "## The stop overnight", "",
          "| | Stops | Of which at an open beyond the stop | Worst loss | Worst loss in planned risk | Worst gap fill in planned risk |",
          "|---|---|---|---|---|---|"]
    for k in ("A", "B", "C", "together"):
        for z in SIZES:
            v = r["configs"][f"{k}|{z}"]
            L.append(f"| {names[k]}, {'plan size' if z == 'plan' else 'gap-allowed size'} | {v['stops']} | {v['gap_fills']} | "
                     f"{u(v['worst_loss'])} | {v['worst_r']:.2f}R | {v['worst_gap_r']:.2f}R |")
    L += ["", "| Gap-allowed size | $ a year | Years up | Worst drop |", "|---|---|---|---|"]
    for k in ("A", "B", "C", "together"):
        v = r["configs"][f"{k}|gap"]
        L.append(f"| {names[k]} | {u(v['per_year'])} | {v['years_up']} | {u(v['worst_drop'])} |")
    L += ["", "## Long and short apart (plan size)", "",
          "| | Long trades | Long net | Long right | Holding the ETF long on those days | Short trades | Short net | Short right |",
          "|---|---|---|---|---|---|---|---|"]
    for k in ("A", "B", "C", "together"):
        v = r["configs"][f"{k}|plan"]
        lo, sh = v["long"], v["short"]
        L.append(f"| {names[k]} | {lo['trades']} | {u(lo['net'])} | {'-' if lo['right'] is None else format(lo['right'], '.0%')} | "
                 f"{u(lo['same_days_long'])} | {sh['trades']} | {u(sh['net'])} | {'-' if sh['right'] is None else format(sh['right'], '.0%')} |")
    sp = r["spy"]
    tg = r["configs"]["together|plan"]
    L += ["", "## Against holding", "",
          f"SPY buy-and-hold with the whole $100,000: {u(sp.get('net', 0))} over these years. Holding each traded ETF long on "
          f"the same days and size as all three together: {u(tg['same_days_long'])}. Short borrow paid: {u(tg['borrow'])}.", "",
          "| Year | All three together | A | B | C | SPY buy-and-hold ($100,000) |", "|---|---|---|---|---|---|"]
    for y in r["years"]:
        L.append(f"| {y} | {u(tg['by_year'][y])} | {u(r['configs']['A|plan']['by_year'][y])} | {u(r['configs']['B|plan']['by_year'][y])} | "
                 f"{u(r['configs']['C|plan']['by_year'][y])} | {u(sp.get('by_year', {}).get(y, 0))} |")
    L += ["", "## Together vs alone (plan size)", "",
          "| | Daily P&L spread | Worst drop | Years up |", "|---|---|---|---|"]
    for k in ("A", "B", "C", "together"):
        v = r["configs"][f"{k}|plan"]
        L.append(f"| {names[k]} | {u(v['daily_sd'])} | {u(v['worst_drop'])} | {v['years_up']} |")
    return "\n".join(L) + "\n"

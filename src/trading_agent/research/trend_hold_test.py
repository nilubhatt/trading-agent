"""Hold the funds only in an up-trend, with the QQQ pair on top (design years only).

Pre-registered before this test: knowledge-base/strategies/trend_hold/README.md. Nothing here changes it.
Run with ``research cand --rules trend_hold``.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import qqq_pair_test as qp
from . import swing_trend_test as sw
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "trend-hold"
TITLE = "Hold the funds only in an up-trend, with the QQQ pair on top"
SYMS = sw.SYMS
EQUITY = 100_000.0
MIN_TRADES = 300


def _ser(bars) -> dict:
    ser = sw.series(build_days(bars))
    for rows in ser.values():
        sw._indicators(rows)
    return ser


def hold(sym: str, rows, capital: float) -> tuple[list[dict], dict]:
    """Spells held and daily P&L (day -> $) for one fund with fixed capital per entry."""
    c = costs_for(sym)
    spells, daily = [], {}
    pos = qty = 0
    entry = prev = 0.0
    start = None
    for i, r in enumerate(rows):
        if not r.get("ok"):
            continue
        up = sw.trend(r) == 1
        if pos:
            if up:
                daily[r["day"]] = daily.get(r["day"], 0.0) + (r["c"] - prev) * qty
                prev = r["c"]
                continue
            px = r["p"] - c.half_spread
            fees = sell_fees(px, qty)
            daily[r["day"]] = daily.get(r["day"], 0.0) + (px - prev) * qty - fees
            spells.append({"sym": sym, "start": start, "end": i, "days": i - start, "year": r["day"][:4],
                           "net": round((px - entry) * qty - fees, 2), "exit_day": r["day"]})
            pos = 0
        elif up:
            px = r["p"] + c.half_spread
            qty = int(capital // px)
            if qty <= 0:
                continue
            pos, entry, start = 1, px, i
            daily[r["day"]] = daily.get(r["day"], 0.0) + (r["c"] - px) * qty
            prev = r["c"]
    if pos:   # still held at the end: marked, not sold
        spells.append({"sym": sym, "start": start, "end": len(rows) - 1, "days": len(rows) - 1 - start,
                       "year": rows[-1]["day"][:4], "net": round((rows[-1]["c"] - entry) * qty, 2),
                       "exit_day": rows[-1]["day"], "open": True})
    return spells, daily


def config(ser, syms, capital) -> tuple[list[dict], dict]:
    spells, daily = [], {}
    for s in syms:
        sp, dl = hold(s, ser[s], capital)
        spells += sp
        for k, v in dl.items():
            daily[k] = daily.get(k, 0.0) + v
    return spells, daily


def random_hold(spells, ser, capital, runs: int = tt.RANDOM_RUNS, seed: int = 53) -> dict:
    """Same fund, same spell length, random start in the same year (bought and sold at the 15:55 opens)."""
    cand = round(sum(s["net"] for s in spells), 2)
    if not spells:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    idx = {}
    for sym, rows in ser.items():
        for i, r in enumerate(rows):
            if r.get("ok"):
                idx.setdefault((sym, r["day"][:4]), []).append(i)
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for s in spells:
            rows = ser[s["sym"]]
            pool = [i for i in idx.get((s["sym"], rows[s["start"]]["day"][:4]), []) if i + s["days"] < len(rows)]
            if not pool:
                continue
            i = rng.choice(pool)
            c = costs_for(s["sym"])
            a, b = rows[i]["p"] + c.half_spread, rows[i + s["days"]]["p"] - c.half_spread
            q = int(capital // a)
            tot += (b - a) * q - sell_fees(b, q)
        nets.append(tot)
    return {"runs": runs, "beat": round(sum(1 for n in nets if n < cand) / runs, 3), "candidate_net": cand,
            "random_median": round(statistics.median(nets), 2)}


def stats(daily_list: list[float], days: list[str], years: list[str]) -> dict:
    by_year = {y: round(sum(v for d, v in zip(days, daily_list) if d[:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    run = peak = worst = 0.0
    hit10, worst_in = None, {}
    for d, v in zip(days, daily_list):
        run += v
        peak = max(peak, run)
        dd = run - peak
        worst = min(worst, dd)
        worst_in[d[:4]] = min(worst_in.get(d[:4], 0.0), dd)
        if hit10 is None and dd <= -0.10 * (EQUITY + peak):
            hit10 = d
    active = [v for v in daily_list if v != 0]
    net = round(sum(daily_list), 2)
    sd = statistics.pstdev(daily_list) if daily_list else 0.0
    sharpe = (statistics.mean(daily_list) / sd * 252 ** 0.5) if sd else 0.0
    return {"net": net, "per_year": round(net / max(1, len(years)), 2), "by_year": by_year, "up": up,
            "years_up": f"{up}/{len(years)}", "green_days": round(sum(1 for v in active if v > 0) / len(active), 3) if active else 0.0,
            "worst_drop": round(worst, 2), "worst_in_year": {y: round(v, 2) for y, v in worst_in.items()},
            "stop10_hit": hit10, "sharpe": round(sharpe, 2)}


def spy_bh(ser, days) -> list[float]:
    rows = {r["day"]: r for r in ser["SPY"]}
    out, prev, qty = [], None, 0
    for d in days:
        r = rows.get(d)
        if r is None:
            out.append(0.0)
            continue
        if prev is None:
            qty = int(EQUITY // r["o"])
            out.append((r["c"] - r["o"]) * qty)
        else:
            out.append((r["c"] - prev) * qty)
        prev = r["c"]
    return out


def _parts(bars, base, ser, with_pair=True):
    days = sorted({r["day"] for r in ser["SPY"] if r.get("ok")})
    h8_sp, h8_d = config(ser, SYMS, EQUITY / len(SYMS))
    hs_sp, hs_d = config(ser, ["SPY"], EQUITY)
    pair = []
    if with_pair:
        qbars = [b for b in bars if b.symbol == "QQQ"]
        _, pair, _, _, _ = qp._all(qbars, base)
    pair_d = {}
    for t in pair:
        pair_d[t["exit_day"]] = pair_d.get(t["exit_day"], 0.0) + t["net"]
    return days, (h8_sp, h8_d), (hs_sp, hs_d), pair, pair_d


def run(bars, base: dict, files=None, rw_days: int = 900) -> dict:
    bars = [b for b in bars if b.symbol in SYMS]
    assert_design(sorted({session_day(b.ts) for b in bars}))
    ser = _ser(bars)
    days, (h8_sp, h8_d), (hs_sp, hs_d), pair, pair_d = _parts(bars, base, ser)
    years = sorted({d[:4] for d in days})
    lst = lambda dd: [dd.get(d, 0.0) for d in days]  # noqa: E731
    series = {"H8": lst(h8_d), "HS": lst(hs_d)}
    series["H8+pair"] = [a + b for a, b in zip(series["H8"], lst(pair_d))]
    series["HS+pair"] = [a + b for a, b in zip(series["HS"], lst(pair_d))]
    spells = {"H8": h8_sp, "HS": hs_sp, "H8+pair": h8_sp, "HS+pair": hs_sp}
    cap = {"H8": EQUITY / len(SYMS), "HS": EQUITY, "H8+pair": EQUITY / len(SYMS), "HS+pair": EQUITY}
    n_trials = tt._n_trials(files) + 4
    p_val = pbo(list(series.values()))
    rw = vol_shock_walk(SYMS, date(2001, 1, 2), rw_days)
    rw_ser = _ser(rw)
    rw_sp, _ = config(rw_ser, SYMS, EQUITY / len(SYMS))
    rw_rnd = random_hold(rw_sp, rw_ser, EQUITY / len(SYMS))
    gate_ok = not (rw_rnd["beat"] is not None and rw_rnd["beat"] >= RANDOM_MIN_BEAT)
    spy = spy_bh(ser, days)
    out = {"years": years, "first_day": days[0], "n_trials": n_trials, "pbo": round(p_val, 3),
           "random_walk": {"spells": len(rw_sp), "random": rw_rnd, "ok": gate_ok},
           "spy": stats(spy, days, years), "pair": stats(lst(pair_d), days, years), "configs": {}}
    out["pair"]["trades"] = len(pair)
    for k, dl in series.items():
        s = stats(dl, days, years)
        rnd = random_hold(spells[k], ser, cap[k])
        trades = len(spells[k]) + (len(pair) if "pair" in k else 0)
        dsr = deflated_sharpe([x / EQUITY for x in dl], n_trials)
        # exposure: average share of the account held in the funds
        held_days = {}
        for sp in spells[k]:
            for i in range(sp["start"], sp["end"]):
                d = ser[sp["sym"]][i]["day"]
                held_days[d] = held_days.get(d, 0.0) + cap[k]
        expo = sum(held_days.get(d, 0.0) for d in days) / (EQUITY * len(days))
        checks = {"net": s["net"] > 0, "years": s["up"] / len(years) >= WF_MIN_WIN,
                  "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
                  "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX, "random_walk_gate": gate_ok,
                  "min_trades": trades >= MIN_TRADES}
        spy_drop = out["spy"]["worst_drop"]
        out["configs"][k] = {**s, "trades": trades, "spells": len(spells[k]), "random": rnd, "deflated_sharpe": round(dsr, 3),
                             "exposure": round(expo, 3), "spy_at_same_exposure": round(out["spy"]["net"] * expo, 2),
                             "at_spy_worst_drop": round(s["net"] * (spy_drop / s["worst_drop"]), 2) if s["worst_drop"] else None,
                             "checks": checks, "passed": all(checks.values())}
    out["passed_any"] = [k for k, v in out["configs"].items() if v["passed"]]
    return out


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"THD|{k}", "run": stamp, "stage": "trend-hold", "n": v["trades"],
                               "net_usd": v["net"], "passed": v["passed"]}, sort_keys=True) + "\n"
                   for k, v in r["configs"].items())


def report(r: dict, stamp: str) -> str:
    u = sw._usd
    sp = r["spy"]
    L = [f"# {TITLE} ({stamp})", "",
         f"All eight ETFs, 5-minute bars (split and dividend adjusted), design years only (2025-2026 locked). From "
         f"{r['first_day']} (the first day the 100-day average exists). Rules written first: "
         "knowledge-base/strategies/trend_hold/README.md. Trades at the 15:55 open, half the spread and fees on each fill. "
         "History only: nothing live changes.", "", "## Verdict", "",
         ("PASSED: " + ", ".join(r["passed_any"])) if r["passed_any"] else "Nothing passed.", "",
         f"Deflated Sharpe counts {r['n_trials']} trials. PBO across the 4 configurations {r['pbo']:.2f}. Random-walk gate: "
         f"{'ok' if r['random_walk']['ok'] else 'FAIL'}.", "",
         "| | $ a year | Net | Years up | Green days | Worst drop | 10% stop hit | Sharpe (a year) | Share of money in the market | Beat random | Deflated Sharpe | Passed |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    names = {"H8": "8 funds, in up-trends only", "HS": "SPY, in up-trends only", "H8+pair": "8 funds + QQQ pair",
             "HS+pair": "SPY + QQQ pair"}
    for k, v in r["configs"].items():
        rb = v["random"]["beat"]
        L.append(f"| {names[k]} | {u(v['per_year'])} | {u(v['net'])} | {v['years_up']} | {v['green_days']:.0%} | {u(v['worst_drop'])} | "
                 f"{v['stop10_hit'] or 'no'} | {v['sharpe']:.2f} | {v['exposure']:.0%} | {'-' if rb is None else format(rb, '.0%')} | "
                 f"{v['deflated_sharpe']:.2f} | {'yes' if v['passed'] else 'no'} |")
    pr = r["pair"]
    L += [f"| QQQ pair alone | {u(pr['per_year'])} | {u(pr['net'])} | {pr['years_up']} | {pr['green_days']:.0%} | {u(pr['worst_drop'])} | "
          f"{pr['stop10_hit'] or 'no'} | {pr['sharpe']:.2f} | - | - | - | - |",
          f"| SPY bought and held ($100,000) | {u(sp['per_year'])} | {u(sp['net'])} | {sp['years_up']} | {sp['green_days']:.0%} | "
          f"{u(sp['worst_drop'])} | {sp['stop10_hit'] or 'no'} | {sp['sharpe']:.2f} | 100% | - | - | - |", "",
          "Failed checks: " + "; ".join(f"{names[k]}: " + (", ".join(c for c, ok in v["checks"].items() if not ok) or "none")
                                       for k, v in r["configs"].items()), "",
          "## Against SPY buy-and-hold on equal terms", "",
          "| | Net | SPY at the same share of money in the market | This scaled to SPY's worst drop |", "|---|---|---|---|"]
    for k, v in r["configs"].items():
        L.append(f"| {names[k]} | {u(v['net'])} | {u(v['spy_at_same_exposure'])} | "
                 f"{'-' if v['at_spy_worst_drop'] is None else u(v['at_spy_worst_drop'])} |")
    L += ["", "## The hard years", "", "| | 2018 | worst drop in 2018 | 2020 | worst drop in 2020 | 2022 | worst drop in 2022 |",
          "|---|---|---|---|---|---|---|"]
    for k, v in list(r["configs"].items()) + [("SPY", sp)]:
        nm = names.get(k, "SPY bought and held")
        cells = []
        for y in ("2018", "2020", "2022"):
            cells += [u(v["by_year"].get(y, 0)), u(v["worst_in_year"].get(y, 0))]
        L.append(f"| {nm} | " + " | ".join(cells) + " |")
    L += ["", "| Year | " + " | ".join(names[k] for k in r["configs"]) + " | SPY bought and held |",
          "|---|" + "---|" * (len(r["configs"]) + 1)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(u(v["by_year"][y]) for v in r["configs"].values()) + f" | {u(sp['by_year'][y])} |")
    return "\n".join(L) + "\n"

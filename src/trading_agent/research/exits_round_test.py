"""Exits round 1: stop and target pairs for entries that beat random, chosen walk-forward (design years only).

Pre-registered before any result: knowledge-base/strategies/exits_round_1/README.md. Nothing here changes it.

Entry sets (their entry rules do not change):
- NBB: noise-band breakout, band_vwap version, SPY and QQQ, entries as the live engine takes them.
- B9A: Brooks confluence on 60-minute bars, QQQ (research/brooks.py B9a, scan form: first signal of the day).
- Any Dec 21 candidate whose rule version beat random entries in 95%+ of draws (read from its saved result).

Each entry is replayed with 8 stop/target pairs (E0-E7) in one research simulator on 5-minute bars. For each
test year 2019-2024 the pair with the best net on all earlier design years is used; the unseen years are judged
with the usual pass bars. Run with ``research cand --rules exits_round``.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from datetime import date

from ..clock import session_day, to_et
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..universe import costs_for, sell_fees
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .days import EXIT_SLOT, build_days
from .vault import assert_design

FILE_PREFIX = "exits-round-1"
TITLE = "Exits round 1: stop and target pairs for entries that beat random"
EQUITY = 100_000.0
RISK_USD = 0.0005 * EQUITY            # 0.05% of the account (Nil, Dec 18)
NOTIONAL_CAP = 50_000.0
TICK = 0.01
TEST_YEARS = ["2019", "2020", "2021", "2022", "2023", "2024"]
MIN_TRADES = 300
RUNS = tt.RANDOM_RUNS

# pair -> (stop in R, target in R or None, breakeven after +1R, time exit in bars or None); E0 = the entry's own exit
PAIRS = {
    "E0": None,
    "E1": (1.0, 1.0, False, None),
    "E2": (1.0, 2.0, False, None),
    "E3": (1.0, None, False, None),
    "E4": (1.0, 2.0, True, None),
    "E5": (1.0, 1.0, False, 6),
    "E6": (2.0, 2.0, False, None),
    "E7": (0.5, 1.0, False, None),
}
B9A_OWN = (None, None, False, None)   # B9A's own exit as first tested: no stop, hold to 15:55
TOD = [("09:30-10:30", 0, 11), ("10:30-12:00", 12, 29), ("12:00-14:00", 30, 53), ("14:00-15:55", 54, 77)]
CANDIDATES = ["ema60_double", "tr_open_edge", "late_trend_trap", "half_pullback", "final_flag_fail",
              "open_bounce_late", "open_fade_late"]
CAND_PREFIX = {"ema60_double": "ema60-double", "tr_open_edge": "tr-open-edge", "late_trend_trap": "late-trend-trap",
               "half_pullback": "half-pullback", "final_flag_fail": "final-flag-fail",
               "open_bounce_late": "open-bounce-late", "open_fade_late": "open-fade-late"}


# ---------- entries --------------------------------------------------------------------------------
def _slot(ts: str) -> int:
    from datetime import datetime
    t = to_et(datetime.fromisoformat(ts))
    return (t.hour * 60 + t.minute - 570) // 5


def engine_entries(bars, base, strat: str, symbols: list[str], exits, account) -> list[dict]:
    out = []
    for t in tt.run_version(bars, base, strat, exits, account=account, symbols=symbols):
        if not t.get("qty") or not t.get("risk"):
            continue
        r = t["risk"] / t["qty"]
        s = _slot(t["entry_ts"])
        if r <= 0 or not 0 <= s < EXIT_SLOT:
            continue
        out.append({"sym": t["sym"], "day": t["day"], "slot": s, "side": t["side"], "R": r,
                    "e0_net": t["net"], "hold": t["hold_bars"]})
    return out


def b9a_entries(days_by_sym: dict, symbol: str = "QQQ") -> list[dict]:
    from . import brooks as bk
    out = []
    for d in days_by_sym.get(symbol, []):
        if not d.complete() or not d.prior:
            continue
        bars = d.tf(60)
        for s in bk._signals(d, 60, "B9a"):
            if s.side == 0 or s.i + 1 >= len(bars):
                continue
            a = bars[s.i + 1].start
            if a >= EXIT_SLOT or d.o[a] is None:
                break
            r = (d.o[a] - s.stop) * s.side
            if r > 0:
                out.append({"sym": symbol, "day": d.day, "slot": a, "side": s.side, "R": r, "e0_net": None,
                            "hold": EXIT_SLOT - a})
            break      # scan form: the first signal of the day only
    return out


# ---------- the simulator --------------------------------------------------------------------------
def simulate(d, slot: int, side: int, R: float, pair, hold: int | None = None) -> dict | None:
    """One trade on 5-minute slots. ``pair`` = (stop R, target R | None, breakeven, time bars | None).
    pair None with ``hold``: 1R stop and out after ``hold`` bars (used for E0's random draws)."""
    if pair is None:
        pair = (1.0, None, False, hold)
    ks, kt, be, tbars = pair
    px = d.o[slot] if slot < len(d.o) else None
    if px is None or R <= 0:
        return None
    c = costs_for(d.symbol)
    stop_d = (ks or 1.0) * R          # ks None: no stop at all, sized as if 1R (B9A's own exit)
    qty = int(min(RISK_USD / stop_d, NOTIONAL_CAP / px))
    if qty < 1:
        return None
    entry = px + side * c.half_spread
    stop = px - side * stop_d if ks else None
    target = px + side * kt * R if kt else None
    slip = lambda p: p * c.stop_slippage_bps / 1e4
    moved = False
    exit_px, why, last = None, "flat by the close", slot
    for s in range(slot, EXIT_SLOT + 1):
        o, h, lo = d.o[s], d.h[s], d.l[s]
        if o is None:
            continue
        last = s
        if s == EXIT_SLOT or (tbars and s >= slot + tbars):
            exit_px, why = o - side * c.half_spread, "time" if s < EXIT_SLOT else "flat by the close"
            break
        hit_stop = stop is not None and ((lo <= stop) if side > 0 else (h >= stop))
        if hit_stop:
            through = (o <= stop) if side > 0 else (o >= stop)
            fill = o if through else stop
            exit_px, why = fill - side * (slip(fill) + c.half_spread), "stop"
            break
        if target is not None and ((h >= target + TICK) if side > 0 else (lo <= target - TICK)):
            exit_px, why = target - side * c.half_spread, "target"
            break
        if be and not moved and ((h >= px + R) if side > 0 else (lo <= px - R)):
            stop, moved = px + side * TICK, True
    if exit_px is None:
        cl = next((d.c[s] for s in range(min(last, len(d.c) - 1), -1, -1) if d.c[s] is not None), px)
        exit_px = cl - side * c.half_spread
    gross = side * (exit_px - entry) * qty
    sell_px = exit_px if side > 0 else entry
    net = gross - sell_fees(sell_px, qty)
    return {"net": round(net, 2), "why": why, "bars": max(1, last - slot), "qty": qty}


def excursions(d, slot: int, side: int, R: float) -> dict | None:
    px = d.o[slot]
    if px is None or R <= 0:
        return None
    mfe = mae = 0.0
    first = None    # which of +1R, +2R or -1R came first (an adverse touch on the same bar wins)
    hit1 = hit2 = None
    for s in range(slot, EXIT_SLOT):
        if d.o[s] is None:
            continue
        fav = (d.h[s] - px) * side if side > 0 else (px - d.l[s])
        adv = (px - d.l[s]) if side > 0 else (d.h[s] - px)
        if adv >= R and first is None:
            first = "stop"
        if first is None and fav >= R and hit1 is None:
            hit1 = True
        if first is None and fav >= 2 * R and hit2 is None:
            hit2 = True
        mfe, mae = max(mfe, fav), max(mae, adv)
    return {"mfe_r": mfe / R, "mae_r": mae / R, "mfe_pct": mfe / px * 100, "mae_pct": mae / px * 100,
            "r1_first": bool(hit1), "r2_first": bool(hit2)}


# ---------- one entry set --------------------------------------------------------------------------
def _replay(entries, days_idx, pair_name):
    out = []
    for e in entries:
        d = days_idx.get((e["sym"], e["day"]))
        if d is None:
            continue
        if pair_name == "E0":
            if e["e0_net"] is not None:
                out.append({"sym": e["sym"], "exit_day": e["day"], "net": e["e0_net"], "why": "own exit",
                            "bars": e["hold"], "e": e})
                continue
            r = simulate(d, e["slot"], e["side"], e["R"], B9A_OWN)   # B9A: no stop, hold to 15:55
        else:
            r = simulate(d, e["slot"], e["side"], e["R"], PAIRS[pair_name])
        if r:
            out.append({"sym": e["sym"], "exit_day": e["day"], "net": r["net"], "why": r["why"], "bars": r["bars"], "e": e})
    return out


def walk_forward(by_pair: dict, years: list[str]) -> tuple[dict, list[dict]]:
    picks, oos = {}, []
    for y in [y for y in TEST_YEARS if y in years]:
        train = {p: sum(t["net"] for t in ts if t["exit_day"][:4] < y) for p, ts in by_pair.items()}
        best = max(sorted(train), key=lambda p: (train[p], -int(p[1:])))
        if train[best] <= 0:
            picks[y] = {"pair": None, "train_net": round(train[best], 2)}
            continue
        picks[y] = {"pair": best, "train_net": round(train[best], 2)}
        oos += [t for t in by_pair[best] if t["exit_day"][:4] == y]
    return picks, oos


def random_draws(oos, picks, days_by_sym, window, runs: int = RUNS, seed: int = 23) -> dict:
    cand = round(sum(t["net"] for t in oos), 2)
    if not oos:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    by_year = {}
    for sym, ds in days_by_sym.items():
        for d in ds:
            if d.complete():
                by_year.setdefault((sym, d.day[:4]), []).append(d)
    lo, hi = window
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in oos:
            y = t["exit_day"][:4]
            pool = by_year.get((t["sym"], y)) or []
            if not pool:
                continue
            d = rng.choice(pool)
            k = rng.randint(lo, hi)
            if d.o[k] is None:
                continue
            e = t["e"]
            ref = days_idx_price(e)
            r_px = e["R"] / ref * d.o[k] if ref else e["R"]
            pair = picks[y]["pair"]
            if pair == "E0":
                pr = B9A_OWN if e["e0_net"] is None else None
                res = simulate(d, k, rng.choice((1, -1)), r_px, pr, hold=e["hold"])
            else:
                res = simulate(d, k, rng.choice((1, -1)), r_px, PAIRS[pair])
            tot += res["net"] if res else 0.0
        nets.append(tot)
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2)}


_PX: dict = {}


def days_idx_price(e) -> float | None:
    return _PX.get((e["sym"], e["day"], e["slot"]))


def _drop(oos) -> float:
    run = peak = worst = 0.0
    for t in sorted(oos, key=lambda t: t["exit_day"]):
        run += t["net"]
        peak = max(peak, run)
        worst = min(worst, run - peak)
    return round(worst, 2)


def judge_set(name, entries, days_by_sym, window, all_days, n_trials) -> dict:
    days_idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    for e in entries:
        d = days_idx.get((e["sym"], e["day"]))
        if d is not None and d.o[e["slot"]] is not None:
            _PX[(e["sym"], e["day"], e["slot"])] = d.o[e["slot"]]
    years = sorted({d[:4] for d in all_days})
    by_pair = {p: _replay(entries, days_idx, p) for p in PAIRS}
    p_val = pbo([tt._daily(by_pair[p], all_days) for p in PAIRS]) if entries else 1.0
    picks, oos = walk_forward(by_pair, years)
    oos_days = [d for d in all_days if d[:4] in TEST_YEARS]
    by_year = {y: round(sum(t["net"] for t in oos if t["exit_day"][:4] == y), 2) for y in TEST_YEARS if y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in oos), 2)
    rnd = random_draws(oos, picks, days_by_sym, window)
    dsr = deflated_sharpe([x / EQUITY for x in tt._daily(oos, oos_days)], n_trials) if oos else 0.0
    day_net = {}
    for t in oos:
        day_net[t["exit_day"]] = day_net.get(t["exit_day"], 0.0) + t["net"]
    green = round(sum(1 for v in day_net.values() if v > 0) / len(day_net), 3) if day_net else 0.0
    checks = {"net": net > 0, "years": bool(by_year) and up / len(by_year) >= WF_MIN_WIN,
              "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
              "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX, "min_trades": len(oos) >= MIN_TRADES}
    pair_table = {p: {"net": round(sum(t["net"] for t in ts), 2), "trades": len(ts),
                      "win": round(sum(1 for t in ts if t["net"] > 0) / len(ts), 3) if ts else 0.0,
                      "by_year": {y: round(sum(t["net"] for t in ts if t["exit_day"][:4] == y), 2) for y in years}}
                  for p, ts in by_pair.items()}
    exc = [dict(x, sym=e["sym"], slot=e["slot"]) for e in entries
           for x in [excursions(days_idx[(e["sym"], e["day"])], e["slot"], e["side"], e["R"])]
           if (e["sym"], e["day"]) in days_idx and x]
    return {"entries": len(entries), "pairs": pair_table, "picks": picks, "pbo": round(p_val, 3),
            "oos": {"net": net, "trades": len(oos), "by_year": by_year, "years_up": f"{up}/{len(by_year)}",
                    "per_year": round(net / max(1, len(by_year)), 2), "green_days": green, "worst_drop": _drop(oos),
                    "random": rnd, "deflated_sharpe": round(dsr, 3)},
            "checks": checks, "desk_bar": net > 0 and rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
            "excursions": summarize_exc(exc)}


def summarize_exc(exc) -> dict:
    out = {}
    for sym in sorted({x["sym"] for x in exc}):
        for label, a, b in TOD:
            xs = [x for x in exc if x["sym"] == sym and a <= x["slot"] <= b]
            if not xs:
                continue
            med = lambda k: round(statistics.median(x[k] for x in xs), 2)
            out[f"{sym} {label}"] = {"n": len(xs), "mfe_r": med("mfe_r"), "mae_r": med("mae_r"),
                                     "mfe_pct": med("mfe_pct"), "mae_pct": med("mae_pct"),
                                     "r1_before_stop": round(sum(x["r1_first"] for x in xs) / len(xs), 3),
                                     "r2_before_stop": round(sum(x["r2_first"] for x in xs) / len(xs), 3)}
    return out


# ---------- the run --------------------------------------------------------------------------------
def _third_sets(files) -> list[str]:
    out = []
    for m in CANDIDATES:
        try:
            names = [n for n in (files.list("knowledge-base/research/patterns") if files is not None else [])
                     if n.split("/")[-1].startswith(CAND_PREFIX[m] + "-v1-") and n.endswith(".json")]
        except Exception:
            names = []
        for n in names:
            try:
                r = json.loads(files.read(n))
                beat = r["verdict"]["rule"]["random"]["beat"]
            except Exception:
                continue
            if beat is not None and beat >= RANDOM_MIN_BEAT:
                out.append(m)
            break
    return out


def _sets(bars, base, files, days_by_sym, third: list[str]):
    from . import noise_band_test as nt
    from . import early_extreme_test as et
    sets = {"NBB": (engine_entries(bars, base, "noise_band_breakout", ["SPY", "QQQ"], et.EXITS, et.ACCOUNT), (6, 66)),
            "B9A": (b9a_entries(days_by_sym, "QQQ"), (12, 72))}
    import importlib
    for m in third:
        ct = importlib.import_module(f".{m}_test", __package__)
        ent = engine_entries(bars, base, ct.VERSIONS["rule"], ct.SYMBOLS, ct.EXITS, ct.ACCOUNT)
        sets[m] = (ent, (ct.FIRST_SLOT, ct.LAST_SLOT_ENTRY))
    _ = nt
    return sets


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in ("SPY", "QQQ", "IWM")]
    all_days = sorted({session_day(b.ts) for b in bars})
    assert_design(all_days)
    third = _third_sets(files)
    days_by_sym = build_days(bars)
    sets = _sets(bars, base, files, days_by_sym, third)
    n_trials = tt._n_trials(files) + len(PAIRS) * len(sets)
    res = {name: judge_set(name, ent, days_by_sym, win, all_days, n_trials) for name, (ent, win) in sets.items()}
    # random-walk gate: the whole procedure on the walk must NOT beat random 95%
    rw = vol_shock_walk(["SPY", "QQQ", "IWM"], date(2001, 1, 2), rw_days)
    rw_days_list = sorted({session_day(b.ts) for b in rw})
    rw_by = build_days(rw)
    rw_sets = _sets(rw, base, None, rw_by, third)
    gate = {}
    global TEST_YEARS
    saved = TEST_YEARS
    yrs = sorted({d[:4] for d in rw_days_list})
    TEST_YEARS = yrs[1:]
    try:
        for name, (ent, win) in rw_sets.items():
            g = judge_set(name, ent, rw_by, win, rw_days_list, n_trials)
            gate[name] = {"trades": g["oos"]["trades"], "net": g["oos"]["net"], "random": g["oos"]["random"],
                          "ok": not (g["oos"]["random"]["beat"] is not None and g["oos"]["random"]["beat"] >= RANDOM_MIN_BEAT)}
    finally:
        TEST_YEARS = saved
    for name in res:
        res[name]["checks"]["random_walk_gate"] = gate.get(name, {"ok": True})["ok"]
        res[name]["passed"] = all(res[name]["checks"].values())
    return {"years": sorted({d[:4] for d in all_days}), "test_years": TEST_YEARS, "n_trials": n_trials,
            "third_sets": third, "sets": res, "random_walk": gate}


def trial_lines(r: dict, stamp: str) -> str:
    out = []
    for name, x in r["sets"].items():
        for p, v in x["pairs"].items():
            out.append(json.dumps({"key": f"EXR1_{p}|{name}", "run": stamp, "stage": "exits-round",
                                   "n": v["trades"], "net_usd": v["net"], "passed": False}, sort_keys=True))
        out.append(json.dumps({"key": f"EXR1_wf|{name}", "run": stamp, "stage": "exits-round",
                               "n": x["oos"]["trades"], "net_usd": x["oos"]["net"], "passed": x["passed"]}, sort_keys=True))
    return "\n".join(out) + "\n"


def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def report(r: dict, stamp: str) -> str:
    L = [f"# {TITLE} ({stamp})", "",
         f"Design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Pairs picked walk-forward on "
         f"earlier years only; judged on the unseen years {r['test_years'][0]}-{r['test_years'][-1]}. Risk 0.05% of "
         "the account ($50 on $100,000) on each pair's stop, $50,000 notional cap, spread, fees and stop slippage. "
         "Rules written first: knowledge-base/strategies/exits_round_1/README.md. Not modelled in this simulator: the "
         "1% daily stop, the fill-drift and cost-share lessons and the one-index-bet limit for trades held longer.", "",
         f"Third entry sets from the Dec 21 candidates (beat random 95%+): {', '.join(r['third_sets']) or 'none'}.", "",
         "## Verdict on the unseen years", "",
         "| Entry set | $ a year | Net | Trades | Years up | Green days | Worst drop | Beat random | Deflated Sharpe | PBO | Random-walk gate | Desk bar | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, x in r["sets"].items():
        o = x["oos"]
        b = o["random"]["beat"]
        L.append(f"| {name} | {_usd(o['per_year'])} | {_usd(o['net'])} | {o['trades']} | {o['years_up']} | "
                 f"{o['green_days']:.0%} | {_usd(o['worst_drop'])} | {'-' if b is None else f'{b:.0%}'} | "
                 f"{o['deflated_sharpe']:.2f} | {x['pbo']:.2f} | {'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | "
                 f"{'yes' if x['desk_bar'] else 'no'} | {'yes' if x['passed'] else 'no'} |")
    for name, x in r["sets"].items():
        L += ["", f"## {name}: {x['entries']} entries", "",
              "Checks: " + ", ".join(f"{k} {'ok' if v else 'FAIL'}" for k, v in x["checks"].items()) + ".", "",
              "Pair picked each unseen year (best net on the years before): " +
              ", ".join(f"{y} {p['pair'] or 'none'}" for y, p in x["picks"].items()) + ".", "",
              "| Year | Unseen-year net |", "|---|---|"]
        L += [f"| {y} | {_usd(v)} |" for y, v in x["oos"]["by_year"].items()]
        L += ["", "All pairs on all design years (for reference; the choice above used only earlier years):", "",
              "| Pair | Net 2016-2024 | Trades | Win rate |", "|---|---|---|---|"]
        L += [f"| {p} | {_usd(v['net'])} | {v['trades']} | {v['win']:.0%} |" for p, v in x["pairs"].items()]
        L += ["", "How far price went after entry (medians; R = the entry's own first stop distance):", "",
              "| Fund, entry time | Entries | Best move (R) | Worst move (R) | Best move (%) | Worst move (%) | +1R before -1R | +2R before -1R |",
              "|---|---|---|---|---|---|---|---|"]
        for k, v in x["excursions"].items():
            L.append(f"| {k} | {v['n']} | {v['mfe_r']} | {v['mae_r']} | {v['mfe_pct']} | {v['mae_pct']} | "
                     f"{v['r1_before_stop']:.0%} | {v['r2_before_stop']:.0%} |")
    L += ["", "## Random-walk gate", "", "| Entry set | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for name, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {name} | {g['trades']} | {_usd(g['net'])} | {'-' if b is None else f'{b:.0%}'} | {'yes' if g['ok'] else 'no'} |")
    L += ["", "E0's random draws: for NBB a 1R stop and the trade's own holding time (its trailing exit can't be "
          "replayed on random entries); for B9A no stop, held to 15:55 as first tested."]
    return "\n".join(L) + "\n"

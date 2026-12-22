"""QQQ pair: noise-band breakout and the Brooks hourly pattern as one strategy (design years only).

Pre-registered before this test: knowledge-base/strategies/qqq_pair/README.md. Nothing here changes it.
Entries come from the exits-round code (research/exits_round_test.py): NB = noise-band band_vwap on QQQ via the
live engine, exit E3 (1R stop, out at 15:55); BH = Brooks B9a on 60-minute bars, its own exit (no stop, 15:55).
One QQQ position at a time; judged on 2019-2024. Run with ``research cand --rules qqq_pair``.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from . import exits_round_test as xr
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .days import build_days
from .vault import assert_design

FILE_PREFIX = "qqq-pair"
TITLE = "QQQ pair: noise-band breakout and the Brooks hourly pattern as one strategy"
SYM = "QQQ"
JUDGE_YEARS = ["2019", "2020", "2021", "2022", "2023", "2024"]
WINDOW = (6, 72)            # random entries 10:00-15:30
MIN_TRADES = 300
NB_EXIT = xr.PAIRS["E3"]    # 1R stop, out at 15:55
BH_EXIT = xr.B9A_OWN        # no stop, out at 15:55


def _entries(bars, base, days_by_sym):
    from . import early_extreme_test as et
    nb = [dict(e, part="NB") for e in xr.engine_entries(bars, base, "noise_band_breakout", [SYM], et.EXITS, et.ACCOUNT)]
    bh = [dict(e, part="BH") for e in xr.b9a_entries(days_by_sym, SYM)]
    return nb, bh


def _trade(d, e, exit_pair):
    r = xr.simulate(d, e["slot"], e["side"], e["R"], exit_pair)
    if not r:
        return None
    return {"exit_day": e["day"], "net": r["net"], "why": r["why"], "slot": e["slot"], "end": e["slot"] + r["bars"],
            "part": e["part"], "side": e["side"], "R_pct": e["R"] / d.o[e["slot"]], "exit": exit_pair}


def alone(entries, days_idx, exit_pair):
    out = []
    for e in entries:
        d = days_idx.get((e["sym"], e["day"]))
        t = _trade(d, e, exit_pair) if d is not None else None
        if t:
            out.append(t)
    return out


def combine(nb, bh, days_idx) -> tuple[list[dict], dict]:
    by_day: dict[str, list] = {}
    for e in nb + bh:
        by_day.setdefault(e["day"], []).append(e)
    stats = {"days_both": 0, "skipped_open": {"NB": 0, "BH": 0}, "same_bar_agree": 0, "same_bar_clash": 0}
    trades = []
    for day in sorted(by_day):
        es = sorted(by_day[day], key=lambda e: (e["slot"], e["part"]))
        if {e["part"] for e in es} == {"NB", "BH"}:
            stats["days_both"] += 1
        d = days_idx.get((SYM, day))
        if d is None:
            continue
        busy_until = -1
        i = 0
        while i < len(es):
            same = [x for x in es[i:] if x["slot"] == es[i]["slot"]]
            i += len(same)
            parts = {x["part"] for x in same}
            if parts == {"NB", "BH"}:
                sides = {x["side"] for x in same}
                if len(sides) > 1:
                    stats["same_bar_clash"] += 1
                    continue
                stats["same_bar_agree"] += 1
                same = [x for x in same if x["part"] == "NB"]
            e = same[0]
            if e["slot"] <= busy_until:
                stats["skipped_open"][e["part"]] += 1
                continue
            t = _trade(d, e, NB_EXIT if e["part"] == "NB" else BH_EXIT)
            if t:
                trades.append(t)
                busy_until = t["end"]
    return trades, stats


def summary(trades, years: list[str], all_days: list[str]) -> dict:
    ts = [t for t in trades if t["exit_day"][:4] in years]
    by_year = {y: round(sum(t["net"] for t in ts if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    day_net: dict[str, float] = {}
    for t in ts:
        day_net[t["exit_day"]] = day_net.get(t["exit_day"], 0.0) + t["net"]
    net = round(sum(t["net"] for t in ts), 2)
    return {"net": net, "trades": len(ts), "per_year": round(net / max(1, len(years)), 2),
            "trades_per_year": round(len(ts) / max(1, len(years)), 1), "by_year": by_year,
            "years_up": f"{up}/{len(years)}", "up": up,
            "green_days": round(sum(1 for v in day_net.values() if v > 0) / len(day_net), 3) if day_net else 0.0,
            "worst_drop": xr._drop(ts),
            "win_rate": round(sum(1 for t in ts if t["net"] > 0) / len(ts), 3) if ts else 0.0}


def random_draws(trades, days_by_sym, years, runs: int = tt.RANDOM_RUNS, seed: int = 29) -> dict:
    ts = [t for t in trades if t["exit_day"][:4] in years]
    cand = round(sum(t["net"] for t in ts), 2)
    pool = {}
    for d in days_by_sym.get(SYM, []):
        if d.complete():
            pool.setdefault(d.day[:4], []).append(d)
    if not ts or not pool:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in ts:
            ds = pool.get(t["exit_day"][:4])
            if not ds:
                continue
            d = rng.choice(ds)
            k = rng.randint(*WINDOW)
            if d.o[k] is None:
                continue
            r = xr.simulate(d, k, rng.choice((1, -1)), t["R_pct"] * d.o[k], t["exit"])
            tot += r["net"] if r else 0.0
        nets.append(tot)
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2)}


def _all(bars, base):
    days_by_sym = build_days(bars)
    days_idx = {(d.symbol, d.day): d for ds in days_by_sym.values() for d in ds}
    nb, bh = _entries(bars, base, days_by_sym)
    pair, stats = combine(nb, bh, days_idx)
    return days_by_sym, pair, stats, alone(nb, days_idx, NB_EXIT), alone(bh, days_idx, BH_EXIT)


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol == SYM]
    all_days = sorted({session_day(b.ts) for b in bars})
    assert_design(all_days)
    years = [y for y in JUDGE_YEARS if any(d.startswith(y) for d in all_days)]
    early = [y for y in sorted({d[:4] for d in all_days}) if y not in JUDGE_YEARS]
    days_by_sym, pair, stats, nb_t, bh_t = _all(bars, base)
    n_trials = tt._n_trials(files) + 1
    judge_days = [d for d in all_days if d[:4] in years]
    s = summary(pair, years, all_days)
    s_nb, s_bh = summary(nb_t, years, all_days), summary(bh_t, years, all_days)
    rnd = random_draws(pair, days_by_sym, years)
    dsr = deflated_sharpe([x / xr.EQUITY for x in tt._daily([t for t in pair if t["exit_day"][:4] in years], judge_days)],
                          n_trials) if s["trades"] else 0.0
    p_val = pbo([tt._daily(x, all_days) for x in (pair, nb_t, bh_t)])
    # random-walk gate: the same procedure on the walk
    rw = [b for b in vol_shock_walk([SYM], date(2001, 1, 2), rw_days)]
    rw_years = sorted({session_day(b.ts)[:4] for b in rw})
    rw_by, rw_pair, _, _, _ = _all(rw, base)
    rw_rnd = random_draws(rw_pair, rw_by, rw_years)
    gate_ok = not (rw_rnd["beat"] is not None and rw_rnd["beat"] >= RANDOM_MIN_BEAT)
    checks = {"net": s["net"] > 0, "years": bool(years) and s["up"] / len(years) >= WF_MIN_WIN,
              "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
              "deflated_sharpe": dsr >= DSR_MIN, "pbo": p_val < PBO_MAX, "random_walk_gate": gate_ok,
              "min_trades": s["trades"] >= MIN_TRADES,
              "beats_each_alone": s["net"] > s_nb["net"] and s["net"] > s_bh["net"]}
    return {"years": sorted({d[:4] for d in all_days}), "judge_years": years, "early_years": early,
            "n_trials": n_trials, "pair": s, "nb_alone": s_nb, "bh_alone": s_bh,
            "pair_early": summary(pair, early, all_days), "random": rnd, "deflated_sharpe": round(dsr, 3),
            "pbo": round(p_val, 3), "overlap": stats, "entries": {"NB": len(nb_t), "BH": len(bh_t)},
            "random_walk": {"trades": len(rw_pair), "net": round(sum(t["net"] for t in rw_pair), 2),
                            "random": rw_rnd, "ok": gate_ok},
            "checks": checks, "passed": all(checks.values()),
            "desk_bar": s["net"] > 0 and rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT}


def trial_lines(r: dict, stamp: str) -> str:
    return json.dumps({"key": "QQP|QQQ", "run": stamp, "stage": "pair", "n": r["pair"]["trades"],
                       "net_usd": r["pair"]["net"], "passed": r["passed"]}, sort_keys=True) + "\n"


def report(r: dict, stamp: str) -> str:
    u = xr._usd
    p, a, b = r["pair"], r["nb_alone"], r["bh_alone"]
    o = r["overlap"]
    L = [f"# {TITLE} ({stamp})", "",
         "QQQ only, 5-minute bars, design years 2016-2024 (2025-2026 locked, not read). Judged on "
         f"{r['judge_years'][0]}-{r['judge_years'][-1]}. Risk 0.05% of the account ($50 on $100,000), $50,000 notional "
         "cap, spread, fees and stop slippage. Rule written first: knowledge-base/strategies/qqq_pair/README.md. "
         "These years were already looked at for both parts and their exits came from them, so a pass here means "
         "'worth a forward proof', not a proven edge.", "",
         "## Verdict", "",
         ("PASSED every check." if r["passed"] else "FAILED: " + ", ".join(k for k, v in r["checks"].items() if not v) + "."), "",
         f"Desk bar (net > 0 and beat random 95%): {'yes' if r['desk_bar'] else 'no'}. Deflated Sharpe {r['deflated_sharpe']:.2f} "
         f"(needs 0.95, {r['n_trials']} trials counted). PBO across pair / NB alone / BH alone: {r['pbo']:.2f}.", "",
         "| 2019-2024 | $ a year | Net | Trades a year | Years up | Green days | Win rate | Worst drop |",
         "|---|---|---|---|---|---|---|---|"]
    for name, x in (("Pair", p), ("NB alone (QQQ)", a), ("BH alone", b)):
        L.append(f"| {name} | {u(x['per_year'])} | {u(x['net'])} | {x['trades_per_year']} | {x['years_up']} | "
                 f"{x['green_days']:.0%} | {x['win_rate']:.0%} | {u(x['worst_drop'])} |")
    rb = r["random"]["beat"]
    L += ["", f"Beat random entries: {'-' if rb is None else f'{rb:.0%}'} of {r['random']['runs']} draws "
          f"(random median {u(r['random'].get('random_median', 0))}).", "",
          "| Year | Pair | NB alone | BH alone |", "|---|---|---|---|"]
    for y in r["judge_years"]:
        L.append(f"| {y} | {u(p['by_year'][y])} | {u(a['by_year'][y])} | {u(b['by_year'][y])} |")
    e = r["pair_early"]
    L += ["", f"2016-2018 (not judged): pair {u(e['net'])}, {e['years_up']} years up, {e['trades']} trades.", "",
          "## Overlap", "",
          f"- Entries: NB {r['entries']['NB']}, BH {r['entries']['BH']} (2016-2024).",
          f"- Days with entries from both: {o['days_both']}.",
          f"- Skipped because a QQQ position was open: NB {o['skipped_open']['NB']}, BH {o['skipped_open']['BH']}.",
          f"- Same bar, same way (one trade): {o['same_bar_agree']}; same bar, opposite ways (no trade): {o['same_bar_clash']}.",
          "", "## Random-walk gate", "",
          f"{r['random_walk']['trades']} trades, net {u(r['random_walk']['net'])}, beat random "
          f"{'-' if r['random_walk']['random']['beat'] is None else format(r['random_walk']['random']['beat'], '.0%')}: "
          f"{'ok' if r['random_walk']['ok'] else 'FAIL'}.", "",
          "## Checks", ""] + [f"- {k}: {'ok' if v else 'FAIL'}" for k, v in r["checks"].items()]
    return "\n".join(L) + "\n"

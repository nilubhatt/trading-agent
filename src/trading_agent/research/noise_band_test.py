"""History test of the noise-band breakout (strategies/noise_band.py), design years only.

Candidate 2 on the senior expert's ranked list (knowledge-base/sme/ranked.md, Dec 18 2026). Rule, versions
and pass rules were written and committed first: knowledge-base/strategies/noise_band_breakout/README.md.
SPY and QQQ through the live engine (settings v5), risk 0.05% of the account, one fresh $100,000 account a
year. The locked 2025-2026 years are not read.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from . import early_extreme_test as et
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .vault import assert_design

SYMBOLS = ["SPY", "QQQ"]
VERSIONS = {"band_vwap": "noise_band_breakout", "band": "noise_band_breakout_band"}
ENTRY_SLOTS = list(range(6, 67, 6))   # entry at the open after a half-hour check (10:00 ... 15:00)
LAST_SLOT = 77
EQUITY = et.EQUITY
MAX_YEAR_SHARE = 0.5


def random_entries(trades, sessions, runs: int = tt.RANDOM_RUNS, seed: int = 11) -> dict:
    cand = round(sum(t["net"] for t in trades), 2)
    keys = [k for k, s in sessions.items() if all(x is not None for x in s[ENTRY_SLOTS[0]:LAST_SLOT + 1])]
    if not trades or not keys:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            s = sessions[rng.choice(keys)]
            k = rng.choice(ENTRY_SLOTS)
            px_in = s[k].open
            j = k + t["hold_bars"]
            px_out = s[j].open if j <= LAST_SLOT else s[LAST_SLOT].close
            shares = t["qty"] * t["entry_price"] / px_in
            tot += rng.choice((1, -1)) * (px_out - px_in) * shares - (t["gross"] - t["net"])
        nets.append(tot)
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2)}


def judge(trades, days, sessions, n_trials: int, pbo_value: float) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    top_share = (max(by_year.values()) / net) if net > 0 and by_year else None
    rnd = random_entries(trades, sessions)
    dsr = deflated_sharpe([x / EQUITY for x in tt._daily(trades, days)], n_trials)
    checks = {"net": net > 0, "years": bool(years) and up / len(years) >= WF_MIN_WIN,
              "no_one_year": top_share is not None and top_share <= MAX_YEAR_SHARE,
              "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
              "pbo": pbo_value < PBO_MAX, "deflated_sharpe": dsr >= DSR_MIN}
    wins = sum(1 for t in trades if t["net"] > 0)
    return {"net": net, "trades": len(trades), "win_rate": round(wins / len(trades), 3) if trades else 0.0,
            "avg_trade": round(net / len(trades), 2) if trades else 0.0, "by_year": by_year,
            "top_year_share": None if top_share is None else round(top_share, 3),
            "years_up": f"{up}/{len(years)}", "random": rnd, "deflated_sharpe": round(dsr, 3),
            "checks": checks, "facts": et.facts(trades)}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = tt._sessions(bars)
    res = {v: tt.run_version(bars, base, s, et.EXITS, account=et.ACCOUNT, symbols=SYMBOLS) for v, s in VERSIONS.items()}
    n_trials = tt._n_trials(files) + len(VERSIONS)
    p = pbo([tt._daily(res[v], days) for v in VERSIONS])
    verdict = {v: judge(res[v], days, sessions, n_trials, p) for v in VERSIONS}
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    rw_sessions = tt._sessions(rw_bars)
    gate = {}
    for v, s in VERSIONS.items():
        t = tt.run_version(rw_bars, base, s, et.EXITS, account=et.ACCOUNT, symbols=SYMBOLS)
        rr = random_entries(t, rw_sessions)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
        verdict[v]["passed"] = all(verdict[v]["checks"].values())
    return {"years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "verdict": verdict, "random_walk": gate}


def trial_lines(r: dict, stamp: str) -> str:
    return "".join(json.dumps({"key": f"NBB_{v}|SPY+QQQ", "run": stamp, "stage": "live-engine", "n": x["trades"],
                               "net_usd": x["net"], "passed": x["passed"]}, sort_keys=True) + "\n"
                   for v, x in r["verdict"].items())


def report(r: dict, stamp: str) -> str:
    v, _usd = r["verdict"], et._usd
    passed = [k for k in VERSIONS if v[k]["passed"]]
    L = [f"# Noise-band breakout, SPY and QQQ: history test ({stamp})", "",
         f"Design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine with settings v5, "
         "risk 0.05% of the account ($50 on $100,000), one fresh $100,000 account a year, spread, fees and stop "
         "slippage counted. Rule and pass rules written first: knowledge-base/strategies/noise_band_breakout/README.md. "
         "Candidate 2 on knowledge-base/sme/ranked.md.", "", "## Verdict", "",
         f"PASSED: {', '.join(passed)}." if passed else "FAILED: no version passed every check. The rule stays off; no re-tuning.", "",
         f"PBO across the 2 versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "| Version | Net | Trades | Win rate | Avg trade | Years up | Top year share | Beat random | Deflated Sharpe | Random-walk gate | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        x = v[k]
        b = x["random"]["beat"]
        ts = "-" if x["top_year_share"] is None else f"{x['top_year_share']:.0%}"
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | {x['years_up']} | {ts} | "
                 f"{'-' if b is None else f'{b:.0%}'} | {x['deflated_sharpe']:.2f} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | {'yes' if x['passed'] else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(VERSIONS) + " |", "|---|" + "---|" * len(VERSIONS)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in VERSIONS) + " |")
    L += ["", "## Facts", "", "| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Exits |", "|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        f = v[k]["facts"]
        if not f:
            L.append(f"| {k} | - | - | - | - | - | - |")
            continue
        etf = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_etf"].items()))
        ex = ", ".join(f"{r_} {n}" for r_, n in sorted(f["exit_reasons"].items(), key=lambda z: -z[1]))
        cs = "-" if f["cost_share_of_risk"] is None else f"{f['cost_share_of_risk']:.0%}"
        L.append(f"| {k} | {_usd(f['avg_win'])} | {_usd(f['avg_loss'])} | {_usd(f['avg_cost'])} | {cs} | {etf} | {ex} |")
    L += ["", "## Random-walk gate", "", "| Version | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {'-' if b is None else f'{b:.0%}'} | {'yes' if g['ok'] else 'no'} |")
    return "\n".join(L) + "\n"

"""History test of the opening reversal at the 60-minute EMA, second entry (strategies/ema60_double.py).

Rank 1 on the senior expert's third ranked list (Dec 21 2026). The rule, its two versions and the pass
rules were written and committed before this test existed:
knowledge-base/strategies/opening_ema60_double/README.md. Nothing here changes them after a result.

SPY, QQQ, IWM through the live engine (settings v5), risk 0.05% of the account, fixed stop, one fresh
$100,000 account a year. Design years only; the locked 2025-2026 years are not read.
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..clock import session_day
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..strategies import ema60_double  # noqa: F401  (registers ema60_double and ema60_double_close)
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .vault import assert_design

SYMBOLS = ["SPY", "QQQ", "IWM"]
VERSIONS = {"rule": "ema60_double", "close": "ema60_double_close"}
CONTROL = "close"                # same entries held to 15:55; reported and feeds PBO, can never pass
FILE_PREFIX = "ema60-double"
SHORTCODE = "E60"
MIN_TRADES = 300                 # the senior's minimum to judge it at all
FIRST_SLOT, LAST_SLOT_ENTRY, LAST_SLOT = 2, 25, 77   # random entries 09:40-11:35; 15:55 bar is 77
EQUITY = 100_000.0
ACCOUNT = tt._acct(EQUITY)       # risk 0.05% of the account
EXITS = tt.FIXED                 # stop never moves; no breakeven, trail, giveback or lock; no R target
TITLE = "Opening reversal at the 60-minute EMA, second entry (double top / double bottom)"


def random_entries(trades, sessions, runs: int = tt.RANDOM_RUNS, seed: int = 11) -> dict:
    cand = round(sum(t["net"] for t in trades), 2)
    keys = [k for k, s in sessions.items() if all(x is not None for x in s[FIRST_SLOT:LAST_SLOT + 1])]
    if not trades or not keys:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            s = sessions[rng.choice(keys)]
            k = rng.randint(FIRST_SLOT, LAST_SLOT_ENTRY)
            px_in = s[k].open
            j = k + t["hold_bars"]
            px_out = s[j].open if j <= LAST_SLOT else s[LAST_SLOT].close
            shares = t["qty"] * t["entry_price"] / px_in
            tot += rng.choice((1, -1)) * (px_out - px_in) * shares - (t["gross"] - t["net"])
        nets.append(tot)
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2)}


def stop_share(trades) -> float | None:
    """Share of trades that ended at their stop (the engine's 'stop loss' exit)."""
    if not trades:
        return None
    return round(sum(1 for t in trades if str(t["exit_reason"]).startswith("stop loss")) / len(trades), 3)


def facts(trades) -> dict:
    if not trades:
        return {}
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    costs = [t["gross"] - t["net"] for t in trades]
    risks = [t["risk"] for t in trades if t["risk"]]
    by_sym, by_side, reasons = {}, {}, {}
    for t in trades:
        by_sym[t["sym"]] = round(by_sym.get(t["sym"], 0.0) + t["net"], 2)
        side = "long" if t["side"] > 0 else "short"
        by_side[side] = round(by_side.get(side, 0.0) + t["net"], 2)
        r = str(t["exit_reason"]).split(" (")[0]
        reasons[r] = reasons.get(r, 0) + 1
    return {"avg_win": round(statistics.fmean(wins), 2) if wins else 0.0,
            "avg_loss": round(statistics.fmean(losses), 2) if losses else 0.0,
            "avg_cost": round(statistics.fmean(costs), 2),
            "cost_share_of_risk": round(statistics.fmean(costs) / statistics.fmean(risks), 3) if risks else None,
            "by_etf": by_sym, "by_side": by_side, "exit_reasons": reasons, "stop_share": stop_share(trades)}


def judge(trades, days, sessions, n_trials: int, pbo_value: float) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    rnd = random_entries(trades, sessions)
    dsr = deflated_sharpe([x / EQUITY for x in tt._daily(trades, days)], n_trials)
    beat = rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT
    checks = {"net": net > 0, "years": bool(years) and up / len(years) >= WF_MIN_WIN,
              "beat_random": beat, "pbo": pbo_value < PBO_MAX, "deflated_sharpe": dsr >= DSR_MIN,
              "min_trades": len(trades) >= MIN_TRADES}
    wins = sum(1 for t in trades if t["net"] > 0)
    return {"net": net, "trades": len(trades), "win_rate": round(wins / len(trades), 3) if trades else 0.0,
            "avg_trade": round(net / len(trades), 2) if trades else 0.0, "by_year": by_year,
            "years_up": f"{up}/{len(years)}", "random": rnd, "deflated_sharpe": round(dsr, 3),
            "stop_share": stop_share(trades), "desk_bar": net > 0 and beat,
            "checks": checks, "facts": facts(trades)}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = tt._sessions(bars)
    res = {v: tt.run_version(bars, base, s, EXITS, account=ACCOUNT, symbols=SYMBOLS) for v, s in VERSIONS.items()}
    n_trials = tt._n_trials(files) + len(VERSIONS)
    p = pbo([tt._daily(res[v], days) for v in VERSIONS])
    verdict = {v: judge(res[v], days, sessions, n_trials, p) for v in VERSIONS}
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    rw_sessions = tt._sessions(rw_bars)
    gate = {}
    for v, s in VERSIONS.items():
        t = tt.run_version(rw_bars, base, s, EXITS, account=ACCOUNT, symbols=SYMBOLS)
        rr = random_entries(t, rw_sessions)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "stop_share": stop_share(t),
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
        # the senior's falsified_if: the share stopped out must be LOWER on real data than on the
        # random walk with the same rule (same geometry); no random-walk trades = cannot show it = fail
        real, walk = verdict[v]["stop_share"], gate[v]["stop_share"]
        verdict[v]["checks"]["stops_below_random_walk"] = real is not None and walk is not None and real < walk
    for v in VERSIONS:
        verdict[v]["passed"] = v != CONTROL and all(verdict[v]["checks"].values())
    return {"years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "verdict": verdict, "random_walk": gate}


def trial_lines(r: dict, stamp: str) -> str:
    out = []
    for v, x in r["verdict"].items():
        out.append(json.dumps({"key": f"{SHORTCODE}_{v}|SPY+QQQ+IWM", "run": stamp, "stage": "live-engine",
                               "n": x["trades"], "net_usd": x["net"], "passed": x["passed"]}, sort_keys=True))
    return "\n".join(out) + "\n"


def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def _pct(x) -> str:
    return "-" if x is None else f"{x:.0%}"


def report(r: dict, stamp: str) -> str:
    v = r["verdict"]
    passed = [k for k in VERSIONS if v[k]["passed"]]
    rule = v["rule"]
    L = [f"# {TITLE}: history test ({stamp})", "",
         f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
         "with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, 2R target at bar closes "
         "(rule version), one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass "
         "rules written first: knowledge-base/strategies/opening_ema60_double/README.md. Rank 1 on the senior "
         "expert's third ranked list (Dec 21 2026).", "",
         "## Verdict", "",
         f"PASSED: {', '.join(passed)}." if passed else "FAILED: the rule version did not pass every check. The rule stays off; no re-tuning.", "",
         f"desk_bar (rule version net > 0 AND beat random in at least 95% of draws; the combined desk's joining "
         f"test, not a pass rule): {'yes' if rule['desk_bar'] else 'no'}.", "",
         f"PBO across the 2 versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Only the rule version can pass; close "
         f"is the control (same entries held to 15:55). Needs at least {MIN_TRADES} trades. Stop-hit share on real "
         f"data must be lower than on the random walk. Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Stopped out | "
         "Random-walk gate | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        x = v[k]
        b = x["random"]["beat"]
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | "
                 f"{x['years_up']} | {_pct(b)} | {x['deflated_sharpe']:.2f} | {_pct(x['stop_share'])} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | "
                 f"{'yes' if x['passed'] else ('control' if k == CONTROL else 'no')} |")
    L += ["", "## Checks (rule version)", "", "| Check | Met |", "|---|---|"]
    for c, ok in rule["checks"].items():
        L.append(f"| {c} | {'yes' if ok else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(VERSIONS) + " |", "|---|" + "---|" * len(VERSIONS)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in VERSIONS) + " |")
    L += ["", "## Facts", "",
          "| Version | Avg win | Avg loss | Avg cost | Cost / risk | Net by ETF | Net by side | Exits |",
          "|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        f = v[k]["facts"]
        if not f:
            L.append(f"| {k} | - | - | - | - | - | - | - |")
            continue
        etf = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_etf"].items()))
        side = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_side"].items()))
        ex = ", ".join(f"{r_} {n}" for r_, n in sorted(f["exit_reasons"].items(), key=lambda z: -z[1]))
        cs = _pct(f["cost_share_of_risk"])
        L.append(f"| {k} | {_usd(f['avg_win'])} | {_usd(f['avg_loss'])} | {_usd(f['avg_cost'])} | {cs} | {etf} | "
                 f"{side} | {ex} |")
    L += ["", "## Random-walk gate and stop-hit share", "",
          "| Version | Trades | Net | Beat random | Gate OK | Stopped out (walk) | Stopped out (real) | Real lower |",
          "|---|---|---|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {_pct(b)} | {'yes' if g['ok'] else 'no'} | "
                 f"{_pct(g['stop_share'])} | {_pct(v[k]['stop_share'])} | "
                 f"{'yes' if v[k]['checks']['stops_below_random_walk'] else 'no'} |")
    L += ["", "## Pre-check recorded before the run", "",
          "The full test log's Q21 (opening climax reversal at the 5-minute EMA and prior-day levels) on the index "
          "ETFs was negative but not significant: Q21s_5 IWM -9.4 bps (t -1.56), QQQ -3.5 (t -0.63), SPY +0.9 "
          "(t 0.16); Q21f_5 IWM -0.3, QQQ -5.0 (t -1.87), SPY -2.8 (t -1.18). This rule ran as written."]
    return "\n".join(L) + "\n"

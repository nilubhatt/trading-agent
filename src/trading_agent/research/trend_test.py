"""History test of the trend-day pullback rule (strategies/trend_day.py), design years only.

Nil, Dec 17 2026, after a strong up day on which the agent made $61.78: "today we should have easily
made the 1% target ... SPY etc", and "not the 3x yet just the regular index ETF". The rule, its four
versions and the pass rules were written and committed before this test existed:
knowledge-base/strategies/trend_day_pullback/README.md. Nothing here changes them after a result.

Index ETFs only (SPY, QQQ, IWM), the live engine (settings v5: risk gate, sit-out rule, the five
Dec 16 lessons, $100 risk per trade, spread, fees, stop slippage), one fresh $100,000 account a year.
Versions: ``live`` (v5 index exits), ``wide`` (wide trailing stop), ``ctx_live`` and ``ctx_wide``
(prior-day and opening-gap context). The locked 2025-2026 years are not read.
"""

from __future__ import annotations

import random
import statistics
from datetime import date, datetime

from ..backtest.simulator import run_backtest
from ..clock import et_time, session_day
from ..lab import lab_params
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from .chop_test import vol_shock_walk
from .vault import assert_design

SYMBOLS = ["SPY", "QQQ", "IWM"]
GROUP = "equity_index"
RANDOM_RUNS = 200
TRIALS_FILE = "knowledge-base/research/patterns/trials.jsonl"
FIRST_ENTRY_SLOT = 7    # signal bar ending 10:05 -> entry at the 10:05 bar's open
LAST_ENTRY_SLOT = 60    # signal bar ending 14:30 -> entry at the 14:30 bar's open
LAST_SLOT = 77          # 15:55-16:00 bar
WIDE = {"breakeven_trigger_usd": 100, "trail_start_usd": 200, "trail_method": "swing",
        "swing_lookback_bars": 12, "swing_buffer_atr": 0.2, "giveback_from_usd": 2000,
        "max_giveback_pct": 0.9, "lock_from_r": 0.0}
VERSIONS: dict[str, tuple[str, dict | None]] = {
    "live": ("trend_day_pullback", None),
    "wide": ("trend_day_pullback", WIDE),
    "ctx_live": ("trend_day_pullback_ctx", None),
    "ctx_wide": ("trend_day_pullback_ctx", WIDE),
}


def _ts(x) -> datetime:
    return x if isinstance(x, datetime) else datetime.fromisoformat(str(x).replace("Z", "+00:00"))


def _slot(ts) -> int:
    t = et_time(ts)
    return (t.hour * 60 + t.minute - 570) // 5


def _sessions(bars) -> dict[tuple[str, str], list]:
    """(symbol, day) -> 78 regular-hours slots (None where missing)."""
    out: dict[tuple[str, str], list] = {}
    for b in bars:
        k = _slot(b.ts)
        if 0 <= k <= LAST_SLOT:
            out.setdefault((b.symbol, session_day(b.ts)), [None] * (LAST_SLOT + 1))[k] = b
    return out


def _by_year(bars) -> dict[str, list]:
    out: dict[str, list] = {}
    for b in bars:
        out.setdefault(session_day(b.ts)[:4], []).append(b)
    return out


def run_version(bars, base: dict, strat: str, exits: dict | None) -> list[dict]:
    p = lab_params(base, GROUP, strat, exits=exits)
    trades = []
    for y, yb in sorted(_by_year(bars).items()):
        res = run_backtest(yb, p, symbols=SYMBOLS)
        for t in res.trades:
            ent, ext = _ts(t.entry_ts), _ts(t.exit_ts)
            hold = max(1, round((ext - ent).total_seconds() / 300))
            trades.append({"sym": t.symbol, "day": session_day(ent), "exit_day": session_day(ext),
                           "side": 1 if str(getattr(t.side, "value", t.side)).lower() in ("long", "buy") else -1,
                           "qty": t.qty, "entry_price": t.entry_price, "exit_price": t.exit_price,
                           "gross": t.gross_pnl, "net": t.net_pnl, "risk": t.initial_risk_usd,
                           "hold_bars": hold, "exit_reason": t.exit_reason})
    return trades


def random_entries(trades, sessions, runs: int = RANDOM_RUNS, seed: int = 11) -> dict:
    """Same number of trades, each on a random index ETF-day, random bar 10:05-14:30, random way,
    held the same number of bars (flat by the close), same notional, same costs."""
    cand = round(sum(t["net"] for t in trades), 2)
    keys = [k for k, s in sessions.items() if all(x is not None for x in s[FIRST_ENTRY_SLOT:LAST_SLOT + 1])]
    if not trades or not keys:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = []
    for _ in range(runs):
        tot = 0.0
        for t in trades:
            s = sessions[rng.choice(keys)]
            k = rng.randint(FIRST_ENTRY_SLOT, LAST_ENTRY_SLOT)
            px_in = s[k].open
            j = k + t["hold_bars"]
            px_out = s[j].open if j <= LAST_SLOT else s[LAST_SLOT].close
            shares = t["qty"] * t["entry_price"] / px_in
            side = rng.choice((1, -1))
            tot += side * (px_out - px_in) * shares - (t["gross"] - t["net"])
        nets.append(tot)
    beat = sum(1 for n in nets if n < cand) / len(nets)
    return {"runs": len(nets), "beat": round(beat, 3), "candidate_net": cand,
            "random_median": round(statistics.median(nets), 2)}


def _daily(trades, days) -> list[float]:
    d = dict.fromkeys(days, 0.0)
    for t in trades:
        if t["exit_day"] in d:
            d[t["exit_day"]] += t["net"]
    return [d[k] for k in days]


def _n_trials(files=None) -> int:
    try:
        text = files.read(TRIALS_FILE) if files is not None else open(TRIALS_FILE).read()
    except OSError:
        text = ""
    return sum(1 for ln in (text or "").splitlines() if ln.strip())


def strong_days(sessions) -> dict[tuple[str, str], int]:
    """Strong trend days: open to close 1% or more, closing in the outer fifth of the day's range."""
    out = {}
    for k, s in sessions.items():
        bars = [b for b in s if b is not None]
        if len(bars) < 70:
            continue
        o, c = bars[0].open, bars[-1].close
        hi, lo = max(b.high for b in bars), min(b.low for b in bars)
        if hi <= lo or abs(c - o) / o < 0.01:
            continue
        pos = (c - lo) / (hi - lo)
        if (c > o and pos >= 0.8) or (c < o and pos <= 0.2):
            out[k] = 1 if c > o else -1
    return out


def facts(trades, strong) -> dict:
    by_day: dict[tuple[str, str], list] = {}
    for t in trades:
        by_day.setdefault((t["sym"], t["day"]), []).append(t)
    traded = [k for k in strong if k in by_day]
    with_move = [t for k in traded for t in by_day[k] if t["side"] == strong[k]]
    day_nets = [sum(t["net"] for t in by_day[k]) for k in traded]
    risks = [t["risk"] for k in traded for t in by_day[k] if t["risk"]]
    out = {"strong_days": len(strong), "strong_traded": len(traded),
           "strong_trades_with_move": len(with_move),
           "strong_net": round(sum(day_nets), 2),
           "strong_avg_day_net": round(statistics.fmean(day_nets), 2) if day_nets else 0.0,
           "other_days_net": round(sum(t["net"] for k, ts in by_day.items() if k not in strong for t in ts), 2)}
    avg_risk = statistics.fmean(risks) if risks else 0.0
    out["avg_risk_per_trade"] = round(avg_risk, 2)
    r_per_day = out["strong_avg_day_net"] / avg_risk if avg_risk else 0.0
    out["r_per_strong_day"] = round(r_per_day, 2)
    out["risk_needed_for_1000"] = round(1000 / r_per_day, 0) if r_per_day > 0 else None
    return out


def judge(trades, days, sessions, n_trials: int, pbo_value: float) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    rnd = random_entries(trades, sessions)
    rets = [x / 100_000 for x in _daily(trades, days)]
    dsr = deflated_sharpe(rets, n_trials)
    wins = [t for t in trades if t["net"] > 0]
    checks = {"net": net > 0, "years": up / len(years) >= WF_MIN_WIN if years else False,
              "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
              "pbo": pbo_value < PBO_MAX, "deflated_sharpe": dsr >= DSR_MIN}
    return {"net": net, "trades": len(trades), "win_rate": round(len(wins) / len(trades), 3) if trades else 0.0,
            "avg_trade": round(net / len(trades), 2) if trades else 0.0,
            "by_year": by_year, "years_up": f"{up}/{len(years)}", "random": rnd,
            "deflated_sharpe": round(dsr, 3), "checks": checks, "passed": all(checks.values())}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = _sessions(bars)
    strong = strong_days(sessions)
    res = {v: run_version(bars, base, s, e) for v, (s, e) in VERSIONS.items()}
    n_trials = _n_trials(files) + len(VERSIONS)
    p = pbo([_daily(res[v], days) for v in VERSIONS])
    verdict = {v: judge(res[v], days, sessions, n_trials, p) for v in VERSIONS}
    for v in VERSIONS:
        verdict[v]["facts"] = facts(res[v], strong)
    # random-walk gate: on a directionless walk no version may beat random entries
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    rw_sessions = _sessions(rw_bars)
    gate = {}
    for v, (s, e) in VERSIONS.items():
        t = run_version(rw_bars, base, s, e)
        rr = random_entries(t, rw_sessions)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
    for v in VERSIONS:
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
        verdict[v]["passed"] = all(verdict[v]["checks"].values())
    return {"years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "verdict": verdict, "random_walk": gate, "strong_days_total": len(strong)}


def _usd(x) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def report(r: dict, stamp: str) -> str:
    v = r["verdict"]
    passed = [k for k in VERSIONS if v[k]["passed"]]
    L = [f"# Trend-day pullback rule: history test ({stamp})", "",
         f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
         "with settings v5, $100 risk per trade, one fresh $100,000 account a year, spread, fees and stop "
         "slippage counted. Rule and pass rules written first: knowledge-base/strategies/trend_day_pullback/README.md.", "",
         "## Verdict", "",
         f"PASSED: {', '.join(passed)}." if passed else "FAILED: no version passed every check. The rule stays off; no re-tuning.", "",
         f"PBO across the 4 versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        x = v[k]
        b = x["random"]["beat"]
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | {x['years_up']} | "
                 f"{'-' if b is None else f'{b:.0%}'} | {x['deflated_sharpe']:.2f} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | {'yes' if x['passed'] else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(VERSIONS) + " |", "|---|" + "---|" * len(VERSIONS)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in VERSIONS) + " |")
    L += ["", "## Strong trend days (open to close 1%+, close in the outer fifth)", "",
          f"Index ETF-days that were strong trend days: {r['strong_days_total']}.", "",
          "| Version | Strong days traded | Trades with the move | Net on them | Avg per traded day | R per day | Risk per trade needed for $1,000 | Net on other days |",
          "|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        f = v[k]["facts"]
        need = "-" if f["risk_needed_for_1000"] is None else _usd(f["risk_needed_for_1000"])
        L.append(f"| {k} | {f['strong_traded']} | {f['strong_trades_with_move']} | {_usd(f['strong_net'])} | "
                 f"{_usd(f['strong_avg_day_net'])} | {f['r_per_strong_day']:.2f} | {need} | {_usd(f['other_days_net'])} |")
    L += ["", "The $100 risk per trade, the $150 hard cap, the 1% day stop and the 10% halt are Nil's rules; the "
          "risk-needed column is information, not a change.", "", "## Random-walk gate", "",
          "| Version | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {'-' if b is None else f'{b:.0%}'} | {'yes' if g['ok'] else 'no'} |")
    return "\n".join(L) + "\n"

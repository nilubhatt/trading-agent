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
VERSIONS: dict[str, tuple] = {
    "live": ("trend_day_pullback", None),
    "wide": ("trend_day_pullback", WIDE),
    "ctx_live": ("trend_day_pullback_ctx", None),
    "ctx_wide": ("trend_day_pullback_ctx", WIDE),
}
# Trend-day repeat (Dec 18, knowledge-base/strategies/trend_repeat/README.md): fixed target, stop never moves.
FIXED = {"breakeven_trigger_usd": 1_000_000, "trail_start_usd": 1_000_000, "giveback_from_usd": 1_000_000,
         "max_giveback_pct": 0.9, "lock_from_r": 0.0, "target_r": 0.0}
HARD_CAP_TRADES = {"max_trades_per_day": 30}
# Nil Dec 18: "cap the downside to 0.05%" with a ~0.1% target, in % of the account (he will scale real
# money from $10k to $200k). Risk 0.05% of the account, fixed target 2R = 0.1% of the account.
RISK_PCT, TARGET_R = 0.0005, 2.0
SMALL_ACCOUNT = 10_000.0


def _acct(equity: float) -> dict:
    a = {**HARD_CAP_TRADES, "risk_per_trade_usd": round(RISK_PCT * equity, 2)}
    if equity < 50_000:
        a["max_notional_per_trade"] = equity   # no borrowing on the small account
    return a


PCT_EXITS = {**FIXED, "target_r": TARGET_R}
REPEAT: dict[str, tuple] = {
    "pct": ("trend_repeat", PCT_EXITS, None, _acct(100_000)),
    "pct_tight": ("trend_repeat_tight", PCT_EXITS, None, _acct(100_000)),
}
# Dec 18 (strategies/trend_repeat_free/README.md): same rule, one-index-bet lesson off in memory.
REPEAT_FREE: dict[str, tuple] = {
    "free": REPEAT["pct"],
    "free_tight": REPEAT["pct_tight"],
}
# Dec 22 (strategies/trend_repeat_half/README.md): Nil "0.05% is that $50 profit... What if we just make one
# trade that day?" Same entries; target 1R (0.05%) or 2R, up to 30 trades or the day's first trade only.
HALF_EXITS = {**FIXED, "target_r": 1.0}
REPEAT_HALF: dict[str, tuple] = {
    "half": ("trend_repeat", HALF_EXITS, None, _acct(100_000)),
    "half_one": ("trend_repeat", HALF_EXITS, None, {**_acct(100_000), "max_trades_per_day": 1}),
    "full_one": ("trend_repeat", PCT_EXITS, None, {**_acct(100_000), "max_trades_per_day": 1}),
}
TARGET_PCT = {"half": 0.0005, "half_one": 0.0005, "full_one": 0.001,
              "tight_many": 0.0005, "tight_one": 0.0005, "half_ref": 0.0005}
# Dec 22 (strategies/trend_repeat_halfstop/README.md): Nil "we did not adjust the stoploss to 0.025 right?"
# Same size as the 0.05% test: price stop at half the distance, $25 budget, target 2R ($50, same price).
HALFSTOP_ACCT = {**_acct(100_000), "risk_per_trade_usd": 25.0, "min_stop_atr": 0.25}
REPEAT_HALFSTOP: dict[str, tuple] = {
    "tight_many": ("trend_repeat_halfstop", PCT_EXITS, None, HALFSTOP_ACCT),
    "tight_one": ("trend_repeat_halfstop", PCT_EXITS, None, {**HALFSTOP_ACCT, "max_trades_per_day": 1}),
}
OTHER_GROUPS = {"sectors": ["XLK", "XLF", "XLE"], "commodities": ["UNG", "GLD"]}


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


from contextlib import contextmanager


@contextmanager
def index_bet_limit_off():
    """Research only: switch off the 'one index bet per direction' lesson in memory."""
    from .. import engine as eng
    cls = eng.Engine
    orig = cls._cluster_block
    cls._cluster_block = lambda self, sym, side: None
    try:
        yield
    finally:
        cls._cluster_block = orig


@contextmanager
def index_bet_limit_on():
    """Research only: switch the old 'one index bet per direction' check back on in memory, so
    tests registered while it was live (Dec 17-21) still reproduce. Live code has it off since
    Dec 22 (Nil's request)."""
    from .. import engine as eng
    orig = eng.INDEX_CLUSTER
    eng.INDEX_CLUSTER = ("SPY", "QQQ", "IWM")
    try:
        yield
    finally:
        eng.INDEX_CLUSTER = orig


def run_version(bars, base: dict, strat: str, exits: dict | None, overrides: dict | None = None,
                account: dict | None = None, group: str = GROUP, symbols: list[str] | None = None,
                equity: float = 100_000.0, rejections: dict | None = None) -> list[dict]:
    p = lab_params(base, group, strat, overrides=overrides, exits=exits)
    if account:
        p["account"] = {**p["account"], **account}
    trades = []
    for y, yb in sorted(_by_year(bars).items()):
        res = run_backtest(yb, p, start_equity=equity, symbols=symbols or SYMBOLS)
        if rejections is not None:
            for r in res.rejections:
                why = r["why"].split(" (")[0]
                why = "stop tighter than min ATR" if why.startswith("stop ") and "tighter" in why else why
                why = "setup quality too low" if why.startswith("setup quality") else why
                why = "risk gate: " + r["why"].split(": ", 1)[1].split(" ")[0] if why.startswith("risk gate") else why
                rejections[why] = rejections.get(why, 0) + 1
        for t in res.trades:
            ent, ext = _ts(t.entry_ts), _ts(t.exit_ts)
            hold = max(1, round((ext - ent).total_seconds() / 300))
            trades.append({"sym": t.symbol, "day": session_day(ent), "exit_day": session_day(ext),
                           "side": 1 if str(getattr(t.side, "value", t.side)).lower() in ("long", "buy") else -1,
                           "qty": t.qty, "entry_price": t.entry_price, "exit_price": t.exit_price,
                           "gross": t.gross_pnl, "net": t.net_pnl, "risk": t.initial_risk_usd,
                           "spread": getattr(t, "spread_cost", 0.0) or 0.0,
                           "hold_bars": hold, "exit_reason": t.exit_reason, "exit_ts": ext.isoformat(),
                           "entry_ts": ent.isoformat()})
    return trades


def random_entries(trades, sessions, runs: int = RANDOM_RUNS, seed: int = 11, last_slot: int = LAST_ENTRY_SLOT) -> dict:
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
            k = rng.randint(FIRST_ENTRY_SLOT, last_slot)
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


def judge(trades, days, sessions, n_trials: int, pbo_value: float, last_slot: int = LAST_ENTRY_SLOT,
          equity: float = 100_000.0) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    rnd = random_entries(trades, sessions, last_slot=last_slot)
    rets = [x / equity for x in _daily(trades, days)]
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


# -- trend-day repeat (Dec 18) --------------------------------------------------------------------
REPEAT_LAST_SLOT = 72   # signal bar ending 15:30 -> entry at the 15:30 bar's open


def repeat_facts(trades, strong, days, equity: float = 100_000.0, target_pct: float = 0.001) -> dict:
    """What Nil asked about: win rate after costs vs the win rate a 2:1 trade needs, the cost share of each
    target, trades on winning vs losing days, and how often a day hit the 1% day stop."""
    n = len(trades)
    if not n:
        return {"trades": 0}
    target = target_pct * equity
    wins = [t for t in trades if t["net"] > 0]
    losses = [t for t in trades if t["net"] <= 0]
    # fees plus the spread (stop slippage stays inside the fill prices and is not split out)
    costs = [t["gross"] - t["net"] + t.get("spread", 0.0) for t in trades]
    by_day: dict[str, list] = {}
    for t in trades:
        by_day.setdefault(t["day"], []).append(t)
    day_net = {d: sum(t["net"] for t in ts) for d, ts in by_day.items()}
    good = [d for d, v in day_net.items() if v > 0]
    bad = [d for d, v in day_net.items() if v <= 0]
    strong_dates = {d for (_, d) in strong}
    stop_days = [d for d, v in day_net.items() if v <= -0.0095 * equity]
    reasons: dict[str, int] = {}
    for t in trades:
        reasons[t["exit_reason"]] = reasons.get(t["exit_reason"], 0) + 1
    avg_win = statistics.fmean(t["net"] for t in wins) if wins else 0.0
    avg_loss = statistics.fmean(t["net"] for t in losses) if losses else 0.0
    need = abs(avg_loss) / (avg_win + abs(avg_loss)) if (avg_win or avg_loss) else None
    return {
        "trades": n, "days_traded": len(by_day), "days_total": len(days),
        "trades_per_traded_day": round(n / len(by_day), 2),
        "win_rate": round(len(wins) / n, 3),
        "win_rate_needed": round(need, 3) if need is not None else None,
        "target_hits": reasons.get("profit target", 0),
        "avg_win": round(avg_win, 2), "avg_loss": round(avg_loss, 2),
        "avg_cost": round(statistics.fmean(costs), 2),
        "cost_share_of_target": round(statistics.fmean(costs) / target, 3),
        "avg_risk": round(statistics.fmean(t["risk"] for t in trades if t["risk"]), 2) if any(t["risk"] for t in trades) else 0.0,
        "avg_shares": round(statistics.fmean(t["qty"] for t in trades), 1),
        "trades_on_winning_days": round(statistics.fmean(len(by_day[d]) for d in good), 2) if good else 0.0,
        "trades_on_losing_days": round(statistics.fmean(len(by_day[d]) for d in bad), 2) if bad else 0.0,
        "winning_days": len(good), "losing_days": len(bad),
        "green_day_share": round(len(good) / len(by_day), 3),
        "days_1pct_up": sum(1 for v in day_net.values() if v >= 0.01 * equity),
        "days_hit_1pct_stop": len(stop_days),
        "stop_days_not_strong": sum(1 for d in stop_days if d not in strong_dates),
        "best_day": round(max(day_net.values()), 2), "worst_day": round(min(day_net.values()), 2),
        "max_trades_one_day": max(len(ts) for ts in by_day.values()),
        "exit_reasons": reasons,
        "strong_days_traded": len({(t["sym"], t["day"]) for t in trades} & set(strong)),
        "net_on_strong": round(sum(t["net"] for t in trades if (t["sym"], t["day"]) in strong), 2),
        "net_on_other": round(sum(t["net"] for t in trades if (t["sym"], t["day"]) not in strong), 2),
    }


def wiggle_outs(trades, bars, target_r: float) -> dict:
    """Stopped-out trades whose target price was still reached later the same day (ordinary wiggle)."""
    from datetime import datetime as _dt
    idx: dict[tuple, list] = {}
    for b in bars:
        idx.setdefault((b.symbol, session_day(b.ts)), []).append(b)
    stopped = [t for t in trades if t["exit_reason"] == "stop loss" and t["qty"] and t["risk"]]
    hit = 0
    for t in stopped:
        dist = t["risk"] / t["qty"]
        target = t["entry_price"] + t["side"] * target_r * dist
        after = _dt.fromisoformat(t["exit_ts"])
        for b in idx.get((t["sym"], t["exit_day"]), ()):
            if b.ts > after and ((t["side"] > 0 and b.high >= target) or (t["side"] < 0 and b.low <= target)):
                hit += 1
                break
    return {"stopped": len(stopped), "target_reached_later": hit,
            "share": round(hit / len(stopped), 3) if stopped else 0.0}


def run_repeat(bars_all, base: dict, files=None, rw_days: int = 750, free: bool = False, half: bool = False,
               halfstop: bool = False) -> dict:
    if halfstop:
        bars = [b for b in bars_all if b.symbol in SYMBOLS]
        days = sorted({session_day(b.ts) for b in bars})
        with index_bet_limit_off():
            r = _run_repeat(bars_all, base, files, rw_days, REPEAT_HALFSTOP, side_table=False)
            # the old 0.05% target version, re-run for comparison (already counted Dec 22; not judged)
            rej: dict = {}
            ref = run_version(bars, base, *REPEAT_HALF["half"], rejections=rej)
        sessions = _sessions(bars)
        yrs = sorted({d[:4] for d in days})
        by_year = {y: round(sum(x["net"] for x in ref if x["exit_day"][:4] == y), 2) for y in yrs}
        r["half_ref"] = {"net": round(sum(x["net"] for x in ref), 2), "trades": len(ref), "by_year": by_year,
                         "years_up": f"{sum(1 for y in yrs if by_year[y] > 0)}/{len(yrs)}",
                         "facts": repeat_facts(ref, strong_days(sessions), days, target_pct=0.0005),
                         "rejections": rej, "random": random_entries(ref, sessions, last_slot=REPEAT_LAST_SLOT),
                         "wiggle": wiggle_outs(ref, bars, 1.0)}
        for v in REPEAT_HALFSTOP:
            r["verdict"][v]["wiggle"] = wiggle_outs(r["verdict"][v]["_trades"], bars, 2.0)
        for v in REPEAT_HALFSTOP:
            r["verdict"][v].pop("_trades", None)
        return r
    if half:
        with index_bet_limit_off():
            r = _run_repeat(bars_all, base, files, rw_days, REPEAT_HALF, side_table=False, extra_trials=1)
        # Dec 22 addendum: same 'half' version with the live one-index-bet check ON, reported, not judged
        bars = [b for b in bars_all if b.symbol in SYMBOLS]
        days = sorted({session_day(b.ts) for b in bars})
        sessions = _sessions(bars)
        rej: dict = {}
        with index_bet_limit_on():
            t = run_version(bars, base, *REPEAT_HALF["half"], rejections=rej)
        yrs = sorted({d[:4] for d in days})
        by_year = {y: round(sum(x["net"] for x in t if x["exit_day"][:4] == y), 2) for y in yrs}
        r["half_limit"] = {"net": round(sum(x["net"] for x in t), 2), "trades": len(t), "by_year": by_year,
                           "years_up": f"{sum(1 for y in yrs if by_year[y] > 0)}/{len(yrs)}",
                           "facts": repeat_facts(t, strong_days(sessions), days, target_pct=0.0005),
                           "rejections": rej, "random": random_entries(t, sessions, last_slot=REPEAT_LAST_SLOT)}
        return r
    if free:
        with index_bet_limit_off():
            return _run_repeat(bars_all, base, files, rw_days, REPEAT_FREE, side_table=False)
    with index_bet_limit_on():  # registered Dec 17 while the limit was live
        return _run_repeat(bars_all, base, files, rw_days, REPEAT, side_table=True)


def _run_repeat(bars_all, base: dict, files, rw_days: int, versions: dict, side_table: bool, extra_trials: int = 0) -> dict:  # noqa: E501
    REPEAT = versions  # noqa: N806
    bars = [b for b in bars_all if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = _sessions(bars)
    strong = strong_days(sessions)
    rej = {v: {} for v in REPEAT}
    res = {v: run_version(bars, base, *spec, rejections=rej[v]) for v, spec in REPEAT.items()}
    n_trials = _n_trials(files) + len(REPEAT) + extra_trials
    p = pbo([_daily(res[v], days) for v in REPEAT])
    verdict = {v: judge(res[v], days, sessions, n_trials, p, REPEAT_LAST_SLOT) for v in REPEAT}
    for v in REPEAT:
        verdict[v]["facts"] = repeat_facts(res[v], strong, days, target_pct=TARGET_PCT.get(v, 0.001))
        verdict[v]["rejections"] = rej[v]
        if versions is REPEAT_HALFSTOP:
            verdict[v]["_trades"] = res[v]
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    rw_sessions = _sessions(rw_bars)
    gate = {}
    for v, spec in REPEAT.items():
        t = run_version(rw_bars, base, *spec)
        rr = random_entries(t, rw_sessions, last_slot=REPEAT_LAST_SLOT)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
        verdict[v]["passed"] = all(verdict[v]["checks"].values())
    # the $10k account Nil will start real money with: same rule, 0.05% = $5 risk, $10 target, no borrowing
    small = {}
    for v, (strat, ex, ov, acct) in REPEAT.items():
        r10: dict = {}
        a10 = {**_acct(SMALL_ACCOUNT), **{k: x for k, x in acct.items() if k not in ("risk_per_trade_usd", "max_notional_per_trade")},
               "risk_per_trade_usd": round(acct["risk_per_trade_usd"] * SMALL_ACCOUNT / 100_000, 2)}
        t = run_version(bars, base, strat, ex, ov, a10, equity=SMALL_ACCOUNT, rejections=r10)
        yrs = sorted({d[:4] for d in days})
        by_year = {y: round(sum(x["net"] for x in t if x["exit_day"][:4] == y), 2) for y in yrs}
        small[v] = {"net": round(sum(x["net"] for x in t), 2), "trades": len(t), "by_year": by_year,
                    "years_up": f"{sum(1 for y in yrs if by_year[y] > 0)}/{len(yrs)}",
                    "facts": repeat_facts(t, strong, days, SMALL_ACCOUNT, TARGET_PCT.get(v, 0.001)), "rejections": r10,
                    "random": random_entries(t, sessions, last_slot=REPEAT_LAST_SLOT)}
    # side table (Nil: "it can be across any of the instruments"): same versions on the other 5 ETFs
    side = {}
    for g, syms in (OTHER_GROUPS.items() if side_table else ()):
        gb = [b for b in bars_all if b.symbol in syms]
        if not gb:
            continue
        gdays = sorted({session_day(b.ts) for b in gb})
        gs = strong_days(_sessions(gb))
        for v, (strat, ex, ov, acct) in REPEAT.items():
            t = run_version(gb, base, strat, ex, ov, acct, group=g, symbols=syms)
            for sym in syms:
                ts = [x for x in t if x["sym"] == sym]
                yrs = sorted({d[:4] for d in gdays})
                up = sum(1 for y in yrs if sum(x["net"] for x in ts if x["exit_day"][:4] == y) > 0)
                f = repeat_facts(ts, {k: s for k, s in gs.items() if k[0] == sym}, gdays)
                side.setdefault(sym, {})[v] = {"net": round(sum(x["net"] for x in ts), 2), "trades": len(ts),
                                               "years_up": f"{up}/{len(yrs)}", "win_rate": f.get("win_rate", 0.0),
                                               "win_rate_needed": f.get("win_rate_needed"),
                                               "cost_share_of_target": f.get("cost_share_of_target", 0.0)}
    return {"years": sorted({d[:4] for d in days}), "pbo": round(p, 3), "n_trials": n_trials,
            "verdict": verdict, "random_walk": gate, "strong_days_total": len(strong), "other_etfs": side,
            "small_account": small}


def _pct(x) -> str:
    return "-" if x is None else f"{x:.0%}"


def _facts_row(k, f) -> str:
    if not f.get("trades"):
        return f"| {k} | 0 | | | | | | | | | | | | | |"
    return (f"| {k} | {f['days_traded']} of {f['days_total']} | {f['trades_per_traded_day']:.1f} | {f['max_trades_one_day']} | "
            f"{_pct(f['win_rate'])} | {_pct(f['win_rate_needed'])} | {_usd(f['avg_win'])} | {_usd(f['avg_loss'])} | "
            f"{_usd(f['avg_cost'])} | {f['cost_share_of_target']:.0%} | "
            f"{f['trades_on_winning_days']:.1f} / {f['trades_on_losing_days']:.1f} | {f.get('green_day_share', 0):.0%} | {f['days_1pct_up']} | "
            f"{f['days_hit_1pct_stop']} ({f['stop_days_not_strong']}) | {_usd(f['best_day'])} / {_usd(f['worst_day'])} |")


FACTS_HEAD = ["| Version | Days traded | Trades a traded day | Most in a day | Win rate | Win rate needed | Avg win | Avg loss | "
              "Cost a trade | Cost share of target | Trades on winning / losing days | Traded days green | Days +1% | Days at the 1% stop (not strong) | Best / worst day |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]


def _rej(d: dict, top: int = 6) -> str:
    return ", ".join(f"{k} {n}" for k, n in sorted(d.items(), key=lambda z: -z[1])[:top]) or "none"


def report_repeat(r: dict, stamp: str) -> str:
    v = r["verdict"]
    REPEAT = list(v)  # noqa: N806
    passed = [k for k in REPEAT if v[k]["passed"]]
    free = REPEAT[0].startswith("free")
    half = REPEAT[0] == "half"
    halfstop = REPEAT[0] == "tight_many"
    if halfstop:
        L = [f"# Trend-day repeat with the stop at half the distance and a 0.05% target: history test ({stamp})", "",
             f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
             "with settings v5 except, in memory: price stop at half the rule's distance, risk 0.025% of the account "
             "($25) so the size matches the 0.05% test, fixed target 2R (0.05%, $50, the same target price), "
             "minimum stop 0.25 ATR, one-index-bet lesson off. tight_many: up to 30 trades a day; tight_one: the "
             "day's first trade only. The cost check (skip if costs > 10% of the risk) now means over $2.50. "
             "Rule and pass rules written first: knowledge-base/strategies/trend_repeat_halfstop/README.md.", ""]
    elif half:
        L = [f"# Trend-day repeat with a 0.05% target, and one trade a day (0.05% risk, both ways): history test ({stamp})", "",
             f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
             "with settings v5 except: risk 0.05% of the account ($50), stop never moves, one-index-bet lesson off in "
             "memory. half: target 1R (0.05%, $50), up to 30 trades a day. half_one: target 1R, the day's first trade "
             "only. full_one: target 2R (0.1%, $100), the day's first trade only. One fresh $100,000 account a year; "
             "spread, fees, fill buffer and stop slippage counted. Rule and pass rules written first: "
             "knowledge-base/strategies/trend_repeat_half/README.md.", ""]
    else:
        L = [f"# Trend-day repeat{' without the one-index-bet limit' if free else ''} (0.1% targets, 0.05% risk, both ways): history test ({stamp})", "",
         f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
         "with settings v5 except: risk 0.05% of the account ($50), fixed target 2R (0.1%, $100), stop never moves, "
         "up to 30 trades a day (the code's hard cap). One fresh $100,000 account a year; spread, fees, fill buffer "
         "and stop slippage counted. Rule and pass rules written first: knowledge-base/strategies/"
         + ("trend_repeat_free/README.md (the one-index-bet lesson switched off in memory)." if free else "trend_repeat/README.md."), ""]
    L += [
         "## Verdict", "",
         f"PASSED: {', '.join(passed)}." if passed else "FAILED: no version passed every check. The rule stays off; no re-tuning.", "",
         f"PBO across the {len(REPEAT)} versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "| Version | Net | Trades | Win rate | Avg trade | Years up | Beat random | Deflated Sharpe | Random-walk gate | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for k in REPEAT:
        x = v[k]
        b = x["random"]["beat"]
        L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | {x['years_up']} | "
                 f"{'-' if b is None else f'{b:.0%}'} | {x['deflated_sharpe']:.2f} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | {'yes' if x['passed'] else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(REPEAT) + " |", "|---|" + "---|" * len(REPEAT)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in REPEAT) + " |")
    L += ["", "## What Nil asked about ($100,000 account)", "",
          "Win rate needed = the break-even win rate for the actual average win and loss after costs "
          "(33% if a win were exactly twice a loss).", ""] + FACTS_HEAD
    L += [_facts_row(k, v[k]["facts"]) for k in REPEAT]
    L += ["", "Signals the engine turned down: " + "; ".join(f"{k}: {_rej(v[k]['rejections'])}" for k in REPEAT) + "."]
    if halfstop:
        L += ["", "## Tight stop: wiggle-outs, cost share of the risk, and the old 0.05% test re-run", "",
              "Wiggle-outs = stopped-out trades whose target price was still reached later the same day.", "",
              "| Version | Net | Trades | Years up | Beat random | Stopped out | Target reached later | Cost share of the risk |",
              "|---|---|---|---|---|---|---|---|"]
        rows = [(k, v[k], 25.0) for k in REPEAT] + ([("half_ref (old stop, $50 risk)", r["half_ref"], 50.0)] if r.get("half_ref") else [])
        for k, x, risk in rows:
            b = x["random"]["beat"]
            w = x.get("wiggle", {})
            f = x.get("facts", {})
            L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['years_up']} | {'-' if b is None else f'{b:.0%}'} | "
                     f"{w.get('stopped', 0)} | {w.get('target_reached_later', 0)} ({w.get('share', 0):.0%}) | "
                     f"{(f.get('avg_cost', 0) / risk):.0%} |")
        if r.get("half_ref"):
            L += ["", "Old 0.05% test, re-run:", ""] + FACTS_HEAD + [_facts_row("half_ref", r["half_ref"]["facts"])]
    hl = r.get("half_limit")
    if hl:
        b = hl["random"]["beat"]
        h = v.get("half", {})
        L += ["", "## How much the one-index-bet limit changes 'half' (reported, not judged)", "",
              "| Version | Net | Trades | Years up | Beat random |", "|---|---|---|---|---|",
              f"| half (no limit, judged) | {_usd(h.get('net', 0))} | {h.get('trades', 0)} | {h.get('years_up', '-')} | "
              f"{'-' if h.get('random', {}).get('beat') is None else format(h['random']['beat'], '.0%')} |",
              f"| half_limit (live limit on) | {_usd(hl['net'])} | {hl['trades']} | {hl['years_up']} | {'-' if b is None else f'{b:.0%}'} |",
              ""] + FACTS_HEAD + [_facts_row("half_limit", hl["facts"])]
        L += ["", "Signals the engine turned down with the limit on: " + _rej(hl["rejections"]) + "."]
    sm = r.get("small_account", {})
    if sm:
        L += ["", "## The $10,000 account (same % risk and targets as above, notional capped at $10,000)", "",
              "| Version | Net | Trades | Years up | Beat random |", "|---|---|---|---|---|"]
        for k, x in sm.items():
            b = x["random"]["beat"]
            L.append(f"| {k} | {_usd(x['net'])} | {x['trades']} | {x['years_up']} | {'-' if b is None else f'{b:.0%}'} |")
        L += [""] + FACTS_HEAD + [_facts_row(k, x["facts"]) for k, x in sm.items()]
        L += ["", "Average shares a trade: " + ", ".join(f"{k} {x['facts'].get('avg_shares', 0)}" for k, x in sm.items()) + ".",
              "Signals the engine turned down: " + "; ".join(f"{k}: {_rej(x['rejections'])}" for k, x in sm.items()) + "."]
    L += ["", "## Strong trend days (open to close 1%+, close in the outer fifth)", "",
          f"Index ETF-days that were strong trend days: {r['strong_days_total']}.", "",
          "| Version | Strong ETF-days traded | Net on them | Net on other days | Exits |", "|---|---|---|---|---|"]
    for k in REPEAT:
        f = v[k]["facts"]
        if f.get("trades"):
            ex = ", ".join(f"{a} {b}" for a, b in sorted(f["exit_reasons"].items(), key=lambda z: -z[1]))
            L.append(f"| {k} | {f['strong_days_traded']} | {_usd(f['net_on_strong'])} | {_usd(f['net_on_other'])} | {ex} |")
    L += ["", "## The other five ETFs (side table, no luck checks)", "",
          "| ETF | Version | Net | Trades | Years up | Win rate | Win rate needed | Cost share of target |",
          "|---|---|---|---|---|---|---|---|"]
    for sym, vs in r.get("other_etfs", {}).items():
        for k, x in vs.items():
            L.append(f"| {sym} | {k} | {_usd(x['net'])} | {x['trades']} | {x['years_up']} | {_pct(x['win_rate'])} | "
                     f"{_pct(x['win_rate_needed'])} | {x['cost_share_of_target']:.0%} |")
    L += ["", "## Random-walk gate", "", "| Version | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        b = g["random"]["beat"]
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {'-' if b is None else f'{b:.0%}'} | {'yes' if g['ok'] else 'no'} |")
    L += ["", "The risk per trade, the $150 hard cap, the 12-trade daily setting, the 1% day stop and the 10% halt "
          "are Nil's rules; this test changes them only in memory and nothing goes live without his signature."]
    return "\n".join(L) + "\n"

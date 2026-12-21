"""History test of the late open fade on trading-range days (strategies/open_fade_late.py), design years only.

Candidate 7 on the senior expert's third ranked list (Dec 21 2026). The rule, its two versions and the
pass rules were written and committed before this test existed:
knowledge-base/strategies/open_fade_late/README.md. Nothing here changes them after a result.

SPY, QQQ, IWM through the live engine (settings v5), risk 0.05% of the account, fixed stop, one fresh
$100,000 account a year. The locked 2025-2026 years are not read. Only the ``rule`` version can pass;
``close`` (same entries held to 15:55) is the control that feeds PBO. One trial only: if it fails, the
open-as-a-magnet idea is closed (senior expert, Dec 21).
"""

from __future__ import annotations

import json
import random
import statistics
from datetime import date

from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..lab import lab_params
from ..review.ladder import DSR_MIN, PBO_MAX, RANDOM_MIN_BEAT, WF_MIN_WIN, deflated_sharpe, pbo
from ..strategies import open_fade_late  # noqa: F401  (registers the two strategies)
from ..universe import round_trip_cost_per_share
from . import trend_test as tt
from .chop_test import vol_shock_walk
from .vault import assert_design

TITLE = "Late test of the open on trading-range days"
FILE_PREFIX = "open-fade-late"
SHORTCODE = "OFL"
SYMBOLS = ["SPY", "QQQ", "IWM"]
VERSIONS = {"rule": "open_fade_late", "close": "open_fade_late_close"}
CONTROL = "close"                # reported and used for PBO; can never pass
FIRST_SLOT, LAST_SLOT_ENTRY, LAST_SLOT = 55, 73, 77   # random entries 14:05-15:35; 15:55 bar is 77
MIN_TRADES = 300
TICK = 0.01
EQUITY = 100_000.0
ACCOUNT = tt._acct(EQUITY)       # risk 0.05% of the account
EXITS = tt.FIXED                 # stop never moves; no breakeven, trail, giveback or lock; no R target


def run_version(bars, base: dict, strat: str) -> list[dict]:
    """tt.run_version with the same engine call, plus each trade's entry slot (for the same-bar test)."""
    p = lab_params(base, tt.GROUP, strat, exits=EXITS)
    p["account"] = {**p["account"], **ACCOUNT}
    trades = []
    for _, yb in sorted(tt._by_year(bars).items()):
        res = run_backtest(yb, p, start_equity=EQUITY, symbols=SYMBOLS)
        for t in res.trades:
            ent, ext = tt._ts(t.entry_ts), tt._ts(t.exit_ts)
            hold = max(1, round((ext - ent).total_seconds() / 300))
            trades.append({"sym": t.symbol, "day": session_day(ent), "exit_day": session_day(ext),
                           "side": 1 if str(getattr(t.side, "value", t.side)).lower() in ("long", "buy") else -1,
                           "qty": t.qty, "entry_price": t.entry_price, "exit_price": t.exit_price,
                           "gross": t.gross_pnl, "net": t.net_pnl, "risk": t.initial_risk_usd,
                           "spread": getattr(t, "spread_cost", 0.0) or 0.0,
                           "hold_bars": hold, "exit_reason": t.exit_reason, "exit_ts": ext.isoformat(),
                           "entry_slot": tt._slot(ent)})
    return trades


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


def _mirror_net(t, s, use_target: bool) -> float | None:
    """The same trade the other way: same entry bar and price, stop the same distance on the other side,
    target (rule version) the same distance the other way, checked at bar closes and out at the next
    open; otherwise out at the 15:55 bar's open. Same shares, same costs. No stop slippage (so the
    mirror is if anything flattered, which makes the test harder for the rule)."""
    k = t.get("entry_slot")
    if k is None or not 0 <= k <= LAST_SLOT or s[k] is None or not t["qty"]:
        return None
    d, e, q = t["side"], t["entry_price"], t["qty"]
    sd = max(TICK, t["risk"] / q - round_trip_cost_per_share(t["sym"], e)) if t["risk"] else None
    if sd is None:
        return None
    w = -d
    stop = e - w * sd
    tgt = None
    if use_target and s[0] is not None:
        tgt = e - (s[0].open - e)          # the 09:30 open reflected through the entry price
    px_out = None
    for j in range(k, LAST_SLOT):
        b = s[j]
        if b is None:
            continue
        if j > k and (b.open - stop) * w <= 0:
            px_out = b.open                # opened through the stop
            break
        if (b.low <= stop) if w > 0 else (b.high >= stop):
            px_out = stop
            break
        if tgt is not None and ((b.close >= tgt) if w > 0 else (b.close <= tgt)):
            nxt = s[j + 1]
            px_out = nxt.open if nxt is not None else b.close
            break
    if px_out is None:
        last = s[LAST_SLOT] if s[LAST_SLOT] is not None else next((x for x in reversed(s) if x is not None), None)
        px_out = last.open if last is s[LAST_SLOT] else last.close
    return w * (px_out - e) * q - (t["gross"] - t["net"])



def random_way_same_bars(trades, sessions, use_target: bool, runs: int = tt.RANDOM_RUNS, seed: int = 13) -> dict:
    """Senior's falsifier: random direction at the same bars and geometry. Each draw keeps every trade's
    entry bar, stop distance and target distance and flips a coin for the way: heads = the trade as the
    engine took it, tails = its mirror. The rule must beat at least 95% of 200 draws."""
    cand = round(sum(t["net"] for t in trades), 2)
    pairs = []
    for t in trades:
        s = sessions.get((t["sym"], t["day"]))
        m = _mirror_net(t, s, use_target) if s is not None else None
        pairs.append((t["net"], t["net"] if m is None else m))
    if not pairs:
        return {"runs": 0, "beat": None, "candidate_net": cand}
    rng = random.Random(seed)
    nets = [sum(p[rng.randint(0, 1)] for p in pairs) for _ in range(runs)]
    return {"runs": len(nets), "beat": round(sum(1 for n in nets if n < cand) / len(nets), 3),
            "candidate_net": cand, "random_median": round(statistics.median(nets), 2),
            "mirror_net": round(sum(p[1] for p in pairs), 2)}


def _bps(trades) -> float:
    x = [t["net"] / (t["qty"] * t["entry_price"]) * 1e4 for t in trades if t["qty"] and t["entry_price"]]
    return round(statistics.fmean(x), 2) if x else 0.0


def facts(trades) -> dict:
    if not trades:
        return {}
    wins = [t["net"] for t in trades if t["net"] > 0]
    losses = [t["net"] for t in trades if t["net"] <= 0]
    costs = [t["gross"] - t["net"] for t in trades]
    risks = [t["risk"] for t in trades if t["risk"]]
    by_sym, sides, reasons = {}, {}, {}
    for t in trades:
        by_sym[t["sym"]] = round(by_sym.get(t["sym"], 0.0) + t["net"], 2)
        w = "long" if t["side"] > 0 else "short"
        sides[w] = round(sides.get(w, 0.0) + t["net"], 2)
        r = str(t["exit_reason"]).split(" (")[0]
        reasons[r] = reasons.get(r, 0) + 1
    stops = sum(1 for t in trades if "stop" in str(t["exit_reason"]).lower())
    return {"avg_win": round(statistics.fmean(wins), 2) if wins else 0.0,
            "avg_loss": round(statistics.fmean(losses), 2) if losses else 0.0,
            "avg_cost": round(statistics.fmean(costs), 2),
            "cost_share_of_risk": round(statistics.fmean(costs) / statistics.fmean(risks), 3) if risks else None,
            "stop_share": round(stops / len(trades), 3), "by_etf": by_sym, "by_side": sides,
            "exit_reasons": reasons}


def judge(trades, days, sessions, n_trials: int, pbo_value: float, use_target: bool) -> dict:
    years = sorted({d[:4] for d in days})
    by_year = {y: round(sum(t["net"] for t in trades if t["exit_day"][:4] == y), 2) for y in years}
    up = sum(1 for v in by_year.values() if v > 0)
    net = round(sum(t["net"] for t in trades), 2)
    bps = _bps(trades)
    rnd = random_entries(trades, sessions)
    way = random_way_same_bars(trades, sessions, use_target)
    dsr = deflated_sharpe([x / EQUITY for x in tt._daily(trades, days)], n_trials)
    checks = {"net": net > 0, "net_bps": bps > 0, "years": bool(years) and up / len(years) >= WF_MIN_WIN,
              "beat_random": rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT,
              "beat_random_way_same_bars": way["beat"] is not None and way["beat"] >= RANDOM_MIN_BEAT,
              "pbo": pbo_value < PBO_MAX, "deflated_sharpe": dsr >= DSR_MIN,
              "min_trades": len(trades) >= MIN_TRADES}
    wins = sum(1 for t in trades if t["net"] > 0)
    desk_bar = net > 0 and rnd["beat"] is not None and rnd["beat"] >= RANDOM_MIN_BEAT
    return {"net": net, "net_bps": bps, "trades": len(trades),
            "win_rate": round(wins / len(trades), 3) if trades else 0.0,
            "avg_trade": round(net / len(trades), 2) if trades else 0.0, "by_year": by_year,
            "years_up": f"{up}/{len(years)}", "random": rnd, "random_way": way, "deflated_sharpe": round(dsr, 3),
            "checks": checks, "desk_bar": desk_bar, "facts": facts(trades)}


def run(bars, base: dict, files=None, rw_days: int = 750) -> dict:
    bars = [b for b in bars if b.symbol in SYMBOLS]
    days = sorted({session_day(b.ts) for b in bars})
    assert_design(days)
    sessions = tt._sessions(bars)
    res = {v: run_version(bars, base, s) for v, s in VERSIONS.items()}
    n_trials = tt._n_trials(files) + len(VERSIONS)
    p = pbo([tt._daily(res[v], days) for v in VERSIONS])
    verdict = {v: judge(res[v], days, sessions, n_trials, p, use_target=v != CONTROL) for v in VERSIONS}
    rw_bars = vol_shock_walk(SYMBOLS, date(2001, 1, 2), rw_days)
    rw_sessions = tt._sessions(rw_bars)
    gate = {}
    for v, s in VERSIONS.items():
        t = tt.run_version(rw_bars, base, s, EXITS, account=ACCOUNT)
        rr = random_entries(t, rw_sessions)
        gate[v] = {"trades": len(t), "net": round(sum(x["net"] for x in t), 2), "random": rr,
                   "ok": not (rr["beat"] is not None and rr["beat"] >= RANDOM_MIN_BEAT)}
        verdict[v]["checks"]["random_walk_gate"] = gate[v]["ok"]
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


def _pct(b) -> str:
    return "-" if b is None else f"{b:.0%}"


def report(r: dict, stamp: str) -> str:
    v = r["verdict"]
    rule = v["rule"]
    L = [f"# {TITLE}: history test ({stamp})", "",
         f"SPY, QQQ, IWM, design years {r['years'][0]}-{r['years'][-1]} (2025-2026 locked, not read). Live engine "
         "with settings v5, risk 0.05% of the account ($50 on $100,000), fixed stop, target the 09:30 open at bar "
         "closes, one fresh $100,000 account a year, spread, fees and stop slippage counted. Rule and pass rules "
         "written first: knowledge-base/strategies/open_fade_late/README.md. Candidate 7 on the senior expert's "
         "Dec 21 ranked list. One trial only: a fail closes the open-as-a-magnet idea.", "",
         "## Verdict", "",
         "PASSED: the rule version passed every check." if rule["passed"]
         else "FAILED: the rule version did not pass every check. The rule stays off; no re-tuning; the open-as-a-magnet idea is closed.", "",
         f"desk_bar (rule net > 0 AND beat random >= 95%; the combined desk's joining test, not a pass rule): "
         f"{'yes' if rule['desk_bar'] else 'no'}.", "",
         f"PBO across the 2 versions: {r['pbo']:.2f} (needs under {PBO_MAX}). Only the rule version can pass; close "
         f"is the control. Trials counted for deflated Sharpe: {r['n_trials']}.", "",
         "Failed checks (rule): " + (", ".join(k for k, ok in rule["checks"].items() if not ok) or "none") + ".", "",
         "| Version | Net | Net bps/trade | Trades | Win rate | Avg trade | Years up | Beat random | Beat random way, same bars | Deflated Sharpe | Random-walk gate | Pass |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        x = v[k]
        L.append(f"| {k} | {_usd(x['net'])} | {x['net_bps']:.1f} | {x['trades']} | {x['win_rate']:.0%} | {_usd(x['avg_trade'])} | "
                 f"{x['years_up']} | {_pct(x['random']['beat'])} | {_pct(x['random_way']['beat'])} | {x['deflated_sharpe']:.2f} | "
                 f"{'ok' if x['checks']['random_walk_gate'] else 'FAIL'} | {'yes' if x['passed'] else 'no'} |")
    L += ["", "## Net by year", "", "| Year | " + " | ".join(VERSIONS) + " |", "|---|" + "---|" * len(VERSIONS)]
    for y in r["years"]:
        L.append(f"| {y} | " + " | ".join(_usd(v[k]["by_year"].get(y, 0)) for k in VERSIONS) + " |")
    L += ["", "## Facts", "", "| Version | Avg win | Avg loss | Avg cost | Cost / risk | Stops hit | Net by ETF | Net by way | Exits |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k in VERSIONS:
        f = v[k]["facts"]
        if not f:
            L.append(f"| {k} | - | - | - | - | - | - | - | - |")
            continue
        etf = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_etf"].items()))
        way = ", ".join(f"{s} {_usd(n)}" for s, n in sorted(f["by_side"].items()))
        ex = ", ".join(f"{r_} {n}" for r_, n in sorted(f["exit_reasons"].items(), key=lambda z: -z[1]))
        cs = "-" if f["cost_share_of_risk"] is None else f"{f['cost_share_of_risk']:.0%}"
        L.append(f"| {k} | {_usd(f['avg_win'])} | {_usd(f['avg_loss'])} | {_usd(f['avg_cost'])} | {cs} | "
                 f"{f['stop_share']:.0%} | {etf} | {way} | {ex} |")
    L += ["", "## Random-walk gate", "", "| Version | Trades | Net | Beat random | OK |", "|---|---|---|---|---|"]
    for k, g in r["random_walk"].items():
        L.append(f"| {k} | {g['trades']} | {_usd(g['net'])} | {_pct(g['random']['beat'])} | {'yes' if g['ok'] else 'no'} |")
    return "\n".join(L) + "\n"

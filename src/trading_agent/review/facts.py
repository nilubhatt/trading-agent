"""Facts: the numbers the review agents may cite, computed in plain code.

Before the agents run, ``build_facts`` turns the recent trades and bars into one flat table of
named numbers (``metrics``) and one table of trades (``trades``, keyed ``YYYY-MM-DD#n``). The
agents see this table in their packet. Every proposal must cite entries from it, and the
validator checks each citation against the same table. A proposal that quotes a number that
is not there, or gets it wrong, is thrown out before it is tested. This is the main guard
against an agent inventing evidence.

Metric keys
-----------
live.<window>.<scope>.<name>    from real paper trades over the last ``window`` sessions
bt.<scope>.<name>               backtest of the CURRENT settings over the recent bar window
bh.<window>.<symbol>            buy-and-hold of that symbol on BENCHMARK_CAPITAL_USD, live window
<scope> is ``account``, ``group.<group>``, ``symbol.<SYM>`` or ``strategy.<name>``.
<name> is one of trades, net_pnl, win_rate, avg_win, avg_loss, profit_factor, spread_paid,
max_drawdown (bt only), buy_and_hold (group/symbol), exits.<reason>.
"""

from __future__ import annotations

import json
from collections import defaultdict

from ..backtest import data
from ..backtest.metrics import summarize
from ..backtest.simulator import run_backtest
from ..clock import session_day
from ..universe import BENCHMARK_CAPITAL_USD, GROUPS, group_of

LIVE_WINDOW = 10


def _slug(reason: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in reason.lower()).strip("_")


def _stats(trades: list[dict]) -> dict:
    wins = [t["net_pnl"] for t in trades if t["net_pnl"] > 0]
    losses = [t["net_pnl"] for t in trades if t["net_pnl"] <= 0]
    out = {
        "trades": len(trades),
        "net_pnl": round(sum(t["net_pnl"] for t in trades), 2),
        "win_rate": round(len(wins) / len(trades), 3) if trades else 0.0,
        "avg_win": round(sum(wins) / len(wins), 2) if wins else 0.0,
        "avg_loss": round(sum(losses) / len(losses), 2) if losses else 0.0,
        "profit_factor": round(sum(wins) / -sum(losses), 2) if losses and sum(losses) < 0 else None,
        "spread_paid": round(sum(t.get("spread_cost", 0.0) for t in trades), 2),
    }
    exits: dict[str, int] = defaultdict(int)
    for t in trades:
        exits[_slug(t["exit_reason"])] += 1
    for k, v in exits.items():
        out[f"exits.{k}"] = v
    return out


def _put(metrics: dict, prefix: str, stats: dict) -> None:
    for k, v in stats.items():
        if v is not None:
            metrics[f"{prefix}.{k}"] = v


def decision_summary(dec: dict) -> dict:
    """The few numbers behind a trade that the review agents need, kept small."""
    e, x = dec.get("entry") or {}, dec.get("exit") or {}
    sz = e.get("sizing") or {}
    return {k: v for k, v in {
        "signal": e.get("signal"), "quality": e.get("quality"), "atr": e.get("atr"), "vwap": e.get("vwap"),
        "movement": e.get("movement"), "morning_bias": e.get("morning_bias"), "trend": e.get("trend"),
        "regime": e.get("regime"), "stop_atr": sz.get("stop_atr"), "risk_usd": sz.get("risk_usd"),
        "spread_round_trip_usd": sz.get("spread_round_trip_usd"),
        "slippage_vs_estimate": (e.get("fill") or {}).get("vs_estimate"),
        "stop_moves": len(dec.get("stop_moves") or []), "best_unrealized_usd": x.get("best_unrealized_usd"),
        "r_multiple": x.get("r_multiple"), "gain_locked": x.get("gain_locked"),
    }.items() if v not in (None, {}, "")}


def build_facts(files, day: str, params: dict, bars=None, live_window: int = LIVE_WINDOW) -> dict:
    metrics: dict[str, float] = {}
    trade_table: dict[str, dict] = {}

    days = sorted(p.split("/")[-1][:-5] for p in files.list("data/trades")
                  if p.endswith(".json") and p.split("/")[-1][:-5] <= day)[-live_window:]
    live: list[dict] = []
    for d in days:
        for i, t in enumerate(json.loads(files.read(f"data/trades/{d}.json") or "[]"), start=1):
            ref = f"{d}#{i}"
            trade_table[ref] = {k: t.get(k) for k in ("symbol", "side", "qty", "strategy", "entry_ts",
                                                      "entry_price", "exit_price", "net_pnl", "exit_reason",
                                                      "entry_reason", "initial_risk_usd")}
            if d == day and t.get("decision"):
                trade_table[ref]["decision"] = decision_summary(t["decision"])
            live.append(t)
    w = f"live.{len(days)}d"
    _put(metrics, f"{w}.account", _stats(live))
    for g, syms in GROUPS.items():
        _put(metrics, f"{w}.group.{g}", _stats([t for t in live if t["symbol"] in syms]))
    for sym in sorted({t["symbol"] for t in live}):
        _put(metrics, f"{w}.symbol.{sym}", _stats([t for t in live if t["symbol"] == sym]))
    for strat in sorted({t["strategy"] for t in live}):
        _put(metrics, f"{w}.strategy.{strat}", _stats([t for t in live if t["strategy"] == strat]))

    # Buy-and-hold per symbol over the live window, from the stored minute bars.
    first: dict[str, float] = {}
    last: dict[str, float] = {}
    for d in days:
        for b in data.csv_to_bars(files.read(f"data/bars/1min/{d}.csv") or ""):
            first.setdefault(b.symbol, b.open)
            last[b.symbol] = b.close
    for sym in sorted(first):
        if sym in last and first[sym]:
            metrics[f"bh.{len(days)}d.{sym}"] = round(BENCHMARK_CAPITAL_USD * (last[sym] / first[sym] - 1), 2)

    # Backtest of the current settings on the recent bar window (more trades than live, early on).
    bt_days = 0
    if bars:
        res = run_backtest(bars, params)
        s = summarize(res)
        bt_days = s["days"]
        for k in ("trades", "net_pnl", "win_rate", "avg_win", "avg_loss", "profit_factor", "max_drawdown",
                  "spread_paid", "spy_buy_and_hold"):
            if s.get(k) is not None:
                metrics[f"bt.account.{k}"] = s[k]
        for g, b in s["by_group"].items():
            for k in ("trades", "net_pnl", "win_rate", "profit_factor", "spread_paid", "buy_and_hold"):
                if b.get(k) is not None:
                    metrics[f"bt.group.{g}.{k}"] = b[k]
        for sym, b in s["by_symbol"].items():
            for k in ("trades", "net_pnl", "win_rate", "profit_factor", "buy_and_hold"):
                if b.get(k) is not None:
                    metrics[f"bt.symbol.{sym}.{k}"] = b[k]
        for reason, n in s["exits"].items():
            metrics[f"bt.account.exits.{_slug(reason)}"] = n

    return {"day": day, "live_sessions": days, "backtest_sessions": bt_days,
            "metrics": dict(sorted(metrics.items())), "trades": trade_table}


def group_of_symbol(sym: str) -> str:
    return group_of(sym)

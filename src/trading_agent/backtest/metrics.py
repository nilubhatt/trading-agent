"""Summary statistics for a backtest or a stretch of live days."""

from __future__ import annotations

from collections import defaultdict

from ..universe import BENCHMARK_CAPITAL_USD, GROUPS, PORTFOLIO_BENCHMARK, group_of


def max_drawdown(equity_curve: list[float]) -> float:
    peak, worst = float("-inf"), 0.0
    for e in equity_curve:
        peak = max(peak, e)
        worst = min(worst, e - peak)
    return round(-worst, 2)


def buy_and_hold(daily: list[dict], symbol: str, capital: float) -> float | None:
    """Dollars made holding ``capital`` of ``symbol`` from the first session's open to the last close."""
    first = next((d["prices"][symbol][0] for d in daily if symbol in d.get("prices", {})), None)
    last = next((d["prices"][symbol][1] for d in reversed(daily) if symbol in d.get("prices", {})), None)
    if not first or not last:
        return None
    return round(capital * (last / first - 1), 2)


def _block(trades: list) -> dict:
    net = round(sum(t.net_pnl for t in trades), 2)
    wins = [t.net_pnl for t in trades if t.net_pnl > 0]
    losses = [t.net_pnl for t in trades if t.net_pnl <= 0]
    gross_loss = -sum(losses)
    return {
        "trades": len(trades),
        "net_pnl": net,
        "win_rate": round(len(wins) / len(trades), 3) if trades else 0.0,
        "profit_factor": round(sum(wins) / gross_loss, 2) if gross_loss else None,
        "spread_paid": round(sum(t.spread_cost for t in trades), 2),
    }


def per_instrument(result) -> tuple[dict, dict]:
    """Each traded symbol vs buy-and-hold of that symbol, and each group vs its symbols' buy-and-hold.

    Buy-and-hold uses ``BENCHMARK_CAPITAL_USD`` per symbol (the most one trade may hold), so
    "beat" means the strategy made more on that instrument than simply owning it.
    """
    traded = set(result.meta.get("symbols", [])) | {t.symbol for t in result.trades}
    by_symbol: dict[str, dict] = {}
    for sym in sorted(traded):
        block = _block([t for t in result.trades if t.symbol == sym])
        bh = buy_and_hold(result.daily, sym, BENCHMARK_CAPITAL_USD)
        block.update({"group": group_of(sym), "buy_and_hold": bh,
                      "beat_buy_and_hold": (block["net_pnl"] > bh) if bh is not None else None})
        by_symbol[sym] = block
    by_group: dict[str, dict] = {}
    for g, syms in GROUPS.items():
        in_g = [s for s in syms if s in by_symbol]
        if not in_g:
            continue
        block = _block([t for t in result.trades if t.symbol in in_g])
        bhs = [by_symbol[s]["buy_and_hold"] for s in in_g if by_symbol[s]["buy_and_hold"] is not None]
        bh = round(sum(bhs), 2) if bhs else None
        block.update({"symbols": in_g, "buy_and_hold": bh,
                      "beat_buy_and_hold": (block["net_pnl"] > bh) if bh is not None else None})
        by_group[g] = block
    return by_symbol, by_group


def summarize(result) -> dict:
    trades = result.trades
    daily = result.daily
    net = round(sum(t.net_pnl for t in trades), 2)
    wins = [t.net_pnl for t in trades if t.net_pnl > 0]
    losses = [t.net_pnl for t in trades if t.net_pnl <= 0]
    gross_win, gross_loss = sum(wins), -sum(losses)
    curve = [result.start_equity] + [d["equity"] for d in daily]

    spy_bh = buy_and_hold(daily, PORTFOLIO_BENCHMARK, result.start_equity)
    if spy_bh is None:  # older results without per-symbol prices
        spy = [d["spy_close"] for d in daily if d.get("spy_close")]
        spy_bh = round(result.start_equity * (spy[-1] / spy[0] - 1), 2) if len(spy) >= 2 else None
    by_symbol, by_group = per_instrument(result)

    months: dict[str, float] = defaultdict(float)
    for d in daily:
        months[d["day"][:7]] += d["pnl"]

    by_strategy: dict[str, dict] = defaultdict(lambda: {"trades": 0, "net_pnl": 0.0})
    for t in trades:
        by_strategy[t.strategy]["trades"] += 1
        by_strategy[t.strategy]["net_pnl"] = round(by_strategy[t.strategy]["net_pnl"] + t.net_pnl, 2)

    by_exit: dict[str, int] = defaultdict(int)
    for t in trades:
        by_exit[t.exit_reason] += 1

    return {
        "days": len(daily),
        "trades": len(trades),
        "net_pnl": net,
        "avg_per_day": round(net / len(daily), 2) if daily else 0.0,
        "win_rate": round(len(wins) / len(trades), 3) if trades else 0.0,
        "avg_win": round(gross_win / len(wins), 2) if wins else 0.0,
        "avg_loss": round(-gross_loss / len(losses), 2) if losses else 0.0,
        "profit_factor": round(gross_win / gross_loss, 2) if gross_loss else None,
        "max_drawdown": max_drawdown(curve),
        "spread_paid": round(sum(t.spread_cost for t in trades), 2),
        "fees_paid": round(sum(t.fees for t in trades), 2),
        "spy_buy_and_hold": spy_bh,
        "beat_spy": (net > spy_bh) if spy_bh is not None else None,
        "monthly": {k: round(v, 2) for k, v in sorted(months.items())},
        "by_strategy": dict(by_strategy),
        "by_symbol": by_symbol,
        "by_group": by_group,
        "exits": dict(by_exit),
        "guard_events": len(result.guard_events),
    }


def format_summary(s: dict) -> str:
    lines = [
        f"Days {s['days']}, trades {s['trades']}, win rate {s['win_rate']:.0%}",
        f"Net P&L ${s['net_pnl']:,.2f} (after ${s['spread_paid']:,.2f} spread and ${s['fees_paid']:,.2f} fees)",
        f"Average per day ${s['avg_per_day']:,.2f}; avg win ${s['avg_win']:,.2f}, avg loss ${s['avg_loss']:,.2f}",
        f"Profit factor {s['profit_factor']}; max drawdown ${s['max_drawdown']:,.2f}",
    ]
    if s["spy_buy_and_hold"] is not None:
        lines.append(f"Portfolio vs SPY buy-and-hold on the whole account: ${s['spy_buy_and_hold']:,.2f} "
                     f"({'beat' if s['beat_spy'] else 'did not beat'})")
    for g, b in s.get("by_group", {}).items():
        bh = "n/a" if b["buy_and_hold"] is None else f"${b['buy_and_hold']:,.2f}"
        lines.append(f"{g}: ${b['net_pnl']:,.2f} on {b['trades']} trades vs buy-and-hold {bh}")
        for sym in b["symbols"]:
            x = s["by_symbol"][sym]
            xbh = "n/a" if x["buy_and_hold"] is None else f"${x['buy_and_hold']:,.2f}"
            lines.append(f"  {sym}: ${x['net_pnl']:,.2f} on {x['trades']} trades vs buy-and-hold {xbh}")
    if s["monthly"]:
        lines.append("By month: " + ", ".join(f"{k} ${v:,.0f}" for k, v in s["monthly"].items()))
    return "\n".join(lines)

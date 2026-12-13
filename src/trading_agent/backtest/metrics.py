"""Summary statistics for a backtest or a stretch of live days."""

from __future__ import annotations

from collections import defaultdict


def max_drawdown(equity_curve: list[float]) -> float:
    peak, worst = float("-inf"), 0.0
    for e in equity_curve:
        peak = max(peak, e)
        worst = min(worst, e - peak)
    return round(-worst, 2)


def summarize(result) -> dict:
    trades = result.trades
    daily = result.daily
    net = round(sum(t.net_pnl for t in trades), 2)
    wins = [t.net_pnl for t in trades if t.net_pnl > 0]
    losses = [t.net_pnl for t in trades if t.net_pnl <= 0]
    gross_win, gross_loss = sum(wins), -sum(losses)
    curve = [result.start_equity] + [d["equity"] for d in daily]

    spy = [d["spy_close"] for d in daily if d.get("spy_close")]
    spy_bh = round(result.start_equity * (spy[-1] / spy[0] - 1), 2) if len(spy) >= 2 else None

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
        lines.append(f"SPY buy-and-hold over the same days: ${s['spy_buy_and_hold']:,.2f} "
                     f"({'beat' if s['beat_spy'] else 'did not beat'})")
    if s["monthly"]:
        lines.append("By month: " + ", ".join(f"{k} ${v:,.0f}" for k, v in s["monthly"].items()))
    return "\n".join(lines)

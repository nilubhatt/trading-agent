"""Performance summary of a backtest, in the terms Nil asked for: per ETF and group net after spread
and fees vs buy-and-hold of that ETF, the portfolio vs SPY buy-and-hold, win rate, average win and
loss against the $100 target and $100 risk, max drawdown, days the sit-out rule kept an ETF flat,
how often the 1% daily stop and 10% drawdown halt fired, and all of it by year."""

from __future__ import annotations

from .universe import BENCHMARK_CAPITAL_USD, group_of

ACCOUNT = 100_000.0
TARGET = 100.0
PLACEHOLDER_NOTE = ("The strategy is still the opening-range placeholder, so these figures test the machinery "
                    "(data, rules, risk limits, logging), not a real trading edge.")


def max_drawdown(equity: list[float]) -> tuple[float, float]:
    peak, dd, ddp = float("-inf"), 0.0, 0.0
    for e in equity:
        peak = max(peak, e)
        if peak - e > dd:
            dd, ddp = peak - e, (peak - e) / peak
    return round(dd, 2), ddp


def _hold(daily: list[dict], sym: str, capital: float) -> float | None:
    rows = [r for r in daily if sym in r.get("prices", {})]
    if not rows or not rows[0]["prices"][sym][0]:
        return None
    return round(capital * (rows[-1]["prices"][sym][1] / rows[0]["prices"][sym][0] - 1), 2)


def _trade_stats(trades) -> dict:
    wins = [t.net_pnl for t in trades if t.net_pnl > 0]
    losses = [t.net_pnl for t in trades if t.net_pnl <= 0]
    n = len(trades)
    return {"count": n, "win_rate": round(len(wins) / n, 3) if n else None,
            "avg_win": round(sum(wins) / len(wins), 2) if wins else None,
            "avg_loss": round(sum(losses) / len(losses), 2) if losses else None,
            "wins_at_or_above_target": sum(1 for w in wins if w >= TARGET),
            "losses_beyond_risk": sum(1 for l in losses if l < -TARGET * 1.05),
            "worst": round(min((t.net_pnl for t in trades), default=0.0), 2),
            "best": round(max((t.net_pnl for t in trades), default=0.0), 2)}


def summarize(res, symbols: list[str] | None = None) -> dict:
    symbols = symbols or sorted({s for r in res.daily for s in r.get("prices", {})})
    daily = res.daily
    eq = [res.start_equity] + [r["equity"] for r in daily]
    dd, ddp = max_drawdown(eq)
    net = round(sum(t.net_pnl for t in res.trades), 2)
    sat = {s: 0 for s in symbols}
    for n in res.day_notes:
        for s in n["sat_out"]:
            if s in sat:
                sat[s] += 1
    sym = {}
    for s in symbols:
        tr = [t for t in res.trades if t.symbol == s]
        sym[s] = {"group": group_of(s), "net": round(sum(t.net_pnl for t in tr), 2), "trades": len(tr),
                  "buy_and_hold": _hold(daily, s, BENCHMARK_CAPITAL_USD), "sat_out_days": sat[s],
                  "win_rate": _trade_stats(tr)["win_rate"]}
    groups: dict = {}
    for s, v in sym.items():
        g = groups.setdefault(v["group"], {"net": 0.0, "trades": 0, "buy_and_hold": 0.0, "symbols": []})
        g["net"] = round(g["net"] + v["net"], 2)
        g["trades"] += v["trades"]
        g["buy_and_hold"] = round(g["buy_and_hold"] + (v["buy_and_hold"] or 0.0), 2)
        g["symbols"].append(s)
    by_year: dict = {}
    for r in daily:
        y = by_year.setdefault(r["day"][:4], {"net": 0.0, "trades": 0, "days": 0, "flat_days": 0, "eq": []})
        y["net"] = round(y["net"] + r["pnl"], 2)
        y["trades"] += r["trades"]
        y["days"] += 1
        y["flat_days"] += r["trades"] == 0
        y["eq"].append(r["equity"])
    start = res.start_equity
    for yname in sorted(by_year):
        y = by_year[yname]
        rows = [r for r in daily if r["day"][:4] == yname]
        eqs = y.pop("eq")
        y["max_drawdown_usd"] = max_drawdown([start] + eqs)[0]
        start = eqs[-1]
        y["spy_buy_and_hold"] = _hold(rows, "SPY", ACCOUNT)
        y["trade_stats"] = _trade_stats([t for t in res.trades if str(t.exit_ts)[:4] == yname])
    ev = [e.get("event") for e in res.guard_events]
    halt = next((e for e in res.guard_events if e.get("event") == "max_drawdown_halt"), None)
    return {
        "first_day": daily[0]["day"] if daily else None, "last_day": daily[-1]["day"] if daily else None,
        "portfolio": {"net": net, "net_pct": round(net / ACCOUNT, 4), "spy_buy_and_hold": _hold(daily, "SPY", ACCOUNT),
                      "max_drawdown_usd": dd, "max_drawdown_pct": round(ddp, 4), "days": len(daily),
                      "flat_days": sum(1 for r in daily if r["trades"] == 0)},
        "groups": groups, "symbols": sym, "by_year": by_year, "trades": _trade_stats(res.trades),
        "guard": {"daily_loss_stops": ev.count("daily_loss_halt"), "drawdown_halts": ev.count("max_drawdown_halt"),
                  "drawdown_halt_on": (halt or {}).get("ts")},
    }


def _pct(x) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def _m(x) -> str:
    return "n/a" if x is None else f"${x:,.0f}"


def markdown(s: dict, title: str, extra: list[str] | None = None) -> list[str]:
    p, t, g = s["portfolio"], s["trades"], s["guard"]
    out = [f"# {title}", "", f"Period: {s['first_day']} to {s['last_day']} ({p['days']} sessions).", "",
           f"**{PLACEHOLDER_NOTE}**", "",
           "## Portfolio", "",
           f"- Net after spread and fees: {_m(p['net'])} ({p['net_pct']:.1%} of $100,000). "
           f"SPY bought and held with $100,000: {_m(p['spy_buy_and_hold'])}.",
           f"- Largest drop from a high: {_m(p['max_drawdown_usd'])} ({p['max_drawdown_pct']:.1%}).",
           f"- Days with no trades at all: {p['flat_days']} of {p['days']}.",
           f"- Trades: {t['count']}, win rate {_pct(t['win_rate'])}, "
           f"average win {_m(t['avg_win'])}, average loss {_m(t['avg_loss'])} "
           f"(target at least $100 a win, risk about $100 a trade). Wins of $100 or more: {t['wins_at_or_above_target']}. "
           f"Losses worse than the $100 risk: {t['losses_beyond_risk']} (stop slippage and gaps).",
           f"- 1% daily loss stop fired on {g['daily_loss_stops']} days. 10% drawdown halt fired "
           + (f"on {g['drawdown_halt_on']}; as live, trading then stays off until you reset it, so later years show no trades."
              if g["drawdown_halts"] else "never."),
           "", "## By ETF (buy-and-hold = $50,000 held for the whole period)", "",
           "| ETF | Group | Net | Buy-and-hold | Trades | Win rate | Days sat out |", "|---|---|---|---|---|---|---|"]
    for sym, v in sorted(s["symbols"].items(), key=lambda kv: (kv[1]["group"], kv[0])):
        wr = "n/a" if v["win_rate"] is None else f"{v['win_rate']:.0%}"
        out.append(f"| {sym} | {v['group']} | {_m(v['net'])} | {_m(v['buy_and_hold'])} | {v['trades']} | {wr} | {v['sat_out_days']} |")
    out += ["", "## By group", "", "| Group | Net | Buy-and-hold | Trades |", "|---|---|---|---|"]
    for gname, v in sorted(s["groups"].items()):
        out.append(f"| {gname} | {_m(v['net'])} | {_m(v['buy_and_hold'])} | {v['trades']} |")
    out += ["", "## By year", "", "| Year | Net | SPY buy-and-hold ($100k) | Trades | Win rate | Flat days | Largest drop |",
            "|---|---|---|---|---|---|---|"]
    for y, v in sorted(s["by_year"].items()):
        wr = v["trade_stats"]["win_rate"]
        out.append(f"| {y} | {_m(v['net'])} | {_m(v['spy_buy_and_hold'])} | {v['trades']} | "
                   f"{'n/a' if wr is None else f'{wr:.0%}'} | {v['flat_days']} of {v['days']} | {_m(v['max_drawdown_usd'])} |")
    return out + (["", *extra] if extra else [])

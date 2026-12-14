"""The desk's read path: what the screens show, put together from the runner's saved state (the
agent's view of the day) and Alpaca's account, positions and quotes (the market's view). Read only."""

from __future__ import annotations

from datetime import datetime, timezone

from .. import guardrails
from ..universe import UNIVERSE, group_of

DECISIONS_IN_LIVE = 80
REJECTIONS_IN_LIVE = 150
LOG_IN_LIVE = 150


def _r(x, n=4):
    return round(x, n) if isinstance(x, (int, float)) and x is not None else x


def _trade(t, held: set[str], last: float | None) -> dict:
    ctx = t.context or {}
    return {
        "symbol": t.symbol, "side": t.side.value, "qty": t.qty, "entry_price": _r(t.entry_price),
        "entry_ts": t.entry_ts.isoformat(), "stop": _r(t.stop_price), "initial_stop": _r(t.initial_stop),
        "strategy": t.strategy, "reason": t.reason, "best_price": _r(t.peak_price), "locked_in": t.locked_in,
        "risk_usd": _r(abs(t.entry_price - t.initial_stop) * t.qty, 2),
        "open_pnl": _r(t.unrealized(last), 2) if last else None,
        "held": t.symbol in held, "stop_moves": list(getattr(t, "stop_moves", []) or [])[-20:],
        "sizing": ctx.get("sizing"), "signal": ctx.get("signal"), "source": ctx.get("source"),
        "inputs": {k: ctx.get(k) for k in ("atr", "vwap", "movement", "trend", "regime", "morning_bias", "bar")
                   if ctx.get(k) is not None},
    }


def agent_view(state: dict | None, held: set[str] | None = None) -> dict:
    """The agent's side of the screens, from the runner state (None before the first tick)."""
    if not state or "engine" not in state:
        return {"ready": False, "note": "the agent has not started a session yet"}
    held = held or set()
    eng = state["engine"]
    g = eng.guard.state
    acct = eng.account
    start = g.day_start_equity
    sym = {}
    for s in UNIVERSE:
        strategies = [x.name for x in eng.strategies.get(s, [])]
        atr = eng.atr.get(s)
        vw = eng.vwap.get(s)
        mv = eng.movement.get(s) or {}
        mo = eng.morning.get(s) or {}
        sym[s] = {
            "group": group_of(s), "strategies": strategies, "desk_on": "manual" in strategies,
            "blocked": eng.blocked.get(s, {}), "last": _r(eng.last_price.get(s)),
            "atr": _r(atr.value) if atr is not None and atr.ready else None,
            "vwap": _r(vw.value) if vw is not None and vw.value else None,
            "regime": eng.regime.get(s), "trend_filter": eng.trend_dir.get(s),
            "moving": mv.get("ok_now"), "pace": _r(mv.get("pace")), "need": _r(mv.get("need")),
            "movement": mv.get("last_reason") or "",
            "bias": {k: mo.get(k) for k in ("direction", "gap_pct", "volatility") if mo.get(k) is not None},
        }
    gate_refusals = [{"ts": r.get("ts"), "symbol": r.get("symbol"), "strategy": r.get("strategy", ""),
                      "why": "risk gate: " + str(r.get("refused")), "gate": True}
                     for r in getattr(state.get("gate"), "log", [])]
    rejections = sorted(list(eng.rejections) + gate_refusals, key=lambda r: str(r.get("ts") or ""))
    decisions = list(getattr(eng, "decisions", []) or [])
    compact = [{"i": i, "t": d.get("t"), "s": d.get("s"), "rule": d.get("rule"), "ok": d.get("ok"),
                "sig": d.get("sig"), "act": d.get("act"), "open": d.get("open"), "row": d.get("row"),
                "size": d.get("size"), "lag_s": d.get("lag_s")}
               for i, d in enumerate(decisions)][-DECISIONS_IN_LIVE:]
    return {
        "ready": True, "day": state.get("day"), "finalized": state.get("finalized", False),
        "params_version": state.get("params_version"), "rulebook": state.get("rulebook_note"),
        "alerts": state.get("alerts", []), "log": state.get("log", [])[-LOG_IN_LIVE:],
        "guard": {
            "day_start_equity": start, "high_water_mark": g.high_water_mark,
            "daily_limit_usd": round(start * guardrails.DAILY_LOSS_LIMIT_PCT, 2) if start else None,
            "drawdown_floor": round(g.high_water_mark * (1 - guardrails.MAX_DRAWDOWN_PCT), 2),
            "day_halted": g.day_halted, "day_halt_reason": g.day_halt_reason,
            "halted": g.halted, "halt_reason": g.halt_reason,
        },
        "limits": {
            "risk_per_trade_usd": min(acct["risk_per_trade_usd"], guardrails.HARD_MAX_RISK_PER_TRADE_USD),
            "max_positions": min(acct["max_concurrent_positions"], guardrails.HARD_MAX_OPEN_POSITIONS),
            "max_trades": min(acct["max_trades_per_day"], guardrails.HARD_MAX_TRADES_PER_DAY),
            "no_new_entries_after": acct["no_new_entries_after"],
            "flatten_by": guardrails.FLATTEN_BY_ET.strftime("%H:%M"),
            "daily_loss_pct": guardrails.DAILY_LOSS_LIMIT_PCT, "max_drawdown_pct": guardrails.MAX_DRAWDOWN_PCT,
        },
        "trades_today": eng.trades_today, "open_risk_usd": _r(eng.open_trade_risk_usd(), 2),
        "symbols": sym,
        "open": [_trade(t, held, eng.last_price.get(t.symbol)) for t in eng.open_trades.values()],
        "pending": [{"symbol": a.symbol, "side": a.side.value, "qty": a.qty, "stop": a.stop_price,
                     "strategy": a.strategy, "reason": a.reason} for a in eng.pending.values()],
        "closed": [{k: v for k, v in t.to_dict().items() if k != "decision"} | {"i": i}
                   for i, t in enumerate(eng.closed)],
        "rejections": rejections[-REJECTIONS_IN_LIVE:],
        "decisions": compact, "decisions_total": len(decisions),
    }


def decisions(state: dict | None, symbol: str | None = None, start: int = 0, limit: int = 200) -> list[dict]:
    if not state or "engine" not in state:
        return []
    out = []
    for i, d in enumerate(getattr(state["engine"], "decisions", []) or []):
        if i < start or (symbol and d.get("s") != symbol):
            continue
        out.append({"i": i, **d})
        if len(out) >= limit:
            break
    return out


def closed_trade(state: dict | None, i: int) -> dict | None:
    if not state or "engine" not in state:
        return None
    closed = state["engine"].closed
    return closed[i].to_dict() if 0 <= i < len(closed) else None


def risk_view(agent: dict, account: dict | None) -> dict:
    """The numbers behind the guardrail gauges."""
    if not agent.get("ready") or not account:
        return {}
    eq = float(account.get("equity") or 0)
    g, lim = agent["guard"], agent["limits"]
    start = g["day_start_equity"] or eq
    day_pnl = eq - start
    limit = g["daily_limit_usd"] or start * lim["daily_loss_pct"]
    hwm = max(g["high_water_mark"] or eq, eq)
    dd = 1 - eq / hwm if hwm else 0.0
    return {
        "equity": round(eq, 2), "day_pnl": round(day_pnl, 2), "daily_limit_usd": round(limit, 2),
        "daily_used_pct": round(max(0.0, -day_pnl) / limit, 4) if limit else 0.0,
        "room_today_usd": round(limit + day_pnl - (agent.get("open_risk_usd") or 0), 2),
        "drawdown_pct": round(dd, 4), "drawdown_used_pct": round(dd / lim["max_drawdown_pct"], 4),
        "drawdown_floor": round(hwm * (1 - lim["max_drawdown_pct"]), 2),
        "positions": len(agent["open"]) + len(agent["pending"]), "max_positions": lim["max_positions"],
        "trades_today": agent["trades_today"], "max_trades": lim["max_trades"],
        "open_risk_usd": agent.get("open_risk_usd"),
    }


def quotes(snaps: dict) -> dict:
    out = {}
    for s, q in (snaps or {}).items():
        lt, lq = q.get("latestTrade") or {}, q.get("latestQuote") or {}
        d, p = q.get("dailyBar") or {}, q.get("prevDailyBar") or {}
        last = lt.get("p") or d.get("c")
        prev = p.get("c")
        out[s] = {"last": last, "t": lt.get("t"), "bid": lq.get("bp"), "ask": lq.get("ap"),
                  "open": d.get("o"), "high": d.get("h"), "low": d.get("l"), "volume": d.get("v"),
                  "prev_close": prev, "change_pct": round(last / prev - 1, 5) if last and prev else None}
    return out


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

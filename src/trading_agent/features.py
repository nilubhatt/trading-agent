"""The feature snapshot: the plain numbers a rule can test, recorded on every bar.

One flat dict per ETF per bar, with only the names listed in ``rulebook.FEATURES``. Missing
data is left out (a rule on it then never matches). The snapshot is hashed so a later replay
can prove the rule saw exactly the same inputs. Building it never changes the engine.

Times are at the bar's *end*, when the decision is made.
"""

from __future__ import annotations

import hashlib
import json

from .clock import minutes_since_open, to_et
from .universe import group_of


def digest(snap: dict) -> str:
    return hashlib.sha256(json.dumps(snap, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def _r(x, n=4):
    return round(x, n) if isinstance(x, float) else x


def snapshot(engine, sym: str, bar, atr: float | None, equity: float) -> dict:
    bar_end = bar.ts + engine.bar
    m = engine.movement.get(sym) or {}
    checked_now = m.get("checked_at") == bar_end.isoformat()
    morning = engine.morning.get(sym) or {}
    trend = morning.get("trend") or {}
    conv = morning.get("conviction") or {}
    g = engine.guard.state
    start = g.day_start_equity or equity
    vwap = engine.vwap[sym].value if sym in engine.vwap else None
    close = bar.close
    f = {
        "symbol": sym,
        "group": group_of(sym),
        "dow": to_et(bar_end).weekday(),
        "minutes_since_open": int(minutes_since_open(bar_end)),
        "close": close,
        "atr": _r(atr) if atr else None,
        "atr_pct": round(atr / close, 6) if atr and close else None,
        "vwap_dist_atr": round((close - vwap) / atr, 3) if vwap and atr else None,
        "pace": _r(m.get("pace"), 3) if checked_now else None,
        "pace_needed": _r(m.get("need"), 3) if checked_now else None,
        "moving_enough": bool(m.get("ok_now")) if checked_now else None,
        "bias_direction": morning.get("direction"),
        "gap_pct": _r(morning.get("gap_pct")),
        "bias_volatility": morning.get("volatility"),
        "premarket_volume": morning.get("premarket_volume"),
        "high_conviction": bool(conv.get("high")) if conv else None,
        "event_day": sym in engine.bias_floor,
        "trend": trend.get("direction"),
        "trend_filter": engine.trend_dir.get(sym),
        "regime": engine.regime.get(sym),
        "day_pnl_pct": round(equity / start - 1, 5) if start else None,
        "drawdown_pct": round(equity / g.high_water_mark - 1, 5) if g.high_water_mark else None,
        "trades_today": engine.trades_today,
        "open_positions": len(engine.open_trades) + len(engine.pending),
    }
    return {k: v for k, v in f.items() if v is not None}

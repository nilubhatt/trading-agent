"""Stop management for one open trade: cap the risk, then let winners run.

1. Initial stop: from the strategy's signal, sized so a hit loses ~``risk_per_trade_usd``.
2. Breakeven: once the trade has been up ``breakeven_trigger_usd``, the stop moves to entry plus
   exit costs plus ``breakeven_buffer_usd``, so a winner can't turn into a loser (barring a gap).
3. Trailing: once the trade has been up ``trail_start_usd``, the stop follows the move with
   ``trail_method``:
   - ``swing``: below the lowest low of the last ``swing_lookback_bars`` bars (above the highest
     high for shorts), minus ``swing_buffer_atr`` x ATR. Exits on a break of structure, not on a
     normal wobble.
   - ``atr``: ``trail_atr_mult`` x ATR behind the best price since entry.
   - ``wider``: whichever of swing and ATR gives the trade more room.
   - ``tighter``: whichever of swing and ATR protects more profit.
4. Giveback cap: once the trade has been up ``giveback_from_usd``, it never gives back more than
   ``max_giveback_pct`` of its best open profit.
5. Give-back lock (Dec 16): once the trade has been up ``lock_from_r`` x its risk budget, the stop
   keeps at least ``lock_keep_pct`` of the best open profit.

There is no profit target or cap: $100 is a minimum aim, and a trade stays open while the stop
holds, until the strategy says the setup is gone or the 15:55 ET flatten. Stops only move in the
trade's favour.
"""

from __future__ import annotations

from collections.abc import Sequence

from .models import Bar, OpenTrade, Side
from .universe import costs_for, sell_fees

TRAIL_METHODS = ("swing", "atr", "wider", "tighter")


def _exit_cost_per_share(trade: OpenTrade, price: float) -> float:
    """Half spread and slippage on the way out, plus fees on both legs, per share."""
    c = costs_for(trade.symbol)
    fees = trade.entry_costs + (sell_fees(price, trade.qty) if trade.side is Side.LONG else 0.0)
    return c.half_spread + price * c.stop_slippage_bps / 10_000 + fees / trade.qty


def _more_favourable(a: float, b: float, sign: int) -> float:
    return max(a, b) if sign > 0 else min(a, b)


def _less_favourable(a: float, b: float, sign: int) -> float:
    return min(a, b) if sign > 0 else max(a, b)


def trail_level(trade: OpenTrade, recent: Sequence[Bar], atr: float, risk: dict) -> float:
    sign = trade.side.sign
    atr_stop = trade.peak_price - sign * risk["trail_atr_mult"] * atr
    window = list(recent)[-int(risk["swing_lookback_bars"]):]
    if window:
        extreme = min(b.low for b in window) if sign > 0 else max(b.high for b in window)
        swing_stop = extreme - sign * risk["swing_buffer_atr"] * atr
    else:
        swing_stop = atr_stop
    method = risk["trail_method"]
    if method == "swing":
        return swing_stop
    if method == "atr":
        return atr_stop
    if method == "wider":
        return _less_favourable(swing_stop, atr_stop, sign)
    if method == "tighter":
        return _more_favourable(swing_stop, atr_stop, sign)
    raise ValueError(f"unknown trail_method {method!r}")


def update_stop(trade: OpenTrade, high: float, low: float, atr: float, risk: dict,
                recent: Sequence[Bar] = ()) -> float | None:
    """Return a new stop price if the stop should move, else None. Updates ``trade.peak_price``.

    ``recent`` is the session's completed bars for this symbol, newest last (the current bar
    included), used by the swing trail.
    """
    sign = trade.side.sign
    trade.peak_price = max(trade.peak_price, high) if sign > 0 else min(trade.peak_price, low)
    peak_profit = (trade.peak_price - trade.entry_price) * trade.qty * sign

    candidates: list[float] = []
    if peak_profit >= risk["breakeven_trigger_usd"]:
        trade.locked_in = True
        cost_ps = _exit_cost_per_share(trade, trade.peak_price)
        candidates.append(trade.entry_price + sign * (cost_ps + risk["breakeven_buffer_usd"] / trade.qty))
    if peak_profit >= risk["trail_start_usd"]:
        candidates.append(trail_level(trade, recent, atr, risk))
    if peak_profit >= risk["giveback_from_usd"]:
        keep = peak_profit * (1 - risk["max_giveback_pct"])
        candidates.append(trade.entry_price + sign * keep / trade.qty)
    lock_from = float(risk.get("lock_from_r") or 0.0) * float(risk.get("risk_per_trade_usd") or 0.0)
    if lock_from > 0 and peak_profit >= lock_from:
        keep = peak_profit * float(risk.get("lock_keep_pct", 0.5))
        candidates.append(trade.entry_price + sign * keep / trade.qty)
    if not candidates:
        return None

    best = candidates[0]
    for c in candidates[1:]:
        best = _more_favourable(best, c, sign)
    best = round(best, 2)
    improves = best > trade.stop_price if sign > 0 else best < trade.stop_price
    return best if improves else None

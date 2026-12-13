"""Stop management for one open trade.

1. Initial stop: set from the strategy's signal and sized so a hit loses ~risk_per_trade_usd.
2. Lock-in: once open profit reaches ``trail_activation_usd`` the stop jumps to lock in
   ``lock_in_usd``. $100 is a floor, not a cap: the trade is not closed at the target.
3. Trailing: after that the stop follows the best price by ``trail_atr_mult`` x ATR, and
   only ever moves in the trade's favour.
4. Setup check: the strategy can end the trade early if its setup is no longer valid.
"""

from __future__ import annotations

from .models import OpenTrade, Side


def update_stop(trade: OpenTrade, high: float, low: float, atr: float, risk: dict) -> float | None:
    """Return a new stop price if the stop should move, else None. Updates ``trade.peak_price``."""
    if trade.side is Side.LONG:
        trade.peak_price = max(trade.peak_price, high)
    else:
        trade.peak_price = min(trade.peak_price, low)

    peak_profit = (trade.peak_price - trade.entry_price) * trade.qty * trade.side.sign
    if peak_profit < risk["trail_activation_usd"]:
        return None

    sign = trade.side.sign
    lock_price = trade.entry_price + sign * risk["lock_in_usd"] / trade.qty
    trail_price = trade.peak_price - sign * risk["trail_atr_mult"] * atr
    # For longs take the higher of the two; for shorts the lower.
    candidate = max(lock_price, trail_price) if sign > 0 else min(lock_price, trail_price)

    trade.locked_in = True
    improves = candidate > trade.stop_price if sign > 0 else candidate < trade.stop_price
    if improves:
        return round(candidate, 2)
    return None

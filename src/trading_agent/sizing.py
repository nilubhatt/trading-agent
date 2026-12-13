"""Position sizing: every trade risks about the same dollars, whatever the ETF.

Shares = risk / (stop distance + expected round-trip cost per share), then capped by the
notional limit. A volatile ETF such as UNG has wider stops, so it automatically gets fewer
dollars, which keeps each loss near the $100 stop.
"""

from __future__ import annotations

import math

from .universe import round_trip_cost_per_share


def shares_for_risk(
    symbol: str,
    entry_price: float,
    stop_price: float,
    risk_usd: float,
    max_notional: float,
) -> int:
    distance = abs(entry_price - stop_price)
    if distance <= 0 or entry_price <= 0:
        return 0
    per_share_loss = distance + round_trip_cost_per_share(symbol, entry_price, stop_exit=True)
    qty = math.floor(risk_usd / per_share_loss)
    qty = min(qty, math.floor(max_notional / entry_price))
    return max(qty, 0)


def risk_usd(symbol: str, entry_price: float, stop_price: float, qty: int) -> float:
    per_share = abs(entry_price - stop_price) + round_trip_cost_per_share(symbol, entry_price)
    return per_share * qty

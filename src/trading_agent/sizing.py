"""Position sizing: every trade risks about the same dollars, whatever the ETF.

Shares = risk / (stop distance + expected round-trip cost per share), then capped by the
notional limit. A volatile ETF such as UNG has wider stops, so it automatically gets fewer
dollars, which keeps each loss near the $100 stop.
"""

from __future__ import annotations

import math

from .universe import round_trip_cost_per_share

# Fill buffer (Nil, Dec 14: "Add the buffer"). An entry fills at the next price, which can be
# further from the stop than the price the size was set from (past data: about 4% of trades
# risked $106-117). Sizing allows for a fill this much worse per share, so the loss at the
# stop stays within the budget. Fixed in code: the nightly review cannot change it.
ENTRY_SLIP_ATR = 0.15      # share of the 5-minute ATR
ENTRY_SLIP_MIN_USD = 0.02  # at least 2 cents a share (matters for low-priced ETFs like XLF)


def entry_slip_per_share(atr: float) -> float:
    return max(ENTRY_SLIP_ATR * (atr or 0.0), ENTRY_SLIP_MIN_USD)


def shares_for_risk(
    symbol: str,
    entry_price: float,
    stop_price: float,
    risk_usd: float,
    max_notional: float,
    slip: float = 0.0,
) -> int:
    distance = abs(entry_price - stop_price)
    if distance <= 0 or entry_price <= 0:
        return 0
    per_share_loss = distance + max(slip, 0.0) + round_trip_cost_per_share(symbol, entry_price, stop_exit=True)
    qty = math.floor(risk_usd / per_share_loss)
    qty = min(qty, math.floor(max_notional / entry_price))
    return max(qty, 0)


def risk_usd(symbol: str, entry_price: float, stop_price: float, qty: int) -> float:
    per_share = abs(entry_price - stop_price) + round_trip_cost_per_share(symbol, entry_price)
    return per_share * qty

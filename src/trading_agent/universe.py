"""The tradable ETF universe and per-symbol trading costs.

Costs are deliberately on the pessimistic side. Every simulated fill buys at the ask and
sells at the bid (half the spread each way), stop orders pay extra slippage, and US
regulatory fees are charged on sells. Alpaca charges no commission.
"""

from __future__ import annotations

from dataclasses import dataclass

UNIVERSE = ("SPY", "QQQ", "IWM", "XLK", "XLF", "XLE", "UNG", "GLD")


@dataclass(frozen=True)
class SymbolCosts:
    half_spread: float  # dollars per share, paid on every fill
    stop_slippage_bps: float  # extra cost on stop fills, basis points of price


# Typical quoted spreads during regular hours, rounded up.
COSTS: dict[str, SymbolCosts] = {
    "SPY": SymbolCosts(half_spread=0.005, stop_slippage_bps=1.0),
    "QQQ": SymbolCosts(half_spread=0.005, stop_slippage_bps=1.0),
    "IWM": SymbolCosts(half_spread=0.005, stop_slippage_bps=1.5),
    "XLK": SymbolCosts(half_spread=0.015, stop_slippage_bps=2.0),
    "XLF": SymbolCosts(half_spread=0.005, stop_slippage_bps=2.0),
    "XLE": SymbolCosts(half_spread=0.010, stop_slippage_bps=2.0),
    "UNG": SymbolCosts(half_spread=0.005, stop_slippage_bps=5.0),
    "GLD": SymbolCosts(half_spread=0.020, stop_slippage_bps=1.5),
}

# Regulatory fees on sells (approximate; Alpaca passes these through).
SEC_FEE_PER_DOLLAR_SOLD = 0.0000278
FINRA_TAF_PER_SHARE = 0.000166
FINRA_TAF_MAX = 8.30


def costs_for(symbol: str) -> SymbolCosts:
    return COSTS.get(symbol, SymbolCosts(half_spread=0.01, stop_slippage_bps=3.0))


def sell_fees(price: float, qty: int) -> float:
    return price * qty * SEC_FEE_PER_DOLLAR_SOLD + min(qty * FINRA_TAF_PER_SHARE, FINRA_TAF_MAX)


def round_trip_cost_per_share(symbol: str, price: float, stop_exit: bool = True) -> float:
    """Expected cost of entering and exiting one share: both half spreads, plus stop slippage."""
    c = costs_for(symbol)
    slip = price * c.stop_slippage_bps / 10_000 if stop_exit else 0.0
    return 2 * c.half_spread + slip

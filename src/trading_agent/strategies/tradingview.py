"""TradingView alerts as a strategy slot.

Alerts are not decided here: they arrive through the webhook (``trading_agent.tradingview``),
are queued, and the live runner hands each one to ``Engine.external_signal``. Having a strategy
slot means alerts follow the same rules as coded strategies:

* they trade only on ETFs whose group (or symbol override) has ``tradingview`` enabled AND
  approved, and only a named person can turn it on (``human_only``): the validator cannot
  backtest alerts it has never seen;
* the engine sizes the trade for the ETF's risk budget (the alert's quantity is ignored), the
  risk gate checks it, and the usual breakeven and trailing-stop rules manage it.
"""

from __future__ import annotations

from ..models import Signal
from ..params import ParamSpec
from .base import BarContext, Strategy
from .registry import register


@register
class TradingViewAlerts(Strategy):
    name = "tradingview"
    summary = "Trades sent by TradingView alerts through the webhook, sized and gated like any strategy"
    source = "Nil's TradingView alerts"
    human_only = True
    param_space = {
        "stop_atr_mult": ParamSpec(1.5, 0.75, 4.0, help="Initial stop in ATRs when the alert gives no stop"),
    }

    def on_bar(self, ctx: BarContext) -> Signal | None:
        return None  # signals come from the webhook queue, not from bars

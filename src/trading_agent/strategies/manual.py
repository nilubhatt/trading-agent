"""Nil's own orders from the trading desk, as a strategy slot.

Orders are not decided here: Nil places them on the trading desk (``trading_agent.desk``), they are
queued, and the live runner hands each one to ``Engine.external_signal`` and the risk gate, exactly
like a TradingView alert. Having a strategy slot means a desk order follows the same hard rules as
the agent's own trades:

* it trades only on ETFs whose group (or symbol override) has ``manual`` enabled AND approved, and
  only a named person can turn it on (``human_only``): ``trading-agent sign-params --enable
  groups.<group>.strategies.manual``;
* the engine sizes the trade for the ETF's risk budget (Nil can only ask for fewer shares), the risk
  gate checks it ($100 risk, 1% daily stop, 10% drawdown halt, position and trade caps), the usual
  breakeven and trailing-stop rules manage it, and it is flat by the close.
"""

from __future__ import annotations

from ..models import Signal
from ..params import ParamSpec
from .base import BarContext, Strategy
from .registry import register


@register
class ManualDesk(Strategy):
    name = "manual"
    summary = "Nil's own orders from the trading desk, sized and gated like any strategy"
    source = "Nil (trading desk)"
    human_only = True
    param_space = {
        "stop_atr_mult": ParamSpec(1.5, 0.75, 4.0, help="Initial stop in ATRs when the desk order gives no stop"),
    }

    def on_bar(self, ctx: BarContext) -> Signal | None:
        return None  # orders come from the desk queue, not from bars

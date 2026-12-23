"""The overnight hold, as a strategy slot (plan: knowledge-base/plans/overnight-hold-paper-plan.md).

Buys SPY, QQQ and IWM at 15:55 on an up-trend and sells at the next open. It does not trade from bars: the live
runner's overnight step (``trading_agent.live.overnight``) places its orders. Having a slot means it is switched on
per ETF, in a named person's name, like any strategy: ``sign-params --enable symbols.SPY.strategies.overnight_hold``.
It also needs the overnight exception in the locked guardrails (OVERNIGHT_* constants); until those exist it never
trades, whatever the settings say. Its size is the locked per-fund cap there, so only Nil's own words set it.
"""

from __future__ import annotations

from ..models import Signal
from .base import BarContext, Strategy
from .registry import register


@register
class OvernightHold(Strategy):
    name = "overnight_hold"
    summary = "Hold SPY, QQQ and IWM overnight on an up-trend: buy at 15:55, sell at the next open"
    source = "Own research (fresh list 1, overnight sizing, locked-years run Dec 23 2026); owning the market overnight"
    human_only = True
    param_space = {}

    def on_bar(self, ctx: BarContext) -> Signal | None:
        return None  # orders come from the runner's overnight step, not from bars

"""Our own strategies, built from the pattern research (knowledge-base/research/patterns/).

Each starts DISABLED and is first tested on the design years only (2016-2024) in the strategy lab;
the last two years are a locked vault it gets one run on. Rules are written in
``knowledge-base/strategies/<name>/README.md`` before any test.
"""

from __future__ import annotations

from ..params import ParamSpec
from .base import BarContext
from .course import FibPullback
from .registry import register


def daily_trend(prior_days, sma_days: int = 10, slope_days: int = 5) -> int:
    """+1 up, -1 down, 0 neither, from completed sessions only: the last close against the average
    of the last ``sma_days`` closes and against the close ``slope_days`` sessions earlier."""
    closes = [d["close"] for d in prior_days if d.get("close") is not None]
    if len(closes) < max(sma_days, slope_days + 1):
        return 0
    last, sma = closes[-1], sum(closes[-sma_days:]) / sma_days
    if last > sma and last > closes[-1 - slope_days]:
        return 1
    if last < sma and last < closes[-1 - slope_days]:
        return -1
    return 0


@register
class FibPullbackTrend(FibPullback):
    """fib_pullback (ArcisFX lessons 19, 30) taken only in the direction of the daily trend: longs
    when yesterday's close is above its 10-day average and above the close 5 sessions earlier,
    shorts in the mirror case, nothing otherwise (Nil, Dec 14: test it with a daily trend filter)."""

    name = "fib_pullback_trend"
    summary = "fib_pullback, only with the daily trend (10-day average and 5-day slope)"
    source = "ArcisFX Blueprint lessons 19, 30 + daily trend filter (own research, Dec 14 2026)"
    param_space = {
        **FibPullback.param_space,
        "trend_sma_days": ParamSpec(10, 5, 10, help="Daily closes averaged for the trend (completed sessions)."),
        "trend_slope_days": ParamSpec(5, 2, 9, help="The last close must be beyond the close this many sessions back."),
    }

    def on_bar(self, ctx: BarContext):
        sig = super().on_bar(ctx)
        if sig is None:
            return None
        t = daily_trend(ctx.prior_days, int(self.p["trend_sma_days"]), int(self.p["trend_slope_days"]))
        if t == 0 or t != sig.side.sign:
            self._pending_setup = None
            return None
        return sig

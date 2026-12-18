"""Late-day breakout of the quiet 13:00-14:30 range, SPY and QQQ. OFF by default; history test first.

Candidate 5 of the senior expert's first ranked list (Dec 18 2026). The rule was written before any
test in ``knowledge-base/strategies/late_range_breakout/README.md``; this module follows it. No tunable
settings (``param_space`` is empty): only Nil can turn it on.

Long side (short is the mirror), 5-minute bars numbered from 1 (bar 1 = 09:30-09:35):
- AR = high and low of bars 43-60 (13:00-14:30). R20 = mean range of the last 20 bars.
- Breakout bar: the first bar in 61-66 that closes >= AR high + 0.25 x R20.
- ``late_range_breakout`` (confirm): the next bar closes above the breakout bar's high -> market at the
  following open. ``late_range_breakout_direct``: market at the open after the breakout bar.
- Stop: 1 cent below AR low; fixed. Exit only at 15:55. One trade per ETF per day.
- Skip scheduled FOMC days, days that opened 1.5%+ from the prior close, and days after an outsized day
  (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

AR_FIRST, AR_LAST = 43, 60
BREAK_FIRST, BREAK_LAST = 61, 66
BREAK_R = 0.25
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


@register
class LateRangeBreakout(Strategy):
    name = "late_range_breakout"
    summary = "Trade a late break of the quiet 13:00-14:30 range and hold it to the close (SPY, QQQ)"
    source = "Senior expert's candidate 5 (Dec 18 2026): Brooks late trend resumption; not yet tested"
    param_space = {}
    confirm = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.ar = None
        self.breakout = None    # (sign, breakout bar) waiting for confirmation
        self.done = False
        self.skip_day: bool | None = None

    def _ordinary_day(self, ctx: BarContext) -> bool:
        hist = self.days if len(self.days) >= len(ctx.prior_days or ()) else list(ctx.prior_days)
        if len(hist) < RANGE_DAYS + 1:
            return False
        if session_day(ctx.bar.ts) in _FOMC:
            return False
        prev = hist[-1]
        if prev["close"] and abs(self.bars[0].open / prev["close"] - 1) >= GAP_MAX:
            return False
        avg = sum(d["high"] - d["low"] for d in hist[-RANGE_DAYS - 1:-1]) / RANGE_DAYS
        return not (avg > 0 and prev["high"] - prev["low"] > BIG_DAY_X * avg)

    def _signal(self, ctx: BarContext, sign: int, why: str) -> Signal | None:
        if not ctx.entries_allowed:
            return None
        hi, lo = self.ar
        self.done = True
        if sign > 0:
            stop = round(lo - TICK, 2)
            if stop >= ctx.bar.close:
                return None
            return Signal(ctx.symbol, Side.LONG, stop, f"Late break above the 13:00-14:30 range {lo:.2f}-{hi:.2f}; {why}", self.name)
        stop = round(hi + TICK, 2)
        if stop <= ctx.bar.close:
            return None
        return Signal(ctx.symbol, Side.SHORT, stop, f"Late break below the 13:00-14:30 range {lo:.2f}-{hi:.2f}; {why}", self.name)

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.bars.append(b)
        n = len(self.bars)
        if self.skip_day is None:
            self.skip_day = not self._ordinary_day(ctx)
        if n == AR_LAST and len(self.bars) >= AR_LAST:
            seg = self.bars[AR_FIRST - 1:AR_LAST]
            self.ar = (max(x.high for x in seg), min(x.low for x in seg))
        if self.skip_day or self.done or self.ar is None or n <= AR_LAST:
            return None
        if self.breakout is not None:
            sign, bb = self.breakout
            self.breakout = None
            self.done = True
            if (sign > 0 and b.close > bb.high) or (sign < 0 and b.close < bb.low):
                return self._signal(ctx, sign, "the next bar closed beyond the breakout bar; hold to 15:55")
            return None
        if n > BREAK_LAST:
            return None
        last20 = self.bars[-20:]
        r20 = sum(x.high - x.low for x in last20) / len(last20)
        hi, lo = self.ar
        sign = 1 if b.close >= hi + BREAK_R * r20 else -1 if b.close <= lo - BREAK_R * r20 else 0
        if not sign or r20 <= 0:
            return None
        if self.confirm:
            self.breakout = (sign, b)
            return None
        return self._signal(ctx, sign, "breakout bar closed 0.25 x R20 beyond it; hold to 15:55")

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        return True


@register
class LateRangeBreakoutDirect(LateRangeBreakout):
    name = "late_range_breakout_direct"
    summary = "late_range_breakout, entered at the open after the breakout bar (no confirmation bar)"
    source = "Version 'direct' of the pre-registered late-day range breakout (Dec 18 2026); not yet tested"
    confirm = False

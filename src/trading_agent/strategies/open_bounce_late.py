"""Late sell-vacuum test of the open on range days: buy the bounce off the open (index ETFs). OFF by default.

Rank 6 of the senior expert's ranked list (Dec 21 2026). The rule was written before any test in
``knowledge-base/strategies/open_bounce_late/README.md``; this module follows it. No tunable settings
(``param_space`` is empty): only Nil can turn it on.

Long side (short is the mirror: prices are negated, high <-> low), 5-minute bars numbered from 1:
- At the close of bar 54 (14:00 ET): close >= today's open + 1.0 x R20 and the day's range so far
  <= 1.0 x daily ATR(14). (Mirror: close <= open - 1.0 x R20 arms the short side.) One side a day.
- Sell-off: from the highest high since bar 54 (a new high starts it again). The test bar is the first
  bar in 55-72 whose low comes within 0.25 x R20 of the open. It counts only if the sell-off up to and
  including it holds at least 2 bear trend bars (close < open, range >= 1.0 x R20, close in the lower
  third) and its low is no more than 0.5 x R20 below the open; otherwise the day is done.
- Signal: in the 6 bars after the test bar (and no later than bar 72), the first good bull bar (body
  >= 40% of its range, close in the upper third) whose low is within 0.5 x R20 of the open.
- Trigger: the next bar closes above the signal bar's high -> market at the following open. One shot.
- Stop: 1 cent below the lowest low since the sell-off began (through the trigger bar); fixed. Skip if
  risk > 1.5 x R20 or the stop is not below the trigger close.
- ``open_bounce_late`` exits at 2R from the trigger close (checked at bar closes) or 15:55;
  ``open_bounce_late_close`` (the control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

CHECK_BAR = 54           # closes 14:00 ET
LAST_BAR = 72            # closes 15:30 ET: last test bar and last signal bar
UP_R = 1.0               # close of bar 54 at least 1.0 x R20 from the open
RANGE_ATR = 1.0          # day's range at bar 54 at most 1.0 x ATR(14)
BEAR_MIN = 2             # bear trend bars in the sell-off
BEAR_RANGE_R = 1.0
TEST_NEAR_R, TEST_PIERCE_R = 0.25, 0.5
SIGNAL_NEAR_R = 0.5
SIGNAL_WINDOW = 6
BODY_MIN = 0.40
MAX_RISK_R = 1.5
TARGET_R = 2.0
ATR_DAYS = 14
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


class _M:
    """A bar seen from one side: for shorts every price is negated and high/low swap."""
    __slots__ = ("open", "high", "low", "close")

    def __init__(self, b, s: int):
        if s > 0:
            self.open, self.high, self.low, self.close = b.open, b.high, b.low, b.close
        else:
            self.open, self.high, self.low, self.close = -b.open, -b.low, -b.high, -b.close


def _bear_trend(m: _M, r20: float) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close < m.open and rng >= BEAR_RANGE_R * r20 and m.close <= m.low + rng / 3


def _good_bull(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close > m.open and (m.close - m.open) >= BODY_MIN * rng and m.close >= m.high - rng / 3


@register
class OpenBounceLate(Strategy):
    name = "open_bounce_late"
    summary = "Range day after 14:00: a fast late sell-off to the open is bought on a bull reversal bar (mirror below the open), 2R"
    source = "Senior expert's rank 6 (Dec 21 2026): Brooks lessons 48H, 48K, B03 late test of the open; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []          # own record of completed sessions (the engine keeps only 10)
        self.ranges: list[float] = []       # last 20 bar ranges, carried across days

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.ordinary: bool | None = None
        self.s = 0               # +1 long side armed at bar 54, -1 short side, 0 nothing today
        self.done = False
        self.top = None          # mirrored high where the sell-off began
        self.lo = None           # mirrored lowest low since the sell-off began
        self.bears = 0
        self.test_n = None
        self.pending = None      # mirrored signal bar waiting for the trigger bar
        self.target = None

    def _ordinary_day(self, ctx: BarContext) -> bool:
        if len(self.days) < RANGE_DAYS + 1:
            return False
        if session_day(ctx.bar.ts) in _FOMC:
            return False
        prev = self.days[-1]
        if prev["close"] and abs(self.bars[0].open / prev["close"] - 1) >= GAP_MAX:
            return False
        avg = sum(d["high"] - d["low"] for d in self.days[-RANGE_DAYS - 1:-1]) / RANGE_DAYS
        return not (avg > 0 and prev["high"] - prev["low"] > BIG_DAY_X * avg)

    def _atr(self) -> float:
        trs = [max(d["high"], a["close"]) - min(d["low"], a["close"])
               for a, d in zip(self.days[-ATR_DAYS - 1:-1], self.days[-ATR_DAYS:])]
        return sum(trs) / len(trs) if trs else 0.0

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.bars.append(b)
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary or self.done or n < CHECK_BAR:
            return None
        r20 = sum(self.ranges) / len(self.ranges)
        if r20 <= 0:
            return None
        o = self.bars[0].open
        if n == CHECK_BAR:
            atr = self._atr()
            day_range = max(x.high for x in self.bars) - min(x.low for x in self.bars)
            if atr <= 0 or day_range > RANGE_ATR * atr:
                self.done = True
                return None
            if b.close >= o + UP_R * r20:
                self.s = 1
            elif b.close <= o - UP_R * r20:
                self.s = -1
            else:
                self.done = True
                return None
            self.top = _M(b, self.s).high
            return None
        s = self.s
        m = _M(b, s)
        om = s * o                            # the open, mirrored
        if self.pending is not None:          # this bar is the trigger bar
            sb = self.pending
            self.pending = None
            self.done = True                  # one shot: the first signal bar decides
            self.lo = min(self.lo, m.low)
            if m.close > sb.high:
                stop_m = self.lo - TICK
                risk = m.close - stop_m
                if 0 < risk <= MAX_RISK_R * r20 and ctx.entries_allowed:
                    self.target = s * (m.close + TARGET_R * risk)
                    word = "sell-off to the open bought" if s > 0 else "rally to the open sold"
                    return Signal(ctx.symbol, Side.LONG if s > 0 else Side.SHORT, round(s * stop_m, 2),
                                  f"Range day, late {word} at {o:.2f}: signal bar broken; stop beyond the "
                                  f"test extreme, target 2R at {self.target:.2f}", self.name)
            return None
        if self.test_n is None:
            if n > LAST_BAR:
                self.done = True
                return None
            if m.high >= self.top:            # a new high: the sell-off starts again from here
                self.top, self.lo, self.bears = m.high, None, 0
            else:
                self.lo = m.low if self.lo is None else min(self.lo, m.low)
                if _bear_trend(m, r20):
                    self.bears += 1
            if m.low <= om + TEST_NEAR_R * r20:
                if self.bears >= BEAR_MIN and m.low >= om - TEST_PIERCE_R * r20:
                    self.test_n = n
                else:
                    self.done = True
            return None
        self.lo = min(self.lo, m.low)
        if n > self.test_n + SIGNAL_WINDOW or n > LAST_BAR:
            self.done = True
            return None
        if _good_bull(m) and abs(m.low - om) <= SIGNAL_NEAR_R * r20:
            self.pending = m
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached   # False = close at the next open: 2R was traded through at a bar close


@register
class OpenBounceLateClose(OpenBounceLate):
    name = "open_bounce_late_close"
    summary = "open_bounce_late, the same entries held to 15:55 (no target; the control)"
    source = "Control version of the pre-registered late open bounce (Dec 21 2026); not yet tested"
    use_target = False

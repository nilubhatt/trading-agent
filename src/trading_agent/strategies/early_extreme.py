"""Early-extreme reversal after 11:00 (index ETFs). OFF by default; history test first.

Candidate 1 of the senior expert's first ranked list (Dec 18 2026). The rule was written before any
test in ``knowledge-base/strategies/early_extreme_reversal/README.md``; this module follows it. No
tunable settings (``param_space`` is empty): only Nil can turn it on.

Short side (long is the mirror), 5-minute bars:
- H18/L18 = the day's high/low at the close of bar 18 (11:00 ET).
- Signal bar, bars 19-60: a bear bar, body >= 40% of its range, close in the lower third, high within
  [H18 - 0.25 x R20, H18 + 0.5 x R20] (R20 = mean range of the last 20 bars of the day).
- Trigger: the next bar closes below the signal bar's low -> market order at the following open.
- Stop: 1 cent above the day's high at the trigger close; fixed. Skip if risk > 1.5 x R20 or the
  target (midpoint of the day's range at the signal bar's close) is less than 1R away.
- ``early_extreme_reversal`` exits at that target (checked at bar closes) or 15:55;
  ``early_extreme_reversal_close`` holds to 15:55.
- One trade per ETF per day; skip days that gapped 1.5%+, follow an outsized day (prior range > 2.5 x
  the 20 days before it), or are scheduled FOMC days.
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

ANCHOR_BAR = 18
LAST_SIGNAL_BAR = 60
NEAR_R, OVER_R = 0.25, 0.5
BODY_MIN = 0.40
MAX_RISK_R = 1.5
MIN_TARGET_R = 1.0
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


def _bear_signal(b) -> bool:
    rng = b.high - b.low
    return rng > 0 and b.close < b.open and (b.open - b.close) >= BODY_MIN * rng and b.close <= b.low + rng / 3


def _bull_signal(b) -> bool:
    rng = b.high - b.low
    return rng > 0 and b.close > b.open and (b.close - b.open) >= BODY_MIN * rng and b.close >= b.high - rng / 3


@register
class EarlyExtremeReversal(Strategy):
    name = "early_extreme_reversal"
    summary = "After 11:00, fade a failed probe of the day's early high or low back toward the day's middle (index ETFs)"
    source = "Senior expert's candidate 1 (Dec 18 2026): Brooks failed new high/low of day, Nison spring/upthrust; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []   # own record of completed sessions (the engine keeps only 10)

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.h18 = self.l18 = None
        self.pending = None     # (sign, signal bar, target) waiting for the trigger bar
        self.done = False
        self.skip_day: bool | None = None
        self.target = None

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

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.bars.append(b)
        n = len(self.bars)
        if self.skip_day is None:
            self.skip_day = not self._ordinary_day(ctx)
        if n == ANCHOR_BAR:
            self.h18 = max(x.high for x in self.bars)
            self.l18 = min(x.low for x in self.bars)
        if self.skip_day or self.done or self.h18 is None or n <= ANCHOR_BAR:
            return None
        last20 = self.bars[-20:]
        r20 = sum(x.high - x.low for x in last20) / len(last20)
        day_hi = max(x.high for x in self.bars)
        day_lo = min(x.low for x in self.bars)
        sig = None
        if self.pending is not None:
            sign, sb, target = self.pending
            self.pending = None
            if ctx.entries_allowed and r20 > 0:
                if sign < 0 and b.close < sb.low:
                    stop = round(day_hi + TICK, 2)
                    risk = stop - b.close
                    if 0 < risk <= MAX_RISK_R * r20 and b.close - target >= MIN_TARGET_R * risk:
                        sig = Signal(ctx.symbol, Side.SHORT, stop,
                                     f"Failed probe of the day's 11:00 high {self.h18:.2f}: bear signal bar "
                                     f"{sb.high:.2f}-{sb.low:.2f}, next bar closed below it; target the day's "
                                     f"middle {target:.2f}", self.name)
                elif sign > 0 and b.close > sb.high:
                    stop = round(day_lo - TICK, 2)
                    risk = b.close - stop
                    if 0 < risk <= MAX_RISK_R * r20 and target - b.close >= MIN_TARGET_R * risk:
                        sig = Signal(ctx.symbol, Side.LONG, stop,
                                     f"Failed probe of the day's 11:00 low {self.l18:.2f}: bull signal bar "
                                     f"{sb.low:.2f}-{sb.high:.2f}, next bar closed above it; target the day's "
                                     f"middle {target:.2f}", self.name)
            if sig is not None:
                self.done = True
                self.target = target
                return sig
        if n > LAST_SIGNAL_BAR or r20 <= 0:
            return None
        mid = (day_hi + day_lo) / 2
        if _bear_signal(b) and self.h18 - NEAR_R * r20 <= b.high <= self.h18 + OVER_R * r20:
            self.pending = (-1, b, mid)
        elif _bull_signal(b) and self.l18 - OVER_R * r20 <= b.low <= self.l18 + NEAR_R * r20:
            self.pending = (1, b, mid)
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached   # False = close at the next open: the day's middle was reached


@register
class EarlyExtremeReversalClose(EarlyExtremeReversal):
    name = "early_extreme_reversal_close"
    summary = "early_extreme_reversal, held to 15:55 (no target)"
    source = "Version 'close' of the pre-registered early-extreme reversal (Dec 18 2026); not yet tested"
    use_target = False

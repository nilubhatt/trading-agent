"""Gap day: failed counter-move into the 20-bar EMA, trade with the gap (index ETFs). OFF by default.

Candidate 3 of the senior expert's first ranked list (Dec 18 2026). The rule was written before any
test in ``knowledge-base/strategies/gap_ema_continuation/README.md``; this module follows it. No
tunable settings (``param_space`` is empty): only Nil can turn it on.

Gap down (gap up is the mirror), 5-minute bars numbered from 1:
- EMA20 of 5-minute closes carried across days; ATR = 14-day mean daily true range.
- Gap: open <= prior close - 0.3 x ATR and open below the EMA as of the prior close.
- Dead for the day once any bar closes above the EMA.
- Signal: the first good bear bar in bars 2-12 with its high within 0.25 x R20 of the EMA.
- Trigger: the next bar closes below the signal bar's low -> market at the following open.
- Stop 1 cent above the rally's high (from the day's low before the signal bar through the trigger);
  target the day's low at the signal bar. Skip if risk > 1.5 x R20 or the target is under 1R away.
- ``gap_ema_continuation`` exits at the target or 15:55; ``gap_ema_continuation_close`` holds to 15:55.
- Skip days that opened 1.5%+ from the prior close, scheduled FOMC days and days after an outsized day.
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

EMA_N = 20
ALPHA = 2 / (EMA_N + 1)
ATR_DAYS = 14
GAP_ATR = 0.3
FIRST_SIGNAL, LAST_SIGNAL = 2, 12
NEAR_R = 0.25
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
class GapEmaContinuation(Strategy):
    name = "gap_ema_continuation"
    summary = "On a gap day, trade with the gap after the first counter-move stalls at the 20-bar EMA (index ETFs)"
    source = "Senior expert's candidate 3 (Dec 18 2026): Brooks gap-day opening patterns, Nison windows; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []
        self.ema: float | None = None
        self.seen = 0            # closes folded into the EMA so far
        self.ranges: list[float] = []   # last 20 bar ranges, carried across days (bars 2-12 need yesterday's)

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.sign = 0            # -1 gap down, +1 gap up, 0 no setup today
        self.dead = False
        self.pending = None      # (signal bar index, target) waiting for the trigger bar
        self.done = False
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

    def _gap_sign(self, ema_before: float | None) -> int:
        if ema_before is None or self.seen < EMA_N or len(self.days) < ATR_DAYS + 1:
            return 0
        trs = []
        for a, d in zip(self.days[-ATR_DAYS - 1:-1], self.days[-ATR_DAYS:]):
            trs.append(max(d["high"], a["close"]) - min(d["low"], a["close"]))
        atr = sum(trs) / len(trs)
        o, pc = self.bars[0].open, self.days[-1]["close"]
        if atr <= 0:
            return 0
        if o <= pc - GAP_ATR * atr and o < ema_before:
            return -1
        if o >= pc + GAP_ATR * atr and o > ema_before:
            return 1
        return 0

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        ema_before = self.ema
        self.ema = b.close if self.ema is None else self.ema + ALPHA * (b.close - self.ema)
        self.seen += 1
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.bars.append(b)
        n = len(self.bars)
        if n == 1:
            self.sign = self._gap_sign(ema_before) if self._ordinary_day(ctx) else 0
        if not self.sign or self.done:
            return None
        s = self.sign
        if (s < 0 and b.close > self.ema) or (s > 0 and b.close < self.ema):
            self.dead = True
        r20 = sum(self.ranges) / len(self.ranges)
        if self.pending is not None:
            k, target = self.pending
            self.pending = None
            sb = self.bars[k]
            before = self.bars[:k]
            if s < 0:
                lo_i = min(range(len(before)), key=lambda i: before[i].low)
                stop = round(max(x.high for x in self.bars[lo_i:]) + TICK, 2)
                risk = stop - b.close
                fired = b.close < sb.low and 0 < risk <= MAX_RISK_R * r20 and b.close - target >= MIN_TARGET_R * risk
                side, word = Side.SHORT, "down"
            else:
                hi_i = max(range(len(before)), key=lambda i: before[i].high)
                stop = round(min(x.low for x in self.bars[hi_i:]) - TICK, 2)
                risk = b.close - stop
                fired = b.close > sb.high and 0 < risk <= MAX_RISK_R * r20 and target - b.close >= MIN_TARGET_R * risk
                side, word = Side.LONG, "up"
            self.done = True     # one sequence a day: the first signal bar decides
            if fired and ctx.entries_allowed:
                self.target = target
                return Signal(ctx.symbol, side, stop,
                              f"Gap {word} day: the counter-move stalled at the 20-bar EMA {self.ema:.2f} and the next "
                              f"bar broke the signal bar; target the day's extreme {target:.2f}", self.name)
            return None
        if self.dead or n < FIRST_SIGNAL or n > LAST_SIGNAL or r20 <= 0:
            return None
        near = self.ema - NEAR_R * r20 <= (b.high if s < 0 else b.low) <= self.ema + NEAR_R * r20
        if near and (_bear_signal(b) if s < 0 else _bull_signal(b)):
            day = self.bars
            target = min(x.low for x in day) if s < 0 else max(x.high for x in day)
            self.pending = (n - 1, target)
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached


@register
class GapEmaContinuationClose(GapEmaContinuation):
    name = "gap_ema_continuation_close"
    summary = "gap_ema_continuation, held to 15:55 (no target)"
    source = "Version 'close' of the pre-registered gap-day EMA continuation (Dec 18 2026); not yet tested"
    use_target = False

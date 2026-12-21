"""Opening reversal at the 60-minute EMA, second entry (double top / double bottom), index ETFs. OFF by default.

Rank 1 of the senior expert's third ranked list (Dec 21 2026). The rule was written before any test in
``knowledge-base/strategies/opening_ema60_double/README.md``; this module follows it. No tunable settings
(``param_space`` is empty): only Nil can turn it on.

Prices are mirrored for longs (high <-> -low) so one short-side state machine serves both ways.
Short side, 5-minute bars numbered from 1 (bar 1 = 09:30-09:35):
- EMA60 = 20-period EMA of 60-minute closes (blocks 09:30-10:30, ..., 14:30-15:30, 15:30-16:00) built
  here from the strategy's own 5-minute bars and carried across days. A bar is judged against the value
  from the last 60-minute block completed BEFORE that bar opened (no look-ahead).
- R20 = mean high-low range of the last 20 five-minute bars, carried across days.
- (1) Today's open <= EMA60 - 0.5 x R20 (R20 of the 20 bars before the open).
- (2) H1 = the highest high since the open (or since a reset), fixed once a LATER bar's low is at least
  0.5 x R20 below it, and then only if H1 is within [EMA60 - 0.25 x R20, EMA60 + 0.5 x R20]. Below the
  band: reset and look for a new H1. Above the band: no setup today.
- (3) H2 = a high after that pullback with |H2 - H1| <= 0.25 x R20 (the highest such high; a higher one
  still within 0.25 x R20 of H1 becomes the new H2). A high more than 0.25 x R20 above H1 starts a new H1.
- (4) Signal bar: the first good bear bar (body >= 40% of range, close in the lower third) among the H2
  bar and the 3 bars after it, with high >= max(H1, H2) - 0.25 x R20 and H2 <= EMA60 + 0.5 x R20.
  H1, H2 and the signal bar must all be in bars 1-24.
- Trigger: the next bar closes below the signal bar's low -> market at the following open.
- Stop 1 cent above the highest high since H1 (through the trigger bar); fixed. Skip if risk > 1.5 x R20
  or the stop is not above the trigger close. ``ema60_double`` exits at 2R (a bar close through the
  target by 1 cent, out at the next open) or 15:55; ``ema60_double_close`` (the control) holds to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import et_time, session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

EMA_N = 20
ALPHA = 2 / (EMA_N + 1)
HOUR_SLOTS = 12          # twelve 5-minute bars to an hour block; the last block (15:30-16:00) has six
LAST_BLOCK = 6
OPEN_AWAY_R = 0.5
NEAR_R, OVER_R = 0.25, 0.5
PULL_R = 0.5
TWIN_R = 0.25
SIGNAL_WINDOW = 3        # the H2 bar and the 3 bars after it
LAST_SETUP_BAR = 24      # H1, H2 and the signal bar in bars 1-24 (closing by 11:30)
LAST_TRIGGER_BAR = 25    # the trigger bar closes by 11:35 -> entry at the 11:35 open at the latest
BODY_MIN = 0.40
MAX_RISK_R = 1.5
TARGET_R = 2.0
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


class _M:
    """A bar seen from the short side: for longs every price is negated and high/low swap."""
    __slots__ = ("open", "high", "low", "close")

    def __init__(self, b, f: int):
        if f > 0:
            self.open, self.high, self.low, self.close = b.open, b.high, b.low, b.close
        else:
            self.open, self.high, self.low, self.close = -b.open, -b.low, -b.high, -b.close


def _good_bear(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close < m.open and (m.open - m.close) >= BODY_MIN * rng and m.close <= m.low + rng / 3


def _slot(ts) -> int:
    t = et_time(ts)
    return (t.hour * 60 + t.minute - 570) // 5


def _block(slot: int) -> int:
    return min(max(slot, 0) // HOUR_SLOTS, LAST_BLOCK)


def _block_end(block: int) -> int:
    return 77 if block >= LAST_BLOCK else block * HOUR_SLOTS + HOUR_SLOTS - 1


@register
class Ema60Double(Strategy):
    name = "ema60_double"
    summary = "Opening move into the 60-minute EMA, second entry (double top / double bottom) reversal (index ETFs)"
    source = ("Senior expert's third ranked list, rank 1 (Dec 21 2026): Brooks 48a/48b/48c, opening scalping "
              "video, QA8b; Nison moving averages; not yet tested")
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []        # own record of completed sessions
        self.ema60: float | None = None   # EMA of completed 60-minute closes, carried across days
        self.hours = 0                    # 60-minute closes folded in so far
        self.open_block: int | None = None
        self.open_close: float | None = None
        self.ranges: list[float] = []     # last 20 five-minute ranges, carried across days

    # --- 60-minute EMA -------------------------------------------------------------------------------
    def _fold(self) -> None:
        if self.open_close is None:
            return
        c = self.open_close
        self.ema60 = c if self.ema60 is None else self.ema60 + ALPHA * (c - self.ema60)
        self.hours += 1
        self.open_block = self.open_close = None

    def start_day(self) -> None:
        self._fold()                      # a block cut short (half day, missing bars) closes with the day
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.mb: list[_M] = []            # today's bars seen from the setup's side
        self.f = 0                        # +1 short setup, -1 long setup (mirrored), 0 none today
        self.done = False
        self.phase = 0                    # 0 seeking H1, 1 H1 fixed (seeking H2 and the signal bar)
        self.hi = self.hi_n = None        # H1 candidate and its bar index (0-based)
        self.h1 = self.h1_n = None
        self.h2 = self.h2_n = None
        self.spent = False                # the first signal bar of this H2 window has been used
        self.pending = None               # signal bar waiting for its trigger bar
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

    def _side_today(self, ctx: BarContext, r20_before: float | None) -> int:
        if self.ema60 is None or self.hours < EMA_N or not r20_before or r20_before <= 0:
            return 0
        if not self._ordinary_day(ctx):
            return 0
        o = self.bars[0].open
        if o <= self.ema60 - OPEN_AWAY_R * r20_before:
            return 1          # opened below: rally into the EMA, sell the double top
        if o >= self.ema60 + OPEN_AWAY_R * r20_before:
            return -1         # opened above: sell-off into the EMA, buy the double bottom
        return 0

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        slot = _slot(b.ts)
        blk = _block(slot)
        if self.open_block is not None and blk != self.open_block:
            self._fold()                  # the previous block's last bar was missing
        ema_now = self.ema60              # value from the last block completed before this bar opened
        r20_before = sum(self.ranges) / len(self.ranges) if len(self.ranges) >= 20 else None
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.bars.append(b)
        n = len(self.bars)
        if n == 1:
            self.f = self._side_today(ctx, r20_before)
        try:
            return self._step(ctx, n, ema_now)
        finally:
            self.open_block, self.open_close = blk, b.close
            if slot >= _block_end(blk):
                self._fold()

    def _step(self, ctx: BarContext, n: int, ema_now: float | None) -> Signal | None:
        if not self.f or self.done or ema_now is None:
            return None
        f = self.f
        m = _M(ctx.bar, f)
        self.mb.append(m)
        r20 = sum(self.ranges) / len(self.ranges)
        if r20 <= 0:
            return None
        e = f * ema_now
        k = n - 1
        if self.pending is not None:
            sb = self.pending
            self.pending = None
            if m.close < sb.low and n <= LAST_TRIGGER_BAR:
                stop_m = max(x.high for x in self.mb[self.h1_n:]) + TICK
                risk = stop_m - m.close
                if 0 < risk <= MAX_RISK_R * r20 and ctx.entries_allowed:
                    self.done = True
                    self.target = f * (m.close - TARGET_R * risk)
                    word = "double top" if f > 0 else "double bottom"
                    return Signal(ctx.symbol, Side.SHORT if f > 0 else Side.LONG, round(f * stop_m, 2),
                                  f"Opening move into the 60-minute EMA {ema_now:.2f}: {word} "
                                  f"{f * self.h1:.2f}/{f * self.h2:.2f}, the bar after the signal bar broke it; "
                                  f"target 2R at {self.target:.2f}", self.name)
        if n > LAST_SETUP_BAR:
            return None
        if self.phase == 0:
            if self.hi is None or m.high > self.hi:
                self.hi, self.hi_n = m.high, k
            elif m.low <= self.hi - PULL_R * r20:
                if self.hi > e + OVER_R * r20:
                    self.done = True          # the opening move went through the EMA: no setup today
                elif self.hi < e - NEAR_R * r20:
                    self.hi = self.hi_n = None   # the move did not reach the EMA: look for a new first high
                else:
                    self.phase, self.h1, self.h1_n = 1, self.hi, self.hi_n
                    self.h2 = self.h2_n = None
            return None
        if m.high > self.h1 + TWIN_R * r20:
            # the second high went too far past the first: it becomes a new first-high candidate
            self.phase, self.hi, self.hi_n = 0, m.high, k
            self.h1 = self.h1_n = self.h2 = self.h2_n = None
            return None
        if m.high >= self.h1 - TWIN_R * r20 and (self.h2 is None or m.high > self.h2):
            self.h2, self.h2_n, self.spent = m.high, k, False
        if (self.h2 is not None and not self.spent and k - self.h2_n <= SIGNAL_WINDOW and _good_bear(m)
                and m.high >= max(self.h1, self.h2) - TWIN_R * r20):
            self.spent = True                 # only the first good signal bar of this window counts
            if self.h2 <= e + OVER_R * r20:
                self.pending = m
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        c = ctx.bar.close
        reached = c <= self.target - TICK if trade.side.sign < 0 else c >= self.target + TICK
        return not reached   # False = out at the next open: the 2R target was traded through


@register
class Ema60DoubleClose(Ema60Double):
    name = "ema60_double_close"
    summary = "ema60_double, same entries, held to 15:55 (no target; the control)"
    source = "Control version of the pre-registered 60-minute EMA double top/bottom (Dec 21 2026); not yet tested"
    use_target = False

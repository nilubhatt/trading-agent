"""Late trap on a trend day (index ETFs). OFF by default; history test first.

Candidate 3 of the senior expert's ranked list (Dec 21 2026). The rule was written before any test in
``knowledge-base/strategies/late_trend_trap/README.md``; this module follows it. No tunable settings
(``param_space`` is empty): only Nil can turn it on.

Bull day (bear is the mirror; prices are negated for shorts so one long-side state machine serves both):
- At the close of bar 54 (14:00 ET) the day is a bull trend day when close54 - open >= 0.5 x daily ATR(14),
  close54 is in the top 30% of the day's range, and at least 70% of the closes in bars 13-54 are above the
  20-bar EMA (EMA of 5-minute closes, carried across days).
- Pmax = the largest pullback in bars 7-54: for each bar k, the day's high through bar k-1 minus bar k's low.
- Bars 55-72: H = the day's high; L = the lowest low since the bar that made H. The pullback qualifies while
  H - L >= 1.5 x Pmax, H - L >= 1.0 x R20 and L >= day low + 0.5 x (H - day low).
- Signal: the first good bull bar (body >= 40% of its range, close in the top third) with its low within
  0.5 x R20 of L, while the pullback qualifies, closing no later than bar 72. One signal bar per pullback.
- Trigger: the next bar closes above the signal bar's high -> market at the following open.
- Stop 1 cent below the lowest low since H (through the trigger bar); fixed. Skip if risk > 1.5 x R20, the
  stop is not below the trigger close, or the target H + 1 cent is less than 1R away.
- ``late_trend_trap`` exits when a bar closes at or beyond the target (out at the next open), else 15:55;
  ``late_trend_trap_close`` (the control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and days
  after an outsized day (prior range > 2.5 x the 20 days before it).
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
CLASSIFY_BAR = 54            # 14:00 ET close
SHARE_FIRST = 13             # EMA share counted over bars 13-54
PMAX_FIRST = 7               # Pmax over bars 7-54
LAST_SIGNAL = 72             # signal bar closes no later than 15:30
MOVE_ATR = 0.5
CLOSE_POS = 0.7
EMA_SHARE = 0.7
DEPTH_PMAX = 1.5
DEPTH_R = 1.0
HOLD_HALF = 0.5
NEAR_L_R = 0.5
BODY_MIN = 0.40
MAX_RISK_R = 1.5
MIN_TARGET_R = 1.0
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


def _good_bull(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close > m.open and (m.close - m.open) >= BODY_MIN * rng and m.close >= m.high - rng / 3


def classify(bars: list, sides: list[int], atr: float) -> int:
    """+1 bull trend day, -1 bear trend day, 0 neither, judged on bars 1-54 (``bars`` holds them)."""
    if len(bars) < CLASSIFY_BAR or atr <= 0:
        return 0
    day = bars[:CLASSIFY_BAR]
    o, c = day[0].open, day[-1].close
    hi, lo = max(b.high for b in day), min(b.low for b in day)
    if hi <= lo:
        return 0
    counted = sides[SHARE_FIRST - 1:CLASSIFY_BAR]
    need = EMA_SHARE * len(counted)
    if (c - o >= MOVE_ATR * atr and c >= lo + CLOSE_POS * (hi - lo)
            and sum(1 for x in counted if x > 0) >= need):
        return 1
    if (o - c >= MOVE_ATR * atr and c <= hi - CLOSE_POS * (hi - lo)
            and sum(1 for x in counted if x < 0) >= need):
        return -1
    return 0


def pmax(ms: list[_M]) -> float:
    """Largest pullback in bars 7-54 of mirrored bars: the day's high through bar k-1 minus bar k's low."""
    best, run_hi = 0.0, None
    for k, m in enumerate(ms[:CLASSIFY_BAR], start=1):
        if run_hi is not None and k >= PMAX_FIRST:
            best = max(best, run_hi - m.low)
        run_hi = m.high if run_hi is None else max(run_hi, m.high)
    return best


@register
class LateTrendTrap(Strategy):
    name = "late_trend_trap"
    summary = "On a day that is a trend day by 14:00, buy the late, unusually deep pullback (sell the late rally) for the day's extreme (index ETFs)"
    source = "Senior expert's candidate 3 (Dec 21 2026): Brooks end-of-day traps, late larger pullback, trend-resumption day; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []      # own record of completed sessions (the engine keeps only 10)
        self.ema: float | None = None
        self.ranges: list[float] = []   # last 20 bar ranges, carried across days

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.sides: list[int] = []      # today: +1 close above the EMA, -1 below, 0 on it
        self.ordinary: bool | None = None
        self.s = 0                      # +1 bull trend day, -1 bear, 0 none (decided at bar 54)
        self.pmax = 0.0
        self.hi = None                  # mirrored day high H
        self.low_since = None           # mirrored lowest low since the bar that made H
        self.used = False               # the current pullback's one signal bar has been seen
        self.pending = None             # mirrored signal bar waiting for the trigger bar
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

    def _atr(self) -> float:
        trs = [max(d["high"], a["close"]) - min(d["low"], a["close"])
               for a, d in zip(self.days[-ATR_DAYS - 1:-1], self.days[-ATR_DAYS:])]
        return sum(trs) / len(trs) if trs else 0.0

    def _classify(self) -> None:
        self.s = classify(self.bars, self.sides, self._atr())
        if not self.s:
            return
        ms = [_M(x, self.s) for x in self.bars]
        self.pmax = pmax(ms)
        self.hi = max(m.high for m in ms)
        at = max(i for i, m in enumerate(ms) if m.high == self.hi)
        after = ms[at + 1:]
        self.low_since = min(m.low for m in after) if after else None

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ema = b.close if self.ema is None else self.ema + ALPHA * (b.close - self.ema)
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.sides.append(1 if b.close > self.ema else -1 if b.close < self.ema else 0)
        self.bars.append(b)
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary or self.done:
            return None
        if n == CLASSIFY_BAR:
            self._classify()
        if n <= CLASSIFY_BAR or not self.s:
            return None
        s = self.s
        m = _M(b, s)
        r20 = sum(self.ranges) / len(self.ranges)
        if self.pending is not None:
            sb = self.pending
            self.pending = None
            self.used = True             # the first signal bar of this pullback decides
            low_since = m.low if self.low_since is None else min(self.low_since, m.low)
            if m.close > sb.high:
                stop_m = low_since - TICK
                risk = m.close - stop_m
                tgt_m = self.hi + TICK
                if (ctx.entries_allowed and 0 < risk <= MAX_RISK_R * r20
                        and tgt_m - m.close >= MIN_TARGET_R * risk):
                    self.target = round(s * tgt_m, 2)
                    side, word = (Side.LONG, "pullback") if s > 0 else (Side.SHORT, "rally")
                    day = "bull" if s > 0 else "bear"
                    return Signal(ctx.symbol, side, round(s * stop_m, 2),
                                  f"Late {word} on a {day} trend day (judged at 14:00): depth {self.hi - low_since:.2f} "
                                  f">= 1.5 x the day's earlier largest {self.pmax:.2f}, held the {'upper' if s > 0 else 'lower'} "
                                  f"half; signal bar broken; target the day's extreme {self.target:.2f}", self.name)
        if m.high > self.hi:             # a new day extreme ends the pullback
            self.hi = m.high
            self.low_since = None
            self.used = False
            return None
        self.low_since = m.low if self.low_since is None else min(self.low_since, m.low)
        if self.used or n > LAST_SIGNAL or r20 <= 0:
            return None
        day_lo = min(x.low for x in (_M(y, s) for y in self.bars))
        depth = self.hi - self.low_since
        qualifies = (depth >= DEPTH_PMAX * self.pmax and depth >= DEPTH_R * r20
                     and self.low_since >= day_lo + HOLD_HALF * (self.hi - day_lo))
        if qualifies and _good_bull(m) and m.low <= self.low_since + NEAR_L_R * r20:
            self.pending = m
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached   # False = close at the next open: the day's extreme was traded through


@register
class LateTrendTrapClose(LateTrendTrap):
    name = "late_trend_trap_close"
    summary = "late_trend_trap, the same entries held to 15:55 (no target; the control)"
    source = "Control version of the pre-registered late trap on a trend day (Dec 21 2026); not yet tested"
    use_target = False

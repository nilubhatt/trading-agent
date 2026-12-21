"""Late test of the open on trading-range days: second-entry fade from the day's extreme (index ETFs). OFF by default.

Candidate 7 of the senior expert's third ranked list (Dec 21 2026). The rule was written before any
test in ``knowledge-base/strategies/open_fade_late/README.md``; this module follows it. No tunable
settings (``param_space`` is empty): only Nil can turn it on.

Short side (long is the mirror near the day's low), 5-minute bars numbered from 1:
- Daily trading-range context, from the strategy's own completed days: at least 5 of the last 10 daily
  bodies <= 40% of their daily range, or at least 6 direction changes among the last 10 close-to-close
  moves.
- At the close of bar 54 (14:00 ET) the day's 09:30 open lies in the middle third of the day's range.
- Bars 55-72: S1 = the first good bear bar whose high is within 0.5 x R20 of the day's high and whose
  close is at least 1.0 x R20 above the open. S1 is not traded.
- S2 = a later good bear bar within 10 bars after S1 (and by bar 72) with its high >= day high - 0.25 x R20
  and <= (day high at S1) + 0.5 x R20.
- Trigger: the next bar closes below S2's low -> market at the following open. If it does not, a later
  qualifying bar inside the 10 bars may be S2. Once a trigger fires (taken or skipped) that side is done.
- Stop 1 cent above the highest high since S1; fixed. Skip if risk > 1.5 x R20, the stop is not above the
  trigger close, or the open is less than 1R below the trigger close.
- ``open_fade_late`` exits when a bar closes at or through the 09:30 open (out at the next open), else
  15:55; ``open_fade_late_close`` (the control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

CHECK_BAR = 54
FIRST_SIGNAL, LAST_SIGNAL = 55, 72
S2_WITHIN = 10
S1_NEAR_R, S1_AWAY_R = 0.5, 1.0
S2_NEAR_R, S2_OVER_R = 0.25, 0.5
BODY_MIN = 0.40
MAX_RISK_R = 1.5
MIN_TARGET_R = 1.0
TR_DAYS = 10
SMALL_BODY = 0.40
SMALL_BODY_MIN = 5
FLIPS_MIN = 6
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


class _M:
    """A bar seen from one side: for the long side every price is negated and high/low swap, so the
    short-side state machine (fade from the high) serves both ways."""
    __slots__ = ("open", "high", "low", "close")

    def __init__(self, b, s: int):
        if s < 0:
            self.open, self.high, self.low, self.close = b.open, b.high, b.low, b.close
        else:
            self.open, self.high, self.low, self.close = -b.open, -b.low, -b.high, -b.close


def _good_bear(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close < m.open and (m.open - m.close) >= BODY_MIN * rng and m.close <= m.low + rng / 3


def trading_range_daily(days: list[dict]) -> bool:
    """At least 5 of the last 10 daily bodies <= 40% of their range, or at least 6 direction changes
    among the last 10 close-to-close moves (11 closes, 9 neighbouring pairs of moves)."""
    if len(days) < TR_DAYS + 1:
        return False
    last = days[-TR_DAYS:]
    small = 0
    for d in last:
        rng = d["high"] - d["low"]
        if rng <= 0 or abs(d["close"] - d["open"]) <= SMALL_BODY * rng:
            small += 1
    if small >= SMALL_BODY_MIN:
        return True
    closes = [d["close"] for d in days[-TR_DAYS - 1:]]
    moves = [(b > a) - (b < a) for a, b in zip(closes, closes[1:])]
    flips = sum(1 for a, b in zip(moves, moves[1:]) if a * b < 0)
    return flips >= FLIPS_MIN


@register
class OpenFadeLate(Strategy):
    name = "open_fade_late"
    summary = ("After 14:00 on a two-sided day in a sideways daily chart, fade a second entry from the day's "
               "high or low back toward the 09:30 open (index ETFs)")
    source = "Senior expert's candidate 7 (Dec 21 2026): Brooks open as a magnet, late second entries; not yet tested"
    param_space = {}
    use_target = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []        # own record of completed sessions (open, high, low, close)
        self.ranges: list[float] = []     # last 20 bar ranges, carried across days

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.ordinary: bool | None = None
        self.armed = False                # set at bar 54 when the day qualifies
        self.done = False
        self.target = None
        # per side (-1 short near the high, +1 long near the low), all in mirrored prices
        self.side = {s: {"s1": None, "s1_top": None, "top": None, "pending": None, "over": False}
                     for s in (-1, 1)}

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

    def _check_day(self) -> bool:
        if not trading_range_daily(self.days):
            return False
        hi = max(x.high for x in self.bars)
        lo = min(x.low for x in self.bars)
        rng = hi - lo
        o = self.bars[0].open
        return rng > 0 and lo + rng / 3 <= o <= hi - rng / 3

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.bars.append(b)
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary or self.done:
            return None
        if n == CHECK_BAR:
            self.armed = self._check_day()
            return None
        if not self.armed or n < FIRST_SIGNAL:
            return None
        r20 = sum(self.ranges) / len(self.ranges)
        if r20 <= 0:
            return None
        for s in (-1, 1):
            sig = self._side_bar(s, ctx, n, r20)
            if sig is not None:
                self.done = True
                return sig
        return None

    def _side_bar(self, s: int, ctx: BarContext, n: int, r20: float) -> Signal | None:
        st = self.side[s]
        if st["over"]:
            return None
        m = _M(ctx.bar, s)
        mo = self.bars[0].open if s < 0 else -self.bars[0].open             # the open, mirrored
        day_top = max(_M(x, s).high for x in self.bars)                    # day's high (mirrored)
        if st["s1"] is not None:
            st["top"] = max(st["top"], m.high)                             # highest high since S1
        if st["pending"] is not None:
            sb = st["pending"]
            st["pending"] = None
            if m.close < sb.low:
                st["over"] = True                                          # trigger fired: side done
                stop_m = st["top"] + TICK
                risk = stop_m - m.close
                room = m.close - mo                                        # distance to the open
                if 0 < risk <= MAX_RISK_R * r20 and room >= MIN_TARGET_R * risk and ctx.entries_allowed:
                    self.target = self.bars[0].open
                    stop = round(stop_m if s < 0 else -stop_m, 2)
                    word = "high" if s < 0 else "low"
                    return Signal(ctx.symbol, Side.SHORT if s < 0 else Side.LONG, stop,
                                  f"Second entry from the day's {word} after 14:00 on a two-sided day in a "
                                  f"trading-range daily chart; target the 09:30 open {self.target:.2f}", self.name)
                return None
        if n > LAST_SIGNAL:
            return None
        if st["s1"] is None:
            if (_good_bear(m) and m.high >= day_top - S1_NEAR_R * r20
                    and m.close >= mo + S1_AWAY_R * r20):
                st["s1"], st["s1_top"], st["top"] = n, day_top, m.high
            return None
        if n - st["s1"] > S2_WITHIN:
            st["over"] = True                                              # no S2 within 10 bars
            return None
        if (_good_bear(m) and m.high >= day_top - S2_NEAR_R * r20
                and m.high <= st["s1_top"] + S2_OVER_R * r20):
            st["pending"] = m
        return None

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_target or self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached   # False = close at the next open: the 09:30 open was traded through


@register
class OpenFadeLateClose(OpenFadeLate):
    name = "open_fade_late_close"
    summary = "open_fade_late, the same entries held to 15:55 (the control)"
    source = "Control version of the pre-registered late open fade (Dec 21 2026); not yet tested"
    use_target = False

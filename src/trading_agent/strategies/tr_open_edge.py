"""Trading-range open: edge reversal inside the opening range, target the middle (index ETFs). OFF by default.

Rank 2 of the senior expert's ranked list of Dec 21 2026 (knowledge-base/sme/ranked.md). The rule was
written before any test in ``knowledge-base/strategies/tr_open_edge/README.md``; this module follows it.
No tunable settings (``param_space`` is empty): only Nil can turn it on.

5-minute regular-hours bars numbered from 1 (bar 1 = 09:30-09:35). Long side (short is the mirror):
- R20 = mean high-low range of the last 20 bars, carried across days.
- TR-open test at the close of bar 6 (10:00): (a) at least 4 of bars 1-6 have a body under 50% of their
  range; (b) at least 3 of bars 2-6 overlap the prior bar by at least 50% of the smaller bar's range;
  (c) bar 6 closes in the middle 50% of the bars 1-6 range; (d) at most one of bars 1-6 is a good trend bar
  (body >= 60% of range and range >= R20). Not all true: no trade today.
- OR_t = high and low of today's bars 1..t-1. The TR-open state ends (no new trades) once a bar from bar
  7 on closes 0.5 x R20 or more beyond its OR_t.
- Signal bar t in 7-24: OR_t height >= 2 x R20; a bull bar (close > open, close in the top half of its
  range, range <= R20) with its low inside the bottom 25% of OR_t and its high NOT in the top third of OR_t.
- Trigger (no resting stop entries in the live engine): the next bar closes above the signal bar's high
  -> market at the following open.
- Stop: 1 cent below the OR low at entry (today's low through the trigger bar); fixed. Target: the OR
  midpoint at entry, counted only when a bar closes 1 cent through it (out at the next open). Skip if
  risk > 1.5 x R20, if the stop is not below the trigger close, or if the target is under 1R away.
- ``tr_open_edge`` exits at the target or at the close of bar 36 (12:30); ``tr_open_edge_close`` (the
  control) takes the same entries and holds to 15:55.
- At most 2 trades per ETF per day, one open at a time. Skip scheduled FOMC days, days that opened 1.5%+
  from the prior close and days after an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

CLASSIFY_BAR = 6
FIRST_SIGNAL, LAST_SIGNAL = 7, 24
TIME_EXIT_BAR = 36
SMALL_BODY = 0.50          # (a) body under 50% of the range
SMALL_MIN = 4              # (a) at least 4 of bars 1-6
OVERLAP = 0.50             # (b) overlap >= 50% of the smaller bar's range
OVERLAP_MIN = 3            # (b) at least 3 of bars 2-6
MID_LO, MID_HI = 0.25, 0.75   # (c) bar 6 closes in the middle 50%
TREND_BODY = 0.60          # (d) good trend bar: body >= 60% of range ...
TREND_RANGE_R = 1.0        # ... and range >= 1.0 x R20
TREND_MAX = 1              # (d) at most one
END_R = 0.5                # state ends on a close 0.5 x R20 beyond the OR
MIN_OR_R = 2.0             # OR height >= 2 x R20
EDGE = 0.25                # signal bar's low inside the bottom 25% of the OR
NOT_TOP = 1 / 3            # never off a bar whose high is in the top third of the OR
MAX_SIGNAL_R = 1.0         # signal bar range <= 1 x R20
MAX_RISK_R = 1.5
MIN_TARGET_R = 1.0
MAX_TRADES = 2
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


def tr_open(bars, r20s) -> bool:
    """The TR-open test on bars 1-6 (``r20s`` = R20 as it stood at each of those bars)."""
    six = bars[:CLASSIFY_BAR]
    if len(six) < CLASSIFY_BAR:
        return False
    small = sum(1 for b in six if (b.high - b.low) <= 0 or abs(b.close - b.open) < SMALL_BODY * (b.high - b.low))
    over = 0
    for a, b in zip(six, six[1:]):
        smaller = min(a.high - a.low, b.high - b.low)
        if min(a.high, b.high) - max(a.low, b.low) >= OVERLAP * smaller:
            over += 1
    hi, lo = max(b.high for b in six), min(b.low for b in six)
    h = hi - lo
    mid_ok = h > 0 and lo + MID_LO * h <= six[-1].close <= lo + MID_HI * h
    trend = 0
    for b, r in zip(six, r20s):
        rng = b.high - b.low
        if rng > 0 and abs(b.close - b.open) >= TREND_BODY * rng and rng >= TREND_RANGE_R * r:
            trend += 1
    return small >= SMALL_MIN and over >= OVERLAP_MIN and mid_ok and trend <= TREND_MAX


def _signal_bar(m: _M, or_lo: float, or_hi: float, r20: float) -> bool:
    """Long-side signal bar on mirrored prices (see the module notes)."""
    rng = m.high - m.low
    h = or_hi - or_lo
    if rng <= 0 or h <= 0 or r20 <= 0:
        return False
    return (h >= MIN_OR_R * r20 and m.close > m.open and m.close >= m.low + rng / 2 and rng <= MAX_SIGNAL_R * r20
            and or_lo <= m.low <= or_lo + EDGE * h and m.high < or_hi - NOT_TOP * h)


@register
class TrOpenEdge(Strategy):
    name = "tr_open_edge"
    summary = "On a trading-range open, buy a reversal near the bottom of the opening range (sell near the top), target the middle (index ETFs)"
    source = "Senior expert's rank 2 (Dec 21 2026): Brooks trading-range open (B05, scalping the open, 48d); not yet tested"
    param_space = {}
    use_exits = True     # target at the OR midpoint and time exit at the close of bar 36

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []
        self.ranges: list[float] = []   # last 20 bar ranges, carried across days

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.r20s: list[float] = []
        self.ordinary: bool | None = None
        self.state = False        # TR-open state on
        self.pending = None       # (side, mirrored signal bar)
        self.trades = 0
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

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        r20 = sum(self.ranges) / len(self.ranges)
        self.r20s.append(r20)
        before = self.bars[:]          # bars 1..n-1
        self.bars.append(b)
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary:
            return None
        if n == CLASSIFY_BAR:
            self.state = tr_open(self.bars, self.r20s)
            return None
        if not self.state or n < FIRST_SIGNAL or r20 <= 0:
            return None
        or_hi, or_lo = max(x.high for x in before), min(x.low for x in before)
        if b.close >= or_hi + END_R * r20 or b.close <= or_lo - END_R * r20:
            self.state = False         # the range broke: no new trades today
            self.pending = None
            return None
        sig = None
        if self.pending is not None:
            s, sb = self.pending
            self.pending = None
            m = _M(b, s)
            if m.close > sb.high and ctx.entries_allowed and self.trades < MAX_TRADES:
                hi, lo = max(x.high for x in self.bars), min(x.low for x in self.bars)   # OR at entry
                mh, ml = (hi, lo) if s > 0 else (-lo, -hi)
                stop_m = ml - TICK
                risk = m.close - stop_m
                target_m = (mh + ml) / 2
                if 0 < risk <= MAX_RISK_R * r20 and target_m - m.close >= MIN_TARGET_R * risk:
                    self.target = s * target_m
                    word, edge = ("buy", "bottom") if s > 0 else ("sell", "top")
                    sig = Signal(ctx.symbol, Side.LONG if s > 0 else Side.SHORT, round(s * stop_m, 2),
                                 f"Trading-range open: {word} a reversal at the {edge} of the opening range "
                                 f"{lo:.2f}-{hi:.2f}; target the middle {self.target:.2f}", self.name)
        if sig is not None:
            return sig
        if n > LAST_SIGNAL or self.trades >= MAX_TRADES:
            return None
        for s in (1, -1):
            mo_hi, mo_lo = (or_hi, or_lo) if s > 0 else (-or_lo, -or_hi)
            if _signal_bar(_M(b, s), mo_lo, mo_hi, r20):
                self.pending = (s, _M(b, s))
                break
        return None

    def on_trade_opened(self, trade) -> None:
        self.trades += 1

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_exits or self.target is None:
            return True
        c = ctx.bar.close
        reached = c <= self.target - TICK if trade.side.sign < 0 else c >= self.target + TICK
        if reached:
            return False                       # traded through the middle by 1 cent: out at the next open
        return len(ctx.day_bars) < TIME_EXIT_BAR   # out at the next open after the close of bar 36 (12:30)


@register
class TrOpenEdgeClose(TrOpenEdge):
    name = "tr_open_edge_close"
    summary = "tr_open_edge with the same entries, held to 15:55 (no target, no 12:30 exit): the control"
    source = "Control version of the pre-registered trading-range open edge reversal (Dec 21 2026); not yet tested"
    use_exits = False

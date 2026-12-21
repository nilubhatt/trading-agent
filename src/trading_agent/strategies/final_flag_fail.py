"""Late-trend final flag: a failed with-trend breakout of a small pattern, traded back through it (index ETFs).

OFF by default; history test first. Rank 5 of the senior expert's ranked list (Dec 21 2026). The rule was
written before any test in ``knowledge-base/strategies/final_flag_fail/README.md``; this module follows it.
No tunable settings (``param_space`` is empty): only Nil can turn it on.

Prices are mirrored for bear legs (high <-> -low) so one bull-leg state machine serves both ways. Bull leg
(short trade), 5-minute bars numbered from 1, R20 and EMA20 carried across days:
- Small pattern P completing at bar p (25-70): ii (mother bar + two inside bars), ioi (inside, outside,
  inside) or 3-6 bars whose high-low span is <= 1.5 x R20. Checked in that order (ii, ioi, then 6..3 bars);
  the first pattern that meets every condition is locked and watched until it resolves.
- Late leg: S = the day's lowest low before P's first bar (the latest bar if tied); P's first bar is at
  least 20 bars after S and at least 75% of the closes after S through p are above the EMA.
- P's high is within 0.25 x R20 of the day's high at bar p.
- Breakout: a bar in p+1..p+6 with a high at least 1 cent above P's high (bar B); else the pattern expires.
- Failure: a good bear bar in B+1..B+4 closing below P's high; the next bar closes below its low -> market
  at the following open (the live engine has no resting stop entry).
- Stop 1 cent above the highest high from B through the trigger bar; fixed. Skip if the stop is not above
  the trigger close, risk > 1.5 x R20, or P's low is less than 1R below the trigger close.
- ``final_flag_fail`` exits when a bar closes beyond P's low, or after the close of the 12th bar held
  (the entry bar is bar 1), or 15:55. ``final_flag_fail_close`` (control) holds the same entries to 15:55.
- One trade per ETF per day; skip scheduled FOMC days, days that opened 1.5%+ from the prior close and
  days after an outsized day (prior range > 2.5 x the 20 days before it).
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

EMA_N = 20
ALPHA = 2 / (EMA_N + 1)
FIRST_P, LAST_P = 25, 70          # bar numbers on which a pattern may complete
LATE_BARS = 20                    # P's first bar at least this many bars after the leg start
LATE_SHARE = 0.75                 # share of closes after the leg start above the EMA
NEAR_R = 0.25                     # P's high within this x R20 of the day's high
TIGHT_R = 1.5                     # 3-6 bar span <= this x R20
TIGHT_LENS = (6, 5, 4, 3)
BREAKOUT_BARS = 6
FAIL_BARS = 4
BODY_MIN = 0.40
MAX_RISK_R = 1.5
MIN_TARGET_R = 1.0
HOLD_BARS = 12
GAP_MAX = 0.015
BIG_DAY_X = 2.5
RANGE_DAYS = 20
TICK = 0.01
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


class _M:
    """A bar seen from one side: for bear legs every price is negated and high/low swap."""
    __slots__ = ("open", "high", "low", "close")

    def __init__(self, b, s: int):
        if s > 0:
            self.open, self.high, self.low, self.close = b.open, b.high, b.low, b.close
        else:
            self.open, self.high, self.low, self.close = -b.open, -b.low, -b.high, -b.close


def _good_bear(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close < m.open and (m.open - m.close) >= BODY_MIN * rng and m.close <= m.low + rng / 3


def _inside(a: _M, mother: _M) -> bool:
    return a.high <= mother.high and a.low >= mother.low


def _outside(a: _M, prev: _M) -> bool:
    return a.high > prev.high and a.low < prev.low


class _Side:
    """State of one side (s=+1 bull leg -> short trade, s=-1 bear leg -> long trade)."""

    def __init__(self, s: int):
        self.s = s
        self.reset()

    def reset(self) -> None:
        self.phase = 0           # 0 look for a pattern, 1 wait for the breakout, 2 wait for the failure
        self.p = None            # bar number the pattern completed on
        self.kind = ""
        self.p_hi = self.p_lo = None
        self.b = None            # breakout bar number
        self.hi_since = None     # highest (mirrored) high from the breakout bar on
        self.pending = None      # (bar number, mirrored signal bar) waiting for the trigger bar


@register
class FinalFlagFail(Strategy):
    name = "final_flag_fail"
    summary = ("Late in an intraday leg, fade a with-trend breakout of a small pause at the day's extreme "
               "that fails within 4 bars, back to the pause's far side (index ETFs)")
    source = ("Senior expert's rank 5 (Dec 21 2026): Brooks final flag (23a, 23b, 42a, 45c, 48h, A11) and "
              "ii/ioi bonus lessons (B15, B16); not yet tested")
    param_space = {}
    use_exit = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []
        self.ema: float | None = None
        self.seen = 0
        self.ranges: list[float] = []

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.emas: list[float] = []     # the EMA after each of today's closes
        self.ms = {1: [], -1: []}       # today's bars seen from each side
        self.ordinary: bool | None = None
        self.done = False
        self.target = None
        self.sides = (_Side(1), _Side(-1))

    def _ordinary_day(self, ctx: BarContext) -> bool:
        if len(self.days) < RANGE_DAYS + 1 or self.seen - 1 < EMA_N:
            return False
        if session_day(ctx.bar.ts) in _FOMC:
            return False
        prev = self.days[-1]
        if prev["close"] and abs(self.bars[0].open / prev["close"] - 1) >= GAP_MAX:
            return False
        avg = sum(d["high"] - d["low"] for d in self.days[-RANGE_DAYS - 1:-1]) / RANGE_DAYS
        return not (avg > 0 and prev["high"] - prev["low"] > BIG_DAY_X * avg)

    # -- pattern search (mirrored prices, 0-based indices into today's bars) --------------------------------
    def _late(self, ms: list[_M], f: int, last: int, s: int) -> bool:
        if f < 1:
            return False
        lo = min(ms[k].low for k in range(f))
        start = max(k for k in range(f) if ms[k].low == lo)        # the latest bar if tied
        if f - start < LATE_BARS:
            return False
        idx = range(start + 1, last + 1)
        above = sum(1 for k in idx if ms[k].close > s * self.emas[k])
        return above >= LATE_SHARE * len(idx)

    def _pattern(self, s: int, r20: float):
        ms = self.ms[s]
        i = len(ms) - 1
        day_hi = max(m.high for m in ms)
        cands = []
        if i >= 2 and _inside(ms[i - 1], ms[i - 2]) and _inside(ms[i], ms[i - 1]):
            cands.append(("ii", i - 2))
        if i >= 3 and _inside(ms[i - 2], ms[i - 3]) and _outside(ms[i - 1], ms[i - 2]) and _inside(ms[i], ms[i - 1]):
            cands.append(("ioi", i - 2))
        for n in TIGHT_LENS:
            f = i - n + 1
            if f >= 0 and max(m.high for m in ms[f:]) - min(m.low for m in ms[f:]) <= TIGHT_R * r20:
                cands.append((f"tight{n}", f))
        for kind, f in cands:
            hi, lo = max(m.high for m in ms[f:]), min(m.low for m in ms[f:])
            if day_hi - hi <= NEAR_R * r20 and self._late(ms, f, i, s):
                return kind, hi, lo
        return None

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ema = b.close if self.ema is None else self.ema + ALPHA * (b.close - self.ema)
        self.seen += 1
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.bars.append(b)
        self.emas.append(self.ema)
        for s in (1, -1):
            self.ms[s].append(_M(b, s))
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary or self.done:
            return None
        r20 = sum(self.ranges) / len(self.ranges)
        if r20 <= 0:
            return None
        for st in self.sides:
            sig = self._step(st, ctx, n, r20)
            if sig is not None:
                return sig
        return None

    def _step(self, st: _Side, ctx: BarContext, n: int, r20: float) -> Signal | None:
        s = st.s
        m = self.ms[s][-1]
        if st.phase == 1:
            if m.high >= st.p_hi + TICK:
                st.phase, st.b, st.hi_since = 2, n, m.high
                return None
            if n - st.p >= BREAKOUT_BARS:
                st.reset()          # expired; this bar may complete a new pattern below
            else:
                return None
        if st.phase == 2:
            st.hi_since = max(st.hi_since, m.high)
            if st.pending is not None:
                k, sb = st.pending
                st.pending = None
                if m.close < sb.low:
                    sig = self._signal(st, ctx, m, r20, sb)
                    st.reset()      # one try per pattern; done is set when a trade opens
                    return sig
            if n - st.b <= FAIL_BARS and _good_bear(m) and m.close < st.p_hi:
                st.pending = (n, m)
                return None
            if n - st.b >= FAIL_BARS:
                st.reset()
            else:
                return None
        if st.phase == 0 and FIRST_P <= n <= LAST_P:
            found = self._pattern(s, r20)
            if found is not None:
                st.kind, st.p_hi, st.p_lo = found
                st.phase, st.p = 1, n
        return None

    def _signal(self, st: _Side, ctx: BarContext, m: _M, r20: float, sb: _M) -> Signal | None:
        if not ctx.entries_allowed:
            return None
        s = st.s
        stop_m = st.hi_since + TICK
        risk = stop_m - m.close
        if risk <= 0 or risk > MAX_RISK_R * r20 or m.close - st.p_lo < MIN_TARGET_R * risk:
            return None
        self.target = s * st.p_lo
        side = Side.SHORT if s > 0 else Side.LONG
        word, edge = ("up", "high") if s > 0 else ("down", "low")
        return Signal(ctx.symbol, side, round(s * stop_m, 2),
                      f"Final flag: late {word} leg, {st.kind} pause at the day's {edge} "
                      f"{s * st.p_lo:.2f}-{s * st.p_hi:.2f}, breakout failed within {FAIL_BARS} bars and the next "
                      f"bar broke the signal bar; target the pause's far side {self.target:.2f}", self.name)

    def on_trade_opened(self, trade) -> None:
        self.done = True

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.use_exit or self.target is None:
            return True
        held = round((ctx.bar.ts - trade.entry_ts).total_seconds() / 300) + 1   # the entry bar is bar 1
        if held >= HOLD_BARS:
            return False
        through = ctx.bar.close < self.target if trade.side.sign < 0 else ctx.bar.close > self.target
        return not through


@register
class FinalFlagFailClose(FinalFlagFail):
    name = "final_flag_fail_close"
    summary = "final_flag_fail, the same entries held to 15:55 (no target, no time exit): the control"
    source = "Control version of the pre-registered final-flag failure (Dec 21 2026); not yet tested"
    use_exit = False

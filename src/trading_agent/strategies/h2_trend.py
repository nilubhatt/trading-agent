"""Two-legged pullback (High 2 / Low 2) to the EMA with the daily trend (index ETFs). OFF by default.

Candidate 4 of the senior expert's first ranked list (Dec 18 2026). The rule was written before any
test in ``knowledge-base/strategies/h2_trend_pullback/README.md``; this module follows it. No tunable
settings (``param_space`` is empty): only Nil can turn it on.

Prices are mirrored for shorts (high <-> -low) so one long-side state machine serves both ways:
leg high -> H1 (high above the prior bar's) -> second leg (high below the prior bar's) -> good bull
signal bar at 10:00-14:30 with the pullback low within 0.25 x R20 of the EMA -> the next bar closes above
it -> market at the following open. Stop 1 cent beyond the pullback low, target 2R at bar closes, else
15:55. At most 2 trades per ETF per day. ``h2_trend_pullback`` needs the daily trend to agree;
``h2_trend_pullback_nodaily`` is the control without that condition.
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

EMA_N = 20
ALPHA = 2 / (EMA_N + 1)
TREND_BARS, TREND_MIN = 20, 15
SMA_DAYS, SLOPE_DAYS = 10, 5
FIRST_SIGNAL, LAST_SIGNAL = 7, 60
NEAR_R = 0.25
BODY_MIN = 0.40
MAX_RISK_R = 1.5
TARGET_R = 2.0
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


def _good_bull(m: _M) -> bool:
    rng = m.high - m.low
    return rng > 0 and m.close > m.open and (m.close - m.open) >= BODY_MIN * rng and m.close >= m.high - rng / 3


@register
class H2TrendPullback(Strategy):
    name = "h2_trend_pullback"
    summary = "Two-legged pullback to the 20-bar EMA in the direction of the daily and intraday trend (index ETFs)"
    source = "Senior expert's candidate 4 (Dec 18 2026): Brooks High 2 / Low 2, Raschke Holy Grail; not yet tested"
    param_space = {}
    need_daily = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.days: list[dict] = []
        self.ema: float | None = None
        self.ranges: list[float] = []
        self.sides: list[int] = []       # +1 close above the EMA, -1 below, for the last 20 bars

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(RANGE_DAYS + 5)]
        self.bars: list = []
        self.ordinary: bool | None = None
        self.trades = 0
        self.target = None
        self._reset(0, None)

    def _reset(self, s: int, m: _M | None) -> None:
        self.s = s
        self.leg_hi = m.high if m is not None else None
        self.phase = 0           # 0 wait for H1, 1 wait for the second leg, 2 in the second leg
        self.pb_low = None
        self.broken = False
        self.pending = None      # (signal bar, mirrored)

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

    def _daily_trend(self) -> int:
        closes = [d["close"] for d in self.days]
        if len(closes) < max(SMA_DAYS, SLOPE_DAYS + 1):
            return 0
        last, sma, back = closes[-1], sum(closes[-SMA_DAYS:]) / SMA_DAYS, closes[-SLOPE_DAYS - 1]
        return 1 if last > sma and last > back else -1 if last < sma and last < back else 0

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.ema = b.close if self.ema is None else self.ema + ALPHA * (b.close - self.ema)
        self.ranges.append(b.high - b.low)
        del self.ranges[:-20]
        self.sides.append(1 if b.close > self.ema else -1 if b.close < self.ema else 0)
        del self.sides[:-TREND_BARS]
        prev_b = self.bars[-1] if self.bars else None
        self.bars.append(b)
        n = len(self.bars)
        if self.ordinary is None:
            self.ordinary = self._ordinary_day(ctx)
        if not self.ordinary or self.trades >= MAX_TRADES or len(self.sides) < TREND_BARS:
            return None
        up = sum(1 for x in self.sides if x > 0)
        dn = sum(1 for x in self.sides if x < 0)
        s = 1 if up >= TREND_MIN else -1 if dn >= TREND_MIN else 0
        if s and self.need_daily and self._daily_trend() != s:
            s = 0
        m = _M(b, s or 1)
        if s == 0:
            self._reset(0, None)
            return None
        if s != self.s or self.leg_hi is None:
            self._reset(s, m)
            return None
        r20 = sum(self.ranges) / len(self.ranges)
        e = self.ema * s
        if self.pending is not None:
            sb = self.pending
            if m.close > sb.high:
                self.pending = None
                stop_m = self.pb_low - TICK
                risk = m.close - stop_m
                if 0 < risk <= MAX_RISK_R * r20 and ctx.entries_allowed:
                    self.target = s * (m.close + TARGET_R * risk)
                    self._reset(s, m)
                    word = "High 2 above" if s > 0 else "Low 2 below"
                    return Signal(ctx.symbol, Side.LONG if s > 0 else Side.SHORT, round(s * stop_m, 2),
                                  f"{word} the 20-bar EMA {self.ema:.2f} with the daily and intraday trend; "
                                  f"target 2R at {self.target:.2f}", self.name)
            else:
                self.pending = None
        if m.high > self.leg_hi:
            self._reset(s, m)
            return None
        pm = _M(prev_b, s) if prev_b is not None else None
        self.pb_low = m.low if self.pb_low is None else min(self.pb_low, m.low)
        if m.close < e - NEAR_R * r20:
            self.broken = True
        if pm is None:
            return None
        if self.phase == 0 and m.high > pm.high:
            self.phase = 1
        elif self.phase == 1 and m.high < pm.high:
            self.phase = 2
        if (self.phase == 2 and not self.broken and FIRST_SIGNAL <= n <= LAST_SIGNAL and _good_bull(m)
                and abs(self.pb_low - e) <= NEAR_R * r20):
            self.pending = m
        return None

    def on_trade_opened(self, trade) -> None:
        self.trades += 1

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if self.target is None:
            return True
        reached = ctx.bar.close <= self.target if trade.side.sign < 0 else ctx.bar.close >= self.target
        return not reached


@register
class H2TrendPullbackNoDaily(H2TrendPullback):
    name = "h2_trend_pullback_nodaily"
    summary = "h2_trend_pullback without the daily-trend condition (the control)"
    source = "Control version of the pre-registered H2/L2 pullback (Dec 18 2026); not yet tested"
    need_daily = False

"""Trend-day pullback: Al Brooks's "Always In" plus tight-channel pullback buying. OFF by default.

Asked for by Nil on Dec 17 2026 after a strong up day the agent barely traded. The rule was written
before any test in ``knowledge-base/strategies/trend_day_pullback/README.md``; this module follows it.
It has no tunable settings (``param_space`` is empty), so the nightly review cannot change it; only
Nil can turn it on (sign-params).

Bull side (shorts are the mirror image), 5-minute bars:
- Always In Long: the last two closes above the opening range (first 6 bars) high, close - open of
  the day at least 0.5 x daily ATR (14 completed sessions), at least 70% of today's closes above the
  20-bar EMA (carried over from earlier days).
- Tight channel since the first close above the OR high: every pullback at most 3 bars long, at most
  2 x the average 5-minute bar deep, and giving back at most half of the move from the day's low.
- Entry: after a pullback of at least one bar, the first bull bar closing above the prior bar's high.
- Stop: 1 cent past the pullback's extreme, at least 0.6 x the average bar from the signal close.
- Signal bars ending 10:05-14:30 ET, at most 3 entries per ETF per day.

``trend_day_pullback_ctx`` adds the prior day and pre-market context: longs only above the prior
day's high and only when the day did not gap against the move (open at or above the prior close).
"""

from __future__ import annotations

from ..models import Side, Signal
from .base import BarContext, Strategy
from .registry import register

OR_BARS = 6
MOVE_D = 0.5            # close - open >= 0.5 x daily ATR
EMA_SHARE = 0.70        # share of today's closes on the trend side of the EMA
EMA_LEN = 20
PB_MAX_BARS = 3
PB_MAX_R = 2.0
PB_MAX_GIVEBACK = 0.5
MIN_STOP_R = 0.6
FIRST_SIGNAL_END = 35   # minutes after 09:30 at which the signal bar ends: 10:05
LAST_SIGNAL_END = 300   # 14:30
MAX_ENTRIES = 3
ATR_DAYS = 14
TICK = 0.01


def daily_atr(prior_days, n: int = ATR_DAYS) -> float | None:
    rows = [d for d in prior_days if d.get("high") is not None and d.get("low") is not None and d.get("close") is not None]
    if len(rows) < n + 1:
        return None
    trs = []
    for prev, d in zip(rows[-n - 1:-1], rows[-n:]):
        trs.append(max(d["high"] - d["low"], abs(d["high"] - prev["close"]), abs(d["low"] - prev["close"])))
    return sum(trs) / n


class _Side:
    """Channel bookkeeping for one direction (sign +1 bull, -1 bear), in 'bull' coordinates:
    prices are multiplied by the sign so the bear side reuses the bull logic."""

    def __init__(self, sign: int):
        self.sign = sign
        self.started = False      # first close beyond the OR extreme seen
        self.tight = True
        self.ext = None           # running extreme (high for bulls) since the day began
        self.day_low = None       # opposite extreme of the day (for give-back)
        self.pb_bars = 0          # bars in the current pullback
        self.pb_low = None        # pullback's extreme (low for bulls)
        self.leg_base = None      # day's low when the current pullback began

    def update(self, hi: float, lo: float, r: float) -> None:
        if self.ext is None:
            self.ext, self.day_low = hi, lo
            return
        if hi > self.ext:
            self.ext = hi
            self.pb_bars, self.pb_low = 0, None
        else:
            if self.pb_bars == 0:
                self.leg_base = self.day_low
            self.pb_bars += 1
            self.pb_low = lo if self.pb_low is None else min(self.pb_low, lo)
            if self.started:
                depth = self.ext - self.pb_low
                leg = self.ext - (self.leg_base if self.leg_base is not None else self.day_low)
                if self.pb_bars > PB_MAX_BARS or depth > PB_MAX_R * r or (leg > 0 and depth > PB_MAX_GIVEBACK * leg):
                    self.tight = False
        self.day_low = min(self.day_low, lo)


@register
class TrendDayPullback(Strategy):
    name = "trend_day_pullback"
    summary = "Strong trend day (Always In, tight channel): buy pullbacks with the trend, stop below the pullback"
    source = "Al Brooks lessons 43A-43B (tight bull channels); Nil's ask Dec 17 2026; not yet tested"
    param_space = {}
    use_context = False
    need_tight = True
    max_entries = MAX_ENTRIES
    last_signal_end = LAST_SIGNAL_END

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.ema: float | None = None   # carried over from day to day
        # Completed sessions this strategy saw itself (open/high/low/close). The engine keeps only
        # 10 prior days for strategies and the daily ATR needs 15, so the rule keeps its own list.
        self.days: list[dict] = []

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            self.days.append({"open": prev[0].open, "high": max(x.high for x in prev),
                              "low": min(x.low for x in prev), "close": prev[-1].close})
            del self.days[:-(ATR_DAYS + 5)]
        self.bars: list = []
        self.above = 0
        self.below = 0
        self.sides = {1: _Side(1), -1: _Side(-1)}
        self.entries = 0
        self.or_hi = self.or_lo = None

    def _context_ok(self, ctx: BarContext, sign: int) -> bool:
        if not self.use_context:
            return True
        if not ctx.prior_days:
            return False
        prev = ctx.prior_days[-1]
        day_open = self.bars[0].open
        if sign > 0:
            return ctx.bar.close > prev["high"] and day_open >= prev["close"]
        return ctx.bar.close < prev["low"] and day_open <= prev["close"]

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.bars.append(b)
        self.ema = b.close if self.ema is None else self.ema + (b.close - self.ema) * 2 / (EMA_LEN + 1)
        self.above += b.close > self.ema
        self.below += b.close < self.ema
        n = len(self.bars)
        r = float(ctx.atr or 0.0)
        for s, side in self.sides.items():
            side.update(b.high * s if s > 0 else -b.low, b.low * s if s > 0 else -b.high, r)
        if n <= OR_BARS:
            self.or_hi = max(x.high for x in self.bars)
            self.or_lo = min(x.low for x in self.bars)
            return None
        # first close beyond the opening range starts the tight-channel count for that side
        if b.close > self.or_hi:
            self.sides[1].started = True
        if b.close < self.or_lo:
            self.sides[-1].started = True
        if not ctx.entries_allowed or r <= 0 or self.entries >= self.max_entries or not self._may_enter(ctx):
            return None
        end = ctx.minutes_since_open + 5
        if end < FIRST_SIGNAL_END or end > self.last_signal_end:
            return None
        hist = self.days if len(self.days) >= len(ctx.prior_days or ()) else list(ctx.prior_days)
        d_atr = daily_atr(hist)
        if not d_atr:
            return None
        prev_bar, prev2 = self.bars[-2], self.bars[-3]
        day_open = self.bars[0].open
        for sign in (1, -1):
            side = self.sides[sign]
            if sign > 0:
                beyond = prev2.close > self.or_hi and b.close > self.or_hi
                moved = b.close - day_open >= MOVE_D * d_atr
                ema_ok = self.above >= EMA_SHARE * n
                trigger = b.close > b.open and b.close > prev_bar.high
            else:
                beyond = prev2.close < self.or_lo and b.close < self.or_lo
                moved = day_open - b.close >= MOVE_D * d_atr
                ema_ok = self.below >= EMA_SHARE * n
                trigger = b.close < b.open and b.close < prev_bar.low
            if not (beyond and moved and ema_ok and side.started and (side.tight or not self.need_tight) and trigger):
                continue
            pb_extreme = self._pullback_extreme(sign)  # None: no pullback bar before this one
            if pb_extreme is None:
                continue
            if not self._context_ok(ctx, sign):
                continue
            if sign > 0:
                stop = min(pb_extreme - TICK, b.close - MIN_STOP_R * r)
                why = (f"Always In Long trend day (close {b.close:.2f} above opening range high {self.or_hi:.2f}, "
                       f"+{b.close - day_open:.2f} from the open vs daily ATR {d_atr:.2f}); bull bar after a pullback "
                       f"to {pb_extreme:.2f}")
                sig = Signal(ctx.symbol, Side.LONG, round(stop, 2), why, self.name)
            else:
                stop = max(pb_extreme + TICK, b.close + MIN_STOP_R * r)
                why = (f"Always In Short trend day (close {b.close:.2f} below opening range low {self.or_lo:.2f}, "
                       f"{b.close - day_open:.2f} from the open vs daily ATR {d_atr:.2f}); bear bar after a pullback "
                       f"to {pb_extreme:.2f}")
                sig = Signal(ctx.symbol, Side.SHORT, round(stop, 2), why, self.name)
            return sig
        return None

    def _may_enter(self, ctx: BarContext) -> bool:
        return True

    def _pullback_extreme(self, sign: int) -> float | None:
        """The low (bull) / high (bear) of the pullback that this bar ends: the bars after the last
        new extreme of the day, up to but not including this bar. A bar that only equals the high
        (low) did not make a new one, so it counts as a pullback bar, as in _Side."""
        bars = self.bars
        if len(bars) < 3:
            return None
        if sign > 0:
            top = max(range(len(bars) - 1), key=lambda i: (bars[i].high, -i))  # first bar at the high
            pb = bars[top + 1:-1]
            if not pb:
                return None
            return min(x.low for x in pb)
        bot = min(range(len(bars) - 1), key=lambda i: (bars[i].low, i))  # first bar at the low
        pb = bars[bot + 1:-1]
        if not pb:
            return None
        return max(x.high for x in pb)

    def on_trade_opened(self, trade) -> None:
        self.entries += 1


@register
class TrendDayPullbackCtx(TrendDayPullback):
    name = "trend_day_pullback_ctx"
    summary = "trend_day_pullback, only beyond the prior day's high/low and not against the opening gap"
    source = "trend_day_pullback + prior day and pre-market context (Dec 17 2026); not yet tested"
    use_context = True

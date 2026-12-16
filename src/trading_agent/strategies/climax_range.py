"""Climax-range fade (research lead Q60f_5, Al Brooks's "climax pair" idea), for PAPER ORDERS ONLY.

Nil, Dec 16 2026: "Paper orders". The rule FAILED its independent review: once the research engine
stopped booking fills past their own stop as wins, it loses a little on every tested ETF
(knowledge-base/research/reviews/climax-range-review-2026-12-16.md). It runs on Alpaca paper to
learn how this kind of fast fade fills in the live market, not because it is expected to make money.
Off by default; only Nil can turn it on (sign-params). Its settings are fixed (nothing to tune), so
the nightly review cannot change the rule.

Rule (5-minute bars, today's session; full wording in knowledge-base/strategies/climax_range_fade/):
1. Climax pair: two bars in a row, each with a range at least 2x the average range as it stood two
   bars before the second one, bodies pointing opposite ways. Only the day's first pair is used.
2. In the 2nd to 24th bar after the pair, the first good bear signal bar whose high is within 0.25
   average ranges of the pair high (or above it) is a SELL; the first good bull signal bar whose low
   is within 0.25 average ranges of the pair low (or below it) is a BUY. A bar starting after 14:55
   is never used. One signal a day at most; if none, nothing that day.
3. Stop: 1 cent past that end of the pair. Target: the pair's middle; once a bar touches it, the
   trade is closed at the next price (``setup_valid``).

Differences from the research test, because the live engine only places market entries:
- Entry is a market order right after the signal bar closes (the test used a stop order 1 cent past
  the signal bar during the next bar).
- The average range is the mean of today's last 20 bars; before 20 bars exist it is the engine's
  warmed-up ATR (the test also used yesterday's bars).
- Pairs that span yesterday's last bar and today's first are not looked for.
- The engine's own rules still apply on top: $100 risk sizing, the minimum stop distance, the
  breakeven/trail stop moves, the multi-day trend filter where a group has it on, the sit-out rule,
  flat by the close, and the hard risk gate (1% day stop, 10% halt). A stop on the wrong side of the
  entry is refused by the engine, which is the case the review found the test had scored as wins.
"""

from __future__ import annotations

from ..models import Side, Signal
from .base import BarContext, Strategy
from .registry import register

LAST_SIGNAL_MIN = 325  # a bar starting 325 minutes after 09:30 (14:55) is the last one used
TICK = 0.01


def _good(b) -> int:
    r = b.high - b.low
    if r <= 0 or abs(b.close - b.open) < 0.4 * r:
        return 0
    if b.close > b.open and b.close - b.low >= 2 / 3 * r:
        return 1
    if b.close < b.open and b.high - b.close >= 2 / 3 * r:
        return -1
    return 0


@register
class ClimaxRangeFade(Strategy):
    name = "climax_range_fade"
    summary = "Climax pair, then fade a test of either end back toward the middle (paper learning only)"
    source = "Al Brooks climax pair; own research lead Q60f_5, failed review Dec 16 2026; on paper by Nil's choice"
    param_space = {}

    def start_day(self) -> None:
        self.bars: list = []
        self.avg: list[float] = []     # average range as it stood at each of today's bars
        self.pair = None               # (index of the second bar, high, low, middle)
        self.done = False              # one signal a day at most
        self.middle: float | None = None

    def _average(self, ctx: BarContext) -> float:
        rngs = [b.high - b.low for b in self.bars[-20:]]
        if len(rngs) >= 20 or not ctx.atr:
            return sum(rngs) / len(rngs)
        return float(ctx.atr)

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.bars.append(b)
        self.avg.append(self._average(ctx))
        j = len(self.bars) - 1
        if self.done or ctx.minutes_since_open > LAST_SIGNAL_MIN:
            if ctx.minutes_since_open > LAST_SIGNAL_MIN:
                self.done = True
            return None
        if self.pair is None:
            if j < 2:
                return None
            a = self.bars[j - 1]
            ref = self.avg[j - 2]
            big = all(x.high - x.low >= 2 * ref for x in (a, b))
            if big and (a.close - a.open) * (b.close - b.open) < 0:
                hi, lo = max(a.high, b.high), min(a.low, b.low)
                self.pair = (j, hi, lo, (hi + lo) / 2)
            return None
        pj, hi, lo, mid = self.pair
        if j < pj + 2:
            return None
        if j > pj + 24:
            self.done = True
            return None
        g, r = _good(b), self.avg[j]
        side = None
        if g == -1 and b.high >= hi - 0.25 * r:
            side, stop = Side.SHORT, round(hi + TICK, 2)
        elif g == 1 and b.low <= lo + 0.25 * r:
            side, stop = Side.LONG, round(lo - TICK, 2)
        if side is None:
            return None
        self.done = True  # the day's one signal, taken or not
        if not ctx.entries_allowed:
            return None
        if (mid - b.close) * side.sign <= 0:
            return None   # the middle is already behind the price: nothing to aim for
        self.middle = mid
        why = (f"climax pair {lo:.2f}-{hi:.2f}; {'bull' if side is Side.LONG else 'bear'} signal bar near the "
               f"{'low' if side is Side.LONG else 'high'} end; target the middle {mid:.2f}")
        return Signal(ctx.symbol, side, stop, why, self.name)

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if self.middle is None:
            return True
        if trade.side is Side.LONG:
            return ctx.bar.high < self.middle
        return ctx.bar.low > self.middle

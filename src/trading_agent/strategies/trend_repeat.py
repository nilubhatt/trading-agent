"""Trend-day repeat: many small fixed-target trades in the direction of a one-way day. OFF by default.

Nil, Dec 18 2026: "the target for each trade is around 0.1% and there's no upward limit of how many
trades we can do in a day... we buy then sell and if it's still upward buy again and sell again", and the
same on the short side. Written down before any test in knowledge-base/strategies/trend_repeat/README.md.

Same day context and entry as trend_day_pullback (Always In, a bar that closes past the prior bar after a
pullback bar, stop past the pullback, at least 0.6 x the 5-minute ATR), but:
- re-entries all day while the day stays Always In that way (signal bars up to 15:30);
- a fixed target: $100 (exits target_r 1.0, set in the test) or a 0.1% price move (``target_pct``);
- stops re-entering an ETF for the day after two stop-outs in a row on it;
- ``_tight`` versions also need the tight channel of the pullback rule.
No tunable settings (``param_space`` is empty): only Nil can turn it on.
"""

from __future__ import annotations

from dataclasses import replace

from .base import BarContext
from .registry import register
from .trend_day import TrendDayPullback

LAST_SIGNAL_END_REPEAT = 360   # signal bar ending 15:30 ET
MAX_STOPS_IN_A_ROW = 2


@register
class TrendRepeat(TrendDayPullback):
    name = "trend_repeat"
    summary = "One-way day (Always In): take a small fixed profit with the trend, again and again; stop after two stop-outs"
    source = "Nil's ask Dec 18 2026 (0.1% per trade, re-enter while it keeps going); Brooks Always In; not yet tested"
    param_space = {}
    need_tight = False
    max_entries = 10_000
    last_signal_end = LAST_SIGNAL_END_REPEAT

    def start_day(self) -> None:
        super().start_day()
        self.stops_in_row = 0
        self.open_trade = None      # (sign, stop, entry) of our open trade
        self.hit_stop = False

    def _may_enter(self, ctx: BarContext) -> bool:
        return self.stops_in_row < MAX_STOPS_IN_A_ROW

    def on_bar(self, ctx: BarContext):
        b = ctx.bar
        if self.open_trade is not None:
            sign, stop, _ = self.open_trade
            if (sign > 0 and b.low <= stop) or (sign < 0 and b.high >= stop):
                self.hit_stop = True
            if ctx.entries_allowed:      # our trade has closed
                self.stops_in_row = self.stops_in_row + 1 if self.hit_stop else 0
                self.open_trade, self.hit_stop = None, False
        return super().on_bar(ctx)

    def on_trade_opened(self, trade) -> None:
        super().on_trade_opened(trade)
        self.open_trade = (trade.side.sign, trade.stop_price, trade.entry_price)
        self.hit_stop = False

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        pct = float(self.p.get("target_pct") or 0.0)
        if pct <= 0:
            return True
        move = (ctx.bar.close - trade.entry_price) / trade.entry_price * trade.side.sign
        return move < pct     # False = close: the 0.1% target was reached at this bar's close


@register
class TrendRepeatTight(TrendRepeat):
    name = "trend_repeat_tight"
    summary = "trend_repeat, only while the trend is a tight channel"
    source = "trend_repeat + the pullback rule's tight-channel test (Dec 18 2026); not yet tested"
    need_tight = True


@register
class TrendRepeatHalfStop(TrendRepeat):
    """Dec 22 2026 (strategies/trend_repeat_halfstop/README.md): same entries, price stop at half the
    distance from the signal bar's close. Tested with a $25 budget so the size matches the 0.05% test."""
    name = "trend_repeat_halfstop"
    summary = "trend_repeat with the price stop at half the distance (Nil's 0.025% stop, Dec 22 2026)"
    source = "Nil's ask Dec 22 2026 ('we did not adjust the stoploss to 0.025 right?'); not yet tested"
    stop_scale = 0.5

    def on_bar(self, ctx: BarContext):
        sig = super().on_bar(ctx)
        if sig is not None:
            close = ctx.bar.close
            sig = replace(sig, stop_price=round(close + (sig.stop_price - close) * self.stop_scale, 2))
        return sig

"""Opening-range breakout. PLACEHOLDER.

This exists to prove the pipeline end to end (signals, sizing, stops, guardrails, backtest,
review loop). It is NOT the strategy we intend to run. The real strategies will be written
from the ArcisFX Swing Trading Blueprint and Al Brooks / Brooks Trading Course notes once
they are read (see knowledge-base/courses/).

Rules
-----
* Opening range = high and low of the first ``range_minutes`` of the session.
* Long when a bar closes above the range high plus a buffer; short when it closes below the
  range low minus the buffer. Optional VWAP filter: longs only above VWAP, shorts below.
* Initial stop: ``stop_atr_mult`` ATRs from the entry bar's close.
* Setup is invalid (exit) if price closes back inside the opening range.
* At most ``max_trades_per_symbol`` trades per symbol per day.
"""

from __future__ import annotations

from ..models import Side, Signal
from ..params import ParamSpec
from .base import BarContext, Strategy
from .registry import register


@register
class OpeningRangeBreakout(Strategy):
    name = "orb_placeholder"
    summary = "Opening-range breakout with ATR stop (placeholder to test the pipeline)"
    source = "Generic textbook setup; to be replaced by course-derived strategies"
    enabled_by_default = True
    param_space = {
        "range_minutes": ParamSpec(15, 5, 60, help="Length of the opening range."),
        "breakout_buffer_atr": ParamSpec(0.1, 0.0, 1.0, help="Close must clear the range by this many ATRs."),
        "stop_atr_mult": ParamSpec(1.5, 0.5, 4.0, help="Initial stop distance in ATRs."),
        "use_vwap_filter": ParamSpec(True, help="Longs only above VWAP, shorts only below."),
        "exit_on_reentry": ParamSpec(True, help="Exit if price closes back inside the range."),
        "max_trades_per_symbol": ParamSpec(1, 1, 3),
    }

    def start_day(self) -> None:
        self.range_high: float | None = None
        self.range_low: float | None = None
        self.trades_today = 0

    def _update_range(self, ctx: BarContext) -> bool:
        """Build the range during its window. Returns True once the range is complete."""
        if ctx.minutes_since_open < self.p["range_minutes"]:
            b = ctx.bar
            self.range_high = b.high if self.range_high is None else max(self.range_high, b.high)
            self.range_low = b.low if self.range_low is None else min(self.range_low, b.low)
            return False
        return self.range_high is not None

    def on_bar(self, ctx: BarContext) -> Signal | None:
        if not self._update_range(ctx) or not ctx.entries_allowed or ctx.atr <= 0:
            return None
        if self.trades_today >= self.p["max_trades_per_symbol"]:
            return None
        close = ctx.bar.close
        buf = self.p["breakout_buffer_atr"] * ctx.atr
        stop_dist = self.p["stop_atr_mult"] * ctx.atr
        vwap_ok_long = not self.p["use_vwap_filter"] or ctx.vwap is None or close > ctx.vwap
        vwap_ok_short = not self.p["use_vwap_filter"] or ctx.vwap is None or close < ctx.vwap

        if close > self.range_high + buf and vwap_ok_long:
            return Signal(ctx.symbol, Side.LONG, round(close - stop_dist, 2),
                          f"close {close:.2f} above opening range high {self.range_high:.2f}", self.name)
        if close < self.range_low - buf and vwap_ok_short:
            return Signal(ctx.symbol, Side.SHORT, round(close + stop_dist, 2),
                          f"close {close:.2f} below opening range low {self.range_low:.2f}", self.name)
        return None

    def on_trade_opened(self, trade) -> None:
        self.trades_today += 1

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if not self.p["exit_on_reentry"] or self.range_high is None:
            return True
        c = ctx.bar.close
        return not (self.range_low < c < self.range_high)

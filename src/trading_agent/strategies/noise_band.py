"""Noise-band breakout from the open, SPY and QQQ. OFF by default; history test first.

Candidate 2 of the senior expert's first ranked list (Dec 18 2026). The rule was written before any
test in ``knowledge-base/strategies/noise_band_breakout/README.md``; this module follows it. No tunable
settings (``param_space`` is empty): only Nil can turn it on.

- sigma_t = mean over the previous 14 sessions of |close at bar time t / day's open - 1|.
- Upper_t = max(open, prior close) x (1 + sigma_t); Lower_t = min(open, prior close) x (1 - sigma_t).
- At the closes of the bars ending 10:00, 10:30, ..., 15:00: flat and close above Upper_t -> long at the
  next open; below Lower_t -> short. Initial stop: the trail level (``noise_band_breakout``: the band or
  VWAP, whichever is tighter; ``noise_band_breakout_band``: the band only).
- At later half-hour checks, close back inside the trail level (which never loosens) -> out at the next
  open. Flat by 15:55. Scheduled FOMC days: no entries 13:30-14:30.
"""

from __future__ import annotations

from ..clock import session_day
from ..models import Side, Signal
from ..research.calendar import fomc_days
from .base import BarContext, Strategy
from .registry import register

LOOKBACK = 14
SLOTS = 78
MIN_STOP_PCT = 0.0005
CHECK_EVERY = 6               # bars: a check at each bar ending on the half hour
FIRST_CHECK_END, LAST_CHECK_END = 30, 330   # minutes after 09:30: 10:00 and 15:00
FOMC_QUIET = (240, 300)       # 13:30-14:30 bar ends, minutes after 09:30
_FOMC = {d for d, kind in fomc_days().items() if kind == "scheduled"}


@register
class NoiseBandBreakout(Strategy):
    name = "noise_band_breakout"
    summary = "SPY/QQQ: trade a move that leaves the normal range for that time of day; trail at the band or VWAP"
    source = "Senior expert's candidate 2 (Dec 18 2026): time-of-day noise band breakout (published intraday study); not yet tested"
    param_space = {}
    use_vwap = True

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.history: list[list] = []   # per completed day: |close_t/open - 1| for each slot (None if missing)
        self.prev_close: float | None = None

    def start_day(self) -> None:
        prev = getattr(self, "bars", None)
        if prev:
            o = prev[0].open
            moves: list = [None] * SLOTS
            for k, b in enumerate(prev[:SLOTS]):
                moves[k] = abs(b.close / o - 1) if o else None
            self.history.append(moves)
            del self.history[:-LOOKBACK]
            self.prev_close = prev[-1].close
        self.bars: list = []
        self.trail: float | None = None
        self.side = 0
        self.exit_now = False

    def _sigma(self, k: int) -> float | None:
        if len(self.history) < LOOKBACK:
            return None
        vals = [d[k] for d in self.history if k < len(d) and d[k] is not None]
        return sum(vals) / len(vals) if len(vals) == LOOKBACK else None

    def _levels(self, k: int, vwap: float | None):
        s = self._sigma(k)
        if s is None:
            return None
        o = self.bars[0].open
        pc = self.prev_close if self.prev_close else o
        upper, lower = max(o, pc) * (1 + s), min(o, pc) * (1 - s)
        if self.use_vwap and vwap:
            return max(upper, vwap), upper, min(lower, vwap), lower
        return upper, upper, lower, lower

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b = ctx.bar
        self.bars.append(b)
        k = len(self.bars) - 1
        if self.side and ctx.entries_allowed:   # entries are only allowed when we are flat: the stop was hit
            self.side, self.trail, self.exit_now = 0, None, False
        end = ctx.minutes_since_open + 5
        if end % (CHECK_EVERY * 5) or not (FIRST_CHECK_END <= end <= LAST_CHECK_END) or k >= SLOTS:
            return None
        lv = self._levels(k, ctx.vwap)
        if lv is None:
            return None
        long_trail, upper, short_trail, lower = lv
        if self.side:   # we hold a trade: half-hour trail check (the level never loosens)
            if self.side > 0:
                self.trail = long_trail if self.trail is None else max(self.trail, long_trail)
                self.exit_now = b.close <= self.trail
            else:
                self.trail = short_trail if self.trail is None else min(self.trail, short_trail)
                self.exit_now = b.close >= self.trail
            return None
        if not ctx.entries_allowed:
            return None
        if session_day(b.ts) in _FOMC and FOMC_QUIET[0] <= end <= FOMC_QUIET[1]:
            return None
        if b.close > upper:
            stop = long_trail
            if b.close - stop >= MIN_STOP_PCT * b.close:
                return Signal(ctx.symbol, Side.LONG, round(stop, 2),
                              f"Close {b.close:.2f} above the noise band {upper:.2f} for this time of day; "
                              f"stop at {'the band/VWAP' if self.use_vwap else 'the band'} {stop:.2f}", self.name)
        elif b.close < lower:
            stop = short_trail
            if stop - b.close >= MIN_STOP_PCT * b.close:
                return Signal(ctx.symbol, Side.SHORT, round(stop, 2),
                              f"Close {b.close:.2f} below the noise band {lower:.2f} for this time of day; "
                              f"stop at {'the band/VWAP' if self.use_vwap else 'the band'} {stop:.2f}", self.name)
        return None

    def on_trade_opened(self, trade) -> None:
        self.side = trade.side.sign
        self.trail = trade.stop_price
        self.exit_now = False

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        if self.exit_now:
            self.side, self.trail, self.exit_now = 0, None, False
            return False
        return True


@register
class NoiseBandBreakoutBand(NoiseBandBreakout):
    name = "noise_band_breakout_band"
    summary = "noise_band_breakout with the band alone as stop and trail (no VWAP)"
    source = "Version 'band' of the pre-registered noise-band breakout (Dec 18 2026); not yet tested"
    use_vwap = False

"""QQQ pair: noise-band breakout and the Brooks hourly pattern as one strategy. OFF by default; paper only.

The rule was written before its test in ``knowledge-base/strategies/qqq_pair/README.md`` and tested on
2016-2024 (run 50979455657): it beat random entries in 200 of 200 draws but FAILED the luck checks
(deflated Sharpe 0.57, PBO 0.93). Nil said "Yes for paper" (Dec 22 2026) so it can be proven on new data;
only his signature turns it on. One setting, ``risk_share`` (the share of the account's risk budget a trade uses,
0.5 = $50 at today's $100 budget, up to 2.0 = $200), which only a named person can change (sign-params --set); the
risk gate still caps every trade at the locked HARD_MAX_RISK_PER_TRADE_USD.

What it does, QQQ only, one position at a time:

- NB part: the signals noise_band_breakout would give if it traded QQQ alone. A shadow copy of that
  strategy runs inside this one, holding its own make-believe position exactly as the engine would
  (entry at the next open, stop never moves, out when its half-hour trail check fails, when the stop
  trades, when the fill used over 40% of the stop room, or at 15:55), so its signals match the ones
  the test used. Stop: the noise-band strategy's own stop (the band or VWAP, whichever is tighter).
- BH part: the first Brooks B9a signal of the day on 60-minute bars (one of wedge, micro double, double,
  expanding triangle at the bar that closes at 10:30, 11:30, 12:30, 13:30 or 14:30), entry at the next
  open. Stop: the signal bar's extreme plus a tick. The test held BH trades with no stop (sized as if the
  stop were there); live always needs a stop, so this one is real (see the README).
- Both on the same bar, same way: one trade with the NB stop. Opposite ways: no trade.
- Exits as tested (``hold_exits``): the stop never moves and the trade is held to 15:55. The engine's
  breakeven, trail, giveback, profit lock and fill-drift close are not applied to this strategy's trades.
- Risk: half the account's risk budget (``risk_mult``), $50 at today's settings = 0.05% of $100k.

Live, the engine is built fresh each morning, so the runner feeds this strategy the last
``warmup_sessions`` sessions of 5-minute bars first (``warm_up``); without them it doesn't trade.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta

from ..clock import minutes_since_open, session_day, to_et
from ..models import Side, Signal
from ..research import brooks as bk
from ..research.days import SLOTS, Day
from ..sizing import entry_slip_per_share, shares_for_risk
from ..universe import costs_for, round_trip_cost_per_share
from .base import BarContext, Strategy
from .noise_band import NoiseBandBreakout
from ..params import ParamSpec
from .registry import register

SYMBOL = "QQQ"
HOUR_ENDS = (60, 120, 180, 240, 300)   # minutes after 09:30 at which a 60-minute signal bar can end (10:30-14:30)
NO_ENTRY_END = 360                     # bar ends at or after 15:30: no new entries (signed settings, v5)
FLAT_END = 385                         # the bar ending 15:55: flat by the close
MIN_STOP_ATR = 0.5                     # the engine's stop-distance check, mirrored for the shadow
MAX_FILL_DRIFT = 0.40                  # the engine's fill-drift close, mirrored for the shadow
MAX_COST_SHARE = 0.10                  # the engine's cost check, mirrored for the shadow
SHADOW_BUDGET = 50.0                   # the test's risk budget: 0.05% of $100k
BH_MIN_PAST_DAYS = 6                   # 40 hourly context bars ~ 6 sessions; fewer: no BH signals
KEEP_DAYS = 20


@dataclass
class _Trade:   # what the noise-band strategy's on_trade_opened reads
    side: Side
    stop_price: float


class _Shadow:
    """The noise-band position the engine would hold if noise_band_breakout traded QQQ alone."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.pos = 0
        self.stop = None
        self.pending = None      # (side, stop, planned stop distance) waiting for the next open
        self.exit_next = False
        self.drift = False


def _day_from(bars, prev: Day | None) -> Day:
    o, h, lo, c, v = ([None] * SLOTS for _ in range(5))
    for b in bars:
        s = int(minutes_since_open(b.ts) // 5)
        if 0 <= s < SLOTS:
            o[s], h[s], lo[s], c[s], v[s] = b.open, b.high, b.low, b.close, b.volume
    day = session_day(bars[0].ts) if bars else ""
    return Day(SYMBOL, day, o, h, lo, c, v, prior=[{"day": prev.day}] if prev else [], prev=prev)


@register
class QQQPair(Strategy):
    name = "qqq_pair"
    summary = "QQQ: noise-band breakout and the Brooks hourly pattern as one strategy, held to the close"
    source = ("Pre-registered pair of the two entries that beat random (Dec 22 2026, run 50979455657); "
              "failed the luck checks; paper only to prove it on new data")
    param_space = {
        "risk_share": ParamSpec(0.5, 0.25, 2.0, help="Share of the account's risk budget per trade (0.5 = $50, 2.0 = $200 "
                                                     "at $100); above 1.0 needs the locked per-trade cap to allow it."),
        "grow_with_account": ParamSpec(0, 0, 1, help="1 = trades grow and shrink with the account (Nil, Dec 28 2026: "
                                                     "'We should let it grow'); 0 = fixed dollars. Only a named person."),
    }
    human_only_params = frozenset({"risk_share", "grow_with_account"})
    hold_exits = True        # stop never moves, held to 15:55 (as tested)
    risk_mult = 0.5          # default share (risk_share setting): half the account's risk budget, $50 = 0.05% of $100k
    warmup_sessions = KEEP_DAYS

    def __init__(self, params: dict, symbol: str):
        super().__init__(params, symbol)
        self.nb = NoiseBandBreakout({}, symbol)
        self.sh = _Shadow()
        self.past: list[Day] = []
        self.bars: list = []
        self.bh_done = False

    # -- days ---------------------------------------------------------------------------------
    def start_day(self) -> None:
        if self.bars:
            d = _day_from(self.bars, self.past[-1] if self.past else None)
            self.past.append(d)
            if len(self.past) > KEEP_DAYS:
                self.past = self.past[-KEEP_DAYS:]
                self.past[0].prev = None   # keep the chain (and the saved state) short
        self.nb.start_day()
        self.sh.reset()
        self.bars = []
        self.bh_done = False

    def warm_up(self, bars) -> None:
        """Earlier sessions' 5-minute bars (regular session, oldest first), before today's start_day."""
        by_day: dict[str, list] = {}
        for b in sorted(bars, key=lambda x: x.ts):
            if b.symbol == self.symbol:
                by_day.setdefault(session_day(b.ts), []).append(b)
        for day in sorted(by_day):
            self.start_day()
            for b in by_day[day]:
                ctx = BarContext(symbol=self.symbol, bar=b, day_bars=[], atr=0.0, vwap=None,
                                 minutes_since_open=minutes_since_open(b.ts), entries_allowed=False)
                self.bars.append(b)
                self.nb.on_bar(ctx)

    # -- the NB part --------------------------------------------------------------------------
    def _shadow_bar(self, ctx: BarContext) -> Signal | None:
        """Advance the shadow position through this bar and return the noise-band signal, if any."""
        b, sh = ctx.bar, self.sh
        end = ctx.minutes_since_open + 5
        if sh.exit_next:
            sh.pos, sh.stop, sh.exit_next = 0, None, False
        if sh.pending:
            side, stop, planned = sh.pending
            sh.pending = None
            sh.pos, sh.stop = side.sign, stop
            used = 1.0 - (b.open - stop) * side.sign / planned if planned > 0 else 0.0
            sh.drift = used > MAX_FILL_DRIFT
            self.nb.on_trade_opened(_Trade(side, stop))
        if sh.pos and ((sh.pos > 0 and b.low <= sh.stop) or (sh.pos < 0 and b.high >= sh.stop)):
            sh.pos, sh.stop, sh.drift = 0, None, False
        flat = not sh.pos and not sh.pending
        ok = flat and bool(ctx.atr) and end < NO_ENTRY_END
        nctx = replace(ctx, entries_allowed=ok)
        sig = self.nb.on_bar(nctx)
        if sh.pos:   # the engine's management of an open trade, at this bar's close
            if end >= FLAT_END:
                sh.exit_next = True
            elif sh.drift:
                sh.exit_next, sh.drift = True, False
            elif not self.nb.setup_valid(None, nctx):
                sh.exit_next = True
            return None
        if sig is None or not ok:
            return None
        if not self._shadow_would_enter(sig, b.close, ctx.atr):
            return None
        half = costs_for(sig.symbol).half_spread
        planned = abs(b.close + sig.side.sign * half - sig.stop_price)
        sh.pending = (sig.side, sig.stop_price, planned)
        return sig

    @staticmethod
    def _shadow_would_enter(sig: Signal, price: float, atr: float) -> bool:
        half = costs_for(sig.symbol).half_spread
        est = price + sig.side.sign * half
        dist = abs(est - sig.stop_price)
        wrong = sig.stop_price >= est if sig.side is Side.LONG else sig.stop_price <= est
        if wrong or dist < MIN_STOP_ATR * atr:
            return False
        qty = shares_for_risk(sig.symbol, est, sig.stop_price, SHADOW_BUDGET, 50_000, slip=entry_slip_per_share(atr))
        if qty <= 0:
            return False
        return round_trip_cost_per_share(sig.symbol, est, stop_exit=True) * qty <= MAX_COST_SHARE * SHADOW_BUDGET

    # -- the BH part --------------------------------------------------------------------------
    def _brooks(self, ctx: BarContext) -> Signal | None:
        end = ctx.minutes_since_open + 5
        if self.bh_done or end not in HOUR_ENDS or len(self.past) < BH_MIN_PAST_DAYS:
            return None
        d = _day_from(self.bars, self.past[-1])
        c = bk.Ctx(d, 60)
        i = len(c.b) - 1
        if i < c.t0 or c.b[i].start != (end - 60) // 5 or c.b[i].end >= bk.LAST_SIGNAL_END:
            return None
        sigs = bk.RULES["B9a"][1](c, i)
        if not sigs:
            return None
        self.bh_done = True          # the first signal of the day only, taken or not
        s = sigs[0]
        side = Side.LONG if s.side > 0 else Side.SHORT
        return Signal(ctx.symbol, side, round(s.stop, 2),
                      f"BH: Brooks hourly pattern (one of wedge, micro double, double, expanding triangle) "
                      f"on the 60-minute bar ending {to_et(ctx.bar.ts + timedelta(minutes=5)).strftime('%H:%M')} ET; "
                      f"stop {s.stop:.2f} beyond the signal bar",
                      self.name)

    # -- the strategy ---------------------------------------------------------------------------
    def on_bar(self, ctx: BarContext) -> Signal | None:
        if ctx.symbol != SYMBOL:
            return None
        self.bars.append(ctx.bar)
        self.held_back = None
        nb = self._shadow_bar(ctx)
        bh = self._brooks(ctx)
        sig = self._combine(ctx, nb, bh)
        if not ctx.entries_allowed:
            # logging only (Dec 31 2026): the signal it would have sent, so a held-back signal shows in the report
            self.held_back = sig
            return None
        return sig

    def _combine(self, ctx: BarContext, nb: Signal | None, bh: Signal | None) -> Signal | None:
        if nb is not None and bh is not None:
            if nb.side is not bh.side:
                return None
            bh = None
        if nb is not None:
            return Signal(ctx.symbol, nb.side, nb.stop_price, "NB: " + nb.reason, self.name)
        return bh

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        return True   # held to 15:55 unless the stop trades

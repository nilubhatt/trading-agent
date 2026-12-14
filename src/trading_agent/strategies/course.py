"""Intraday strategies built from the course and book notes (Dec 14 2026, Nil: "Start them now").

Each one is a rule set written down in ``knowledge-base/strategies/<name>/README.md`` first, from
the ArcisFX Swing Trading Blueprint notes (lessons cited) and Nison's candlestick book. They are
intraday versions only: entries on 5-minute bars, stops beyond the level or wick the course names,
and the engine's own exits (breakeven, trailing stop, flat by 15:55 ET). None of them uses the
Blueprint's leverage, hedging or averaging down.

All six start DISABLED. A strategy trades only once Nil signs it on (sign-params); until then it
can only be tested (``trading-agent lab``) or run in the shadow lane.

They read only today's bars and the completed prior sessions in the bar context, so a backtest
and the live engine (fresh each morning, seeded with the same prior sessions) behave the same.
"""

from __future__ import annotations

from ..models import Side, Signal
from ..params import ParamSpec
from . import patterns as pt
from .base import BarContext, Strategy
from .registry import register


def _floor_stop(close: float, stop: float, side: Side, atr: float, min_atr: float) -> float:
    """Keep the stop at least ``min_atr`` ATRs away (the engine rejects stops tighter than 0.5 ATR)."""
    d = max(abs(close - stop), min_atr * atr)
    return round(close - d if side is Side.LONG else close + d, 2)


class _CourseStrategy(Strategy):
    """Shared per-day trade count and stop floor."""

    enabled_by_default = False

    def start_day(self) -> None:
        self.trades_today = 0
        self.open_setup: dict | None = None

    def _can_enter(self, ctx: BarContext) -> bool:
        return ctx.entries_allowed and ctx.atr > 0 and self.trades_today < self.p["max_trades_per_symbol"]

    def _signal(self, ctx: BarContext, side: Side, stop: float, why: str, setup: dict | None = None) -> Signal:
        self._pending_setup = setup
        stop = _floor_stop(ctx.bar.close, stop, side, ctx.atr, self.p.get("min_stop_atr", 0.6))
        return Signal(ctx.symbol, side, stop, why, self.name)

    def on_trade_opened(self, trade) -> None:
        self.trades_today += 1
        self.open_setup = getattr(self, "_pending_setup", None)


# -----------------------------------------------------------------------------------------------
@register
class FalseBreakFade(_CourseStrategy):
    """ArcisFX lessons 7, 21 (Wyckoff spring) and 25: a false breakout is traded the other way once
    it fails. Price pokes beyond the prior day's high or low (or the opening range) and closes back
    inside within a few bars; enter against the poke, stop beyond its extreme."""

    name = "false_break_fade"
    summary = "Fade a failed break of the prior-day or opening-range high/low (trap reversal)"
    source = "ArcisFX Blueprint lessons 7, 21, 25 (false breakout, Wyckoff spring)"
    regimes = ("any",)
    param_space = {
        "poke_atr": ParamSpec(0.1, 0.0, 1.0, help="How far beyond the level the poke must reach, in ATRs."),
        "confirm_bars": ParamSpec(3, 1, 12, help="Bars allowed for the close back inside the level."),
        "stop_buffer_atr": ParamSpec(0.2, 0.0, 1.5, help="Stop this far beyond the poke's extreme."),
        "use_opening_range": ParamSpec(True, help="Also use the opening-range high and low."),
        "use_prior_day": ParamSpec(True, help="Use the prior day's high and low."),
        "or_bars": ParamSpec(6, 2, 18, help="Opening range length in 5-minute bars."),
        "exit_on_reclaim": ParamSpec(True, help="Exit if price closes back beyond the level (trap failed)."),
        "reclaim_atr": ParamSpec(0.25, 0.0, 2.0, help="How far back beyond the level counts as failed."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0, help="Stop never closer than this many ATRs."),
        "max_trades_per_symbol": ParamSpec(1, 1, 3),
    }

    def start_day(self) -> None:
        super().start_day()
        self.state: dict[str, dict] = {}  # level name -> {"poke": extreme, "bars": n} or {"done": True}

    def _levels(self, ctx: BarContext) -> list[tuple[str, float, int]]:
        """(name, price, +1 for a high that is faded short / -1 for a low that is faded long)."""
        out = []
        pd = pt.prior_day(ctx.prior_days)
        if self.p["use_prior_day"] and pd:
            out += [("prior-day high", pd["high"], 1), ("prior-day low", pd["low"], -1)]
        if self.p["use_opening_range"]:
            n = int(self.p["or_bars"])
            if len(ctx.day_bars) > n:  # only once the range is complete (it excludes this bar)
                orr = pt.opening_range(ctx.day_bars, n)
                out += [("opening-range high", orr[0], 1), ("opening-range low", orr[1], -1)]
        return out

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b, atr = ctx.bar, ctx.atr
        prev = ctx.day_bars[-2] if len(ctx.day_bars) >= 2 else None
        if atr <= 0 or prev is None:
            return None
        signal = None
        for name, lvl, kind in self._levels(ctx):
            st = self.state.setdefault(name, {})
            if st.get("done"):
                continue
            beyond = (b.high - lvl) if kind > 0 else (lvl - b.low)
            if "poke" not in st:
                came_from_inside = (prev.close <= lvl) if kind > 0 else (prev.close >= lvl)
                if beyond > self.p["poke_atr"] * atr and came_from_inside:
                    st.update(poke=b.high if kind > 0 else b.low, bars=0)
                else:
                    continue
            else:
                st["bars"] += 1
                st["poke"] = max(st["poke"], b.high) if kind > 0 else min(st["poke"], b.low)
            back_inside = b.close < lvl if kind > 0 else b.close > lvl
            if back_inside:
                st["done"] = True
                if signal is None and self._can_enter(ctx):
                    side = Side.SHORT if kind > 0 else Side.LONG
                    buf = self.p["stop_buffer_atr"] * atr
                    stop = st["poke"] + buf if kind > 0 else st["poke"] - buf
                    signal = self._signal(ctx, side, stop,
                                          f"false break of the {name} {lvl:.2f}: poked to {st['poke']:.2f}, "
                                          f"closed back at {b.close:.2f}", {"level": lvl, "kind": kind})
            elif st["bars"] >= self.p["confirm_bars"]:
                st["done"] = True  # it held outside: a real breakout, not a trap
        return signal

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        s = self.open_setup
        if not self.p["exit_on_reclaim"] or not s:
            return True
        lim = self.p["reclaim_atr"] * ctx.atr
        c = ctx.bar.close
        return not (c > s["level"] + lim if s["kind"] > 0 else c < s["level"] - lim)


# -----------------------------------------------------------------------------------------------
@register
class BreakoutRetest(_CourseStrategy):
    """ArcisFX lesson 20 (BOPB, "the single most codable entry in the course") and 24: after a
    close through a key level, wait for price to pull back to that level, and enter in the
    breakout's direction when the retest holds. Stop just beyond the level."""

    name = "breakout_retest"
    summary = "Breakout, pullback to the broken level, enter when the retest holds (BOPB)"
    source = "ArcisFX Blueprint lessons 20, 24 (BOPB rule)"
    regimes = ("trend", "any")
    param_space = {
        "break_atr": ParamSpec(0.2, 0.0, 1.5, help="The breakout close must clear the level by this many ATRs."),
        "retest_atr": ParamSpec(0.3, 0.0, 1.5, help="A pullback counts as a retest within this many ATRs of the level."),
        "max_wait_bars": ParamSpec(12, 2, 36, help="Bars after the breakout to wait for the retest."),
        "stop_buffer_atr": ParamSpec(0.3, 0.0, 1.5, help="Stop this far beyond the level or the retest bar."),
        "or_bars": ParamSpec(6, 2, 18, help="Opening range length in 5-minute bars."),
        "use_prior_day": ParamSpec(True, help="Use the prior day's high and low."),
        "use_opening_range": ParamSpec(True, help="Use the opening-range high and low."),
        "use_vwap_filter": ParamSpec(True, help="Longs only above VWAP, shorts only below."),
        "fail_atr": ParamSpec(0.25, 0.0, 2.0, help="Exit if price closes this far back through the level."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0),
        "max_trades_per_symbol": ParamSpec(1, 1, 3),
    }

    def start_day(self) -> None:
        super().start_day()
        self.state: dict[str, dict] = {}

    def _levels(self, ctx: BarContext) -> list[tuple[str, float, int]]:
        out = []
        pd = pt.prior_day(ctx.prior_days)
        if self.p["use_prior_day"] and pd:
            out += [("prior-day high", pd["high"], 1), ("prior-day low", pd["low"], -1)]
        n = int(self.p["or_bars"])
        if self.p["use_opening_range"] and len(ctx.day_bars) > n:
            orr = pt.opening_range(ctx.day_bars, n)
            out += [("opening-range high", orr[0], 1), ("opening-range low", orr[1], -1)]
        return out

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b, atr = ctx.bar, ctx.atr
        prev = ctx.day_bars[-2] if len(ctx.day_bars) >= 2 else None
        if atr <= 0 or prev is None:
            return None
        signal = None
        for name, lvl, kind in self._levels(ctx):
            st = self.state.setdefault(name, {})
            if st.get("done"):
                continue
            s = kind  # +1: break up through a high (long), -1: break down through a low (short)
            if "broke" not in st:
                was_inside = (prev.close <= lvl) if s > 0 else (prev.close >= lvl)
                if was_inside and (b.close - lvl) * s > self.p["break_atr"] * atr:
                    st.update(broke=True, bars=0)
                continue
            st["bars"] += 1
            if (b.close - lvl) * s < 0:  # closed back through: failed breakout (a trap, not ours)
                st["done"] = True
                continue
            if st["bars"] > self.p["max_wait_bars"]:
                st["done"] = True
                continue
            touch = (b.low - lvl) if s > 0 else (lvl - b.high)
            holds = pt.bullish(b) if s > 0 else pt.bearish(b)
            vwap_ok = not self.p["use_vwap_filter"] or ctx.vwap is None or (b.close - ctx.vwap) * s > 0
            if touch <= self.p["retest_atr"] * atr and holds and vwap_ok:
                st["done"] = True
                if signal is None and self._can_enter(ctx):
                    side = Side.LONG if s > 0 else Side.SHORT
                    buf = self.p["stop_buffer_atr"] * atr
                    stop = min(b.low, lvl) - buf if s > 0 else max(b.high, lvl) + buf
                    signal = self._signal(ctx, side, stop,
                                          f"broke the {name} {lvl:.2f}, retested it and held (close {b.close:.2f})",
                                          {"level": lvl, "kind": s})
        return signal

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        st = self.open_setup
        if not st:
            return True
        return (ctx.bar.close - st["level"]) * st["kind"] > -self.p["fail_atr"] * ctx.atr


# -----------------------------------------------------------------------------------------------
@register
class CandleAtLevel(_CourseStrategy):
    """ArcisFX lessons 17, 24, 25 and Nison ch. 4, 9, 10: a reversal candle (hammer/pin bar,
    engulfing, piercing / dark cloud) counts only at a key level, after a move into that level, with
    one confluence (above-average volume or a second level in the same place). Enter on the candle's
    close, stop beyond its wick."""

    name = "candle_at_level"
    summary = "Reversal candle at a key level after a move into it, with one confluence"
    source = "ArcisFX Blueprint lessons 17, 24, 25; Nison, Japanese Candlestick Charting Techniques ch. 4, 9, 10"
    regimes = ("range", "any")
    param_space = {
        "touch_atr": ParamSpec(0.25, 0.0, 1.0, help="The candle's wick must reach within this many ATRs of the level."),
        "approach_bars": ParamSpec(6, 3, 20, help="Bars that make up the move into the level."),
        "approach_atr": ParamSpec(1.5, 0.5, 6.0, help="The move into the level must be at least this many ATRs."),
        "wick_mult": ParamSpec(2.0, 1.5, 4.0, help="Hammer/shooting star: shadow at least this many bodies."),
        "require_confluence": ParamSpec(True, help="Also need above-average volume or a second level nearby."),
        "volume_mult": ParamSpec(1.3, 1.0, 3.0, help="Above-average volume: this multiple of the last 12 bars."),
        "cluster_atr": ParamSpec(0.3, 0.0, 1.0, help="Two levels within this many ATRs make a cluster."),
        "use_vwap_level": ParamSpec(True, help="Treat VWAP as a level too."),
        "or_bars": ParamSpec(6, 2, 18),
        "stop_buffer_atr": ParamSpec(0.15, 0.0, 1.5, help="Stop this far beyond the candle's wick."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0),
        "max_trades_per_symbol": ParamSpec(2, 1, 3),
    }

    def on_bar(self, ctx: BarContext) -> Signal | None:
        b, atr, bars = ctx.bar, ctx.atr, ctx.day_bars
        n = int(self.p["approach_bars"])
        if not self._can_enter(ctx) or len(bars) < n + 1:
            return None
        prev = bars[-2]
        n_or = int(self.p["or_bars"])
        levels = pt.key_levels(bars[:-1], ctx.prior_days, n_or, use_or=len(bars) > n_or)
        if self.p["use_vwap_level"] and ctx.vwap:
            levels.append(("VWAP", ctx.vwap))
        if not levels:
            return None
        window = bars[-n - 1:-1]
        touch = self.p["touch_atr"] * atr
        vol_ok = b.volume >= self.p["volume_mult"] * pt.avg_volume(bars, 12) > 0

        def near(price, name):
            return [(nm, lv) for nm, lv in levels if nm != name and abs(lv - price) <= self.p["cluster_atr"] * atr]

        pat = pt.bullish_reversal(prev, b, self.p["wick_mult"])
        if pat and max(x.high for x in window) - b.low >= self.p["approach_atr"] * atr:
            for nm, lv in levels:
                if b.low <= lv + touch and b.low >= lv - 2 * touch - 0.5 * atr and b.close > lv:
                    conf = "above-average volume" if vol_ok else (f"near the {near(lv, nm)[0][0]}" if near(lv, nm) else None)
                    if self.p["require_confluence"] and not conf:
                        continue
                    stop = b.low - self.p["stop_buffer_atr"] * atr
                    return self._signal(ctx, Side.LONG, stop, f"{pat} at the {nm} {lv:.2f}"
                                        + (f", {conf}" if conf else ""))
        pat = pt.bearish_reversal(prev, b, self.p["wick_mult"])
        if pat and b.high - min(x.low for x in window) >= self.p["approach_atr"] * atr:
            for nm, lv in levels:
                if b.high >= lv - touch and b.high <= lv + 2 * touch + 0.5 * atr and b.close < lv:
                    conf = "above-average volume" if vol_ok else (f"near the {near(lv, nm)[0][0]}" if near(lv, nm) else None)
                    if self.p["require_confluence"] and not conf:
                        continue
                    stop = b.high + self.p["stop_buffer_atr"] * atr
                    return self._signal(ctx, Side.SHORT, stop, f"{pat} at the {nm} {lv:.2f}"
                                        + (f", {conf}" if conf else ""))
        return None


# -----------------------------------------------------------------------------------------------
@register
class FibPullback(_CourseStrategy):
    """ArcisFX lessons 19 and 30: in a strong move, buy the pullback into the 38.2-61.8% zone when
    a bullish candle confirms (sell the mirror). The 78.6% level is the "last chance": the stop goes
    just beyond it, and a close beyond it ends the setup."""

    name = "fib_pullback"
    summary = "Pullback into 38.2-61.8% of the day's impulse, entered on a confirming candle"
    source = "ArcisFX Blueprint lessons 19, 30 (Fibonacci retracements)"
    regimes = ("trend", "any")
    param_space = {
        "impulse_atr": ParamSpec(4.0, 2.0, 12.0, help="The impulse (day low to high, or high to low) must be this many ATRs."),
        "zone_shallow": ParamSpec(0.382, 0.236, 0.5, help="Shallow edge of the entry zone."),
        "zone_deep": ParamSpec(0.618, 0.5, 0.786, help="Deep edge of the entry zone."),
        "min_bars_after_extreme": ParamSpec(2, 1, 12, help="Bars since the impulse's end before a pullback entry."),
        "stop_buffer_atr": ParamSpec(0.2, 0.0, 1.5, help="Stop this far beyond the 78.6% level."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0),
        "max_trades_per_symbol": ParamSpec(1, 1, 3),
    }

    def on_bar(self, ctx: BarContext) -> Signal | None:
        bars, atr = ctx.day_bars, ctx.atr
        if not self._can_enter(ctx) or len(bars) < 6:
            return None
        b, prev = bars[-1], bars[-2]
        hi_i = max(range(len(bars) - 1), key=lambda i: (bars[i].high, -i))
        lo_i = min(range(len(bars) - 1), key=lambda i: (bars[i].low, i))
        hi, lo = bars[hi_i].high, bars[lo_i].low
        move = hi - lo
        if move < self.p["impulse_atr"] * atr:
            return None
        if lo_i < hi_i and len(bars) - 1 - hi_i >= self.p["min_bars_after_extreme"]:  # up impulse, long pullback
            fib = pt.fib_levels(lo, hi)
            shallow, deep = hi - self.p["zone_shallow"] * move, hi - self.p["zone_deep"] * move
            if deep <= b.low <= shallow and b.close > fib[0.786] and pt.bullish(b) and b.close > prev.high:
                stop = fib[0.786] - self.p["stop_buffer_atr"] * atr
                return self._signal(ctx, Side.LONG, stop, f"pullback to {(hi - b.low) / move:.0%} of the "
                                    f"{lo:.2f}-{hi:.2f} impulse, bullish close {b.close:.2f}", {"invalid": fib[0.786], "s": 1})
        if hi_i < lo_i and len(bars) - 1 - lo_i >= self.p["min_bars_after_extreme"]:  # down impulse, short
            fib = pt.fib_levels(hi, lo)
            shallow, deep = lo + self.p["zone_shallow"] * move, lo + self.p["zone_deep"] * move
            if shallow <= b.high <= deep and b.close < fib[0.786] and pt.bearish(b) and b.close < prev.low:
                stop = fib[0.786] + self.p["stop_buffer_atr"] * atr
                return self._signal(ctx, Side.SHORT, stop, f"pullback to {(b.high - lo) / move:.0%} of the "
                                    f"{hi:.2f}-{lo:.2f} impulse, bearish close {b.close:.2f}", {"invalid": fib[0.786], "s": -1})
        return None

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        st = self.open_setup
        if not st:
            return True
        return (ctx.bar.close - st["invalid"]) * st["s"] > 0


# -----------------------------------------------------------------------------------------------
@register
class BollingerThirdPierce(_CourseStrategy):
    """ArcisFX lessons 8, 17, 19, 21: the third pierce of a 2.5-standard-deviation Bollinger band
    (the "triple spike") marks exhaustion; enter the reversal when price closes back inside the
    band. The course treats this as a range tool, and names natural gas as range-bound."""

    name = "bollinger_third_pierce"
    summary = "Fade the third pierce of a 2.5-SD Bollinger band once price closes back inside"
    source = "ArcisFX Blueprint lessons 8, 17, 19, 21 (Bollinger third pierce, triple spike)"
    regimes = ("range", "any")
    param_space = {
        "bb_bars": ParamSpec(20, 10, 40, help="Bollinger window in 5-minute bars (today's bars only)."),
        "bb_sd": ParamSpec(2.5, 2.0, 3.0, help="Band width in standard deviations."),
        "pierces": ParamSpec(3, 2, 4, help="Which pierce is traded."),
        "require_further": ParamSpec(True, help="Each pierce must reach further than the last (triple spike)."),
        "stop_buffer_atr": ParamSpec(0.2, 0.0, 1.5, help="Stop this far beyond the last pierce's extreme."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0),
        "max_trades_per_symbol": ParamSpec(1, 1, 3),
    }

    def start_day(self) -> None:
        super().start_day()
        self.up = {"n": 0, "ext": None, "in": False}
        self.dn = {"n": 0, "ext": None, "in": False}

    def _track(self, st: dict, pierced: bool, extreme: float, further) -> None:
        if pierced and not st["in"]:
            if st["n"] and self.p["require_further"] and not further(extreme, st["ext"]):
                st["n"], st["ext"] = 0, None  # a weaker pierce starts a new count
            st["n"] += 1
            st["in"] = True
            st["ext"] = extreme if st["ext"] is None or further(extreme, st["ext"]) else st["ext"]
        elif pierced:
            st["ext"] = extreme if st["ext"] is None or further(extreme, st["ext"]) else st["ext"]
        else:
            st["in"] = False

    def on_bar(self, ctx: BarContext) -> Signal | None:
        bars, atr = ctx.day_bars, ctx.atr
        n = int(self.p["bb_bars"])
        bb = pt.bollinger([x.close for x in bars[:-1]], n, self.p["bb_sd"])  # bands as of the last bar
        if bb is None or atr <= 0:
            return None
        lower, mid, upper = bb
        b = bars[-1]
        was_in_up, was_in_dn = self.up["in"], self.dn["in"]
        self._track(self.up, b.high > upper, b.high, lambda a, c: a > c)
        self._track(self.dn, b.low < lower, b.low, lambda a, c: a < c)
        if b.close <= mid:
            if not self.up["in"]:
                self.up.update(n=0, ext=None)
        if b.close >= mid:
            if not self.dn["in"]:
                self.dn.update(n=0, ext=None)
        k = int(self.p["pierces"])
        buf = self.p["stop_buffer_atr"] * atr
        if self.up["n"] >= k and b.close < upper and pt.bearish(b) and (was_in_up or b.high > upper):
            ext = self.up["ext"]
            self.up.update(n=0, ext=None)
            if self._can_enter(ctx):
                return self._signal(ctx, Side.SHORT, ext + buf,
                                    f"pierce {k} of the upper {self.p['bb_sd']} SD band ({upper:.2f}), closed back "
                                    f"inside at {b.close:.2f}")
        if self.dn["n"] >= k and b.close > lower and pt.bullish(b) and (was_in_dn or b.low < lower):
            ext = self.dn["ext"]
            self.dn.update(n=0, ext=None)
            if self._can_enter(ctx):
                return self._signal(ctx, Side.LONG, ext - buf,
                                    f"pierce {k} of the lower {self.p['bb_sd']} SD band ({lower:.2f}), closed back "
                                    f"inside at {b.close:.2f}")
        return None


# -----------------------------------------------------------------------------------------------
@register
class MaCrossTrend(_CourseStrategy):
    """ArcisFX lessons 13, 19, 24: time entries with a 5/13 moving-average crossover, only in the
    direction of the higher-timeframe trend, confirmed by the crossover candle. Here: 5/13 EMA on
    5-minute bars, the daily trend from the prior sessions' closes, and VWAP on the same side."""

    name = "ma_cross_trend"
    summary = "5/13 EMA crossover in the direction of the multi-day trend and VWAP"
    source = "ArcisFX Blueprint lessons 13, 19, 24 (5/13 crossover within the trend)"
    regimes = ("trend", "any")
    param_space = {
        "fast": ParamSpec(5, 3, 10),
        "slow": ParamSpec(13, 8, 30),
        "trend_days": ParamSpec(5, 3, 10, help="Prior sessions in the daily trend average."),
        "swing_bars": ParamSpec(6, 3, 20, help="Stop beyond the extreme of this many recent bars."),
        "stop_buffer_atr": ParamSpec(0.1, 0.0, 1.5),
        "exit_on_cross_back": ParamSpec(True, help="Exit when the fast average crosses back."),
        "min_stop_atr": ParamSpec(0.6, 0.5, 3.0),
        "max_trades_per_symbol": ParamSpec(2, 1, 3),
    }

    def _trend(self, ctx: BarContext) -> int:
        closes = [d["close"] for d in ctx.prior_days]
        avg = pt.sma(closes, int(self.p["trend_days"]))
        if avg is None:
            return 0
        return 1 if closes[-1] > avg else -1 if closes[-1] < avg else 0

    def _emas(self, ctx: BarContext):
        closes = [x.close for x in ctx.day_bars]
        if len(closes) < int(self.p["slow"]) + 1:
            return None
        f, s = pt.ema(closes, int(self.p["fast"])), pt.ema(closes, int(self.p["slow"]))
        return f[-2], s[-2], f[-1], s[-1]

    def on_bar(self, ctx: BarContext) -> Signal | None:
        if not self._can_enter(ctx):
            return None
        e = self._emas(ctx)
        if e is None:
            return None
        f0, s0, f1, s1 = e
        b, atr = ctx.bar, ctx.atr
        tr = self._trend(ctx)
        recent = ctx.day_bars[-int(self.p["swing_bars"]):]
        buf = self.p["stop_buffer_atr"] * atr
        if f0 <= s0 and f1 > s1 and tr > 0 and pt.bullish(b) and (ctx.vwap is None or b.close > ctx.vwap):
            return self._signal(ctx, Side.LONG, min(x.low for x in recent) - buf,
                                f"5/13 EMA cross up at {b.close:.2f} in a multi-day uptrend, above VWAP", {"s": 1})
        if f0 >= s0 and f1 < s1 and tr < 0 and pt.bearish(b) and (ctx.vwap is None or b.close < ctx.vwap):
            return self._signal(ctx, Side.SHORT, max(x.high for x in recent) + buf,
                                f"5/13 EMA cross down at {b.close:.2f} in a multi-day downtrend, below VWAP", {"s": -1})
        return None

    def setup_valid(self, trade, ctx: BarContext) -> bool:
        st = self.open_setup
        if not self.p["exit_on_cross_back"] or not st:
            return True
        e = self._emas(ctx)
        if e is None:
            return True
        return (e[2] - e[3]) * st["s"] > 0

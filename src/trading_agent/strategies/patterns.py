"""Shared building blocks for the course-derived strategies: candlestick shapes (Nison, ArcisFX
lessons 3, 5, 24), key intraday levels (ArcisFX lessons 7, 20, 25) and small rolling indicators.

Everything here reads only today's bars and the completed prior sessions in ``BarContext``, so a
strategy built from it behaves the same in a backtest and live (the live engine starts fresh each
morning and is seeded with the same prior sessions).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from ..models import Bar


# -- candles ------------------------------------------------------------------------------------
def body(b: Bar) -> float:
    return abs(b.close - b.open)


def rng(b: Bar) -> float:
    return b.high - b.low


def upper_wick(b: Bar) -> float:
    return b.high - max(b.open, b.close)


def lower_wick(b: Bar) -> float:
    return min(b.open, b.close) - b.low


def bullish(b: Bar) -> bool:
    return b.close > b.open


def bearish(b: Bar) -> bool:
    return b.close < b.open


def hammer(b: Bar, wick_mult: float = 2.0) -> bool:
    """Hammer / bullish pin bar (Nison ch. 4, ArcisFX 25): long lower shadow at least ``wick_mult``
    times the real body, little or no upper shadow, close in the upper third of the range."""
    r = rng(b)
    if r <= 0:
        return False
    bd = max(body(b), r * 0.05)
    return lower_wick(b) >= wick_mult * bd and upper_wick(b) <= 0.25 * r and b.close >= b.low + 2 * r / 3


def shooting_star(b: Bar, wick_mult: float = 2.0) -> bool:
    """Shooting star / bearish pin bar: the mirror of ``hammer``."""
    r = rng(b)
    if r <= 0:
        return False
    bd = max(body(b), r * 0.05)
    return upper_wick(b) >= wick_mult * bd and lower_wick(b) <= 0.25 * r and b.close <= b.high - 2 * r / 3


def bullish_engulfing(prev: Bar, b: Bar) -> bool:
    """Nison ch. 4: a white real body that wraps the prior black real body."""
    return bearish(prev) and bullish(b) and b.close >= prev.open and b.open <= prev.close and body(b) > body(prev)


def bearish_engulfing(prev: Bar, b: Bar) -> bool:
    return bullish(prev) and bearish(b) and b.open >= prev.close and b.close <= prev.open and body(b) > body(prev)


def piercing(prev: Bar, b: Bar) -> bool:
    """Piercing pattern (Nison ch. 4, ArcisFX 24): after a black candle, a white candle opens at or
    below the prior close and closes more than halfway into the prior body (but not above its open)."""
    return bearish(prev) and bullish(b) and b.open <= prev.close and \
        prev.close + body(prev) / 2 < b.close < prev.open


def dark_cloud(prev: Bar, b: Bar) -> bool:
    return bullish(prev) and bearish(b) and b.open >= prev.close and \
        prev.open < b.close < prev.close - body(prev) / 2


def bullish_reversal(prev: Bar | None, b: Bar, wick_mult: float = 2.0) -> str | None:
    """Name of the bullish reversal candle this bar completes, or None."""
    if prev is not None and bullish_engulfing(prev, b):
        return "bullish engulfing"
    if prev is not None and piercing(prev, b):
        return "piercing pattern"
    if hammer(b, wick_mult):
        return "hammer"
    return None


def bearish_reversal(prev: Bar | None, b: Bar, wick_mult: float = 2.0) -> str | None:
    if prev is not None and bearish_engulfing(prev, b):
        return "bearish engulfing"
    if prev is not None and dark_cloud(prev, b):
        return "dark cloud cover"
    if shooting_star(b, wick_mult):
        return "shooting star"
    return None


# -- levels -------------------------------------------------------------------------------------
def opening_range(day_bars: Sequence[Bar], n_bars: int) -> tuple[float, float] | None:
    """High and low of the first ``n_bars`` bars, once they are complete."""
    if len(day_bars) < n_bars or n_bars <= 0:
        return None
    first = day_bars[:n_bars]
    return max(b.high for b in first), min(b.low for b in first)


def prior_day(prior_days: Sequence[dict]) -> dict | None:
    return prior_days[-1] if prior_days else None


def key_levels(day_bars: Sequence[Bar], prior_days: Sequence[dict], or_bars: int, use_or: bool = True,
               use_prior: bool = True) -> list[tuple[str, float]]:
    """The intraday levels the course says price reacts to: prior day high/low/close and the
    opening range high/low. Named, so the reason text can say which level traded."""
    out: list[tuple[str, float]] = []
    pd = prior_day(prior_days)
    if use_prior and pd:
        out += [("prior-day high", pd["high"]), ("prior-day low", pd["low"]), ("prior-day close", pd["close"])]
    if use_or:
        orr = opening_range(day_bars, or_bars)
        if orr:
            out += [("opening-range high", orr[0]), ("opening-range low", orr[1])]
    return out


def fib_levels(start: float, end: float) -> dict[float, float]:
    """Retracement prices of the move ``start`` -> ``end`` (ArcisFX 19: 38.2/50/61.8/78.6)."""
    move = end - start
    return {r: end - r * move for r in (0.382, 0.5, 0.618, 0.786)}


# -- rolling indicators -------------------------------------------------------------------------
def ema(values: Sequence[float], n: int) -> list[float]:
    k, out = 2 / (n + 1), []
    for v in values:
        out.append(v if not out else out[-1] + k * (v - out[-1]))
    return out


def sma(values: Sequence[float], n: int) -> float | None:
    if len(values) < n or n <= 0:
        return None
    return sum(values[-n:]) / n


def bollinger(closes: Sequence[float], n: int, k: float) -> tuple[float, float, float] | None:
    """(lower, middle, upper) of the last ``n`` closes, ``k`` population standard deviations."""
    if len(closes) < n:
        return None
    w = closes[-n:]
    m = sum(w) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in w) / n)
    return m - k * sd, m, m + k * sd


def avg_volume(day_bars: Sequence[Bar], n: int) -> float:
    w = list(day_bars)[-n - 1:-1]
    return sum(b.volume for b in w) / len(w) if w else 0.0

"""Synthetic intraday bars for tests and for proving the pipeline before real data exists.

Not a market model. Prices follow a random walk with a little intraday trend and higher
volatility near the open, which is enough to exercise every code path. Never draw trading
conclusions from synthetic results.
"""

from __future__ import annotations

import random
from datetime import date, datetime, time, timedelta, timezone

from ..clock import ET
from ..models import Bar

START_PRICES = {"SPY": 600.0, "QQQ": 520.0, "IWM": 225.0, "XLK": 260.0,
                "XLF": 52.0, "XLE": 90.0, "UNG": 15.0, "GLD": 380.0}
DAILY_VOL = {"SPY": 0.010, "QQQ": 0.013, "IWM": 0.015, "XLK": 0.015,
             "XLF": 0.012, "XLE": 0.016, "UNG": 0.040, "GLD": 0.010}


def trading_days(start: date, n: int) -> list[date]:
    days, d = [], start
    while len(days) < n:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


def generate(symbols, start: date, n_days: int, bar_minutes: int = 5, seed: int = 7, trend: bool = True) -> list[Bar]:
    """trend=False gives a pure random walk (no daily drift): no rule can have an edge on it."""
    rng = random.Random(seed)
    bars: list[Bar] = []
    price = {s: START_PRICES.get(s, 100.0) for s in symbols}
    n_bars = int(390 / bar_minutes)
    for d in trading_days(start, n_days):
        open_dt = datetime.combine(d, time(9, 30), tzinfo=ET)
        for s in symbols:
            vol = DAILY_VOL.get(s, 0.015) / (n_bars ** 0.5)
            drift = rng.gauss(0, DAILY_VOL.get(s, 0.015) * 0.4) / n_bars if trend else 0.0
            p = price[s] * (1 + rng.gauss(0, DAILY_VOL.get(s, 0.015) * 0.3))  # overnight gap
            for i in range(n_bars):
                boost = 2.0 if i < 6 else (1.3 if i > n_bars - 6 else 1.0)
                ret = drift + rng.gauss(0, vol * boost)
                o = p
                c = max(0.5, o * (1 + ret))
                wick = abs(rng.gauss(0, vol * boost * 0.6)) * o
                h = max(o, c) + wick
                l = min(o, c) - abs(rng.gauss(0, vol * boost * 0.6)) * o
                ts = (open_dt + timedelta(minutes=i * bar_minutes)).astimezone(timezone.utc)
                bars.append(Bar(ts, s, round(o, 2), round(h, 2), round(l, 2), round(c, 2),
                                float(rng.randint(5_000, 50_000))))
                p = c
            price[s] = p
    return sorted(bars, key=lambda b: (b.ts, b.symbol))

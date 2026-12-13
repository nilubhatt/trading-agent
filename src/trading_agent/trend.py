"""Multi-day trend detector (Nil, Dec 13 2026).

Nil's observation about UNG: "if it is on an upward trend, it stays on an upward trend for a few days
and then goes down. Then we can short it. It goes down for a few days." This module reads daily
closes and says whether an ETF is in a multi-day up-leg, down-leg, or neither. It is an input only:
the engine may use it to skip entries against the trend (``bias.trend_filter``), and the morning
note reports it. It never opens a trade and never holds anything overnight (we stay flat by the
close until Nil decides otherwise).

Rule: up when the 3-day EMA of closes is above the 8-day EMA and today's close is above the close
3 sessions ago; down is the mirror; otherwise "none". Strength is the EMA gap in units of the
average absolute daily move, so it reads the same for UNG and GLD.
"""
from __future__ import annotations

FAST, SLOW, LOOKBACK = 3, 8, 3


def _ema(values: list[float], n: int) -> list[float]:
    k, out = 2 / (n + 1), []
    for v in values:
        out.append(v if not out else out[-1] + k * (v - out[-1]))
    return out


def _state(closes: list[float], i: int, fast: list[float], slow: list[float]) -> str:
    if i < LOOKBACK:
        return "none"
    if fast[i] > slow[i] and closes[i] > closes[i - LOOKBACK]:
        return "up"
    if fast[i] < slow[i] and closes[i] < closes[i - LOOKBACK]:
        return "down"
    return "none"


def detect(closes: list[float]) -> dict:
    """``closes`` oldest first (completed sessions). Returns direction, strength, days in the trend."""
    if len(closes) < SLOW + LOOKBACK:
        return {"direction": "none", "strength": 0.0, "days": 0, "why": f"only {len(closes)} sessions of history"}
    fast, slow = _ema(closes, FAST), _ema(closes, SLOW)
    last = len(closes) - 1
    d = _state(closes, last, fast, slow)
    days = 0
    for i in range(last, -1, -1):
        if _state(closes, i, fast, slow) != d:
            break
        days += 1
    moves = [abs(closes[i] - closes[i - 1]) for i in range(1, len(closes))][-10:]
    avg = sum(moves) / len(moves) if moves else 0.0
    strength = round((fast[last] - slow[last]) / avg, 2) if avg else 0.0
    why = (f"{d}-leg for {days} session{'s' if days != 1 else ''}" if d != "none"
           else "no clear multi-day direction")
    return {"direction": d, "strength": strength, "days": days if d != "none" else 0, "why": why}


def daily_closes(bars) -> dict[str, list[float]]:
    """Daily bars (oldest first) -> closes per symbol."""
    out: dict[str, list[float]] = {}
    for b in sorted(bars, key=lambda b: (b.symbol, b.ts)):
        out.setdefault(b.symbol, []).append(b.close)
    return out

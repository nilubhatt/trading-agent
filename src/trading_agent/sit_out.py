"""Sit out quiet markets: Nil's standing rule that we don't need to trade every day.

Nil, Dec 13 2026: "we don't need to trade every day. If the market is not moving enough we
should sit on the sidelines. It's fine. ... we don't need to trade every day unless the setup is
favorable."

How it works (plain code, no AI)
--------------------------------
For each ETF the engine keeps its regular-session range (high minus low) for the last
``lookback_days`` sessions; their average is the ETF's normal daily range (ADR).

From ``check_from_minutes`` after the open, before any entry, the engine compares today's
range so far with the range a normal day would have covered by now::

    pace = today's range so far / (ADR x sqrt(minutes since open / 390))

The square root is how ranges grow with time when price wanders at random, so pace stays near
1.0 on an ordinary day at any hour. An ETF may open a trade only while its pace is at least
``min_pace``. Below that, it sits out, and the reason is recorded for the journal and the
evening report. On a quiet day every ETF sits out and the agent makes no trades, which is a
valid outcome, not a failure.

Also:
* Fewer than ``min_history_days`` sessions of history: sit out (we can't tell what quiet is).
* Before ``check_from_minutes``: no entries (too early to judge).
* A signal that carries a setup quality score (0 to 1) below ``min_setup_quality`` is not taken.
  Strategies that don't score their setups are not affected.
* A morning market-bias note (``premarket.py``) may only make the filter stricter, never looser.

Who may change it
-----------------
Only a named person (``sign-params``). The nightly review cannot change these settings, so it
can never loosen the filter to get more trades. Defaults are in code, so a settings file that
leaves them out gets them without a re-sign.
"""

from __future__ import annotations

import math
from collections import deque

from .params import SIT_OUT_PARAM_SPACE

SESSION_MINUTES = 390



def defaults() -> dict:
    return {k: s.default for k, s in SIT_OUT_PARAM_SPACE.items()}


def check(cfg: dict, history: list[float], today_range: float, minutes: float,
          bias_floor: float | None = None) -> tuple[bool, str, float | None]:
    """Return (ok to enter, reason, pace). ``bias_floor`` may raise ``min_pace``, never lower it."""
    if not cfg.get("enabled", True):
        return True, "sit-out filter off", None
    if minutes < cfg["check_from_minutes"]:
        return False, f"too early to judge movement (first {cfg['check_from_minutes']} minutes)", None
    hist = [r for r in history[-int(cfg["lookback_days"]):] if r > 0]
    if len(hist) < cfg["min_history_days"]:
        return False, f"only {len(hist)} of {cfg['min_history_days']} sessions of range history", None
    adr = sum(hist) / len(hist)
    expected = adr * math.sqrt(min(max(minutes, 1.0), SESSION_MINUTES) / SESSION_MINUTES)
    pace = today_range / expected if expected > 0 else 0.0
    need = max(cfg["min_pace"], bias_floor or 0.0)
    if pace < need:
        return False, f"market too quiet: moving at {pace:.0%} of a normal day's pace, needs {need:.0%}", round(pace, 3)
    return True, f"moving at {pace:.0%} of normal pace", round(pace, 3)


class RangeHistory:
    """Regular-session daily ranges for one ETF, newest last."""

    def __init__(self, maxlen: int = 30):
        self.ranges: deque[float] = deque(maxlen=maxlen)
        self.hi: float | None = None
        self.lo: float | None = None

    def start_day(self) -> None:
        if self.hi is not None and self.lo is not None:
            self.ranges.append(self.hi - self.lo)
        self.hi = self.lo = None

    def update(self, high: float, low: float) -> None:
        self.hi = high if self.hi is None else max(self.hi, high)
        self.lo = low if self.lo is None else min(self.lo, low)

    @property
    def today(self) -> float:
        return (self.hi - self.lo) if self.hi is not None and self.lo is not None else 0.0

    def seed(self, ranges: list[float]) -> None:
        self.ranges.clear()
        self.ranges.extend(r for r in ranges if r > 0)


def daily_ranges(bars) -> dict[str, list[float]]:
    """Regular-session (09:30 to 16:00 ET) high minus low per symbol per day, oldest first."""
    from .clock import et_time, session_day, parse_hhmm

    start, end = parse_hhmm("09:30"), parse_hhmm("16:00")
    hl: dict[str, dict[str, list[float]]] = {}
    for b in bars:
        t = et_time(b.ts)
        if not (start <= t < end):
            continue
        d = hl.setdefault(b.symbol, {}).setdefault(session_day(b.ts), [b.high, b.low])
        d[0], d[1] = max(d[0], b.high), min(d[1], b.low)
    return {s: [v[0] - v[1] for _, v in sorted(days.items())] for s, days in hl.items()}

"""Kind of day per ETF, decided at 09:30 ET from what is known then (combined desk v1).

Pre-registered in knowledge-base/strategies/combined_desk/README.md before any test; the thresholds
below are that page's and must not change after a result (a new selector needs a new page).

Inputs: completed regular sessions (open, high, low, close) and today's first 5-minute open.
Kinds, first that holds: ``shock`` (SPY's prior range >= 2.5x its 20-session mean, or SPY gaps 1.5%+),
``trend_likely`` (gap >= 0.5 ATR, or yesterday NR7, or yesterday an inside day), ``range_likely``
(gap < 0.25 ATR and yesterday a trend day or a wide day), else ``neutral``. ``None`` when there are fewer
than 21 completed sessions (no new entries that day).

Pure functions, no I/O: usable by research now and by the live morning step later.
"""

from __future__ import annotations

from dataclasses import dataclass

ATR_DAYS = 14
GAP_TREND_ATR = 0.5
GAP_QUIET_ATR = 0.25
TREND_BODY_ATR = 0.75
TREND_CLOSE_FRAC = 0.2
WIDE_ATR = 1.25
NR_DAYS = 7
SHOCK_RANGE_X = 2.5
SHOCK_RANGE_DAYS = 20
SHOCK_GAP_PCT = 0.015
MIN_SESSIONS = 21
KINDS = ("shock", "trend_likely", "range_likely", "neutral")


@dataclass(frozen=True)
class Session:
    day: str
    open: float
    high: float
    low: float
    close: float


def sessions_from_bars(bars) -> dict[str, list[Session]]:
    """Symbol -> regular sessions in day order, built from 5-minute bars."""
    from .clock import session_day

    acc: dict[str, dict[str, list]] = {}
    for b in sorted(bars, key=lambda x: x.ts):
        d = session_day(b.ts)
        row = acc.setdefault(b.symbol, {}).get(d)
        if row is None:
            acc[b.symbol][d] = [b.open, b.high, b.low, b.close]
        else:
            row[1] = max(row[1], b.high)
            row[2] = min(row[2], b.low)
            row[3] = b.close
    return {s: [Session(d, *v) for d, v in sorted(days.items())] for s, days in acc.items()}


def _tr(cur: Session, prev: Session | None) -> float:
    if prev is None:
        return cur.high - cur.low
    return max(cur.high, prev.close) - min(cur.low, prev.close)


def _atr(prior: list[Session], end: int) -> float | None:
    """Mean true range of the ATR_DAYS sessions ending at index ``end`` (inclusive)."""
    if end - ATR_DAYS < 0:
        return None
    trs = [_tr(prior[i], prior[i - 1]) for i in range(end - ATR_DAYS + 1, end + 1)]
    return sum(trs) / len(trs)


def facts(prior: list[Session], today_open: float) -> dict | None:
    """The measured inputs for one ETF; ``prior`` = completed sessions before today, oldest first."""
    if len(prior) < MIN_SESSIONS or not today_open:
        return None
    y, y2 = prior[-1], prior[-2]
    atr = _atr(prior, len(prior) - 1)
    atr_before = _atr(prior, len(prior) - 2)
    if not atr or not atr_before:
        return None
    rng = y.high - y.low
    ranges = [s.high - s.low for s in prior[-NR_DAYS:]]
    up = y.close > y.open
    pos = (y.close - y.low) / rng if rng > 0 else 0.5
    trend_day = abs(y.close - y.open) >= TREND_BODY_ATR * atr and (
        (up and pos >= 1 - TREND_CLOSE_FRAC) or (not up and pos <= TREND_CLOSE_FRAC))
    return {
        "gap_atr": abs(today_open - y.close) / atr,
        "nr7": rng <= min(ranges),
        "inside": y.high <= y2.high and y.low >= y2.low,
        "trend_day": bool(trend_day),
        "wide_day": _tr(y, y2) >= WIDE_ATR * atr_before,
    }


def spy_shock(prior: list[Session], today_open: float) -> bool | None:
    if len(prior) < SHOCK_RANGE_DAYS + 1 or not today_open:
        return None
    rng = [s.high - s.low for s in prior[-(SHOCK_RANGE_DAYS + 1):]]
    last, avg = rng[-1], sum(rng[:-1]) / SHOCK_RANGE_DAYS
    pc = prior[-1].close
    return bool((avg and last >= SHOCK_RANGE_X * avg) or (pc and abs(today_open / pc - 1) >= SHOCK_GAP_PCT))


def classify(f: dict | None, shock: bool | None) -> str | None:
    if f is None or shock is None:
        return None
    if shock:
        return "shock"
    if f["gap_atr"] >= GAP_TREND_ATR or f["nr7"] or f["inside"]:
        return "trend_likely"
    if f["gap_atr"] < GAP_QUIET_ATR and (f["trend_day"] or f["wide_day"]):
        return "range_likely"
    return "neutral"


def kinds_by_day(sessions: dict[str, list[Session]], symbols) -> dict[str, dict[str, str]]:
    """Session day -> {ETF: kind} for every day where the kind is known (needs SPY in ``sessions``)."""
    spy = sessions.get("SPY", [])
    spy_idx = {s.day: i for i, s in enumerate(spy)}
    out: dict[str, dict[str, str]] = {}
    for sym in symbols:
        ss = sessions.get(sym, [])
        for i, s in enumerate(ss):
            j = spy_idx.get(s.day)
            if j is None:
                continue
            k = classify(facts(ss[:i], s.open), spy_shock(spy[:j], spy[j].open))
            if k is not None:
                out.setdefault(s.day, {})[sym] = k
    return out

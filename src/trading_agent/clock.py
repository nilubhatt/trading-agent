"""US/Eastern session helpers."""

from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
MARKET_OPEN = time(9, 30)
MARKET_CLOSE = time(16, 0)


def to_et(ts: datetime) -> datetime:
    return ts.astimezone(ET)


def session_day(ts: datetime) -> str:
    return to_et(ts).date().isoformat()


def et_time(ts: datetime) -> time:
    return to_et(ts).time()


def parse_hhmm(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


def minutes_since_open(ts: datetime) -> float:
    t = to_et(ts)
    return (t.hour * 60 + t.minute) - (MARKET_OPEN.hour * 60 + MARKET_OPEN.minute)


def in_regular_session(ts: datetime) -> bool:
    return MARKET_OPEN <= et_time(ts) < MARKET_CLOSE

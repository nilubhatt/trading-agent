"""Long price history for the validation ladder: Alpaca SIP 5-minute bars since 2016 (included in
Nil's Algo Trader Plus plan), split- and dividend-adjusted (UNG has had reverse splits), regular
hours only (09:30 to 16:00 New York time), stored once per ETF per year in AWS at
history/5min/{SYMBOL}/{YEAR}.csv. Past years never change, so they are downloaded once; the
current year is refreshed. These files stay in AWS (they are not synced to GitHub).

1-minute bars (Nil, Dec 14: "Add 1-minute bars") are kept the same way at history/1min/ for the
most liquid ETFs (MINUTE_SYMBOLS). They settle whether a fast 5-minute bar hit the target or the
stop first, which the 0.1% scalp tests need. They load only after the 5-minute files are complete."""

from __future__ import annotations

import json
import time
from datetime import date, datetime, timezone

from .backtest.data import bars_to_csv, csv_to_bars
from .clock import ET

FIRST_YEAR = 2016


REFRESHED_PATH = "history/5min/refreshed.json"  # the day each ETF's current year was last downloaded
TIMEFRAMES = {"5min": "5Min", "1min": "1Min"}  # folder name -> Alpaca timeframe
MINUTE_SYMBOLS = ("SPY", "QQQ", "IWM")


def path(symbol: str, year: int, tf: str = "5min") -> str:
    return f"history/{tf}/{symbol}/{year}.csv"


def refreshed_path(tf: str = "5min") -> str:
    return f"history/{tf}/refreshed.json"


def regular_hours(ts: datetime) -> bool:
    t = ts.astimezone(ET)
    if t.weekday() >= 5:
        return False
    m = t.hour * 60 + t.minute
    return 9 * 60 + 30 <= m < 16 * 60


def backfill(broker, files, symbols: list[str], first_year: int = FIRST_YEAR, last_year: int | None = None,
             today: date | None = None, time_budget_s: float | None = None, tf: str = "5min") -> dict:
    if tf not in TIMEFRAMES:
        raise ValueError(f"unknown timeframe {tf!r}")
    today = today or datetime.now(timezone.utc).date()
    last_year = last_year or today.year
    t0 = time.monotonic()
    out = {"stored": [], "skipped": [], "remaining": [], "bars": 0}
    todo = [(s, y) for y in range(first_year, last_year + 1) for s in symbols]
    have = {p for s in symbols for p in files.list(f"history/{tf}/{s}")}
    stamp = _read_json(files, refreshed_path(tf)) or {}
    for i, (sym, year) in enumerate(todo):
        key = f"{sym}/{year}"
        if path(sym, year, tf) in have and (year < today.year or stamp.get(sym) == today.isoformat()):
            out["skipped"].append(key)
            continue
        if time_budget_s is not None and (out["stored"] or "(no data)" in " ".join(out["skipped"])) \
                and time.monotonic() - t0 >= time_budget_s:  # always do at least one download per run
            out["remaining"] = [f"{s}/{y}" for s, y in todo[i:] if f"{s}/{y}" not in out["skipped"]]
            break
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = min(datetime(year + 1, 1, 1, tzinfo=timezone.utc),
                  datetime(today.year, today.month, today.day, tzinfo=timezone.utc))
        bars = [b for b in broker.bars([sym], start, end, timeframe=TIMEFRAMES[tf], adjustment="all")
                if regular_hours(b.ts)]
        bars.sort(key=lambda b: b.ts)
        if bars:
            files.write(path(sym, year, tf), bars_to_csv(bars), f"History {tf} {key}")
            out["stored"].append(key)
            out["bars"] += len(bars)
        else:
            out["skipped"].append(key + " (no data)")
        if year == today.year:
            stamp[sym] = today.isoformat()
            files.write(refreshed_path(tf), json.dumps(stamp, indent=1), f"History {tf}: current year refreshed")
    return out


def _read_json(files, p):
    text = files.read(p)
    try:
        return json.loads(text) if text else None
    except ValueError:
        return None


def load(files, symbols: list[str], first_year: int = FIRST_YEAR, last_year: int | None = None,
         tf: str = "5min") -> list:
    last_year = last_year or datetime.now(timezone.utc).year
    bars = []
    for y in range(first_year, last_year + 1):
        for s in symbols:
            text = files.read(path(s, y, tf))
            if text:
                bars.extend(csv_to_bars(text))
    bars.sort(key=lambda b: (b.ts, b.symbol))
    return bars


def coverage(files, symbols: list[str], first_year: int = FIRST_YEAR, last_year: int | None = None,
             tf: str = "5min") -> dict:
    last_year = last_year or datetime.now(timezone.utc).year
    out: dict = {}
    for s in symbols:
        for y in range(first_year, last_year + 1):
            text = files.read(path(s, y, tf))
            if not text:
                continue
            lines = text.strip().splitlines()[1:]
            out.setdefault(s, {})[str(y)] = {"bars": len(lines), "first": lines[0].split(",")[0],
                                            "last": lines[-1].split(",")[0]}
    return out

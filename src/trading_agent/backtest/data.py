"""Historical bars: CSV storage in the repo, plus loaders.

Storage layout: ``data/bars/<interval>/<YYYY-MM-DD>.csv`` with columns
``ts,symbol,open,high,low,close,volume`` (ts in ISO-8601 UTC, bar start time). One file per
session day keeps diffs small and lets the AWS job append a day with one commit.
"""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Iterable

from ..models import Bar

FIELDS = ("ts", "symbol", "open", "high", "low", "close", "volume")


def bars_to_csv(bars: Iterable[Bar]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(FIELDS)
    for b in sorted(bars, key=lambda b: (b.ts, b.symbol)):
        w.writerow([b.ts.isoformat(), b.symbol, b.open, b.high, b.low, b.close, b.volume])
    return buf.getvalue()


def csv_to_bars(text: str) -> list[Bar]:
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        out.append(Bar(
            ts=datetime.fromisoformat(row["ts"]), symbol=row["symbol"],
            open=float(row["open"]), high=float(row["high"]), low=float(row["low"]),
            close=float(row["close"]), volume=float(row["volume"] or 0),
        ))
    return out


def load_dir(directory: str | Path, start: str | None = None, end: str | None = None) -> list[Bar]:
    """Load every day file in ``directory`` whose date is within [start, end]."""
    bars: list[Bar] = []
    for f in sorted(Path(directory).glob("*.csv")):
        day = f.stem
        if (start and day < start) or (end and day > end):
            continue
        bars.extend(csv_to_bars(f.read_text()))
    return bars


def save_days(bars: Iterable[Bar], directory: str | Path) -> list[Path]:
    from ..clock import session_day

    by_day: dict[str, list[Bar]] = defaultdict(list)
    for b in bars:
        by_day[session_day(b.ts)].append(b)
    Path(directory).mkdir(parents=True, exist_ok=True)
    written = []
    for day, day_bars in sorted(by_day.items()):
        p = Path(directory) / f"{day}.csv"
        p.write_text(bars_to_csv(day_bars))
        written.append(p)
    return written


def resample(bars: list[Bar], minutes: int) -> list[Bar]:
    """Aggregate bars (e.g. 1-minute to 5-minute) within each session."""
    groups: dict[tuple, list[Bar]] = defaultdict(list)
    for b in bars:
        floored = b.ts.replace(minute=b.ts.minute - b.ts.minute % minutes, second=0, microsecond=0)
        groups[(b.symbol, floored)].append(b)
    out = []
    for (sym, ts), g in groups.items():
        g.sort(key=lambda x: x.ts)
        out.append(Bar(ts, sym, g[0].open, max(x.high for x in g), min(x.low for x in g),
                       g[-1].close, sum(x.volume for x in g)))
    return sorted(out, key=lambda b: (b.ts, b.symbol))

"""Long history: download once per ETF per year into AWS, regular hours only, split-adjusted."""

from datetime import date, datetime, timedelta, timezone

from trading_agent import history as H
from trading_agent.backtest import synthetic
from trading_agent.storage import LocalFileStore


class _Broker:
    def __init__(self, bars):
        self.all = bars
        self.calls = []

    def bars(self, symbols, start, end, timeframe="1Min", adjustment="raw"):
        self.calls.append((tuple(symbols), start, end, timeframe, adjustment))
        return [b for b in self.all if b.symbol in symbols and start <= b.ts < end]


def _with_extended(bars):
    """Add a pre-market and an after-hours bar per day, which history must drop."""
    from trading_agent.models import Bar
    extra = []
    for b in bars:
        if b.ts.minute == 30 and b.ts.hour in (14, 13):  # first bar of a session in UTC
            extra.append(Bar(b.ts - timedelta(hours=1), b.symbol, b.open, b.high, b.low, b.close, 10))
            extra.append(Bar(b.ts + timedelta(hours=7), b.symbol, b.open, b.high, b.low, b.close, 10))
    return bars + extra


def test_backfill_stores_one_file_per_symbol_year_and_skips_what_is_there(tmp_path):
    files = LocalFileStore(tmp_path)
    bars = _with_extended(synthetic.generate(["SPY", "UNG"], date(2025, 12, 22), 10, seed=1))
    broker = _Broker(bars)
    done = H.backfill(broker, files, ["SPY", "UNG"], 2025, 2026, today=date(2026, 1, 10))
    assert sorted(done["stored"]) == ["SPY/2025", "SPY/2026", "UNG/2025", "UNG/2026"]
    assert all(c[3] == "5Min" and c[4] == "all" for c in broker.calls)
    loaded = H.load(files, ["SPY", "UNG"], 2025, 2026)
    assert loaded and all(H.regular_hours(b.ts) for b in loaded)
    assert len(loaded) == len([b for b in bars if H.regular_hours(b.ts)])
    n = len(broker.calls)
    again = H.backfill(broker, files, ["SPY", "UNG"], 2025, 2026, today=date(2026, 1, 10))
    # the same day: nothing is downloaded again
    assert len(again["skipped"]) == 4 and len(broker.calls) == n
    later = H.backfill(broker, files, ["SPY", "UNG"], 2025, 2026, today=date(2026, 1, 11))
    # the next day: past years are kept; only the current year is refreshed
    assert later["skipped"] == ["SPY/2025", "UNG/2025"] and len(broker.calls) == n + 2


def test_backfill_stops_cleanly_at_its_time_budget_and_reports_what_is_left(tmp_path):
    files = LocalFileStore(tmp_path)
    broker = _Broker(synthetic.generate(["SPY", "QQQ"], date(2025, 12, 29), 3, seed=2))
    out = H.backfill(broker, files, ["SPY", "QQQ"], 2024, 2025, today=date(2026, 1, 2), time_budget_s=0)
    assert out["remaining"] and len(out["stored"]) <= 1


def test_coverage_lists_years_and_bar_counts(tmp_path):
    files = LocalFileStore(tmp_path)
    broker = _Broker(synthetic.generate(["SPY"], date(2025, 12, 22), 10, seed=1))
    H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10))
    cov = H.coverage(files, ["SPY"], 2025, 2026)
    assert cov["SPY"]["2025"]["bars"] > 0 and cov["SPY"]["2025"]["first"].startswith("2025-12-22")


def test_one_minute_bars_go_to_their_own_folder_and_leave_5_minute_files_alone(tmp_path):
    files = LocalFileStore(tmp_path)
    broker = _Broker(synthetic.generate(["SPY"], date(2025, 12, 22), 10, seed=1))
    H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10))
    five = files.read(H.path("SPY", 2025))
    n = len(broker.calls)
    out = H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10), tf="1min")
    assert sorted(out["stored"]) == ["SPY/2025", "SPY/2026"]
    assert all(c[3] == "1Min" and c[4] == "all" for c in broker.calls[n:])
    assert files.read(H.path("SPY", 2025, "1min")) and files.read(H.path("SPY", 2025)) == five
    assert files.read(H.refreshed_path("1min")) and H.load(files, ["SPY"], 2025, 2026, tf="1min")
    again = H.backfill(broker, files, ["SPY"], 2025, 2026, today=date(2026, 1, 10), tf="1min")
    assert len(again["skipped"]) == 2

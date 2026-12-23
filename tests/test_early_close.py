"""Early-close days (e.g. 1:00 PM ET on Christmas Eve): no new entries in the last 30 minutes and every position flat
5 minutes before the exchange's close, using the close time Alpaca's clock gives. Ordinary days are unchanged."""

from datetime import datetime, time, timezone

from test_order_handling import _setup

from trading_agent.guardrails import FLATTEN_BY_ET
from trading_agent.live import runner
from trading_agent.live.broker import Clock
from trading_agent.models import Bar, ExitAction

XMAS_EVE_NOW = datetime(2026, 12, 24, 15, 0, tzinfo=timezone.utc)          # 10:00 AM ET
XMAS_EVE_CLOSE = datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc)        # 1:00 PM ET
ORDINARY_CLOSE = datetime(2026, 12, 23, 21, 0, tzinfo=timezone.utc)        # 4:00 PM ET


def test_the_early_close_is_read_from_the_clock():
    assert runner.early_close_hhmm(Clock(True, XMAS_EVE_NOW, XMAS_EVE_NOW, XMAS_EVE_CLOSE), XMAS_EVE_NOW) == "13:00"
    ordinary_now = datetime(2026, 12, 23, 15, 0, tzinfo=timezone.utc)
    assert runner.early_close_hhmm(Clock(True, ordinary_now, ordinary_now, ORDINARY_CLOSE), ordinary_now) is None
    # a clock whose close is not later today (tests' fake brokers, or a stale clock) is never an early close
    assert runner.early_close_hhmm(Clock(True, XMAS_EVE_NOW, XMAS_EVE_NOW, XMAS_EVE_NOW), XMAS_EVE_NOW) is None
    assert runner.early_close_hhmm(Clock(True, XMAS_EVE_NOW, XMAS_EVE_NOW, None), XMAS_EVE_NOW) is None


def test_early_close_moves_the_flat_time_and_the_entry_cutoff_earlier_only():
    engine, *_ = _setup()
    normal_cutoff = engine.no_entries_after
    assert engine.flat_time() == FLATTEN_BY_ET
    engine.set_early_close("13:00")
    assert engine.flat_time() == time(12, 55)
    assert engine.no_entries_after == min(normal_cutoff, time(12, 30))
    engine.start_day("2026-12-28", 100_000.0)   # the next session is an ordinary day again
    assert engine.flat_time() == FLATTEN_BY_ET and engine.no_entries_after == normal_cutoff


def _bar(sym, hh, mm, px):
    ts = datetime(2026, 12, 14, hh + 5, mm, tzinfo=timezone.utc)   # ET + 5 h in December
    return Bar(ts, sym, px, px + 0.05, px - 0.05, px, 1000)


def test_an_open_trade_is_closed_at_12_55_on_an_early_close_day():
    engine, *_ = _setup()
    engine.set_early_close("13:00")
    acts = engine.on_bar(_bar("GLD", 12, 50, 337.0), 100_000.0)   # bar ends 12:55
    assert any(isinstance(a, ExitAction) and a.reason == "flat before the early close" for a in acts)


def test_an_ordinary_day_keeps_the_trade_at_12_55():
    engine, *_ = _setup()
    acts = engine.on_bar(_bar("GLD", 12, 50, 337.0), 100_000.0)
    assert not any(isinstance(a, ExitAction) and "close" in a.reason for a in acts)


def test_flatten_on_the_clock_after_the_flat_time():
    """The runner closes everything on the clock at 12:55 ET, even if no bar arrives."""
    engine, *_ = _setup()
    close = datetime(2026, 12, 14, 18, 0, tzinfo=timezone.utc)
    at_1240 = datetime(2026, 12, 14, 17, 40, tzinfo=timezone.utc)
    at_1256 = datetime(2026, 12, 14, 17, 56, tzinfo=timezone.utc)
    assert runner.close_out_actions(engine, Clock(True, at_1240, at_1240, close), at_1240) == []
    acts = runner.close_out_actions(engine, Clock(True, at_1256, at_1256, close), at_1256)
    assert [a.symbol for a in acts] == ["GLD"] and "early close" in acts[0].reason
    # an ordinary day doesn't close at 12:56, but does at 15:55 on the clock
    normal = datetime(2026, 12, 14, 21, 0, tzinfo=timezone.utc)
    engine2, *_ = _setup()
    assert runner.close_out_actions(engine2, Clock(True, at_1256, at_1256, normal), at_1256) == []
    at_1555 = datetime(2026, 12, 14, 20, 55, tzinfo=timezone.utc)
    acts = runner.close_out_actions(engine2, Clock(True, at_1555, at_1555, normal), at_1555)
    assert [a.symbol for a in acts] == ["GLD"] and acts[0].reason == "flat by the close"


def test_a_whole_early_close_session_ends_flat_before_1_pm(tmp_path):
    """Drive the live runner through a 9:30-13:00 session with Alpaca's clock saying the close is 1:00 PM."""
    import json
    from datetime import date, timedelta

    from test_review_and_runner import FakeBroker

    from trading_agent import params, signing
    from trading_agent.backtest.synthetic import generate
    from trading_agent.live.runner import end_of_day, tick
    from trading_agent.live.state import LocalStateStore
    from trading_agent.storage import LocalFileStore
    from trading_agent.universe import UNIVERSE

    open_utc = datetime(2026, 6, 4, 13, 30, tzinfo=timezone.utc)    # 09:30 ET in June
    close_utc = datetime(2026, 6, 4, 17, 0, tzinfo=timezone.utc)    # an early 13:00 ET close

    class EarlyCloseBroker(FakeBroker):
        def clock(self):
            return Clock(self.now < close_utc, self.now, self.now, close_utc)

    files = LocalFileStore(tmp_path)
    signing.write_signed(files, params.default_params(), "test", "defaults")
    broker = EarlyCloseBroker(generate(UNIVERSE, date(2026, 6, 1), 4, bar_minutes=1, seed=11), open_utc)
    store = LocalStateStore(tmp_path / ".state/runner.pkl")
    for m in range(1, 211):
        broker.now = open_utc + timedelta(minutes=m)
        tick(broker, store, files)
    assert not broker.positions(), "everything must be flat before the 1 PM close"
    res = end_of_day(broker, store, files)
    assert res["status"] == "finalized"
    trades = json.loads(files.read("data/trades/2026-06-04.json"))
    assert all(t["exit_ts"] < close_utc.isoformat() for t in trades)
    assert all(t["entry_ts"] <= datetime(2026, 6, 4, 16, 30, tzinfo=timezone.utc).isoformat() for t in trades)
    journal = files.read("knowledge-base/journal/2026-06-04.md")
    assert "Replay check" not in journal or "mismatch" not in journal.lower()

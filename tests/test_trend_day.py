"""Trend-day pullback rule (strategies/trend_day.py): fires on a clean trend day, not on a flat one."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.clock import ET
from trading_agent.lab import lab_params
from trading_agent.models import Bar
from trading_agent.strategies.trend_day import daily_atr

ROOT = Path(__file__).resolve().parents[1]


def _day(d: date, path: list[float], sym: str = "SPY") -> list[Bar]:
    out = []
    for k, (o, c) in enumerate(zip(path, path[1:])):
        ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * k)).astimezone(timezone.utc)
        out.append(Bar(ts, sym, round(o, 2), round(max(o, c) + 0.03, 2), round(min(o, c) - 0.03, 2), round(c, 2), 100_000))
    return out


def _flat(d, base=500.0):
    # zig-zag around base, about $1.5 range
    return _day(d, [base + (0.6 if k % 2 else -0.6) * ((k % 7) / 6) for k in range(79)])


def _trend(d, base=500.0):
    path, p = [base], base
    for k in range(78):
        p += -0.05 if k % 4 == 3 else 0.12   # up three bars, one small pullback bar
        path.append(p)
    return _day(d, path)


def _days(n):
    d, out = date(2019, 3, 1), []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _params():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", "trend_day_pullback")
    # Written against the $50,000 per-trade cap of settings v5-v7; Nil's v12 (Dec 24) raised it to $100,000, which
    # sizes these synthetic trades past the cost check. Pin the cap the test was written with.
    p["account"] = {**p["account"], "max_notional_per_trade": 50_000}
    return p


def test_daily_atr_needs_15_sessions():
    rows = [{"high": 101, "low": 99, "close": 100}] * 14
    assert daily_atr(rows) is None
    assert daily_atr(rows + [{"high": 102, "low": 99, "close": 101}]) == (2 * 13 + 3) / 14


def test_long_on_a_trend_day_with_stop_below_the_pullback():
    days = _days(18)
    bars = [b for d in days[:-1] for b in _flat(d)] + _trend(days[-1])
    res = run_backtest(bars, _params(), symbols=["SPY"])
    trades = [t for t in res.trades if t.strategy == "trend_day_pullback"]
    assert trades, res.rejections[-5:]
    assert all(t.side == "long" for t in trades)
    assert all(t.entry_ts.startswith(days[-1].isoformat()) for t in trades)
    assert trades[0].entry_ts >= days[-1].isoformat() + "T14:05"   # signal bar ends 10:05 ET at the earliest
    assert len(trades) <= 3


def test_no_trade_on_flat_days():
    days = _days(25)
    bars = [b for d in days for b in _flat(d)]
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "trend_day_pullback"]


def test_trend_repeat_is_registered_and_sized_in_percent():
    import trading_agent.strategies  # noqa: F401  (registers every strategy)
    from trading_agent.strategies.registry import exists
    from trading_agent.research import trend_test as tt
    assert exists("trend_repeat") and exists("trend_repeat_tight")
    assert tt._acct(100_000)["risk_per_trade_usd"] == 50.0
    small = tt._acct(10_000)
    assert small["risk_per_trade_usd"] == 5.0 and small["max_notional_per_trade"] == 10_000
    assert all(spec[1]["target_r"] == 2.0 for spec in tt.REPEAT.values())


def test_index_bet_limit_off_is_temporary():
    from trading_agent.engine import Engine
    from trading_agent.research import trend_test as tt
    orig = Engine._cluster_block
    with tt.index_bet_limit_off():
        assert Engine._cluster_block(None, "SPY", None) is None
    assert Engine._cluster_block is orig
    assert set(tt.REPEAT_FREE) == {"free", "free_tight"}


def test_index_bet_limit_on_is_temporary():
    from trading_agent import engine as E
    from trading_agent.research import trend_test as tt
    assert E.INDEX_CLUSTER == ()
    with tt.index_bet_limit_on():
        assert E.INDEX_CLUSTER == ("SPY", "QQQ", "IWM")
    assert E.INDEX_CLUSTER == ()


def test_trend_repeat_half_versions_match_preregistration():
    from trading_agent.research import trend_test as tt
    assert list(tt.REPEAT_HALF) == ["half", "half_one", "full_one"]
    assert tt.REPEAT_HALF["half"][1]["target_r"] == 1.0
    assert tt.REPEAT_HALF["full_one"][1]["target_r"] == 2.0
    assert tt.REPEAT_HALF["half"][3]["max_trades_per_day"] == 30
    assert tt.REPEAT_HALF["half_one"][3]["max_trades_per_day"] == 1
    assert tt.REPEAT_HALF["full_one"][3]["max_trades_per_day"] == 1
    assert all(v[3]["risk_per_trade_usd"] == 50.0 for v in tt.REPEAT_HALF.values())
    assert {k: tt.TARGET_PCT[k] for k in ("half", "half_one", "full_one")} == {"half": 0.0005, "half_one": 0.0005, "full_one": 0.001}


def test_trend_repeat_halfstop_matches_preregistration():
    from trading_agent.research import trend_test as tt
    from trading_agent.strategies.registry import exists
    from trading_agent.strategies.trend_repeat import TrendRepeatHalfStop
    assert exists("trend_repeat_halfstop") and TrendRepeatHalfStop.stop_scale == 0.5
    assert list(tt.REPEAT_HALFSTOP) == ["tight_many", "tight_one"]
    for v in tt.REPEAT_HALFSTOP.values():
        assert v[0] == "trend_repeat_halfstop" and v[1]["target_r"] == 2.0
        assert v[3]["risk_per_trade_usd"] == 25.0 and v[3]["min_stop_atr"] == 0.25
    assert tt.REPEAT_HALFSTOP["tight_many"][3]["max_trades_per_day"] == 30
    assert tt.REPEAT_HALFSTOP["tight_one"][3]["max_trades_per_day"] == 1

"""Noise-band breakout (strategies/noise_band.py): enters only at half-hour checks once price leaves the
time-of-day band, sits out quiet days, and the history test runs end to end."""

import json
from datetime import date, timedelta
from pathlib import Path

from test_early_extreme import _days, _flat, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]


def _trend(d, base=500.0, step=0.12):
    return _path(d, [base + step * k for k in range(79)])


def _params(strat="noise_band_breakout"):
    from trading_agent.research import early_extreme_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=et.EXITS)
    p["account"] = {**p["account"], **et.ACCOUNT}
    return p


def test_long_at_a_half_hour_check_on_a_trend_day():
    days = _days(17)
    bars = [b for d in days[:-1] for b in _flat(d)] + _trend(days[-1])
    for strat in ("noise_band_breakout", "noise_band_breakout_band"):
        res = run_backtest(bars, _params(strat), symbols=["SPY"])
        trades = [t for t in res.trades if t.strategy == strat]
        assert trades, (strat, res.rejections[-5:])
        assert all(t.side == "long" and t.entry_ts.startswith(days[-1].isoformat()) for t in trades)
        minute = int(trades[0].entry_ts[14:16])
        assert minute in (0, 30, 5, 35)   # the open after a half-hour check (engine fills at the next bar)


def test_no_trade_without_14_sessions_or_on_quiet_days():
    days = _days(10)
    res = run_backtest([b for d in days[:-1] for b in _flat(d)] + _trend(days[-1]), _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "noise_band_breakout"]
    days = _days(25)
    res = run_backtest([b for d in days for b in _flat(d)], _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "noise_band_breakout"]


def test_history_test_runs_end_to_end():
    from trading_agent.research import noise_band_test as nt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(18)
    spy = [b for d in days[:-1] for b in _flat(d)] + _trend(days[-1])
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in nt.SYMBOLS for b in spy]
    r = nt.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"band_vwap", "band"}
    assert "no_one_year" in r["verdict"]["band"]["checks"]
    assert "Noise-band breakout" in nt.report(r, "2026-12-18")
    assert nt.trial_lines(r, "x").count("\n") == 2

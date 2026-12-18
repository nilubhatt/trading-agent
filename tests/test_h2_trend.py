"""H2/L2 pullback with the daily trend (strategies/h2_trend.py): takes the second leg of a pullback to the
EMA in an up or down trend, skips it against the daily trend, and the history test runs end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # the last test day must not be a scheduled FOMC day (the rule skips those)


def _trend_day(d, base, sign):
    p = [base]
    for k in range(78):
        p.append(p[-1] + sign * (0.10 if k % 2 == 0 else -0.02))
    return _path(d, p)


def _h2_day(d, c0, sign):
    """Up 12 bars, a first leg down, H1, a second leg, a bull signal bar at the EMA, the trigger, then up."""
    rows, c = [], c0
    for _ in range(12):
        rows.append((c, c + 0.55, c - 0.25, c + 0.3))
        c += 0.3
    top = c
    rows += [(top, top + 0.08, top - 0.72, top - 0.62),
             (top - 0.62, top - 0.52, top - 1.32, top - 1.22),
             (top - 1.22, top - 0.42, top - 1.32, top - 0.62),      # H1
             (top - 0.62, top - 0.57, top - 1.52, top - 1.42),      # second leg
             (top - 1.42, top - 0.82, top - 1.67, top - 0.87),      # bull signal bar at the EMA
             (top - 0.87, top - 0.67, top - 0.92, top - 0.72)]      # trigger: closes above the signal bar
    c = top - 0.72
    while len(rows) < 78:
        rows.append((c, c + 0.35, c - 0.05, c + 0.3))
        c += 0.3
    if sign < 0:
        rows = [(2 * c0 - o, 2 * c0 - lo, 2 * c0 - h, 2 * c0 - cl) for o, h, lo, cl in rows]
    return _bars(d, rows)


def _series(sign, n=23):
    days = _days(n, START)
    bars, base = [], 480.0 if sign > 0 else 520.0
    for i, d in enumerate(days[:-1]):
        bars += _trend_day(d, base + sign * 1.5 * i, sign)
    return days, bars + _h2_day(days[-1], bars[-1].close, sign)


def _params(strat="h2_trend_pullback"):
    from trading_agent.research import h2_trend_test as ht
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=ht.EXITS)
    p["account"] = {**p["account"], **ht.ACCOUNT}
    return p


def test_second_leg_entry_both_ways():
    for sign, side in ((1, "long"), (-1, "short")):
        days, bars = _series(sign)
        for strat in ("h2_trend_pullback", "h2_trend_pullback_nodaily"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(days[-1].isoformat())]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            assert trades[0].side == side and trades[0].net_pnl > 0


def test_daily_version_skips_a_pullback_against_the_daily_trend():
    days = _days(23, START)
    bars = []
    for i, d in enumerate(days[:-1]):
        bars += _flat(d, 520.0 - 0.5 * i)                    # daily trend down, quiet days
    bars += _h2_day(days[-1], bars[-1].close, 1)              # intraday long setup
    last = days[-1].isoformat()
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.entry_ts.startswith(last)]
    res = run_backtest(bars, _params("h2_trend_pullback_nodaily"), symbols=["SPY"])
    assert [t.side for t in res.trades if t.entry_ts.startswith(last)] == ["long"]   # the control takes it


def test_history_test_runs_end_to_end():
    from trading_agent.research import h2_trend_test as ht
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(1, 24)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in ht.SYMBOLS for b in spy]
    r = ht.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"daily", "nodaily"}
    assert r["verdict"]["nodaily"]["passed"] is False
    assert "beats_control" in r["verdict"]["daily"]["checks"]
    assert "H2/L2" in ht.report(r, "2026-12-18")
    assert ht.trial_lines(r, "x").count("\n") == 2

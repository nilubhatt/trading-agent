"""Late-day range breakout (strategies/late_range.py): trades a late break of the 13:00-14:30 range
either way, only in bars 61-66, holds to the close, and the history test runs end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _days, _flat, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # the last test day must not be a scheduled FOMC day (the rule skips those)


def _late_break(d, sign=1, at=60, base=500.0):
    p = [base + (0.5 if k % 2 else -0.5) for k in range(at + 1)]
    p.append(base + sign * 2.0)
    while len(p) < 79:
        p.append(p[-1] + sign * 0.3)
    return _path(d, p)


def _params(strat="late_range_breakout"):
    from trading_agent.research import late_range_test as lt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=lt.EXITS)
    p["account"] = {**p["account"], **lt.ACCOUNT}
    return p


def test_late_break_either_way_held_to_the_close():
    days = _days(23, START)
    for sign, side in ((1, "long"), (-1, "short")):
        bars = [b for d in days[:-1] for b in _flat(d)] + _late_break(days[-1], sign)
        for strat in ("late_range_breakout", "late_range_breakout_direct"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.entry_ts.startswith(days[-1].isoformat())
            assert t.entry_ts[11:16] >= "14:35" and t.net_pnl > 0
            assert "stop" not in str(t.exit_reason).lower()


def test_no_trade_when_the_break_comes_too_late_or_too_early_in_history():
    days = _days(23, START)
    late = [b for d in days[:-1] for b in _flat(d)] + _late_break(days[-1], 1, at=67)
    res = run_backtest(late, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "late_range_breakout"]
    days = _days(10, START)
    short_history = [b for d in days[:-1] for b in _flat(d)] + _late_break(days[-1], 1)
    res = run_backtest(short_history, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "late_range_breakout"]


def test_history_test_runs_end_to_end():
    from trading_agent.research import late_range_test as lt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(24, START)
    spy = [b for d in days[:-1] for b in _flat(d)] + _late_break(days[-1], 1)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in lt.SYMBOLS for b in spy]
    r = lt.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"confirm", "direct"}
    assert "Late-day breakout" in lt.report(r, "2026-12-18")
    assert lt.trial_lines(r, "x").count("\n") == 2

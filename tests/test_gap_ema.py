"""Gap-day EMA continuation (strategies/gap_ema.py): after a gap, trades with the gap once the first
counter-move stalls at the 20-bar EMA; no trade on non-gap days; the history test runs end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # the last test day must not be a scheduled FOMC day (the rule skips those)


def _gap_day(d, sign=-1, base=500.0):
    """Gap 2 away from the prior close, a counter-move back to the EMA, a stall, then on with the gap."""
    def m(x):                       # mirror around base for a gap up
        return base + sign * -(x - base) if sign > 0 else x
    raw = [(498.0, 498.1, 495.6, 495.8),      # bar 1: gap down and on down
           (495.8, 496.9, 495.7, 496.8),      # bars 2-3: counter-move up
           (496.8, 498.0, 496.7, 497.9),
           (497.9, 498.75, 497.75, 497.9),     # bar 4: bear signal bar with its high at the EMA
           (497.9, 497.95, 497.2, 497.3)]      # bar 5: closes below the signal bar's low
    p = 497.3
    while len(raw) < 78:
        raw.append((p, p + 0.1, p - 0.3, p - 0.2))
        p -= 0.2
    raw[3] = (498.6, 498.75, 497.75, 497.85)
    out = []
    for o, h, l, c in raw:
        o, h, l, c = m(o), m(h), m(l), m(c)
        out.append((o, max(o, h, l, c), min(o, h, l, c), c))
    return _bars(d, out)


def _params(strat="gap_ema_continuation"):
    from trading_agent.research import gap_ema_test as gt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=gt.EXITS)
    p["account"] = {**p["account"], **gt.ACCOUNT}
    return p


def test_trades_with_the_gap_after_the_stall_at_the_ema():
    days = _days(23, START)
    for sign, side in ((-1, "short"), (1, "long")):
        bars = [b for d in days[:-1] for b in _flat(d)] + _gap_day(days[-1], sign)
        for strat in ("gap_ema_continuation", "gap_ema_continuation_close"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.entry_ts.startswith(days[-1].isoformat()) and t.net_pnl > 0


def test_no_trade_without_a_gap_or_history():
    days = _days(23, START)
    res = run_backtest([b for d in days for b in _flat(d)], _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "gap_ema_continuation"]
    days = _days(10, START)
    res = run_backtest([b for d in days[:-1] for b in _flat(d)] + _gap_day(days[-1]), _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "gap_ema_continuation"]


def test_history_test_runs_end_to_end():
    from trading_agent.research import gap_ema_test as gt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(24, START)
    spy = [b for d in days[:-1] for b in _flat(d)] + _gap_day(days[-1])
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in gt.SYMBOLS for b in spy]
    r = gt.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"target", "close"}
    assert "min_trades" in r["verdict"]["close"]["checks"]
    assert "Gap day" in gt.report(r, "2026-12-18")
    assert gt.trial_lines(r, "x").count("\n") == 2

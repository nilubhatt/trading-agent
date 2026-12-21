"""Opening reversal at the 60-minute EMA, second entry (strategies/ema60_double.py): sells a double top
after an opening rally into the 60-minute EMA (and buys the mirror), does not trade when the opening move
runs through the EMA, and the history test runs end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 business days end on 2019-10-31 (2019-10-30 is a scheduled FOMC day)
MID = 499.5                 # flat days close every hour block at 499.5, so the 60-minute EMA sits there


def _double_top_day(d, lift=0.0):
    """Opens 2.5 below the 60-minute EMA, rallies into it (H1), pulls back, makes a second high (H2) with a
    bear signal bar, the next bar breaks it, then falls. ``lift`` raises everything from bar 3 on."""
    rows = [(497.0, 497.9, 496.8, 497.8),        # bar 1: opens far below the EMA
            (497.8, 498.7, 497.6, 498.6)]
    rest = [(498.6, 499.5, 498.4, 499.3),
            (499.3, 499.9, 499.1, 499.4),        # bar 4: H1 inside the EMA band
            (499.4, 499.5, 498.9, 499.0),        # bar 5: pullback of 0.5 x R20 or more confirms H1
            (499.0, 499.2, 498.6, 498.8),
            (498.8, 499.6, 498.7, 499.5),        # bar 7: back near H1
            (499.6, 499.85, 498.9, 499.0),       # bar 8: H2 and a good bear signal bar
            (499.0, 499.05, 498.5, 498.6)]       # bar 9: closes below the signal bar's low (trigger)
    c = 498.6
    while len(rows) + len(rest) < 78:
        rest.append((c, c + 0.1, c - 0.35, c - 0.3))
        c -= 0.3
    rows += [(o + lift, h + lift, lo + lift, cl + lift) for o, h, lo, cl in rest]
    return _bars(d, rows)


def _mirror(bars):
    return [Bar(b.ts, b.symbol, round(2 * MID - b.open, 2), round(2 * MID - b.low, 2), round(2 * MID - b.high, 2),
                round(2 * MID - b.close, 2), b.volume) for b in bars]


def _series(n=23, lift=0.0):
    days = _days(n, START)
    return days, [b for d in days[:-1] for b in _flat(d)] + _double_top_day(days[-1], lift)


def _params(strat="ema60_double"):
    from trading_agent.research import ema60_double_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=et.EXITS)
    p["account"] = {**p["account"], **et.ACCOUNT}
    return p


def test_double_top_and_double_bottom_at_the_60_minute_ema():
    days, bars = _series()
    last = days[-1].isoformat()
    for series, side in ((bars, "short"), (_mirror(bars), "long")):
        for strat in ("ema60_double", "ema60_double_close"):
            res = run_backtest(series, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(last)]
            assert len(trades) == 1, (strat, side, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.net_pnl > 0
            assert 0 < t.initial_risk_usd <= 60          # 0.05% of $100,000, whole shares
        # the rule version leaves at the 2R target; the control holds to the close
        res = run_backtest(series, _params(), symbols=["SPY"])
        t = [t for t in res.trades if t.strategy == "ema60_double" and t.entry_ts.startswith(last)][0]
        assert t.exit_ts[11:16] < "19:00"                # well before 15:55 ET (UTC in late October)


def test_no_trade_when_the_opening_move_runs_through_the_ema():
    days, bars = _series(lift=1.2)                       # H1 at 501.1: more than 0.5 x R20 above the EMA
    last = days[-1].isoformat()
    for series in (bars, _mirror(bars)):
        res = run_backtest(series, _params(), symbols=["SPY"])
        assert not [t for t in res.trades if t.strategy == "ema60_double" and t.entry_ts.startswith(last)]
    days, bars = _series(n=10)                           # too little history: no trade either
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "ema60_double"]


def test_history_test_runs_end_to_end():
    from trading_agent.research import ema60_double_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(24)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in et.SYMBOLS for b in spy]
    r = et.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    for c in ("min_trades", "stops_below_random_walk", "random_walk_gate"):
        assert c in r["verdict"]["rule"]["checks"]
    assert "desk_bar" in r["verdict"]["rule"]
    text = et.report(r, "2026-12-21")
    assert et.TITLE in text and "desk_bar" in text
    assert et.trial_lines(r, "x").count("\n") == 2
    assert et.FILE_PREFIX == "ema60-double"

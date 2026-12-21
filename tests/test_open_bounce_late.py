"""Late sell-vacuum test of the open (strategies/open_bounce_late.py): buys the bounce off the open after a
fast late sell-off on a range day (and sells the mirror), skips a slow drift back to the open, and the
history test runs end to end on synthetic bars."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 weekdays -> the last day is 2019-10-31 (2019-10-30 is FOMC)
X = 3.0                     # price scale of the test day: big enough that costs stay under 10% of the risk
AMP = 3.2                   # quiet days: range 2 x 3.2 + wicks = 6.9 = ATR; the test day's 14:00 range is 6.6


def _quiet(d, base, amp=AMP):
    """A range day: alternates base -/+ amp (range 2 x amp + wicks); closes at base - amp."""
    return _path(d, [base + (amp if k % 2 else -amp) for k in range(79)])


def _rows_to_bars(d, o0, rows, sign):
    """rows are (open, high, low, close) offsets from today's open; sign -1 mirrors them below the open."""
    if sign < 0:
        rows = [(-o, -lo, -h, -c) for o, h, lo, c in rows]
    return _bars(d, [(o0 + X * o, o0 + X * h, o0 + X * lo, o0 + X * c) for o, h, lo, c in rows])


def _morning():
    """Bars 1-54: up 2.0 by bar 20, then a tight hover; range by 14:00 2.2 (x X = 6.6, ATR 6.9)."""
    rows, c = [], 0.0
    for _ in range(20):
        rows.append((c, c + 0.2, c - 0.1, c + 0.1))
        c += 0.1
    for k in range(34):
        o, cl = (1.95, 2.05) if k % 2 == 0 else (2.05, 1.95)
        rows.append((o, 2.1, 1.9, cl))
    return rows


def _afternoon(rows):
    """Bars after the trigger: up 0.1 a bar until 15:55 (through the 2R target)."""
    c = rows[-1][3]
    while len(rows) < 78:
        rows.append((c, c + 0.15, c - 0.05, c + 0.1))
        c += 0.1
    return rows


def _vacuum_day(d, o0, sign=1):
    rows = _morning()
    rows += [(2.0, 2.05, 1.45, 1.5),       # 55-58: big bear trend bars into the open (sell vacuum)
             (1.5, 1.55, 0.95, 1.0),
             (1.0, 1.05, 0.45, 0.5),
             (0.5, 0.55, 0.05, 0.1),       # 58: test bar, low within 0.25 x R20 of the open
             (0.1, 0.15, -0.02, 0.0),      # 59
             (0.0, 0.28, -0.05, 0.25),     # 60: good bull signal bar at the open
             (0.25, 0.33, 0.22, 0.30)]     # 61: closes above the signal bar -> buy at 62's open
    return _rows_to_bars(d, o0, _afternoon(rows), sign)


def _drift_day(d, o0, sign=1):
    """Same end, but the fall to the open has no bear trend bar (every close is mid-bar): no sell vacuum."""
    rows = _morning()
    c = 2.0
    for _ in range(7):                     # 55-61: lows 1.5 ... 0.0, closes in the middle of each bar
        rows.append((c, c + 0.1, c - 0.5, c - 0.25))
        c -= 0.25
    rows += [(0.0, 0.28, -0.05, 0.25),     # the same bull signal bar at the open and the same trigger
             (0.25, 0.33, 0.22, 0.30)]
    return _rows_to_bars(d, o0, _afternoon(rows), sign)


def _series(day_fn, sign=1, n=23, sym="SPY"):
    days = _days(n, START)
    bars = [b for d in days[:-1] for b in _quiet(d, 500.0)]
    bars += day_fn(days[-1], bars[-1].close, sign)
    return days, [Bar(b.ts, sym, b.open, b.high, b.low, b.close, b.volume) for b in bars]


def _params(strat="open_bounce_late"):
    from trading_agent.research import open_bounce_late_test as ot
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=ot.EXITS)
    p["account"] = {**p["account"], **ot.ACCOUNT}
    return p


def test_versions_registered():
    from trading_agent.research import open_bounce_late_test  # noqa: F401
    from trading_agent.strategies.registry import exists
    assert exists("open_bounce_late") and exists("open_bounce_late_close")


def test_buys_the_bounce_off_the_open_and_sells_the_mirror():
    for sign, side in ((1, "long"), (-1, "short")):
        days, bars = _series(_vacuum_day, sign)
        last = days[-1].isoformat()
        for strat in ("open_bounce_late", "open_bounce_late_close"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(last)]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.net_pnl > 0, (strat, sign, t.exit_reason)
            assert 0 < t.initial_risk_usd <= 60          # 0.05% of $100,000, whole shares
        res = run_backtest(bars, _params(), symbols=["SPY"])
        t = [t for t in res.trades if t.entry_ts.startswith(last)][0]
        assert "setup" in t.exit_reason.lower() or "target" in t.exit_reason.lower(), t.exit_reason


def test_no_trade_when_price_drifts_back_to_the_open_without_a_sell_vacuum():
    for sign in (1, -1):
        days, bars = _series(_drift_day, sign)
        for strat in ("open_bounce_late", "open_bounce_late_close"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            assert not [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(days[-1].isoformat())]


def test_no_trade_on_a_wide_day():
    """The same sell vacuum on a day whose range by 14:00 is bigger than the daily ATR is not a range day."""
    days = _days(23, START)
    bars = [b for d in days[:-1] for b in _quiet(d, 500.0, amp=1.8)]   # ATR about 4.1, below 14:00's 6.6
    o0 = bars[-1].close
    bars += [Bar(b.ts, "SPY", b.open, b.high, b.low, b.close, b.volume) for b in _vacuum_day(days[-1], o0)]
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.entry_ts.startswith(days[-1].isoformat())]


def test_history_test_runs_end_to_end():
    from trading_agent.research import open_bounce_late_test as ot
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(_vacuum_day, 1)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in ot.SYMBOLS for b in spy]
    r = ot.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == set(ot.VERSIONS) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    checks = r["verdict"]["rule"]["checks"]
    assert {"random_walk_gate", "min_trades", "stop_share_below_random_walk"} <= set(checks)
    assert r["verdict"]["rule"]["trades"] >= 1
    text = ot.report(r, "2026-12-21")
    assert ot.TITLE in text and "desk_bar" in text
    assert ot.trial_lines(r, "x").count("\n") == len(ot.VERSIONS)
    assert ot.FILE_PREFIX == "open-bounce-late" and ot.tt.FIXED == ot.EXITS

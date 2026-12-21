"""Late open fade on trading-range days (strategies/open_fade_late.py): takes the second entry from the day's
high (and, mirrored, low) after 14:00 when the open sits in the middle third, skips a one-sided morning and a
first entry with no second one, and the history test runs end to end on synthetic bars."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 days -> the last test day is 2019-10-31 (2019-10-30 is a scheduled FOMC day)
W = 0.25
NAMES = ("open_fade_late", "open_fade_late_close")


def _leg(rows, c, n, step):
    for _ in range(n):
        o, c = c, c + step
        rows.append((o, max(o, c) + W, min(o, c) - W, c))
    return c


def _day(d, morning="range", second=True, sign=-1, c0=500.0):
    """Bars 1-54: a two-sided morning (open ends in the middle third) or a one-sided one (open near the low).
    Bars 55-62 rally to a new high, bar 63 is S1 (good bear bar near the high, well above the open), then two
    bull bars, bar 66 is S2 near the high, bar 67 closes below S2's low (trigger), then a fall through the open.
    With second=False the bar after S1 already breaks down and no second entry forms. sign=+1 mirrors it."""
    rows, c = [], c0
    if morning == "range":
        c = _leg(rows, c, 18, 2.0 / 18)
        c = _leg(rows, c, 22, -5.0 / 22)
        c = _leg(rows, c, 14, 3.0 / 14)
    else:
        c = _leg(rows, c, 54, 1.5 / 54)
    a = round(c, 2)
    for _ in range(8):
        rows.append((a, a + 0.3 + W, a - W, a + 0.3))
        a += 0.3
    a = round(a - 2.4, 2)                                     # back to the bar-54 close as the anchor
    rows.append((a + 2.4, a + 2.75, a + 1.85, a + 1.95))      # 63: S1
    if second:
        rows += [(a + 1.95, a + 2.3, a + 1.85, a + 2.2),      # 64: bull
                 (a + 2.2, a + 2.6, a + 2.1, a + 2.5),        # 65: bull
                 (a + 2.5, a + 2.75, a + 1.95, a + 2.05),     # 66: S2
                 (a + 2.05, a + 2.1, a + 1.8, a + 1.85)]      # 67: trigger
        c = a + 1.85
    else:
        c = a + 1.95
    while len(rows) < 78:
        o, c = c, c - 0.3
        rows.append((o, o + 0.1, c - 0.1, c))
    if sign > 0:
        rows = [(2 * c0 - o, 2 * c0 - lo, 2 * c0 - h, 2 * c0 - cl) for o, h, lo, cl in rows]
    return _bars(d, rows)


def _series(n=23, **kw):
    days = _days(n, START)
    return days, [b for d in days[:-1] for b in _flat(d)] + _day(days[-1], **kw)


def _params(strat="open_fade_late"):
    from trading_agent.research import open_fade_late_test as ot
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=ot.EXITS)
    p["account"] = {**p["account"], **ot.ACCOUNT}
    return p


def test_second_entry_fade_toward_the_open_both_ways():
    import trading_agent.strategies.open_fade_late  # noqa: F401
    for sign, side in ((-1, "short"), (1, "long")):
        days, bars = _series(sign=sign)
        last = days[-1].isoformat()
        for strat in NAMES:
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(last)]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.net_pnl > 0, (strat, t)
            assert 0 < t.initial_risk_usd <= 60          # 0.05% of $100,000, whole shares
        rule = [t for t in run_backtest(bars, _params(), symbols=["SPY"]).trades if t.entry_ts.startswith(last)][0]
        assert "setup" in rule.exit_reason.lower() or "target" in rule.exit_reason.lower(), rule.exit_reason


def test_no_trade_on_a_one_sided_morning_or_without_a_second_entry():
    import trading_agent.strategies.open_fade_late  # noqa: F401
    for kw in ({"morning": "trend"}, {"second": False}, {"morning": "trend", "sign": 1}, {"second": False, "sign": 1}):
        days, bars = _series(**kw)
        last = days[-1].isoformat()
        for strat in NAMES:
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            assert not [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(last)], (kw, strat)


def test_trading_range_daily_context():
    from trading_agent.strategies.open_fade_late import trading_range_daily
    flat = [{"open": 100, "high": 101, "low": 99, "close": 100} for _ in range(11)]
    assert trading_range_daily(flat)                                   # small bodies
    trend = [{"open": 100 + i, "high": 101.1 + i, "low": 99.9 + i, "close": 101 + i} for i in range(11)]
    assert not trading_range_daily(trend)                              # big bodies, no direction changes
    zig = [{"open": 100 + (i % 2) * 2, "high": 102.1, "low": 99.9, "close": 102 - (i % 2) * 2} for i in range(11)]
    assert trading_range_daily(zig)                                    # big bodies but alternating closes
    assert not trading_range_daily(flat[:10])                          # not enough history


def test_history_test_runs_end_to_end():
    from trading_agent.research import open_fade_late_test as ot
    from trading_agent.strategies.registry import exists
    assert exists("open_fade_late") and exists("open_fade_late_close")
    assert ot.VERSIONS == {"rule": "open_fade_late", "close": "open_fade_late_close"} and ot.FILE_PREFIX == "open-fade-late"
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(26)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in ot.SYMBOLS for b in spy]
    r = ot.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    for k in ("random_walk_gate", "beat_random_way_same_bars", "min_trades", "net_bps"):
        assert k in r["verdict"]["rule"]["checks"]
    assert r["verdict"]["rule"]["trades"] >= 1 and "desk_bar" in r["verdict"]["rule"]
    text = ot.report(r, "2026-12-21")
    assert "Late test of the open on trading-range days" in text and "desk_bar" in text
    lines = ot.trial_lines(r, "x")
    assert lines.count("\n") == 2 and "OFL_rule|SPY+QQQ+IWM" in lines

"""Late-trend final flag (strategies/final_flag_fail.py): fades a with-trend breakout of a small ii pause at
the day's extreme that fails within 4 bars (both ways), does not trade when the breakout keeps going or the
leg is too young, and the history test runs end to end on synthetic bars."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 weekdays -> last day 2019-10-31 (2019-10-30 is a scheduled FOMC day)
STRATS = ("final_flag_fail", "final_flag_fail_close")


def _up(c):
    return (c, c + 0.35, c - 0.15, c + 0.25)


def _final_flag_day(d, c0, sign=1, fail=True, dip=3, drift=False):
    """Dip for ``dip`` bars (the leg start is the last of them), rise 0.25 a bar to bar 33, an ii at the
    day's high (big mother bar), a breakout 1 cent+ above it, then either a bear signal bar and a trigger
    bar (fail=True) or a run higher. dip=18 leaves only 15 bars between the leg start and the pattern."""
    rows, c = [], c0
    for _ in range(dip):
        rows.append((c, c + 0.1, c - 0.2, c - 0.1))
        c -= 0.1
    while len(rows) < 33:
        rows.append(_up(c))
        c += 0.25
    t = c
    rows += [(t, t + 0.3, t - 0.9, t - 0.5),                # bar 34: mother bar, the day's high
             (t - 0.5, t - 0.1, t - 0.6, t - 0.2),          # bar 35: inside
             (t - 0.2, t - 0.15, t - 0.45, t - 0.25),       # bar 36: inside (ii complete)
             (t - 0.25, t + 0.1, t - 0.3, t + 0.05),
             (t + 0.05, t + 0.35, t, t + 0.3)]              # bar 38: breakout above the mother's high
    if fail:
        rows += [(t + 0.3, t + 0.33, t - 0.08, t - 0.03),   # bar 39: good bear bar, closes back below
                 (t - 0.03, t, t - 0.2, t - 0.15)]          # bar 40: closes below its low -> entry at 41
        c = t - 0.15
        while len(rows) < 78:
            if drift:                                       # stalls above the pattern's low, below the stop
                rows.append((c, c + 0.15, c - 0.15, c))
            else:
                rows.append((c, c + 0.05, c - 0.25, c - 0.2))
                c -= 0.2
    else:
        c = t + 0.3
        while len(rows) < 78:
            rows.append(_up(c))
            c += 0.25
    if sign < 0:
        rows = [(2 * c0 - o, 2 * c0 - lo, 2 * c0 - h, 2 * c0 - cl) for o, h, lo, cl in rows]
    return _bars(d, rows)


def _series(sign=1, n=23, **kw):
    days = _days(n, START)
    bars = [b for d in days[:-1] for b in _flat(d, 500.0)]
    return days, bars + _final_flag_day(days[-1], bars[-1].close, sign, **kw)


def _params(strat="final_flag_fail"):
    from trading_agent.research import final_flag_fail_test as ft
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=ft.EXITS)
    p["account"] = {**p["account"], **ft.ACCOUNT}
    return p


def _last_day_trades(bars, days, strat):
    res = run_backtest(bars, _params(strat), symbols=["SPY"])
    return [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(days[-1].isoformat())], res


def test_failed_breakout_of_an_ii_at_the_day_extreme_both_ways():
    for sign, side in ((1, "short"), (-1, "long")):
        days, bars = _series(sign)
        for strat in STRATS:
            trades, res = _last_day_trades(bars, days, strat)
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.net_pnl > 0 and 0 < t.initial_risk_usd <= 60
            if strat == "final_flag_fail":
                assert "setup" in t.exit_reason.lower(), t.exit_reason        # traded through the pattern's low
            else:
                assert "setup" not in t.exit_reason.lower(), t.exit_reason    # the control holds to 15:55


def test_time_exit_after_12_bars_when_the_target_is_not_reached():
    from datetime import datetime
    days, bars = _series(1, drift=True)
    trades, res = _last_day_trades(bars, days, "final_flag_fail")
    assert len(trades) == 1, res.rejections[-5:]
    t = trades[0]
    held = (datetime.fromisoformat(t.exit_ts) - datetime.fromisoformat(t.entry_ts)).total_seconds() / 300
    assert "setup" in t.exit_reason.lower() and held == 12, (t.exit_reason, held)
    trades, _ = _last_day_trades(bars, days, "final_flag_fail_close")
    assert len(trades) == 1 and "setup" not in trades[0].exit_reason.lower()


def test_no_trade_when_the_breakout_keeps_going_or_the_leg_is_too_young():
    days, bars = _series(1, fail=False)
    for strat in STRATS:
        trades, res = _last_day_trades(bars, days, strat)
        assert not trades, [(t.side, t.entry_ts) for t in trades]
    days, bars = _series(1, dip=18)                # the leg starts at bar 18: only 15 bars before the pattern
    for strat in STRATS:
        trades, res = _last_day_trades(bars, days, strat)
        assert not trades, [(t.side, t.entry_ts) for t in trades]


def test_versions_registered_and_no_trade_on_flat_days():
    import trading_agent.strategies  # noqa: F401
    from trading_agent.research import final_flag_fail_test  # noqa: F401
    from trading_agent.strategies.registry import exists
    assert all(exists(s) for s in STRATS)
    days = _days(30, START)
    res = run_backtest([b for d in days for b in _flat(d)], _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy.startswith("final_flag")]


def test_history_test_runs_end_to_end():
    from trading_agent.research import final_flag_fail_test as ft
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(1, 23)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in ft.SYMBOLS for b in spy]
    r = ft.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    checks = r["verdict"]["rule"]["checks"]
    assert {"random_walk_gate", "stop_share_below_random_walk", "min_trades"} <= set(checks)
    assert checks["min_trades"] is False and r["verdict"]["rule"]["passed"] is False
    md = ft.report(r, "2026-12-21")
    assert ft.TITLE in md and "desk_bar" in md
    lines = ft.trial_lines(r, "x")
    assert lines.count("\n") == 2 and '"FFF_rule|SPY+QQQ+IWM"' in lines

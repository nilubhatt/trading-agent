"""Late trap on a trend day (strategies/late_trend_trap.py): buys the late, unusually deep pullback on a bull
trend day and sells the late rally on a bear one, skips a late pullback that is no deeper than the morning's,
skips a day that is not a trend day by 14:00, and the history test runs end to end on synthetic bars."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.backtest.simulator import run_backtest
from trading_agent.clock import ET
from trading_agent.lab import lab_params
from trading_agent.models import Bar
from trading_agent.strategies.base import BarContext
from trading_agent.strategies.late_trend_trap import LateTrendTrap

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 weekdays end on 2019-10-31 (2019-10-30 is a scheduled FOMC day)


def _trap_day(d, c0, sign, early_dip=False, flat_morning=False):
    """Bars 1-54 trend up (small pullbacks); bars 55-58 a late deep pullback holding the upper half;
    bar 59 a good bull signal bar; bar 60 closes above it; then up through the day's high.
    ``early_dip``: a 5-bar pullback in bars 20-24 deeper than the late one (Pmax too big).
    ``flat_morning``: bars 1-54 go sideways (not a trend day by 14:00)."""
    rows, c = [], c0
    for k in range(1, 55):
        if flat_morning:
            step = 0.3 if k % 2 else -0.3
            rows.append((c, max(c, c + step) + 0.15, min(c, c + step) - 0.15, c + step))
            c += step
        elif early_dip and 20 <= k <= 24:
            rows.append((c, c + 0.1, c - 0.5, c - 0.4))
            c -= 0.4
        else:
            rows.append((c, c + 0.45, c - 0.15, c + 0.3))
            c += 0.3
    for _ in range(4):                                               # bars 55-58: late pullback
        rows.append((c, c + 0.1, c - 0.5, c - 0.4))
        c -= 0.4
    rows.append((c, c + 0.6, c - 0.15, c + 0.55))                    # bar 59: good bull signal bar
    c += 0.55
    sig_hi = c + 0.05
    rows.append((c, sig_hi + 0.15, c - 0.05, sig_hi + 0.05))         # bar 60: closes above the signal bar
    c = sig_hi + 0.05
    while len(rows) < 78:
        rows.append((c, c + 0.4, c - 0.1, c + 0.3))
        c += 0.3
    if sign < 0:
        rows = [(2 * c0 - o, 2 * c0 - lo, 2 * c0 - h, 2 * c0 - cl) for o, h, lo, cl in rows]
    return _bars(d, rows)


def _series(sign, n=23, **kw):
    days = _days(n, START)
    bars = []
    for d in days[:-1]:
        bars += _flat(d, 500.0)
    return days, bars + _trap_day(days[-1], bars[-1].close, sign, **kw)


def _params(strat="late_trend_trap"):
    from trading_agent.research import late_trend_trap_test as lt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=lt.EXITS)
    p["account"] = {**p["account"], **lt.ACCOUNT}
    return p


def _feed(bars, days):
    """Drive the strategy directly (entries always allowed); return it and its signals on the last day."""
    st = LateTrendTrap({}, "SPY")
    sigs, day = [], None
    for b in bars:
        d = b.ts.astimezone(ET).date()
        if d != day:
            st.start_day()
            day, today = d, []
        today.append(b)
        g = st.on_bar(BarContext("SPY", b, today, 0.5, None, 0.0, True))
        if g is not None and d == days[-1]:
            sigs.append(g)
    return st, sigs


def test_late_trap_entry_both_ways():
    for sign, side in ((1, "long"), (-1, "short")):
        days, bars = _series(sign)
        for strat in ("late_trend_trap", "late_trend_trap_close"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(days[-1].isoformat())]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            assert trades[0].side == side and trades[0].net_pnl > 0
        st, sigs = _feed(bars, days)
        assert st.s == sign and len(sigs) == 1


def test_no_trade_when_the_late_pullback_is_not_unusually_deep():
    days, bars = _series(1, early_dip=True)
    st, sigs = _feed(bars, days)
    assert st.s == 1                       # still a bull trend day at 14:00
    assert st.pmax > 2.0 and not sigs      # the morning pullback (> 2.0) was deeper than the late one (1.9)
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.entry_ts.startswith(days[-1].isoformat())]


def test_no_trade_when_the_day_is_not_a_trend_day_by_14():
    days, bars = _series(1, flat_morning=True)
    st, sigs = _feed(bars, days)
    assert st.s == 0 and not sigs
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.entry_ts.startswith(days[-1].isoformat())]


def test_history_test_runs_end_to_end():
    from trading_agent.research import late_trend_trap_test as lt
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(1, 24)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in lt.SYMBOLS for b in spy]
    r = lt.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    for c in ("min_trades", "other_days_positive", "beat_random_direction", "random_walk_gate"):
        assert c in r["verdict"]["rule"]["checks"]
    assert "desk_bar" in r["verdict"]["rule"]
    text = lt.report(r, "2026-12-21")
    assert lt.TITLE in text and "desk_bar" in text
    assert lt.trial_lines(r, "x").count("\n") == len(lt.VERSIONS)
    assert lt.FILE_PREFIX == "late-trend-trap" and lt.tt.RANDOM_RUNS == 200

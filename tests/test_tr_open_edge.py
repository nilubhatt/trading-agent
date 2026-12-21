"""Trading-range open edge reversal (strategies/tr_open_edge.py): buys a reversal at the bottom of a
trading-range open (sells the top), skips a day whose open is not a trading range, exits at 12:30 when
the middle is not reached, and the history test runs end to end on synthetic bars."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar
from trading_agent.strategies import tr_open_edge  # noqa: F401  (registers the two versions)

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 weekdays from here end on 2019-10-31 (2019-10-30 is a scheduled FOMC day)
BASE = 500.0

# Bars 1-6: small bodies, heavy overlap, bar 6 closes in the middle of the 499.00-501.20 range.
OPEN_TR = [(500.0, 500.6, 499.6, 500.1), (500.1, 500.9, 499.9, 500.3), (500.3, 501.2, 500.2, 500.4),
           (500.4, 500.9, 499.9, 500.2), (500.2, 500.4, 499.4, 499.9), (499.9, 500.3, 499.0, 500.2)]
# Bar 6 replaced by a strong bull bar closing at the top of the range: not a trading-range open.
OPEN_TREND = OPEN_TR[:5] + [(499.9, 501.2, 499.8, 501.15)]
# Bars 7-8 grind to a new low (498.70) without closing 0.5 x R20 below the range.
DRIFT = [(500.2, 500.3, 499.3, 499.4), (499.4, 499.5, 498.7, 498.8)]
SIGNAL = (498.90, 499.25, 498.85, 499.20)    # bar 9: small bull bar, low in the bottom 25% of the range
TRIGGER = (499.20, 499.35, 499.15, 499.30)   # bar 10: closes above the signal bar's high; middle 499.95


def _quiet(d, base=BASE):
    """A quiet day (bar ranges 0.6) so that R20 is small going into the test day."""
    rows = []
    for k in range(78):
        o, c = (base - 0.2, base + 0.2) if k % 2 == 0 else (base + 0.2, base - 0.2)
        rows.append((o, max(o, c) + 0.1, min(o, c) - 0.1, c))
    return _bars(d, rows)


def _rest(rise: bool):
    """Bars 11-78: up through the middle (499.95) by bar 13 and drift there, or stay below it until 12:30."""
    rows = []
    if rise:
        c = 499.30
        for _ in range(4):
            rows.append((c, c + 0.28, c - 0.05, c + 0.25))
            c += 0.25                       # bar 13 closes 500.05, through the middle
        while len(rows) < 68:
            o, cl = (500.25, 500.35) if len(rows) % 2 else (500.35, 500.25)
            rows.append((o, 500.45, 500.15, cl))
    else:
        while len(rows) < 68:
            o, cl = (499.40, 499.50) if len(rows) % 2 else (499.50, 499.40)
            rows.append((o, 499.60, 499.35, cl))
    return rows


def _day(d, opening=OPEN_TR, rise=True, sign=1, sym="SPY"):
    rows = list(opening) + DRIFT + [SIGNAL, TRIGGER] + _rest(rise)
    if sign < 0:
        rows = [(2 * BASE - o, 2 * BASE - lo, 2 * BASE - h, 2 * BASE - c) for o, h, lo, c in rows]
    return _bars(d, rows, sym)


def _series(n=23, **kw):
    days = _days(n, START)
    return days, [b for d in days[:-1] for b in _quiet(d)] + _day(days[-1], **kw)


def _params(strat="tr_open_edge"):
    from trading_agent.research import tr_open_edge_test as tt_
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=tt_.EXITS)
    p["account"] = {**p["account"], **tt_.ACCOUNT}
    return p


def _trades(res, strat, day):
    return [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(day.isoformat())]


def test_tr_open_classification():
    from trading_agent.models import Bar as B
    from trading_agent.strategies.tr_open_edge import tr_open
    mk = lambda rows: [B(None, "SPY", *r, 1) for r in rows]   # noqa: E731
    assert tr_open(mk(OPEN_TR), [1.0] * 6)
    assert not tr_open(mk(OPEN_TREND), [1.0] * 6)          # bar 6 closes at the top
    strong = [(500 + i, 501 + i, 499.9 + i, 500.95 + i) for i in range(6)]
    assert not tr_open(mk(strong), [0.5] * 6)              # a trend open


def test_edge_reversal_both_ways_target_the_middle():
    from trading_agent.research import tr_open_edge_test as te
    from trading_agent.research import trend_test as tt
    for sign, side in ((1, "long"), (-1, "short")):
        days, bars = _series(sign=sign)
        res = run_backtest(bars, _params(), symbols=["SPY"])
        trades = _trades(res, "tr_open_edge", days[-1])
        assert len(trades) == 1, (sign, res.rejections[-5:])
        t = trades[0]
        assert t.side == side and t.net_pnl > 0
        assert t.exit_reason.startswith("setup no longer valid"), t.exit_reason
        assert 0 < t.initial_risk_usd <= 60                       # 0.05% of $100,000, whole shares
        stop_side = t.entry_price - 499.30 if sign > 0 else 500.70 - t.entry_price
        assert abs(stop_side) < 0.2                               # entered at the open after the trigger bar
        rows = tt.run_version(bars, json.loads((ROOT / "config" / "params.json").read_text()), "tr_open_edge",
                              te.EXITS, account=te.ACCOUNT, symbols=["SPY"])
        last = [x for x in rows if x["day"] == days[-1].isoformat()]
        assert len(last) == 1 and te.target_hit(last[0], tt._sessions(bars))
        ctl = _trades(run_backtest(bars, _params("tr_open_edge_close"), symbols=["SPY"]), "tr_open_edge_close", days[-1])
        assert len(ctl) == 1 and ctl[0].side == side and "close" in ctl[0].exit_reason.lower()   # held to 15:55


def test_time_exit_at_1230_when_the_middle_is_not_reached():
    days, bars = _series(rise=False)
    res = run_backtest(bars, _params(), symbols=["SPY"])
    trades = _trades(res, "tr_open_edge", days[-1])
    assert len(trades) == 1 and trades[0].exit_reason.startswith("setup no longer valid")
    assert "T16:30" in trades[0].exit_ts or "12:30" in trades[0].exit_ts, trades[0].exit_ts   # 12:30 ET = 16:30 UTC (EDT)


def test_no_trade_when_the_open_is_not_a_trading_range_or_on_quiet_days():
    import trading_agent.strategies  # noqa: F401
    from trading_agent.strategies.registry import exists
    assert exists("tr_open_edge") and exists("tr_open_edge_close")
    for strat in ("tr_open_edge", "tr_open_edge_close"):
        days, bars = _series(opening=OPEN_TREND)
        assert not _trades(run_backtest(bars, _params(strat), symbols=["SPY"]), strat, days[-1])
    days = _days(30, START)
    res = run_backtest([b for d in days for b in _quiet(d)], _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy.startswith("tr_open_edge")]


def test_history_test_runs_end_to_end_and_refuses_locked_years():
    import pytest
    from trading_agent.research import tr_open_edge_test as te
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(24)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in te.SYMBOLS for b in spy]
    r = te.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    checks = r["verdict"]["rule"]["checks"]
    assert {"random_walk_gate", "target_above_random_walk", "min_trades"} <= set(checks)
    assert checks["min_trades"] is False                    # a handful of trades, not 300
    text = te.report(r, "2026-12-21")
    assert te.TITLE in text and "desk_bar" in text
    lines = te.trial_lines(r, "x").strip().splitlines()
    assert len(lines) == len(te.VERSIONS) and all(json.loads(x)["key"].startswith("TRO_") for x in lines)
    assert te.FILE_PREFIX == "tr-open-edge"
    late = [Bar(b.ts.replace(year=2025), b.symbol, b.open, b.high, b.low, b.close, b.volume) for b in bars[:100]]
    with pytest.raises(Exception):
        te.run(late, base, rw_days=30)

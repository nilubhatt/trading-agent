"""50% pullback with a symmetric 1:1 bracket (strategies/half_pullback.py): step 1 counts a filled limit's
target-first and stop-first outcomes; the engine version buys (sells) the 50% pullback of a bull (bear) leg;
no trade when the pullback touched the midpoint before the order or price first traded above the leg's high;
the history test runs end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
START = date(2019, 10, 1)   # 23 days end on 2019-10-31; 2019-10-30 is a scheduled FOMC day


def _trend_day(d, base, sign):
    """A quiet trend day (bars about 0.7 wide) that ends where the next one opens."""
    p = [base]
    for k in range(78):
        p.append(p[-1] + sign * (0.25 if k % 2 == 0 else -0.15))
    return _path(d, p)


# Bull leg (offsets from the prior close): swing low at bar 4, leg high at bar 9 (confirmed at bar 11),
# midpoint P+1.15; bar 13 trades through it and closes at P+0.45; then the day rallies past the leg's high.
LEG = [(0.00, 0.50, -0.20, 0.40), (0.40, 0.80, 0.10, 0.60), (0.60, 0.70, 0.00, 0.10),
       (0.10, 0.40, -0.30, 0.30),                                             # bar 4: swing low L = P-0.30
       (0.30, 0.90, 0.20, 0.80), (0.80, 1.40, 0.70, 1.30), (1.30, 1.90, 1.20, 1.80),
       (1.80, 2.30, 1.60, 2.20), (2.20, 2.60, 1.90, 2.40),                    # bar 9: swing high H = P+2.60
       (2.40, 2.50, 1.80, 1.90), (1.90, 2.20, 1.50, 1.60),                    # bar 11 confirms: limit at P+1.15
       (1.60, 1.80, 1.20, 1.30)]                                              # bar 12: not yet through M
FILL = (1.30, 1.40, 0.30, 0.45)                                               # bar 13: low through M
EARLY = (1.90, 2.20, 1.10, 1.60)          # bar 11 already trades at M before the order: no order
ABOVE = (1.30, 2.65, 1.25, 1.35)          # bar 13 trades above H before any fill: order cancelled


def _leg_day(d, c0, sign, bar11=None, bar13=FILL, after="up"):
    rows = list(LEG)
    if bar11 is not None:
        rows[10] = bar11
    rows.append(bar13)
    c = bar13[3]
    if bar13 is ABOVE:                     # then falls through M: too late, the order is gone
        rows.append((c, c + 0.05, 0.40, 0.45))
        c = 0.45
    while len(rows) < 78:
        if after == "up":
            rows.append((c, c + 0.65, c - 0.05, c + 0.60))
            c += 0.60
        else:                              # straight down through the stop
            rows.append((c, c + 0.05, c - 0.65, c - 0.60))
            c -= 0.60
    rows = [tuple(c0 + sign * x for x in r) for r in rows]
    if sign < 0:
        rows = [(o, lo, h, cl) for o, h, lo, cl in rows]       # mirrored: high and low swap
    return _bars(d, rows)


def _series(sign, n=23, **kw):
    days = _days(n, START)
    bars, base = [], 480.0 if sign > 0 else 560.0
    for d in days[:-1]:
        bars += _trend_day(d, base, sign)
        base = bars[-1].close
    return days, bars + _leg_day(days[-1], bars[-1].close, sign, **kw)


def _params(strat="half_pullback"):
    from trading_agent.research import half_pullback_test as hp
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=hp.EXITS)
    p["account"] = {**p["account"], **hp.ACCOUNT}
    return p


def test_step1_counts_target_first_and_stop_first():
    from trading_agent.research import half_pullback_test as hp
    for sign in (1, -1):
        _, bars = _series(sign)
        m = hp.measure(bars)
        assert (m["fills"], m["target"], m["stop"], m["neither"]) == (1, 1, 0, 0), m
        assert m["rate"] == 1.0
        _, bars = _series(sign, after="down")
        m = hp.measure(bars)
        assert (m["fills"], m["target"], m["stop"]) == (1, 0, 1), m
    # a bar after the fill that touches both the target and the stop counts as a stop
    days, bars = _series(1)
    last = [b for b in bars if b.ts.date() == days[-1] or b.ts.astimezone().date() == days[-1]]
    i = bars.index(last[13])
    b = bars[i]
    bars[i] = Bar(b.ts, b.symbol, b.open, last[0].open + 2.70, last[0].open - 0.40, b.close, b.volume)
    m = hp.measure(bars)
    assert (m["fills"], m["target"], m["stop"]) == (1, 0, 1), m
    z = hp.two_prop_z(60, 100, 50, 100)
    assert z is not None and 1.4 < z < 1.5


def test_buys_and_sells_the_half_pullback_both_ways():
    for sign, side in ((1, "long"), (-1, "short")):
        days, bars = _series(sign)
        last = days[-1].isoformat()
        for strat in ("half_pullback", "half_pullback_close"):
            res = run_backtest(bars, _params(strat), symbols=["SPY"])
            trades = [t for t in res.trades if t.strategy == strat and t.entry_ts.startswith(last)]
            assert len(trades) == 1, (strat, sign, res.rejections[-5:])
            t = trades[0]
            assert t.side == side and t.net_pnl > 0
            assert 0 < t.initial_risk_usd <= 60          # 0.05% of $100,000, whole shares
        rule = [t for t in run_backtest(bars, _params(), symbols=["SPY"]).trades if t.entry_ts.startswith(last)][0]
        held = [t for t in run_backtest(bars, _params("half_pullback_close"), symbols=["SPY"]).trades
                if t.entry_ts.startswith(last)][0]
        assert rule.exit_ts < held.exit_ts               # the rule exits at the leg's extreme, the control at 15:55


def test_no_trade_when_midpoint_touched_early_or_high_broken_first():
    from trading_agent.research import half_pullback_test as hp
    for sign in (1, -1):
        for kw in ({"bar11": EARLY}, {"bar13": ABOVE}):
            days, bars = _series(sign, **kw)
            last = days[-1].isoformat()
            assert hp.measure(bars)["fills"] == 0, (sign, kw)
            for strat in ("half_pullback", "half_pullback_close"):
                res = run_backtest(bars, _params(strat), symbols=["SPY"])
                assert not [t for t in res.trades if t.entry_ts.startswith(last)], (strat, sign, kw)


def test_history_test_runs_end_to_end():
    from trading_agent.research import half_pullback_test as hp
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days, spy = _series(1, 24)
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in hp.SYMBOLS for b in spy]
    r = hp.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"rule", "close"}
    assert r["verdict"]["close"]["passed"] is False
    assert r["verdict"]["rule"]["passed"] is False          # far fewer than 300 trades, step 1 too small
    for k in ("step1", "min_trades", "random_walk_gate"):
        assert k in r["verdict"]["rule"]["checks"]
    assert r["step1"]["real"]["fills"] >= 1
    assert "desk_bar" in r
    text = hp.report(r, "2026-12-21")
    assert hp.TITLE in text and "50% pullback" in text and "desk_bar" in text and "Step 1" in text
    assert hp.trial_lines(r, "x").count("\n") == len(hp.VERSIONS)
    assert all(json.loads(x)["key"].startswith("HPB_") for x in hp.trial_lines(r, "x").splitlines())
    assert hp.FILE_PREFIX == "half-pullback" and hp.tt.FIXED == hp.EXITS

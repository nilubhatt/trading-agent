"""Early-extreme reversal (strategies/early_extreme.py): fades a failed probe of the 11:00 high, skips
non-ordinary days, and the history test runs end to end on synthetic bars."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.clock import ET
from trading_agent.lab import lab_params
from trading_agent.models import Bar

ROOT = Path(__file__).resolve().parents[1]
W = 0.25   # wick on each side


def _bars(d: date, ohlc: list[tuple], sym: str = "SPY") -> list[Bar]:
    out = []
    for k, (o, h, l, c) in enumerate(ohlc):
        ts = (datetime(d.year, d.month, d.day, 9, 30, tzinfo=ET) + timedelta(minutes=5 * k)).astimezone(timezone.utc)
        out.append(Bar(ts, sym, round(o, 2), round(h, 2), round(l, 2), round(c, 2), 100_000))
    return out


def _path(d, path, sym="SPY"):
    return _bars(d, [(o, max(o, c) + W, min(o, c) - W, c) for o, c in zip(path, path[1:])], sym)


def _flat(d, base=500.0):
    return _path(d, [base + (0.5 if k % 2 else -0.5) for k in range(79)])


def _probe_day(d, base=500.0):
    """Up to a high by 10:20, down into 11:00, back up to probe the high, a bear bar, then a break."""
    p = [base]
    for _ in range(10):
        p.append(p[-1] + 0.5)          # bars 1-10 up to base + 5
    for _ in range(8):
        p.append(p[-1] - 0.4)          # bars 11-18 down to base + 1.8
    for _ in range(10):
        p.append(p[-1] + 0.3)          # bars 19-28 back up to base + 4.8
    ohlc = [(o, max(o, c) + W, min(o, c) - W, c) for o, c in zip(p, p[1:])]
    top = p[-1]
    ohlc.append((top, base + 5.2, top - 0.45, top - 0.4))          # bar 29: bear signal bar near the 11:00 high
    q = top - 0.4
    ohlc.append((q, q + 0.1, q - 0.2, q - 0.1))                    # bar 30: closes below the signal bar's low
    q -= 0.1
    while len(ohlc) < 78:
        ohlc.append((q, q + W, q - 0.3 - W, q - 0.3))
        q -= 0.3
    return _bars(d, ohlc)


def _days(n, start=date(2019, 4, 1)):
    d, out = start, []
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _params(strat="early_extreme_reversal"):
    from trading_agent.research import early_extreme_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", strat, exits=et.EXITS)
    p["account"] = {**p["account"], **et.ACCOUNT}
    return p


def test_short_after_a_failed_probe_of_the_11am_high_with_stop_above_the_day_high():
    days = _days(24)
    bars = [b for d in days[:-1] for b in _flat(d)] + _probe_day(days[-1])
    res = run_backtest(bars, _params(), symbols=["SPY"])
    trades = [t for t in res.trades if t.strategy == "early_extreme_reversal"]
    assert len(trades) == 1, res.rejections[-5:]
    t = trades[0]
    assert t.side == "short" and t.entry_ts.startswith(days[-1].isoformat())
    assert 0 < t.initial_risk_usd <= 60      # 0.05% of $100,000, whole shares
    assert t.net_pnl > 0                     # the day falls to its middle
    assert "setup" in t.exit_reason.lower() or "target" in t.exit_reason.lower(), t.exit_reason


def test_no_trade_on_a_fomc_day_or_after_a_big_gap():
    from trading_agent.strategies.early_extreme import _FOMC
    fomc = date.fromisoformat(sorted(d for d in _FOMC if d.startswith("2019"))[2])   # 2019-05-01
    days = [d for d in _days(40, date(2019, 3, 20)) if d <= fomc]
    bars = [b for d in days[:-1] for b in _flat(d)] + _probe_day(days[-1])
    res = run_backtest(bars, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "early_extreme_reversal"]
    days = _days(24)
    gapped = [Bar(b.ts, b.symbol, b.open + 9, b.high + 9, b.low + 9, b.close + 9, b.volume) for b in _probe_day(days[-1])]
    res = run_backtest([b for d in days[:-1] for b in _flat(d)] + gapped, _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy == "early_extreme_reversal"]


def test_no_trade_on_flat_days_and_versions_registered():
    import trading_agent.strategies  # noqa: F401
    from trading_agent.strategies.registry import exists
    assert exists("early_extreme_reversal") and exists("early_extreme_reversal_close")
    days = _days(30)
    res = run_backtest([b for d in days for b in _flat(d)], _params(), symbols=["SPY"])
    assert not [t for t in res.trades if t.strategy.startswith("early_extreme")]


def test_history_test_runs_end_to_end_and_refuses_locked_years():
    import pytest
    from trading_agent.research import early_extreme_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(26)
    bars = [b for s in et.SYMBOLS for d in days[:-1] for b in _flat(d, 300.0 if s == "IWM" else 500.0)]
    bars += [b for s in et.SYMBOLS for b in _probe_day(days[-1])]
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in et.SYMBOLS for b in bars if b.symbol == "SPY"]
    r = et.run(bars, base, rw_days=30)
    assert set(r["verdict"]) == {"mid", "close"} and "random_walk_gate" in r["verdict"]["mid"]["checks"]
    assert "Early-extreme reversal" in et.report(r, "2026-12-18")
    assert et.trial_lines(r, "x").count("\n") == 2
    late = [Bar(b.ts.replace(year=2025), b.symbol, b.open, b.high, b.low, b.close, b.volume) for b in bars[:100]]
    with pytest.raises(Exception):
        et.run(late, base, rw_days=30)

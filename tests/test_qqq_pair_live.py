"""Live QQQ pair (strategies/qqq_pair.py): QQQ only, held to 15:55 with the stop where it started, half the
risk budget, warmed up from earlier sessions, and the same entries as the research test."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _days, _flat, _path

from trading_agent.backtest.simulator import run_backtest
from trading_agent.lab import lab_params
from trading_agent.models import Bar
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def _q(bars):
    return [Bar(b.ts, "QQQ", b.open, b.high, b.low, b.close, b.volume) for b in bars]


def _trend(d, base=500.0, step=0.12):
    return _q(_path(d, [base + step * k for k in range(79)]))


def _params(sit_out=True):
    from trading_agent.research import early_extreme_test as et
    base = json.loads((ROOT / "config" / "params.json").read_text())
    p = lab_params(base, "equity_index", "qqq_pair", exits=et.EXITS)
    p["account"] = {**p["account"], **et.ACCOUNT, "risk_per_trade_usd": 100}
    # The tested size: half the budget (risk_share 0.5, the default). Nil's v12 (Dec 24) signs 2.0 for QQQ;
    # test_signed_v12_share_trades_qqq_at_twice_the_budget covers that size.
    p.setdefault("symbols", {}).setdefault("QQQ", {}).setdefault("strategies", {}).setdefault("qqq_pair", {}) \
        .setdefault("params", {})["risk_share"] = 0.5
    if not sit_out:
        p["groups"]["equity_index"].setdefault("sit_out", {})["enabled"] = False
    return p


def _live_exits_params():
    """The signed v5 exits (breakeven, trail, profit lock): hold_exits must ignore them."""
    p = _params()
    p["groups"]["equity_index"]["exits"] = json.loads((ROOT / "config" / "params.json").read_text())[
        "groups"]["equity_index"]["exits"]
    return p


def _trend_run(params):
    days = _days(17)
    bars = [b for d in days[:-1] for b in _q(_flat(d))] + _trend(days[-1])
    return run_backtest(bars, params, symbols=["QQQ"]), days


def test_trades_qqq_at_half_the_budget_and_holds_to_the_close():
    res, days = _trend_run(_live_exits_params())
    trades = [t for t in res.trades if t.strategy == "qqq_pair"]
    assert trades, res.rejections[-5:]
    t = trades[0]
    assert t.side == "long" and t.entry_ts.startswith(days[-1].isoformat())
    assert t.exit_reason.startswith("flat by the close")      # no trail, lock or breakeven exit on a trend day
    assert t.initial_risk_usd <= 50.0 + 1e-6                   # $100 budget x 0.5


def test_signed_v12_share_trades_qqq_at_twice_the_budget():
    p = _live_exits_params()
    p["symbols"]["QQQ"]["strategies"]["qqq_pair"]["params"]["risk_share"] = 2.0
    res, _ = _trend_run(p)
    trades = [t for t in res.trades if t.strategy == "qqq_pair"]
    assert trades, res.rejections[-5:]
    assert 50.0 < trades[0].initial_risk_usd <= 200.0 + 1e-6    # $100 budget x 2.0, never past the locked cap


def test_other_symbols_never_trade():
    from trading_agent.strategies.qqq_pair import QQQPair
    from trading_agent.strategies.base import BarContext
    s = QQQPair({}, "SPY")
    b = _flat(_days(1)[0])[10]
    ctx = BarContext(symbol="SPY", bar=b, day_bars=[b], atr=1.0, vwap=None, minutes_since_open=50, entries_allowed=True)
    assert s.on_bar(ctx) is None


def test_warm_up_gives_a_fresh_engine_its_history():
    """Live engines start each morning with no history; warm_strategies feeds the earlier sessions."""
    from trading_agent.engine import Engine
    from trading_agent.guardrails import GuardState, RiskGuard
    days = _days(17)
    hist = [b for d in days[:-1] for b in _q(_flat(d))]
    p = _params()
    for g in p["groups"].values():
        for name, cfg in g["strategies"].items():
            if name == "qqq_pair":
                cfg["approval"] = {"by": "human:test", "on": "2026-12-22"}
    eng = Engine(p, RiskGuard(GuardState(high_water_mark=100_000.0)), symbols=["QQQ"])
    assert eng.warmup_sessions() == {"QQQ": 20}
    eng.warm_strategies(hist)
    strat = eng.strategies["QQQ"][0]
    eng.start_day(days[-1].isoformat(), 100_000.0)
    assert len(strat.nb.history) == 14 and len(strat.past) == 16


def test_same_entries_as_the_research_test():
    """With the sit-out filter off (the test's BH entries never saw it) the live code finds the test's trades."""
    from trading_agent.research import qqq_pair_replay_test as rp
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = rp.run(vol_shock_walk(["QQQ"], date(2001, 1, 2), 120), base)
    assert r["test_trades"] > 50
    assert r["quiet_filter_off"]["match_share"] >= 0.95, r["quiet_filter_off"]
    assert r["as_signed"]["matched_by_part"].get("NB", 0) >= 0.95 * (
        r["as_signed"]["matched_by_part"].get("NB", 0) + r["as_signed"]["test_only_by_part"].get("NB", 0))
    assert "live code vs the test" in rp.report(r, "x") and rp.trial_lines(r, "x") == ""


def test_engine_leaves_hold_trades_alone_but_still_manages_others():
    """hold_exits: no stop move, no profit lock and no fill-drift close for qqq_pair; noise_band still gets them."""
    from trading_agent.engine import Engine
    from trading_agent.guardrails import GuardState, RiskGuard
    from trading_agent.models import OpenTrade, Side
    from trading_agent.strategies.base import BarContext
    p = _live_exits_params()
    for name in ("qqq_pair", "noise_band_breakout"):
        p["groups"]["equity_index"]["strategies"].setdefault(name, {})
        p["groups"]["equity_index"]["strategies"][name].update(
            enabled=True, approval={"by": "human:test", "on": "2026-12-22"})
    eng = Engine(p, RiskGuard(GuardState(high_water_mark=100_000.0)), symbols=["QQQ"])
    d = _days(1)[0]
    eng.start_day(d.isoformat(), 100_000.0)
    bar = _q(_flat(d))[20]
    big = Bar(bar.ts, "QQQ", 505.0, 506.0, 504.9, 505.9, 1000)
    ctx = BarContext(symbol="QQQ", bar=big, day_bars=[big], atr=1.0, vwap=None, minutes_since_open=100,
                     entries_allowed=False)
    from trading_agent.clock import et_time
    for name, expect_moves in (("qqq_pair", False), ("noise_band_breakout", True)):
        t = OpenTrade("QQQ", Side.LONG, 100, 500.0, bar.ts, 499.5, 499.5, name, "x", 500.0,
                      close_reason="fill used 60% of the stop room")
        acts = eng._manage_open_trade(t, big, ctx, et_time(big.ts))
        assert bool(acts) is expect_moves, (name, acts)

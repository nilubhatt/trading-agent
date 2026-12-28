"""Sizes that grow with the account (Nil, Dec 28 2026: "We should let it grow"): off until a person signs
grow_with_account = 1; the sizing value is read once a day and checked against our own end-of-day record."""

import math
from datetime import date, datetime, timezone

import pytest

from trading_agent import guardrails
from trading_agent import params as pm
from trading_agent import sizing_equity as se
from trading_agent.engine import Engine
from trading_agent.guardrails import RiskGuard
from trading_agent.live import overnight as on
from trading_agent.models import EnterAction, Side
from trading_agent.risk_gate import RiskGate

SHARE = "symbols.QQQ.strategies.qqq_pair.params.risk_share"
GROW = "symbols.QQQ.strategies.qqq_pair.params.grow_with_account"
TS = datetime(2026, 12, 14, 16, 0, tzinfo=timezone.utc)


# -- the sizing value --------------------------------------------------------------------------------------------
def test_normal_reading_is_used():
    assert se.compute(120_000.0, 118_000.0) == (120_000.0, None)


def test_a_jump_over_ten_percent_uses_our_record_with_an_alert():
    v, alert = se.compute(140_000.0, 120_000.0)
    assert v == 120_000.0 and alert and "more than 10%" in alert


def test_a_missing_or_bad_reading_falls_back_safely():
    for bad in (None, 0, -5, float("nan"), float("inf"), "x"):
        v, alert = se.compute(bad, 110_000.0)
        assert v == 110_000.0 and alert
        v, alert = se.compute(bad, None)
        assert v == guardrails.SIZING_BASE_EQUITY and alert


def test_without_our_record_a_reading_cannot_grow_sizes():
    assert se.compute(250_000.0, None) == (guardrails.SIZING_BASE_EQUITY, None)
    assert se.compute(90_000.0, None) == (90_000.0, None)     # shrinking is always allowed


# -- the review may not touch it; a person may ---------------------------------------------------------------------
def test_only_a_person_can_turn_growth_on():
    assert not any(p.endswith("grow_with_account") for p in pm.allowed_paths())
    with pytest.raises(KeyError):
        pm.with_change(pm.default_params(), GROW, 1)
    assert pm.get_path(pm.set_by_human(pm.default_params(), GROW, 1), GROW) == 1
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), GROW, 2)


# -- the QQQ pair --------------------------------------------------------------------------------------------------
def _pair(grow: int, value: float):
    p = pm.enable_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24")
    p = pm.set_by_human(pm.set_by_human(p, SHARE, 2.0), "account.max_notional_per_trade", 100_000)
    if grow:
        p = pm.set_by_human(p, GROW, 1)
    eng = Engine(p, RiskGuard.fresh(value))
    eng.start_day("2026-12-14", value)
    eng.last_equity = value
    eng.set_sizing_equity(value)
    return p, eng


def test_off_means_fixed_dollars_whatever_the_account():
    _, eng = _pair(0, 150_000.0)
    assert eng.growth("QQQ", "qqq_pair") == 1.0 and eng.sizing_value("QQQ", "qqq_pair") == guardrails.SIZING_BASE_EQUITY
    assert eng.max_notional_for("QQQ", "qqq_pair") == 100_000.0


def test_on_the_pair_grows_and_shrinks_with_the_sizing_value():
    _, up = _pair(1, 150_000.0)
    _, down = _pair(1, 80_000.0)
    assert math.isclose(up.growth("QQQ", "qqq_pair"), 1.5) and math.isclose(down.growth("QQQ", "qqq_pair"), 0.8)
    assert up.max_notional_for("QQQ", "qqq_pair") == 150_000.0
    assert down.max_notional_for("QQQ", "qqq_pair") == 80_000.0


def test_gate_lets_a_growing_pair_reach_02_percent_and_no_more():
    p, eng = _pair(1, 150_000.0)
    gate = RiskGate(p)
    ok = EnterAction("QQQ", Side.LONG, 150, 518.0, "qqq_pair", "t")       # about $300 at risk: 0.2% of $150,000
    assert gate.check(ok, ts=TS, price=520.0, engine=eng).allowed
    huge = EnterAction("QQQ", Side.LONG, 175, 518.0, "qqq_pair", "t")     # about $350: over 0.21%
    assert not gate.check(huge, ts=TS, price=520.0, engine=eng).allowed
    p0, fixed = _pair(0, 150_000.0)
    assert not RiskGate(p0).check(ok, ts=TS, price=520.0, engine=fixed).allowed   # off: still $210


def test_other_strategies_never_grow():
    p, eng = _pair(1, 150_000.0)
    assert eng.growth("SPY", "orb_placeholder") == 1.0
    spy = EnterAction("SPY", Side.LONG, 100, 598.4, "orb_placeholder", "t")
    assert not RiskGate(p).check(spy, ts=TS, price=600.0, engine=eng).allowed


def test_backtest_shares_grow_about_with_the_value():
    from trading_agent.backtest.simulator import run_backtest
    from trading_agent.backtest.synthetic import generate

    bars = generate(["QQQ"], date(2026, 3, 2), 40, bar_minutes=5, seed=7)
    p, _ = _pair(1, 100_000.0)
    for name in pm.resolve(p, "QQQ")["strategies"]:
        if name != "qqq_pair":
            p = pm.enable_by_human(p, f"symbols.QQQ.strategies.{name}", False, "nil", "2026-12-24")
    base = run_backtest(bars, p, symbols=["QQQ"]).trades
    assert base   # at the base the growing pair trades exactly as the fixed one
    off = pm.set_by_human(p, GROW, 0)
    assert [t.qty for t in run_backtest(bars, off, symbols=["QQQ"]).trades] == [t.qty for t in base]


# -- the overnight hold --------------------------------------------------------------------------------------------
def test_hold_caps_at_the_base_are_todays_dollars():
    c = on.caps()
    assert c["per"] == 33_333.0 and c["total"] == 100_000.0


def test_hold_grows_only_for_funds_signed_to_grow():
    p = pm.default_params()
    for s in ("SPY", "QQQ", "IWM"):
        p = pm.enable_by_human(p, f"symbols.{s}.strategies.overnight_hold", True, "nil", "2026-12-24")
    p = pm.set_by_human(p, "symbols.SPY.strategies.overnight_hold.params.grow_with_account", 1)
    c = on.sizing_caps(p, ["SPY", "QQQ", "IWM"], 150_000.0)
    assert c["per_fund"]["SPY"] == 50_000.0 and c["per_fund"]["QQQ"] == 33_333.0
    assert c["total"] == 116_666.0                     # SPY's grown share plus QQQ's and IWM's base shares
    small = on.sizing_caps(p, ["SPY", "QQQ", "IWM"], 60_000.0)
    assert small["per_fund"] == {"SPY": 20_000.0, "QQQ": 33_333.0, "IWM": 33_333.0} and small["total"] == 86_666.0
    every = on.sizing_caps(p, ["SPY"], 150_000.0)
    assert every["total"] == 150_000.0
    none = on.sizing_caps(pm.default_params(), ["SPY"], 150_000.0)
    assert none["per_fund"]["SPY"] == 33_333.0 and none["total"] == 100_000.0


# -- the review's findings (Dec 28) --------------------------------------------------------------------------------
def test_a_bad_closing_value_cannot_ratchet_sizes_up():
    rec, alert = se.record(1e12, 120_000.0, 118_000.0)
    assert math.isclose(rec, 132_000.0) and alert                       # at most 10% above today's sizing value
    assert se.compute(1e12, rec) == (rec, se.compute(1e12, rec)[1]) and se.compute(1e12, rec)[1]
    v = 120_000.0
    for _ in range(3):                                                   # a broker stuck on a bad value
        rec, _ = se.record(1e12, v, rec)
        v, _ = se.compute(1e12, rec)
    assert v <= 120_000.0 * 1.1 ** 4 + 1
    assert se.record(90_000.0, 120_000.0, 118_000.0) == (90_000.0, None)    # a fall is always recorded
    assert se.record(None, 120_000.0, 118_000.0)[0] == 118_000.0
    assert se.record(250_000.0, None, None) == (guardrails.SIZING_BASE_EQUITY, None)


def test_engine_and_gate_agree_for_a_growing_pair_at_share_one():
    from trading_agent.backtest.simulator import run_backtest
    from trading_agent.backtest.synthetic import generate

    bars = generate(["QQQ"], date(2026, 3, 2), 40, bar_minutes=5, seed=7)
    p, _ = _pair(1, 100_000.0)
    p = pm.set_by_human(p, SHARE, 1.0)
    for name in pm.resolve(p, "QQQ")["strategies"]:
        if name != "qqq_pair":
            p = pm.enable_by_human(p, f"symbols.QQQ.strategies.{name}", False, "nil", "2026-12-24")
    res = run_backtest(bars, p, symbols=["QQQ"], on_day_start=lambda e, d: e.set_sizing_equity(300_000.0))
    assert res.trades                                                 # sized by the engine and let through by the gate
    assert max(t.initial_risk_usd for t in res.trades) <= 150.0 * 1.05 + 0.01
    assert not [r for r in res.rejections if "cap" in r["why"] and r.get("strategy") == "qqq_pair"]


def test_engine_sizes_grow_in_a_backtest_when_the_value_is_set():
    from trading_agent.backtest.simulator import run_backtest
    from trading_agent.backtest.synthetic import generate

    bars = generate(["QQQ"], date(2026, 3, 2), 40, bar_minutes=5, seed=7)
    p, _ = _pair(1, 100_000.0)
    for name in pm.resolve(p, "QQQ")["strategies"]:
        if name != "qqq_pair":
            p = pm.enable_by_human(p, f"symbols.QQQ.strategies.{name}", False, "nil", "2026-12-24")
    base = run_backtest(bars, p, symbols=["QQQ"]).trades
    big = run_backtest(bars, p, start_equity=150_000.0, symbols=["QQQ"],
                       on_day_start=lambda e, d: e.set_sizing_equity(150_000.0)).trades
    assert base and big and len(big) == len(base)
    ratio = sum(t.qty for t in big) / sum(t.qty for t in base)
    assert 1.4 < ratio < 1.6, ratio
    assert max(t.initial_risk_usd / 150_000.0 for t in big) <= 0.0021


def test_an_engine_from_an_old_pickle_sizes_at_the_base():
    _, eng = _pair(1, 150_000.0)
    del eng.sizing_equity                                              # saved before this change
    assert eng.growth("QQQ", "qqq_pair") == 1.0 and eng.sizing_value("QQQ", "qqq_pair") == guardrails.SIZING_BASE_EQUITY

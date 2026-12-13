from datetime import datetime, timezone

from trading_agent import guardrails, params
from trading_agent.engine import Engine
from trading_agent.guardrails import RiskGuard
from trading_agent.models import EnterAction, ExitAction, MoveStopAction, OpenTrade, Side
from trading_agent.risk_gate import RiskGate

TS = datetime(2026, 12, 14, 16, 0, tzinfo=timezone.utc)  # 11:00 ET


def _setup(p=None):
    p = p or params.default_params()
    eng = Engine(p, RiskGuard.fresh(100_000))
    eng.start_day("2026-12-14", 100_000)
    eng.last_equity = 100_000
    return RiskGate(p), eng


def _enter(sym="SPY", qty=60, stop=598.5, strategy="orb_placeholder", side=Side.LONG):
    return EnterAction(sym, side, qty, stop, strategy, "test")


def test_normal_entry_passes():
    gate, eng = _setup()
    assert gate.check(_enter(), ts=TS, price=600.0, engine=eng).allowed


def test_refuses_oversized_risk_unknown_symbol_and_unapproved_strategy():
    gate, eng = _setup()
    assert not gate.check(_enter(qty=500), ts=TS, price=600.0, engine=eng).allowed       # ~$750 at risk
    assert not gate.check(_enter(sym="TSLA"), ts=TS, price=600.0, engine=eng).allowed
    assert not gate.check(_enter(strategy="made_up"), ts=TS, price=600.0, engine=eng).allowed
    p = params.with_change(params.default_params(), "groups.equity_index.strategies.orb_placeholder.enabled", True)
    gate2, eng2 = _setup(p)  # re-enabled through a proposal: pending approval
    assert not gate2.check(_enter(), ts=TS, price=600.0, engine=eng2).allowed


def test_ung_risk_is_capped_at_half():
    gate, eng = _setup()
    assert not gate.check(_enter("UNG", qty=200, stop=14.6), ts=TS, price=15.0, engine=eng).allowed  # ~$80
    assert gate.check(_enter("UNG", qty=110, stop=14.6), ts=TS, price=15.0, engine=eng).allowed      # ~$45


def test_refuses_missing_or_wrong_side_stop_and_late_entries():
    gate, eng = _setup()
    assert not gate.check(_enter(stop=601.0), ts=TS, price=600.0, engine=eng).allowed
    assert not gate.check(_enter(stop=0), ts=TS, price=600.0, engine=eng).allowed
    late = datetime(2026, 12, 14, 20, 50, tzinfo=timezone.utc)  # 15:50 ET
    assert not gate.check(_enter(), ts=late, price=600.0, engine=eng).allowed


def test_refuses_when_halted_and_always_allows_exits():
    gate, eng = _setup()
    eng.guard.state.halted = True
    assert not gate.check(_enter(), ts=TS, price=600.0, engine=eng).allowed
    assert gate.check(ExitAction("SPY", "x"), ts=TS, price=600.0, engine=eng).allowed


def test_stop_may_tighten_but_never_loosen():
    gate, eng = _setup()
    eng.open_trades["SPY"] = OpenTrade("SPY", Side.LONG, 60, 600.0, TS, 598.5, 598.5, "orb_placeholder", "t", 600.0)
    assert gate.check(MoveStopAction("SPY", 599.5, "trail"), ts=TS, price=601.0, engine=eng).allowed
    assert not gate.check(MoveStopAction("SPY", 599.0, "loosen"), ts=TS, price=601.0, engine=eng).allowed


def test_hard_caps_hold_even_if_settings_say_more():
    gate, eng = _setup()
    gate.params = {**gate.params, "account": {**gate.params["account"], "risk_per_trade_usd": 10_000,
                                              "max_trades_per_day": 999}}
    big = _enter(qty=120)  # ~$180 at risk: above the $150 hard cap
    assert not gate.check(big, ts=TS, price=600.0, engine=eng).allowed
    eng.trades_today = guardrails.HARD_MAX_TRADES_PER_DAY
    assert not gate.check(_enter(), ts=TS, price=600.0, engine=eng).allowed

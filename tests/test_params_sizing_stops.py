from datetime import datetime, timezone

import pytest

from trading_agent import params
from trading_agent.models import OpenTrade, Side
from trading_agent.sizing import risk_usd, shares_for_risk
from trading_agent.trade_manager import update_stop


def test_one_change_validated_and_versioned():
    p = params.default_params()
    new = params.with_change(p, "risk.trail_atr_mult", 1.5)
    assert new["risk"]["trail_atr_mult"] == 1.5 and new["version"] == p["version"] + 1
    with pytest.raises(ValueError):
        params.with_change(p, "risk.trail_atr_mult", 99)
    with pytest.raises(KeyError):
        params.with_change(p, "guardrails.DAILY_LOSS_LIMIT_PCT", 0.05)
    with pytest.raises(ValueError):
        params.with_change(p, "risk.lock_in_usd", 150)  # not below activation


def test_sizing_keeps_loss_near_budget_for_every_etf():
    for sym, price, stop in [("SPY", 600, 598.5), ("UNG", 15, 14.6), ("GLD", 380, 378.8)]:
        q = shares_for_risk(sym, price, stop, 100, 50_000)
        assert q > 0
        assert risk_usd(sym, price, stop, q) <= 100.01
    # UNG's wider relative stop means fewer dollars at risk of a gap
    ung_notional = shares_for_risk("UNG", 15, 14.6, 100, 50_000) * 15
    spy_notional = shares_for_risk("SPY", 600, 598.5, 100, 50_000) * 600
    assert ung_notional < spy_notional


def _trade(side=Side.LONG):
    return OpenTrade("SPY", side, 100, 600.0, datetime.now(timezone.utc), 599.0, 599.0,
                     "x", "r", peak_price=600.0)


RISK = {"trail_activation_usd": 100, "lock_in_usd": 75, "trail_atr_mult": 1.0}


def test_no_stop_move_before_activation():
    t = _trade()
    assert update_stop(t, high=600.9, low=600.0, atr=0.5, risk=RISK) is None


def test_lock_in_then_trail_long():
    t = _trade()
    s1 = update_stop(t, high=601.0, low=600.5, atr=0.5, risk=RISK)  # +$100 peak
    assert s1 == 600.75  # lock $75
    t.stop_price = s1
    s2 = update_stop(t, high=602.0, low=601.5, atr=0.5, risk=RISK)
    assert s2 == 601.5  # trails peak - 1 ATR
    t.stop_price = s2
    assert update_stop(t, high=601.8, low=601.0, atr=0.5, risk=RISK) is None  # never loosens


def test_lock_in_short():
    t = _trade(Side.SHORT)
    t.stop_price = t.initial_stop = 601.0
    s = update_stop(t, high=599.5, low=599.0, atr=0.5, risk=RISK)
    assert s == 599.25

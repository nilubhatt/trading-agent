from datetime import datetime, timezone

import pytest

from trading_agent import params
from trading_agent.models import Bar, OpenTrade, Side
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
        params.with_change(p, "risk.trail_start_usd", 60)  # below breakeven trigger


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


RISK = {"breakeven_trigger_usd": 100, "breakeven_buffer_usd": 10, "trail_start_usd": 100,
        "trail_method": "swing", "trail_atr_mult": 2.0, "swing_lookback_bars": 3,
        "swing_buffer_atr": 0.2, "giveback_from_usd": 300, "max_giveback_pct": 0.5}


def _bars(lows_highs):
    t0 = datetime(2026, 12, 14, 15, 0, tzinfo=timezone.utc)
    return [Bar("SPY", t0, (lo + hi) / 2, hi, lo, (lo + hi) / 2, 1000) for lo, hi in lows_highs]


def test_no_stop_move_before_trigger():
    t = _trade()
    assert update_stop(t, high=600.9, low=600.0, atr=0.5, risk=RISK) is None


def test_breakeven_plus_buffer_once_up_100():
    t = _trade()
    s = update_stop(t, high=601.0, low=600.5, atr=0.5, risk=RISK, recent=_bars([(599.0, 600.2)]))
    # entry 600 + costs (~0.065/share) + $10/100 shares; swing low is far below, so breakeven wins
    assert 600.15 <= s <= 600.2


def test_swing_trail_follows_structure_and_has_no_cap():
    t = _trade()
    t.stop_price = 600.17
    bars = _bars([(601.0, 602.0), (601.6, 602.5), (602.0, 602.4)])
    s = update_stop(t, high=602.4, low=602.0, atr=0.5, risk=RISK, recent=bars)
    assert s == 600.9  # lowest low of last 3 bars (601.0) minus 0.2 ATR; still in the trade at +$250
    t.stop_price = s
    # a normal wobble that stays above the swing low does not loosen or close anything
    assert update_stop(t, high=602.3, low=601.9, atr=0.5, risk=RISK, recent=bars[1:] + _bars([(601.9, 602.3)])) == 601.5


def test_giveback_cap_on_big_winner():
    t = _trade()
    t.stop_price = 600.17
    risk = dict(RISK, trail_method="atr", trail_atr_mult=5.0)
    s = update_stop(t, high=606.0, low=605.5, atr=1.0, risk=risk, recent=_bars([(600.5, 606.0)]))
    assert s == 603.0  # ATR trail would be 601; cap keeps half of the $600 peak


def test_breakeven_short():
    t = _trade(Side.SHORT)
    t.stop_price = t.initial_stop = 601.0
    s = update_stop(t, high=599.5, low=599.0, atr=0.5, risk=RISK, recent=_bars([(599.0, 600.8)]))
    assert 599.8 <= s <= 599.85


def test_stop_never_loosens():
    t = _trade()
    t.stop_price = 601.5
    assert update_stop(t, high=601.8, low=601.0, atr=0.5, risk=RISK, recent=_bars([(599.0, 601.8)])) is None

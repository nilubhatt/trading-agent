from datetime import datetime, timezone

import pytest

from trading_agent import params
from trading_agent.models import Bar, OpenTrade, Side
from trading_agent.sizing import risk_usd, shares_for_risk
from trading_agent.trade_manager import update_stop


def test_one_change_validated_and_versioned():
    p = params.default_params()
    path = "groups.commodities.exits.trail_atr_mult"
    new = params.with_change(p, path, 1.5)
    assert new["groups"]["commodities"]["exits"]["trail_atr_mult"] == 1.5 and new["version"] == p["version"] + 1
    assert new["groups"]["equity_index"]["exits"]["trail_atr_mult"] == 2.0  # other groups untouched
    assert params.scope_of(path) == "commodities"
    with pytest.raises(ValueError):
        params.with_change(p, path, 99)
    with pytest.raises(KeyError):
        params.with_change(p, "guardrails.DAILY_LOSS_LIMIT_PCT", 0.05)
    with pytest.raises(ValueError):
        params.with_change(p, "groups.sectors.exits.trail_start_usd", 60)  # below breakeven trigger


def test_symbol_override_and_ung_half_size():
    p = params.default_params()
    assert params.resolve(p, "UNG")["risk_per_trade_usd"] == 50.0
    assert params.resolve(p, "GLD")["risk_per_trade_usd"] == 100.0
    p2 = params.with_change(p, "symbols.UNG.exits.trail_atr_mult", 3.0)
    assert params.resolve(p2, "UNG")["exits"]["trail_atr_mult"] == 3.0
    assert params.resolve(p2, "GLD")["exits"]["trail_atr_mult"] == 2.0
    assert params.scope_of("symbols.UNG.exits.trail_atr_mult") == "commodities"


def test_enabling_a_strategy_leaves_it_pending_until_approved():
    p = params.with_change(params.default_params(), "groups.sectors.strategies.orb_placeholder.enabled", False)
    assert "orb_placeholder" not in params.resolve(p, "XLK")["strategies"]
    p = params.with_change(p, "groups.sectors.strategies.orb_placeholder.enabled", True)
    r = params.resolve(p, "XLK")
    assert "orb_placeholder" not in r["strategies"] and "orb_placeholder" in r["blocked"]
    p = params.approve(p, "groups.sectors.strategies.orb_placeholder", "validation:record.md", "2026-12-14")
    assert "orb_placeholder" in params.resolve(p, "XLK")["strategies"]
    with pytest.raises(ValueError):
        params.approve(p, "groups.sectors.strategies.orb_placeholder", "agent:strategist", "2026-12-14")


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

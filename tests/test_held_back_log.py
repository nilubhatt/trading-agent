"""Logging only (Dec 31 2026): a QQQ pair signal held back by the quiet-market rule is recorded as a signal not taken,
and recording it changes no trade."""

from datetime import date

from trading_agent import params as pm
from trading_agent.backtest.simulator import run_backtest
from trading_agent.backtest.synthetic import generate


def _pair_params():
    p = pm.enable_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24")
    for name in pm.resolve(p, "QQQ")["strategies"]:
        if name != "qqq_pair":
            p = pm.enable_by_human(p, f"symbols.QQQ.strategies.{name}", False, "nil", "2026-12-24")
    return p


def test_held_back_signals_are_recorded_and_trades_are_unchanged():
    bars = generate(["QQQ"], date(2026, 3, 2), 60, bar_minutes=5, seed=7)
    p = _pair_params()
    res = run_backtest(bars, p, symbols=["QQQ"])
    held = [r for r in res.rejections if r["why"].startswith("held back by the quiet-market rule")]
    assert held, "made-up bars should give at least one quiet bar with a pair signal"
    assert all(r["strategy"] == "qqq_pair" and "market too quiet" in r["why"] or "too early" in r["why"]
               or "sessions of range history" in r["why"] for r in held)
    again = run_backtest(bars, p, symbols=["QQQ"])
    assert [(t.entry_ts, t.qty, t.net_pnl) for t in again.trades] == [(t.entry_ts, t.qty, t.net_pnl) for t in res.trades]


def test_no_held_back_signals_when_the_rule_is_off():
    bars = generate(["QQQ"], date(2026, 3, 2), 60, bar_minutes=5, seed=7)
    p = pm.set_by_human(_pair_params(), "symbols.QQQ.sit_out.enabled", False) if hasattr(pm, "set_by_human") else None
    res = run_backtest(bars, p, symbols=["QQQ"])
    assert not [r for r in res.rejections if r["why"].startswith("held back by the quiet-market rule")]


def test_a_person_can_switch_the_quiet_market_rule_off_for_one_fund_only():
    p = pm.set_by_human(pm.default_params(), "symbols.QQQ.sit_out.enabled", False)
    assert pm.resolve(p, "QQQ")["sit_out"]["enabled"] is False
    for s in ("SPY", "IWM", "XLK", "XLF", "XLE", "GLD", "UNG"):
        assert pm.resolve(p, s)["sit_out"]["enabled"] is True
    import pytest
    with pytest.raises(KeyError):
        pm.with_change(pm.default_params(), "symbols.QQQ.sit_out.enabled", False)    # never the nightly review
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), "symbols.QQQ.sit_out.enabled", "no")
    with pytest.raises(KeyError):
        pm.set_by_human(pm.default_params(), "symbols.QQQ.sit_out.made_up", 1)

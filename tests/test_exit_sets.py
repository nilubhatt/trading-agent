"""Exit rule sets for the exits test, and the human-only profit target."""
from datetime import date

import pytest

from trading_agent import lab
from trading_agent import params as P
from trading_agent.backtest.simulator import run_backtest
from trading_agent.backtest.synthetic import generate


def test_profit_target_is_off_by_default_and_human_only():
    assert P.default_params()["groups"]["equity_index"]["exits"]["target_r"] == 0.0
    with pytest.raises(KeyError):
        P.spec_for("groups.equity_index.exits.target_r")
    assert not any(p.endswith("exits.target_r") for p in P.allowed_paths())
    assert "groups.equity_index.exits.breakeven_trigger_usd" in P.allowed_paths()


def test_every_exit_set_is_valid_settings():
    for name, ov in lab.EXIT_SETS.items():
        p = lab.lab_params(P.default_params(), "sectors", "fib_pullback", exits=ov)
        P.validate(p)
        assert all(p["groups"]["sectors"]["exits"][k] == v for k, v in ov.items())
        assert p["groups"]["commodities"]["exits"] == P.default_params()["groups"]["commodities"]["exits"]
        assert name in lab.EXIT_SET_WORDS


def test_target_closes_winners_at_the_target_and_never_lets_one_run_far_past_it():
    bars = generate(["SPY", "QQQ", "IWM"], date(2025, 1, 2), 80, seed=4)
    syms = ["SPY", "QQQ", "IWM"]
    base = lab.lab_params(P.default_params(), "equity_index", "orb_placeholder")
    tgt = lab.lab_params(P.default_params(), "equity_index", "orb_placeholder", exits={"target_r": 1.0})
    a, b = run_backtest(bars, base, symbols=syms), run_backtest(bars, tgt, symbols=syms)
    hits = [t for t in b.trades if t.exit_reason == "profit target"]
    assert hits, "expected some trades to reach a $100 target on 80 days"
    # closed at the next open after a bar ended $100+ up: well short of a runaway winner
    assert all(t.net_pnl > 50 for t in hits)
    assert not any(t.exit_reason == "profit target" for t in a.trades)


def test_lab_screens_exit_sets_and_counts_them_as_trials():
    bars = generate(["SPY", "QQQ", "IWM"], date(2025, 1, 2), 40, seed=5)
    sets = {k: lab.EXIT_SETS[k] for k in ("current", "target_2x")}
    r = lab.run_group(bars, P.default_params(), "equity_index", ["ma_cross_trend"], random_runs=1,
                      replay_days=1, log=lambda *_: None, exit_sets=sets)
    s = r["strategies"]["ma_cross_trend"]
    assert s["exit_set"] in sets and set(s["exit_screen"]) == set(sets)
    assert r["n_trials"] == 4  # two exit sets + two neighbours
    text = lab.report([r], "x")
    assert "with new exit rules" in text and "target_2x" in text


def test_lab_can_run_one_fixed_exit_set():
    bars = generate(["SPY", "QQQ", "IWM"], date(2024, 1, 2), 30, seed=2)
    bars.sort(key=lambda b: (b.ts, b.symbol))
    r = lab.run_group(bars, P.default_params(), "equity_index", ["fib_pullback_trend"], random_runs=2,
                      replay_days=1, log=lambda *_: None, fixed_exits="late_wide_trail")
    s = r["strategies"]["fib_pullback_trend"]
    assert s["exit_set"] == "late_wide_trail" and not s["exit_screen"]
    assert "late_wide_trail" in lab.report([r], "2026-12-14")

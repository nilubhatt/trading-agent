"""Long-history validation ladder: walk-forward by year, random-entry benchmark, deflated Sharpe,
probability of backtest overfitting (CSCV), buy-and-hold, and the trial register."""

import json
import math
import random
from datetime import date

import pytest

from trading_agent import params as P
from trading_agent.backtest import synthetic
from trading_agent.review import ladder as L
from trading_agent.storage import LocalFileStore


def test_sharpe_and_moments_match_hand_calculation():
    r = [1.0, -1.0, 2.0, 0.0]
    m, sd = 0.5, math.sqrt(sum((x - 0.5) ** 2 for x in r) / 3)
    assert L.sharpe(r) == pytest.approx(m / sd)
    assert L.sharpe([0, 0, 0]) == 0.0


def test_deflated_sharpe_falls_as_more_variants_are_tried():
    rng = random.Random(1)
    r = [rng.gauss(0.08, 1.0) for _ in range(2500)]  # a real but small edge (annual Sharpe ~1.3)
    one = L.deflated_sharpe(r, n_trials=1)
    many = L.deflated_sharpe(r, n_trials=200, trial_sharpes=[rng.gauss(0, 0.03) for _ in range(200)])
    assert one > 0.99 and many < one
    noise = [rng.gauss(0, 1) for _ in range(2500)]
    assert L.deflated_sharpe(noise, n_trials=50, trial_sharpes=[rng.gauss(0, 0.03) for _ in range(50)]) < 0.95


def test_pbo_is_low_for_a_genuinely_better_config_and_high_for_noise():
    rng = random.Random(3)
    T = 1600
    good = [rng.gauss(0.3, 1) for _ in range(T)]
    others = [[rng.gauss(0, 1) for _ in range(T)] for _ in range(5)]
    assert L.pbo([good] + others, blocks=16) < 0.1
    vals = []
    for seed in range(6):
        rng = random.Random(100 + seed)
        vals.append(L.pbo([[rng.gauss(0, 1) for _ in range(T)] for _ in range(6)], blocks=16))
    assert sum(vals) / len(vals) > 0.3  # pure noise: about half the time the in-sample winner loses


def test_walk_forward_counts_yearly_folds_and_needs_the_latest():
    base = {"2016": 10, "2017": 10, "2018": 10, "2019": 10, "2020": 10}
    cand = {"2016": 20, "2017": 20, "2018": 20, "2019": 20, "2020": 5}
    wf = L.walk_forward_verdict(base, cand)
    assert wf["won"] == 4 and wf["folds"] == 5 and not wf["latest_won"] and not wf["passed"]
    cand["2020"] = 30
    assert L.walk_forward_verdict(base, cand)["passed"]
    cand.update({"2016": 0, "2017": 0})
    assert not L.walk_forward_verdict(base, cand)["passed"]  # 3 of 5 = 60% < 70%


def _bars(days=30, seed=5):
    return synthetic.generate(["SPY", "QQQ", "IWM"], date(2025, 11, 24), days, seed=seed)


def test_random_entry_runs_use_the_same_engine_exits_and_never_touch_the_registry():
    from trading_agent.strategies import registry
    prm = P.default_params()
    bars = _bars()
    out = L.random_entry_benchmark(bars, prm, ["SPY", "QQQ", "IWM"], candidate_net=0.0, runs=6, seed=1,
                                   trades_per_symbol_day=0.5)
    assert out["runs"] == 6 and len(out["nets"]) == 6 and len(set(out["nets"])) > 1
    assert 0.0 <= out["beaten_frac"] <= 1.0
    assert not registry.exists(L.RandomEntry.name)  # can never be enabled for live trading
    again = L.random_entry_benchmark(bars, prm, ["SPY", "QQQ", "IWM"], candidate_net=0.0, runs=6, seed=1,
                                     trades_per_symbol_day=0.5)
    assert again["nets"] == out["nets"]  # seeded: reproducible


def test_full_ladder_on_synthetic_history_gives_a_reasoned_verdict_and_logs_the_trial(tmp_path):
    files = LocalFileStore(tmp_path)
    prm = P.default_params()
    cand = P.with_change(prm, "groups.equity_index.strategies.orb_placeholder.params.stop_atr_mult", 2.0)
    bars = synthetic.generate(["SPY", "QQQ", "IWM"], date(2025, 10, 1), 80, seed=9)
    v = L.run_ladder(files, bars, prm, cand, group="equity_index", symbols=["SPY", "QQQ", "IWM"],
                     label="test: wider stop", random_runs=8, min_random_runs=8, min_folds=2, blocks=8)
    assert set(v["steps"]) >= {"walk_forward", "random_entry", "buy_and_hold", "deflated_sharpe", "pbo"}
    assert isinstance(v["passed"], bool) and v["reasons"] if not v["passed"] else True
    trials = [json.loads(l) for l in files.read(L.TRIALS_PATH).splitlines()]
    assert trials[-1]["group"] == "equity_index" and trials[-1]["label"] == "test: wider stop"
    assert trials[-1]["passed"] == v["passed"] and "sharpe_daily" in trials[-1]
    # a second trial in the same group counts toward the deflated Sharpe
    v2 = L.run_ladder(files, bars, prm, cand, group="equity_index", symbols=["SPY", "QQQ", "IWM"],
                      label="again", random_runs=8, min_random_runs=8, min_folds=2, blocks=8)
    assert v2["steps"]["deflated_sharpe"]["n_trials"] == 2


def test_too_few_random_runs_in_the_time_budget_fails_safe(tmp_path):
    files = LocalFileStore(tmp_path)
    prm = P.default_params()
    bars = _bars(20)
    v = L.run_ladder(files, bars, prm, prm, group="equity_index", symbols=["SPY", "QQQ", "IWM"], label="budget",
                     random_runs=200, min_random_runs=150, min_folds=1, blocks=4, time_budget_s=0.01)
    assert not v["passed"] and any("random" in r for r in v["reasons"])

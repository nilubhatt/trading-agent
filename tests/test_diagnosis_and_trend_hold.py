"""Diagnosis (research/diagnosis_test.py) and trend hold (research/trend_hold_test.py) run end to end on a random
walk; the cost switches put the real costs back afterwards; the detectable-edge bar rises with trials."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import diagnosis_test as dg
from trading_agent.research import exits_round_test as xr
from trading_agent.research import swing_trend_test as sw
from trading_agent.research import trend_hold_test as th
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_cost_switches_restore_the_real_costs():
    before = (xr.costs_for("QQQ"), sw.BORROW_DEFAULT, dict(sw.BORROW))
    with dg.costs(False, False, False):
        assert xr.costs_for("QQQ").half_spread == 0 and sw.costs_for("QQQ").stop_slippage_bps == 0
        assert xr.sell_fees(100.0, 100) == 0 and sw.BORROW_DEFAULT == 0
    assert (xr.costs_for("QQQ"), sw.BORROW_DEFAULT, dict(sw.BORROW)) == before


def test_more_trials_need_a_bigger_edge():
    a, b = dg.min_sharpe(1500, 1), dg.min_sharpe(1500, 3000)
    assert 0 < a < b


def test_both_run_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    bars = vol_shock_walk(sw.SYMS, date(2001, 1, 2), 300, seed=5)
    r = dg.run(bars, base)
    assert set(r["funds"]) == set(sw.SYMS) and "QQQ pair" in r["rules"]
    assert "Diagnosis" in dg.report(r, "x") and dg.trial_lines(r, "x") == ""
    t = th.run(bars, base, rw_days=260)
    assert set(t["configs"]) == {"H8", "HS", "H8+pair", "HS+pair"}
    assert "up-trend" in th.report(t, "x") and th.trial_lines(t, "x").count("\n") == 4

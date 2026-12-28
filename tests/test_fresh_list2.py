"""Fresh list 2 (research/fresh_list2_test.py): logs to the fresh trials file, quotes the old count, only trades long in
up-trends inside its windows, and runs end to end on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import fresh_list2_test as f2
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_counts_go_to_the_fresh_file():
    assert f2.TRIALS_FILE == tc.NEW_FILE != tc.OLD_FILE


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = f2.run(vol_shock_walk(f2.ALL_SYMS, date(2001, 1, 2), 320, seed=5), base)
    assert set(r["configs"]) == {"DW1", "DW2", "DW1+DW2"}
    assert r["n_old"] >= tc.OLD_COUNT_AT_RESET and r["n_new"] < r["n_old"]
    assert f2.trial_lines(r, "x").count("\n") == 3 and "Fresh list 2" in f2.report(r, "x")
    c = r["configs"]
    assert c["DW1+DW2"]["trades"] == c["DW1"]["trades"] + c["DW2"]["trades"]
    assert set(r["capacity_per_day_100k"]["SPY"]) == set(f2.WINDOWS)
    assert "$1000 trimmed at $100,000" in r["pair_sizes"]


def test_condition_needs_the_prior_up_trend():
    rows = [{"ok": True, "p": 9.0, "sma100": 10.0, "sma100_prev": 9.0}, {"d": None}]
    assert not f2.condition("DW1", rows, 1)
    rows[0]["p"] = 11.0
    assert f2.condition("DW1", rows, 1)


def test_half_share_pins_the_research_pair_at_50():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    b = f2.half_share(base)
    q = b.get("symbols", {}).get("QQQ", {}).get("strategies", {}).get("qqq_pair", {})
    assert q.get("params", {}).get("risk_share", 0.5) == 0.5


def test_sizing_correction_logs_no_trials():
    from trading_agent.research import fresh_list2_sizing_test as fs
    assert fs.trial_lines({}, "x") == ""

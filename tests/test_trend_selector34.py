"""Trend-day selector versions 3 and 4: fresh count and end-to-end runs on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import trend_selector3_test as t3
from trading_agent.research import trend_selector4_test as t4
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_counts_go_to_the_fresh_file():
    assert t3.TRIALS_FILE == t4.TRIALS_FILE == tc.NEW_FILE


def test_v3_runs_and_logs_two_trials():
    r = t3.run(vol_shock_walk(["SPY", "QQQ", "IWM"], date(2019, 6, 3), 520, seed=9), {})
    assert set(r["versions"]) == {"P", "N3", "P+N3"}
    assert t3.trial_lines(r, "x").count("\n") == 2 and "version 3" in t3.report(r, "x")


def test_v4_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = t4.run(vol_shock_walk(["SPY", "QQQ", "IWM"], date(2019, 6, 3), 520, seed=10), base, runs=5)
    assert set(r["configs"]) == {"TRADE", "CONTROL"}
    assert r["configs"]["TRADE"]["trades"] <= r["configs"]["CONTROL"]["trades"]
    assert t4.trial_lines(r, "x").count("\n") == 2 and "version 4" in t4.report(r, "x")

"""Trend-day selector version 2 (research/trend_selector2_test.py): fresh count, inputs grouped and timed, and an
end-to-end run on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import trend_selector2_test as t2
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_counts_go_to_the_fresh_file():
    assert t2.TRIALS_FILE == tc.NEW_FILE != tc.OLD_FILE


def test_groups_cover_every_input_once():
    cols = [c for g in t2.GROUPS.values() for c in g]
    assert len(cols) == len(set(cols))
    assert t2.VERSIONS["P+N+T"] == ["P", "N", "T"]


def test_auc():
    assert t2.auc([0.1, 0.9], [0, 1]) == 1.0 and t2.auc([0.9, 0.1], [0, 1]) == 0.0


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = t2.run(vol_shock_walk(t2.SYMS, date(2001, 1, 2), 300, seed=7), base, runs=5)
    assert set(r["configs"]) == {"TRADE", "CONTROL"}
    assert t2.trial_lines(r, "x").count("\n") == 7 and "version 2" in t2.report(r, "x")

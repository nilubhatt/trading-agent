"""Fresh list 1 (research/fresh_list1_test.py): logs to the fresh trials file, quotes the old count, and runs end
to end on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import fresh_list1_test as fl
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_counts_go_to_the_fresh_file():
    assert fl.TRIALS_FILE == tc.NEW_FILE != tc.OLD_FILE


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = fl.run(vol_shock_walk(fl.SYMS, date(2001, 1, 2), 300, seed=4), base, rw_days=260, with_pair=False)
    assert set(r["configs"]) == {"IM", "ON", "TOM", "ALL"}
    assert r["n_old"] >= tc.OLD_COUNT_AT_RESET and r["n_new"] < r["n_old"]
    assert fl.trial_lines(r, "x").count("\n") == 4 and "Fresh list 1" in fl.report(r, "x")
    tom = r["configs"]["TOM"]
    assert tom["trades"] > 0 and tom["short"]["trades"] == 0

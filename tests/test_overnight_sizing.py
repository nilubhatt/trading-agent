"""Overnight sizing (research/overnight_sizing_test.py): runs end to end on a random walk and logs 6 fresh trials."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import overnight_sizing_test as os_
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = os_.run(vol_shock_walk(os_.SYMS, date(2001, 1, 2), 300, seed=5), base)
    assert os_.TRIALS_FILE == tc.NEW_FILE
    assert set(r["sizes"]) == {"5000", "10000", "15000", "25000", "33000"}
    assert os_.trial_lines(r, "x").count("\n") == 6 and "how much to hold" in os_.report(r, "x")
    s5, s33 = r["sizes"]["5000"], r["sizes"]["33000"]
    assert s5["stress"]["crash_1987"] == -3000.0 and s33["stress"]["crash_1987"] < -ROOM if (ROOM := 5000) else True
    assert r["every_night"]["trades"] >= s5["trades"]

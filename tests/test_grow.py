"""Option 2 with sizes that grow with the account (research/grow_test.py)."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import grow_test as g
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_sizes():
    assert g.sizes("F", 150_000) == (33_333.0, 200.0, 100_000.0)
    assert g.sizes("G1", 150_000) == (50_000.0, 300.0, 150_000)
    assert g.sizes("G2", 150_000) == (33_333.0, 200.0, 100_000.0)
    assert g.sizes("G2", 90_000) == (30_000.0, 180.0, 90_000)


def test_runs_end_to_end():
    assert g.TRIALS_FILE == tc.NEW_FILE
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = g.run(vol_shock_walk(["SPY", "QQQ", "IWM"], date(2016, 1, 4), 300, seed=11), base)
    assert set(r["versions"]) == {"F", "G1", "G2"}
    assert g.trial_lines(r, "x").count("\n") == 2 and "grow with the account" in g.report(r, "x")

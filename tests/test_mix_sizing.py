"""Mix sizing (research/mix_sizing_test.py): runs end to end on a random walk, respects the room rule, logs 4 trials."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import mix_sizing_test as ms
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_runs_and_respects_the_room_rule():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = ms.run(vol_shock_walk(["SPY", "QQQ", "IWM"], date(2001, 1, 2), 400, seed=11), base)
    assert set(r["mixes"]) == set(ms.MIXES) and ms.trial_lines(r, "x").count("\n") == 4
    for v in r["mixes"].values():
        assert v["worst_drop"] >= -ms.MAX_DROP - 0.01 and v["worst_day"] >= -ms.MAX_DAY_LOSS - 0.01
        assert v["sizes"]["PAIR"] <= ms.MAX_PAIR_MULT + 1e-9
    assert "Best:" in ms.report(r, "x")

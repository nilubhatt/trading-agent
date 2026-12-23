"""Swing holds with the bigger trend (research/swing_trend_test.py): a session that opens beyond the stop exits at
that open, and the whole test runs end to end on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import swing_trend_test as sw
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


class _D:
    def __init__(self, o, h, l):
        self.o, self.h, self.l = o, h, l


def _row(day, o, h, l, c, p, slots_o, slots_h, slots_l):
    return {"day": day, "o": o, "h": h, "l": l, "c": c, "p": p, "atr": 1.0, "gap95": 0.01, "ok": True,
            "d": _D(slots_o, slots_h, slots_l)}


def test_gap_beyond_the_stop_fills_at_the_open():
    flat = lambda v: ([v] * 78, [v + 0.1] * 78, [v - 0.1] * 78)  # noqa: E731
    r0 = _row("2019-01-02", 100, 100.1, 99.9, 100, 100, *flat(100))
    gap = flat(96.0)                       # opens at 96, far below a 98 stop
    r1 = _row("2019-01-03", 96, 96.1, 95.9, 96, 96, *gap)
    rows = [r0, r1, r1, r1, r1, r1]
    t = sw.simulate("SPY", rows, 0, 1, "B")
    assert t["why"] == "gap" and abs(t["exit"] - 95.995) < 1e-6
    assert t["r"] < -1.5                   # lost about twice the planned risk


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = sw.run(vol_shock_walk(sw.SYMS, date(2001, 1, 2), 300, seed=3), base, rw_days=260)
    assert "together|plan" in r["configs"] and len(r["configs"]) == 8
    assert "Swing holds" in sw.report(r, "x")
    assert sw.trial_lines(r, "x").count("\n") == 8

"""Trend-day selector (research/trend_selector_test.py): fresh count, inputs known before the open, one bet split
across funds, and an end-to-end run on a random walk."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import trend_selector_test as ts
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_counts_go_to_the_fresh_file():
    assert ts.TRIALS_FILE == tc.NEW_FILE != tc.OLD_FILE


def test_strong_day_label():
    assert ts.strong({"o": 100.0, "c": 101.5, "h": 101.6, "l": 99.9}) == 1
    assert ts.strong({"o": 100.0, "c": 100.5, "h": 101.6, "l": 99.9}) == 0
    assert ts.strong({"o": 100.0, "c": 98.5, "h": 100.2, "l": 98.4}) == -1


def test_one_bet_split_across_funds():
    raw = [{"sym": s, "day": "2019-01-02", "year": "2019", "side": 1, "entry": 100.0, "exit": 101.0, "rps": 1.0}
           for s in ("SPY", "QQQ")]
    out = ts.size(raw)
    assert [t["qty"] for t in out] == [125, 125]


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = ts.run(vol_shock_walk(ts.SYMS, date(2001, 1, 2), 320, seed=6), base, runs=5)
    assert set(r["configs"]) == {"TRADE", "CONTROL"}
    assert r["n_new"] < r["n_old"]
    assert ts.trial_lines(r, "x").count("\n") == 6 and "trend-day selector" in ts.report(r, "x")

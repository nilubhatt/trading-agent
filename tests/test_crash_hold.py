"""Crash hold (research/crash_hold_test.py): runs end to end on a random walk, logs 4 fresh trials, and parses the
long-history sources from canned text (no network in tests)."""

import json
from datetime import date
from pathlib import Path

from trading_agent.research import crash_hold_test as ch
from trading_agent.research import trial_count as tc
from trading_agent.research.chop_test import vol_shock_walk

ROOT = Path(__file__).resolve().parents[1]


def test_runs_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    r = ch.run(vol_shock_walk(ch.SYMS, date(2001, 1, 2), 400, seed=7), base, fetch=False)
    assert ch.TRIALS_FILE == tc.NEW_FILE
    assert set(r["versions"]) == {"base", "CR1", "CR2"}
    assert ch.trial_lines(r, "x").count("\n") == 4 and "bad overnight fall" in ch.report(r, "x")
    b = r["versions"]["base"]
    assert b["exits"]["open"] == b["bad_n"]
    for v in ("CR1", "CR2"):
        assert r["versions"][v]["bad_n"] == b["bad_n"]


def test_long_history_parsing_and_cutoff():
    days = [f"{2014 + k // 300}-{1 + (k // 25) % 12:02d}-{1 + k % 25:02d}" for k in range(700)]
    csv_txt = "Date,Open,High,Low,Close,Volume\n" + "".join(f"{d},{100 + k % 7},1,1,{100 + k % 5},1\n" for k, d in enumerate(days))
    rows = ch.fetch_daily("SPY", get=lambda url: csv_txt)
    assert rows and all(d < ch.LONG_END for d, _, _ in rows)

    def nothing(url):
        raise OSError("no network")
    assert ch.fetch_daily("SPY", get=nothing) == []

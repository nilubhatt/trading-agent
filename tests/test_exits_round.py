"""Exits round 1 (research/exits_round_test.py): the exit simulator's stop, target, breakeven, time and
no-stop rules; the walk-forward pick uses only earlier years; the whole run works end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.models import Bar
from trading_agent.research import exits_round_test as xr
from trading_agent.research.days import build_days

ROOT = Path(__file__).resolve().parents[1]


def _day(rows):
    d = _days(1, date(2019, 10, 1))[0]
    rows = rows + [(rows[-1][3],) * 4] * (78 - len(rows))
    return build_days(_bars(d, rows))["SPY"][0]


def test_stop_target_and_same_bar_rule():
    up = [(100, 100.2, 99.9, 100.1)] + [(100.1 + k * 0.1, 100.3 + k * 0.1, 100.0 + k * 0.1, 100.2 + k * 0.1) for k in range(20)]
    d = _day(up)
    r = xr.simulate(d, 0, 1, 0.5, (1.0, 1.0, False, None))
    assert r["why"] == "target" and r["net"] > 0
    down = [(100, 100.1, 99.0, 99.2)] + [(99.2, 99.3, 99.1, 99.2)] * 5
    r = xr.simulate(_day(down), 0, 1, 0.5, (1.0, 1.0, False, None))
    assert r["why"] == "stop" and r["net"] < 0
    both = [(100, 101.0, 99.0, 100.0)] * 3
    assert xr.simulate(_day(both), 0, 1, 0.5, (1.0, 1.0, False, None))["why"] == "stop"


def test_breakeven_time_and_no_stop():
    rows = [(100, 100.1, 99.95, 100.0), (100.0, 100.6, 99.95, 100.5), (100.5, 100.55, 99.8, 99.9)] + \
           [(99.9, 99.95, 99.0, 99.1)] * 3
    d = _day(rows)
    r = xr.simulate(d, 0, 1, 0.5, (1.0, 2.0, True, None))
    assert r["why"] == "stop" and abs(r["net"]) < 5      # out near the entry, not at -1R
    assert xr.simulate(d, 0, 1, 0.5, (1.0, 2.0, False, 2))["why"] == "time"
    assert xr.simulate(d, 0, 1, 0.5, xr.B9A_OWN)["why"] == "flat by the close"


def test_walk_forward_uses_only_earlier_years():
    t = lambda y, n: {"exit_day": f"{y}-06-01", "net": n}
    by_pair = {p: [] for p in xr.PAIRS}
    by_pair["E1"] = [t("2016", 100), t("2017", 100), t("2018", 100), t("2019", -500)]
    by_pair["E2"] = [t("2016", 50), t("2019", 900)]
    picks, oos = xr.walk_forward(by_pair, ["2016", "2017", "2018", "2019"])
    assert picks["2019"]["pair"] == "E1" and sum(x["net"] for x in oos) == -500


def test_run_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(30, date(2019, 10, 1))
    spy = [b for d in days for b in _flat(d)]
    bars = [Bar(b.ts, s, b.open, b.high, b.low, b.close, b.volume) for s in ("SPY", "QQQ") for b in spy]
    r = xr.run(bars, base, rw_days=30)
    assert {"NBB", "B9A"} <= set(r["sets"])
    assert "Exits round 1" in xr.report(r, "2026-12-22")
    assert xr.trial_lines(r, "x").count("\n") == 2 * (len(xr.PAIRS) + 1)

"""QQQ pair (research/qqq_pair_test.py): one position at a time, same-bar agreement makes one trade,
a same-bar clash makes none, and the run works end to end."""

import json
from datetime import date
from pathlib import Path

from test_early_extreme import _bars, _days, _flat

from trading_agent.models import Bar
from trading_agent.research import qqq_pair_test as qp
from trading_agent.research.days import build_days

ROOT = Path(__file__).resolve().parents[1]


def _idx(n=1):
    days = _days(n, date(2019, 10, 1))
    bars = [Bar(b.ts, "QQQ", b.open, b.high, b.low, b.close, b.volume) for d in days for b in _flat(d)]
    by = build_days(bars)
    return days, {(d.symbol, d.day): d for d in by["QQQ"]}


def _e(day, slot, side, part):
    return {"sym": "QQQ", "day": day.isoformat(), "slot": slot, "side": side, "R": 1.0, "part": part}


def test_one_position_at_a_time_and_same_bar_rules():
    days, idx = _idx()
    d = days[0]
    trades, st = qp.combine([_e(d, 10, 1, "NB")], [_e(d, 12, -1, "BH")], idx)
    assert len(trades) == 1 and trades[0]["part"] == "NB" and st["skipped_open"]["BH"] == 1
    trades, st = qp.combine([_e(d, 12, 1, "NB")], [_e(d, 12, 1, "BH")], idx)
    assert len(trades) == 1 and trades[0]["part"] == "NB" and st["same_bar_agree"] == 1
    trades, st = qp.combine([_e(d, 12, 1, "NB")], [_e(d, 12, -1, "BH")], idx)
    assert trades == [] and st["same_bar_clash"] == 1


def test_run_end_to_end():
    base = json.loads((ROOT / "config" / "params.json").read_text())
    days = _days(30, date(2019, 10, 1))
    bars = [Bar(b.ts, "QQQ", b.open, b.high, b.low, b.close, b.volume) for d in days for b in _flat(d)]
    r = qp.run(bars, base, rw_days=30)
    assert "beats_each_alone" in r["checks"]
    assert "QQQ pair" in qp.report(r, "2026-12-22")
    assert qp.trial_lines(r, "x").count("\n") == 1

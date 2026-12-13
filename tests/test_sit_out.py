"""Nil's rule: sit out quiet markets. No trades on a quiet day is a valid result."""

import json
from datetime import date, datetime, timedelta, timezone

import pytest

from trading_agent import params, sit_out
from trading_agent.backtest.synthetic import generate
from trading_agent.engine import Engine
from trading_agent.guardrails import GuardState, RiskGuard
from trading_agent.report import daily
from trading_agent.review import discipline
from trading_agent.storage import LocalFileStore

CFG = sit_out.defaults()


def test_normal_pace_trades_and_quiet_pace_sits_out():
    hist = [2.0] * 10
    # 97.5 minutes in: a normal day would have covered 2.0 * sqrt(0.25) = 1.0
    ok, why, pace = sit_out.check(CFG, hist, 1.0, 97.5)
    assert ok and pace == pytest.approx(1.0)
    ok, why, pace = sit_out.check(CFG, hist, 0.5, 97.5)
    assert not ok and "too quiet" in why and pace == pytest.approx(0.5)


def test_sits_out_early_and_without_history():
    assert not sit_out.check(CFG, [2.0] * 10, 5.0, 10)[0]          # first 15 minutes
    ok, why, _ = sit_out.check(CFG, [2.0] * 3, 5.0, 60)
    assert not ok and "history" in why


def test_bias_can_only_tighten():
    hist = [2.0] * 10
    assert sit_out.check(CFG, hist, 0.8, 97.5, bias_floor=0.5)[0]        # floor below min_pace: no effect
    assert not sit_out.check(CFG, hist, 0.8, 97.5, bias_floor=0.9)[0]    # stricter floor applies


def test_review_cannot_change_sit_out_settings():
    with pytest.raises(KeyError):
        params.spec_for("groups.equity_index.sit_out.min_pace")
    assert not any(".sit_out." in p for p in params.allowed_paths())
    with pytest.raises(KeyError):
        params.with_change(params.default_params(), "groups.sectors.sit_out.enabled", False)


def test_old_settings_file_gets_defaults_without_resign():
    p = params.default_params()
    for g in p["groups"].values():
        g.pop("sit_out")
    merged = params.merged(p)
    assert params.resolve(merged, "SPY")["sit_out"] == CFG


def test_daily_ranges_use_regular_session_only():
    bars = generate(["SPY"], date(2026, 6, 1), 3, bar_minutes=5, seed=3)
    r = sit_out.daily_ranges(bars)["SPY"]
    assert len(r) == 3 and all(x > 0 for x in r)


def _engine_day(quiet: bool):
    eng = Engine(params.default_params(), RiskGuard(GuardState(high_water_mark=100_000)), bar_minutes=5)
    for b in generate(eng.symbols, date(2026, 6, 3), 1, bar_minutes=5, seed=9):
        eng.atr[b.symbol].update(b.high, b.low, b.close)
    eng.start_day("2026-06-04", 100_000)
    eng.seed_ranges({s: [1000.0 if quiet else 0.01] * 10 for s in eng.symbols})
    bars = [b for b in generate(eng.symbols, date(2026, 6, 4), 1, bar_minutes=5, seed=4)]
    for b in bars:
        for a in eng.on_bar(b, 100_000):
            if a.__class__.__name__ == "EnterAction":
                eng.on_entry_fill(a.symbol, b.close, a.qty, b.ts)
    return eng


def test_quiet_day_makes_no_trades_and_says_why():
    eng = _engine_day(quiet=True)
    assert not eng.open_trades and not eng.closed
    summary = eng.movement_summary()
    assert all(m["status"] == "sat out" and "too quiet" in m["reason"] for m in summary.values())


def test_moving_day_is_active():
    eng = _engine_day(quiet=False)
    assert all(m["status"] == "active" for m in eng.movement_summary().values())


def test_report_and_discipline_treat_sitting_out_as_fine(tmp_path):
    files = LocalFileStore(tmp_path)
    day = "2026-06-04"
    files.write(f"data/trades/{day}.json", "[]", "t")
    files.write(f"data/movement/{day}.json", json.dumps(
        {s: {"status": "sat out", "reason": "market too quiet: moving at 40% of a normal day's pace, needs 75%",
             "best_pace": 0.4} for s in ("SPY", "QQQ")}), "m")
    audit = discipline.audit_day(files, day, params.default_params())
    assert audit["sat_out"]["all"] and "sat_out" not in audit["flags"]
    text = daily.build(files, day)["text"]
    assert "Sat out: market too quiet" in text
    assert "SPY sat out: market too quiet" in text
    assert "not a miss" in "\n".join(discipline.summary_lines(audit))

"""Choppy-day sit-out filter (Nil, Dec 17 2026): chop.py and its hook in the engine."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as B

from trading_agent import chop
from trading_agent import params as P
from trading_agent.backtest import synthetic
from trading_agent.backtest.simulator import run_backtest
from trading_agent.universe import UNIVERSE

CFG = {**{k: s.default for k, s in P.SIT_OUT_PARAM_SPACE.items()}, "chop_filter": True}


def _bars(closes, start=100.0, wick=0.05):
    out, prev = [], start
    for c in closes:
        out.append(B(open=prev, high=max(prev, c) + wick, low=min(prev, c) - wick, close=c))
        prev = c
    return out


UP = _bars([100.4, 100.9, 101.2, 101.1, 101.6, 102.0, 102.3, 102.2, 102.8])
CHOP = _bars([101.0, 99.2, 100.8, 99.0, 101.1, 99.3, 100.9, 99.4, 100.2])


def test_measure_one_way_and_choppy():
    up, ch = chop.measure(UP), chop.measure(CHOP)
    assert up["direction"] == "up" and up["efficiency"] > 0.7 and up["outer_third"] and up["mid_crosses"] == 0
    assert ch["efficiency"] < 0.1 and ch["mid_crosses"] >= 5


def test_ordinary_day_is_left_alone():
    ok, _, label = chop.check(CFG, 1.2, CHOP)
    assert ok and label == chop.ORDINARY


def test_wild_choppy_day_sits_out_and_one_way_day_trades():
    ok, why, label = chop.check(CFG, 2.0, CHOP)
    assert not ok and label == chop.CHOPPY and "choppy" in why
    ok, _, label = chop.check(CFG, 2.0, UP)
    assert ok and label == chop.ONE_WAY


def test_wild_day_too_early_to_tell():
    ok, _, label = chop.check(CFG, 2.5, UP[:3])
    assert not ok and label == chop.TOO_EARLY


def test_with_the_move_only_variant():
    cfg = {**CFG, "wild_trend_with_only": True}
    assert chop.check(cfg, 2.0, UP, side_sign=1)[0]
    assert not chop.check(cfg, 2.0, UP, side_sign=-1)[0]


def test_filter_off_by_default_and_human_only():
    assert P.SIT_OUT_PARAM_SPACE["chop_filter"].default is False
    assert chop.check({**CFG, "chop_filter": False}, 3.0, CHOP)[0]
    p = P.merged(P.default_params()) if hasattr(P, "default_params") else None
    if p is not None:
        for g in p["groups"].values():
            assert g["sit_out"]["chop_filter"] is False


def test_engine_filter_only_removes_entries():
    """Switched on, the filter can only take trades away: never adds one, never changes the gate."""
    bars = synthetic.generate(list(UNIVERSE), date(2026, 1, 5), 25, seed=5)
    base = P.merged(P.default_params()) if hasattr(P, "default_params") else None
    if base is None:
        import json
        from pathlib import Path
        base = P.merged(json.loads((Path(__file__).resolve().parents[1] / "config/params.json").read_text()))
    for g in base["groups"].values():
        for name, st in g["strategies"].items():
            st["enabled"] = name == "orb_placeholder"
    import copy
    on = copy.deepcopy(base)
    for g in on["groups"].values():
        g["sit_out"].update({"chop_filter": True, "wild_pace": 1.0})
    r_off, r_on = run_backtest(bars, base), run_backtest(bars, on)
    assert len(r_on.trades) <= len(r_off.trades)
    assert any("wild" in str(x) for x in r_on.rejections) or len(r_on.trades) == len(r_off.trades)


def test_range_profile_compares_same_time_of_day():
    prof = chop.RangeProfile()
    for _ in range(6):
        prof.start_day()
        for k in range(10):
            prof.update(k, 100 + 0.1 * (k + 1), 100.0)
    prof.start_day()
    prof.update(0, 100.3, 100.0)  # 3x the usual first-bar range
    assert prof.ratio(0, 10, 5) == 3.0
    prof.update(2, 100.3, 100.0)  # bar 1 missing: carried forward; by bar 2 usual is 0.3
    assert prof.ratio(2, 10, 5) == 1.0
    assert chop.RangeProfile().ratio(0, 10, 5) is None


def test_profiles_from_bars_matches_engine_updates():
    bars = synthetic.generate(["SPY"], date(2026, 1, 5), 3, seed=3)
    paths = chop.profiles_from_bars(bars)["SPY"]
    assert len(paths) == 3 and len(paths[0]) == 78
    assert all(paths[0][i] <= paths[0][i + 1] for i in range(77))


def test_history_test_runs_end_to_end_on_a_small_random_walk():
    import json
    from pathlib import Path
    from trading_agent.research import chop_test as ct
    base = json.loads((Path(__file__).resolve().parents[1] / "config/params.json").read_text())
    bars = ct.vol_shock_walk(list(UNIVERSE), date(2016, 1, 4), 40, seed=2)
    r = ct.run(bars, base, rw_days=30)
    md = ct.report(r, "test")
    assert "## Verdict" in md and set(r["verdict"]) == {"all", "equity_index", "sectors", "commodities"}
    assert r["wild_rejections"]["off"] == 0

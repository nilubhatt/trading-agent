"""Combined desk v1 (knowledge-base/strategies/combined_desk/README.md): kind of day, selector, checks."""

import copy
import json
from datetime import date
from pathlib import Path

import pytest

from trading_agent import day_kind as dk
from trading_agent import params as params_mod
from trading_agent import rulebook
from trading_agent.backtest.synthetic import generate
from trading_agent.research import combined_desk as cd

ROOT = Path(__file__).resolve().parents[1]


def _cfg() -> dict:
    return cd.load_config((ROOT / cd.CONFIG).read_text())


def _base() -> dict:
    return json.loads((ROOT / "config/params.json").read_text())


def _flat(n, price=100.0, rng=2.0):
    """n quiet sessions: open=close=price, range rng."""
    return [dk.Session(f"d{i:03d}", price, price + rng / 2, price - rng / 2, price) for i in range(n)]


def test_kind_needs_history():
    assert dk.classify(dk.facts(_flat(10), 100.0), False) is None
    assert dk.spy_shock(_flat(10), 100.0) is None


def test_kinds_in_order():
    prior = _flat(30)
    f = dk.facts(prior, 100.0)
    assert dk.classify(f, True) == "shock"
    # equal ranges every day -> yesterday ties the 7-day low range -> NR7 -> trend_likely
    assert f["nr7"] and dk.classify(f, False) == "trend_likely"
    # make yesterday a wide up trend day: range_likely on a quiet open
    wide = prior[:-1] + [dk.Session("y", 99.0, 103.0, 98.9, 102.9)]
    f2 = dk.facts(wide, 102.9)
    assert f2["trend_day"] and f2["wide_day"] and not f2["nr7"] and not f2["inside"]
    assert dk.classify(f2, False) == "range_likely"
    # same day with a big gap: trend_likely wins over range_likely
    assert dk.classify(dk.facts(wide, 105.0), False) == "trend_likely"
    # yesterday ordinary (not NR7, not inside, not trend, not wide) and a small gap: neutral
    plain = prior[:-2] + [dk.Session("a", 100, 101.0, 99.0, 100), dk.Session("b", 100.0, 101.8, 99.4, 100.3)]
    f3 = dk.facts(plain, 100.5)
    assert not (f3["nr7"] or f3["inside"] or f3["trend_day"] or f3["wide_day"])
    assert dk.classify(f3, False) == "neutral"


def test_spy_shock_rules():
    prior = _flat(25)
    assert dk.spy_shock(prior, 101.6) is True          # 1.6% gap
    assert dk.spy_shock(prior, 100.5) is False
    big = prior[:-1] + [dk.Session("y", 100, 103, 97.5, 100)]  # 5.5 vs 2.0 average range
    assert dk.spy_shock(big, 100.0) is True


def test_config_is_checked():
    cfg = _cfg()
    assert [p["strategy"] for p in cfg["parts"]] == ["noise_band_breakout", "trend_repeat", "h2_trend_pullback",
                                                     "early_extreme_reversal"]
    bad = copy.deepcopy(cfg)
    bad["selector"][0]["allow"] = ["orb_placeholder"]
    with pytest.raises(ValueError):
        cd.load_config(json.dumps(bad))
    bad = copy.deepcopy(cfg)
    bad["parts"][0]["strategy"] = "no_such_rule"
    with pytest.raises(ValueError):
        cd.load_config(json.dumps(bad))


def test_params_and_rulebook():
    cfg = _cfg()
    names = [p["strategy"] for p in cfg["parts"]]
    p = cd.desk_params(_base(), cfg, names, cfg["exit_sets"]["pct"], 100_000)
    assert set(params_mod.resolve(p, "SPY")["strategies"]) == set(names)
    assert set(params_mod.resolve(p, "IWM")["strategies"]) == set(names) - {"noise_band_breakout"}
    assert params_mod.resolve(p, "XLK")["strategies"] == {}
    assert p["account"]["risk_per_trade_usd"] == 50.0
    assert params_mod.resolve(p, "SPY")["exits"]["target_r"] == 2.0
    rb = cd.desk_rulebook(cfg, names, True)
    rulebook.validate(rb, p)
    assert cd.desk_rulebook(cfg, names, False) is None
    # leave early-extreme out: the range_likely row then blocks instead of naming a strategy that is off
    loo = [n for n in names if n != "early_extreme_reversal"]
    p2 = cd.desk_params(_base(), cfg, loo, cfg["exit_sets"]["open"], 10_000)
    rb2 = cd.desk_rulebook(cfg, loo, True)
    rulebook.validate(rb2, p2)
    row = next(r for r in rb2["groups"]["equity_index"]["rows"] if r["id"] == "kind-range_likely")
    assert row.get("block") is True
    assert p2["account"]["risk_per_trade_usd"] == 5.0 and p2["account"]["max_notional_per_trade"] == 10_000


def test_fomc_events():
    assert cd.fomc_events("2016-01-27")[0]["time"] == "14:00"
    assert cd.fomc_events("2016-01-28") == []


def test_bar_checks_catch_bad_fills():
    from trading_agent.models import Bar
    from datetime import datetime, timezone
    ts = datetime(2019, 3, 4, 15, 0, tzinfo=timezone.utc)
    bar = Bar(ts, "SPY", 280.0, 281.0, 279.0, 280.5, 1000)
    good = {"sym": "SPY", "strategy": "x", "entry_ts": ts.isoformat(), "exit_ts": ts.isoformat(),
            "entry_price": 280.01, "exit_price": 279.0, "risk": 10.0, "exit_reason": "stop loss", "net": -10.0}
    at = {("SPY", ts.isoformat()): bar}
    assert cd.bar_checks([good], at) == []
    assert len(cd.bar_checks([{**good, "entry_price": 283.0}], at)) == 1
    assert len(cd.bar_checks([{**good, "risk": 0.0}], at)) == 1
    assert len(cd.bar_checks([{**good, "net": 4.0}], at)) == 1


def test_small_run_obeys_the_selector():
    cfg = _cfg()
    cfg["exit_sets"] = {"pct": cfg["exit_sets"]["pct"]}
    bars = generate(cfg["symbols"], date(2019, 1, 2), 45, seed=4)
    r = cd.run(bars, _base(), cfg, workers=1, rw_days=30)
    assert set(r["verdict"]) == {"desk_pct"}
    v = r["verdict"]["desk_pct"]
    assert set(v["checks"]) >= {"net", "years", "beat_random", "pbo", "deflated_sharpe", "no_year_over_half",
                                "random_walk_gate", "mix_adds", "clean"}
    assert v["problem_count"] == 0
    assert "loo_noise_band_pct" in r["runs"] and "part_early_extreme_pct" in r["runs"] and "small_pct" in r["runs"]
    # every desk trade was allowed on its ETF's kind of day; nothing traded before a kind was known
    allowed = {row["kind"]: set(row["allow"]) for row in cfg["selector"]}
    kinds = dk.kinds_by_day(dk.sessions_from_bars(bars), cfg["symbols"])
    desk = cd.run_job({"name": "desk_pct", "strategies": [p["strategy"] for p in cfg["parts"]], "exits": "pct",
                       "selector": True, "equity": 100_000.0})
    for t in desk["trades"]:
        k = kinds.get(t["day"], {}).get(t["sym"])
        assert k is not None and t["strategy"] in allowed[k], t
    assert "report" not in r
    md = cd.report(r, "test")
    assert "Combined desk desk-v1" in md and "SPY buy-and-hold" in md
    assert cd.trial_lines(r, "test").count("\n") == len(r["family"])

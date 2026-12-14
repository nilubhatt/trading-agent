"""The strategy lab: tests a strategy alone, in memory, without touching the settings."""
import copy
import json
from datetime import date

from trading_agent import lab
from trading_agent import params as P
from trading_agent.backtest.synthetic import generate


def test_lab_params_enable_only_the_candidate_and_leave_base_alone():
    base = P.default_params()
    before = copy.deepcopy(base)
    p = lab.lab_params(base, "sectors", "fib_pullback", {"impulse_atr": 6.0})
    assert base == before
    for g, body in p["groups"].items():
        on = [n for n, c in body["strategies"].items() if c.get("enabled")]
        assert on == (["fib_pullback"] if g == "sectors" else [])
    r = P.resolve(p, "XLK")
    assert list(r["strategies"]) == ["fib_pullback"] and r["strategies"]["fib_pullback"]["impulse_atr"] == 6.0
    assert P.resolve(p, "SPY")["strategies"] == {}


def test_run_group_reports_every_check_and_is_honest_about_failures(tmp_path):
    bars = generate(["SPY", "QQQ", "IWM"], date(2024, 1, 2), 60, seed=5) + \
        generate(["SPY", "QQQ", "IWM"], date(2025, 1, 2), 60, seed=6)
    bars.sort(key=lambda b: (b.ts, b.symbol))
    r = lab.run_group(bars, P.default_params(), "equity_index", ["ma_cross_trend"], random_runs=2,
                      min_random_runs=200, replay_days=2, log=lambda *_: None)
    s = r["strategies"]["ma_cross_trend"]
    for k in ("years_positive", "walk_forward_vs_placeholder", "random", "deflated_sharpe", "pbo", "replay"):
        assert k in s
    assert set(s["main"]["years"]) == {"2024", "2025"}
    assert s["replay"]["identical"] == s["replay"]["sessions"] == 2
    assert not s["passed"] and any("random-entry test ran 2 of 200" in x for x in s["reasons"])
    f = tmp_path / "equity_index.json"
    f.write_text(json.dumps(r, default=str))
    md = lab.combine([str(f)], str(tmp_path / "out"), "2026-12-14")
    text = open(md).read()
    assert "No strategy passed every test" in text and "ma_cross_trend" in text and "orb_placeholder" in text


def test_a_crashing_strategy_is_reported_and_the_rest_still_run(monkeypatch):
    bars = generate(["SPY", "QQQ", "IWM"], date(2025, 1, 2), 30, seed=5)
    real = lab.lab_params

    def boom(base, group, name, overrides=None, exits=None):
        if name == "fib_pullback":
            raise TypeError("boom")
        return real(base, group, name, overrides, exits=exits)

    monkeypatch.setattr(lab, "lab_params", boom)
    r = lab.run_group(bars, P.default_params(), "equity_index", ["fib_pullback", "ma_cross_trend"], random_runs=1,
                      replay_days=1, log=lambda *_: None)
    assert "boom" in r["errors"]["fib_pullback"] and "ma_cross_trend" in r["strategies"]
    assert "crashed in the test" in lab.report([r], "x")

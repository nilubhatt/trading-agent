"""The QQQ pair's risk share: a setting only a named person can raise (sign-params --set), default $50 as today."""

import json
import subprocess
import sys

import pytest

from trading_agent import params as pm
from trading_agent.strategies import registry

PATH = "symbols.QQQ.strategies.qqq_pair.params.risk_share"


def test_default_is_half_the_budget_as_today():
    cls = registry.get("qqq_pair")
    assert cls.param_space["risk_share"].default == 0.5 == cls.risk_mult


def test_review_may_not_touch_it():
    assert not any(p.endswith("qqq_pair.params.risk_share") for p in pm.allowed_paths())
    with pytest.raises(KeyError):
        pm.with_change(pm.default_params(), PATH, 1.0)


def test_a_person_can_set_it_within_range():
    p = pm.set_by_human(pm.default_params(), PATH, 1.0)
    assert pm.get_path(p, PATH) == 1.0
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), PATH, 2.5)   # never more than twice the account's budget


def test_engine_sizes_the_pair_from_the_signed_share(monkeypatch):
    from trading_agent.engine import Engine
    from trading_agent.guardrails import GuardState, RiskGuard
    p = pm.enable_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24")
    sizes = {}
    for share in (0.5, 1.0):
        q = pm.set_by_human(p, PATH, share)
        eng = Engine(q, RiskGuard(GuardState(high_water_mark=100_000.0)), bar_minutes=5)
        strat = next(s for s in eng.strategies["QQQ"] if s.name == "qqq_pair")
        sizes[share] = strat.p["risk_share"]
    assert sizes == {0.5: 0.5, 1.0: 1.0}


def test_sign_params_dry_run_shows_the_change(tmp_path):
    f = tmp_path / "params.json"
    f.write_text(pm.dumps(pm.default_params()))
    out = subprocess.run([sys.executable, "-m", "trading_agent", "sign-params", "--who", "nil", "--params", str(f),
                          "--set", f"{PATH}=1.0", "--dry-run", "--repo", str(tmp_path)],
                         capture_output=True, text=True, env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"})
    assert "risk_share: None -> 1.0" in out.stdout and "nothing signed" in out.stdout, out.stdout + out.stderr
    assert not (tmp_path / "config" / "params.sig").exists()


def test_set_refuses_nan_and_on_off_paths():
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), PATH, float("nan"))
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), "account.min_stop_atr", float("inf"))
    with pytest.raises(KeyError):
        pm.set_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair.enabled", True)


def test_the_pair_trades_about_four_times_the_shares_at_200():
    from datetime import date

    from trading_agent.backtest.simulator import run_backtest
    from trading_agent.backtest.synthetic import generate

    bars = generate(["QQQ"], date(2026, 3, 2), 40, bar_minutes=5, seed=7)
    p = pm.enable_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24")
    for name in pm.resolve(p, "QQQ")["strategies"]:
        if name != "qqq_pair":
            p = pm.enable_by_human(p, f"symbols.QQQ.strategies.{name}", False, "nil", "2026-12-24")
    half = run_backtest(bars, p, symbols=["QQQ"]).trades
    big = pm.set_by_human(pm.set_by_human(p, PATH, 2.0), "account.max_notional_per_trade", 100_000)
    full = run_backtest(bars, big, symbols=["QQQ"]).trades
    trimmed = run_backtest(bars, pm.set_by_human(p, PATH, 2.0), symbols=["QQQ"]).trades   # $50,000 cap trims
    assert half and full
    ratio = sum(t.qty for t in full) / sum(t.qty for t in half)
    assert 3.4 < ratio < 4.4, ratio
    assert sum(t.qty for t in trimmed) < sum(t.qty for t in full)


def test_gate_lets_only_the_pair_reach_200():
    from datetime import datetime, timezone

    from trading_agent.engine import Engine
    from trading_agent.guardrails import RiskGuard
    from trading_agent.models import EnterAction, Side
    from trading_agent.risk_gate import RiskGate

    ts = datetime(2026, 12, 14, 16, 0, tzinfo=timezone.utc)
    p = pm.enable_by_human(pm.default_params(), "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24")
    p = pm.set_by_human(p, PATH, 2.0)
    eng = Engine(p, RiskGuard.fresh(100_000))
    eng.start_day("2026-12-14", 100_000)
    eng.last_equity = 100_000
    gate = RiskGate(p)
    # 100 shares, $1.95 stop distance: about $200 at risk with costs
    pair = EnterAction("QQQ", Side.LONG, 100, 518.0, "qqq_pair", "t")
    assert gate.check(pair, ts=ts, price=520.0, engine=eng).allowed
    other = EnterAction("SPY", Side.LONG, 100, 598.0, "orb_placeholder", "t")
    assert not gate.check(other, ts=ts, price=600.0, engine=eng).allowed          # still capped at $105
    huge = EnterAction("QQQ", Side.LONG, 120, 518.0, "qqq_pair", "t")
    assert not gate.check(huge, ts=ts, price=520.0, engine=eng).allowed           # over $210


def test_other_trades_keep_the_150_cap_and_pair_shrinks_not_refused_at_higher_account_risk():
    from datetime import datetime, timezone

    from trading_agent import guardrails
    from trading_agent.engine import Engine
    from trading_agent.guardrails import RiskGuard
    from trading_agent.models import EnterAction, Side
    from trading_agent.risk_gate import RiskGate

    ts = datetime(2026, 12, 14, 16, 0, tzinfo=timezone.utc)
    p = pm.set_by_human(pm.default_params(), "account.risk_per_trade_usd", 150)
    gate = RiskGate(p)
    eng = Engine(p, RiskGuard.fresh(100_000))
    eng.start_day("2026-12-14", 100_000)
    eng.last_equity = 100_000
    spy = EnterAction("SPY", Side.LONG, 100, 598.4, "orb_placeholder", "t")      # about $157 at risk
    assert not gate.check(spy, ts=ts, price=600.0, engine=eng).allowed            # $150 hard cap still holds
    assert guardrails.HARD_MAX_RISK_PER_TRADE_USD == 150.0
    q = pm.set_by_human(pm.enable_by_human(p, "symbols.QQQ.strategies.qqq_pair", True, "nil", "2026-12-24"), PATH, 2.0)
    eng2 = Engine(q, RiskGuard.fresh(100_000))
    strat = next(s for s in eng2.strategies["QQQ"] if s.name == "qqq_pair")
    assert eng2._signed_share("QQQ", "qqq_pair") == 2.0 and strat.p["risk_share"] == 2.0

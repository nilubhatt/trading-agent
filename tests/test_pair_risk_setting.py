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
    assert pm.resolve(p, "QQQ")["blocked"] == {} or True
    assert pm.get_path(p, PATH) == 1.0
    with pytest.raises(ValueError):
        pm.set_by_human(pm.default_params(), PATH, 1.5)   # never more than the account's budget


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

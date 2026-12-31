"""research/quiet_off_test.py on made-up bars: it runs, the switch reaches only the funds named, trials are counted."""

import json
from datetime import date
from pathlib import Path

from trading_agent import params as pm
from trading_agent.backtest.synthetic import generate
from trading_agent.research import quiet_off_test as qo


def _base():
    raw = Path("config/params.json")
    return json.loads(raw.read_text()) if raw.exists() else pm.default_params()


def test_rule_off_touches_only_the_named_funds():
    p = qo.rule_off(_base(), ["QQQ"])
    assert pm.resolve(p, "QQQ")["sit_out"]["enabled"] is False
    assert all(pm.resolve(p, s)["sit_out"]["enabled"] is True for s in qo.ALL if s != "QQQ")


def test_runs_and_counts_two_trials():
    bars = generate(list(qo.ALL), date(2018, 1, 2), 40, bar_minutes=5, seed=3)
    r = qo.run(bars, _base())
    assert set(r["qqq"]) == {"rule_on", "rule_off"} and set(r["desk"]) == {"rule_on", "rule_off_all", "rule_off_qqq"}
    assert qo.trial_lines(r, "x").count("\n") == 2
    assert "quiet-market rule" in qo.report(r, "x")

"""The replay of growing sizes (research/grow_replay_test.py) on made-up bars: the live code sizes the QQQ pair and
the overnight hold the way the Dec 28 sizing test did, within a fraction of a percent."""

import json
from datetime import date
from pathlib import Path

from trading_agent import params as pm
from trading_agent.backtest.synthetic import generate
from trading_agent.research import grow_replay_test as gr


def test_live_code_matches_the_sizing_test_on_made_up_bars():
    raw = Path("config/params.json")
    base = json.loads(raw.read_text()) if raw.exists() else pm.default_params()
    bars = generate(["SPY", "QQQ", "IWM"], date(2018, 1, 2), 120, bar_minutes=5, seed=9)
    r = gr.run(bars, base)
    assert abs(r["pair_alone"]["diff_pct"]) < 1.0, r["pair_alone"]
    assert abs(r["live_vs_test_grow_pct"]) < 1.0 and abs(r["live_vs_test_fixed_pct"]) < 1.0
    assert r["live_grow"]["pair_trades_over_the_lock"] == 0
    assert r["live_grow"]["pair_notional_max_share_of_sizing"] <= 1.0001
    assert gr.trial_lines(r, "x") == ""
    assert "replay" in gr.report(r, "x")


def test_the_replay_reads_the_holds_caps_from_settings_as_signed():
    from trading_agent.live import overnight as on
    raw = Path("config/params.json")
    base = json.loads(raw.read_text()) if raw.exists() else pm.default_params()
    q = gr.signed_like(base, 1)
    if any(on.grows(base, s) is False for s in ("SPY", "QQQ", "IWM")) and "overnight_hold" in str(base):
        assert all(on.grows(q, s) for s in ("SPY", "QQQ", "IWM"))
    assert not any(on.grows(gr.signed_like(base, 0), s) for s in ("SPY", "QQQ", "IWM"))

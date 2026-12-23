"""Decision log, replay check and the behavior lock (written before the code).

* Behavior lock: the fingerprints below were taken from the code as it traded before rule
  tables existed (commit ba8a13f). With the built-in default rulebook the engine must produce the
  very same trades, rejections and daily rows, bit for bit.
* Decision log: every bar of every ETF records its features (and their hash), the rulebook
  version, the settings version, the rule that fired, shadow rules that would have fired, the
  signals and the actions.
* Replay: the engine as it stood at the start of the session plus the journal of everything fed
  to it reproduces every action exactly; anything different is reported as a mismatch.
"""

import copy
import hashlib
import json
from datetime import date
from pathlib import Path

import pytest

from trading_agent import features
from trading_agent import params as P
from trading_agent import replay
from trading_agent import rulebook as R
from trading_agent.backtest import synthetic
from trading_agent.backtest.simulator import run_backtest
from trading_agent.universe import UNIVERSE

REPO = Path(__file__).resolve().parents[1]
# Recorded from the code before the decision loop (commit ba8a13f) with config/params.json.
# The trade's own "decision" notes are left out: they may gain the rule id, which is not behavior.
LOCK = {7: (427, -1770.79, "e6ea25692867a607"), 11: (428, -2736.78, "f0d454f91ff702c7"),
        23: (424, -1783.75, "8eb9d7b9523e16f3")}


def _fingerprint(r) -> str:
    blob = json.dumps({"trades": [{k: v for k, v in t.__dict__.items() if k != "decision"} for t in r.trades], "rej": r.rejections,
                       "daily": r.daily, "guard": r.guard_events}, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def _lessons_off(monkeypatch):
    """The Dec 16 lessons (Nil signed them off) change decisions on purpose; with them off,
    every other decision must still match the locked fingerprints."""
    import trading_agent.engine as E
    monkeypatch.setattr(E, "INDEX_CLUSTER", ())
    monkeypatch.setattr(E, "MAX_FILL_DRIFT", 99.0)
    monkeypatch.setattr(E, "MAX_COST_SHARE", 99.0)
    monkeypatch.setattr(E.Engine, "_news_block", lambda self, sym, when: None)


def _repo_params():
    return P.merged(json.loads((REPO / "config/params.json").read_text()))


@pytest.mark.parametrize("seed", sorted(LOCK))
def test_behavior_lock_default_rulebook_trades_exactly_as_before(seed, monkeypatch):
    # The Dec 14 fill buffer changes trade sizes on purpose; with it set to zero, every
    # other decision must still match the locked fingerprints.
    import trading_agent.sizing as sizing
    monkeypatch.setattr(sizing, "ENTRY_SLIP_ATR", 0.0)
    monkeypatch.setattr(sizing, "ENTRY_SLIP_MIN_USD", 0.0)
    _lessons_off(monkeypatch)
    bars = synthetic.generate(list(UNIVERSE), date(2026, 1, 5), 60, seed=seed)
    p = _repo_params()
    for g in p["groups"].values():
        g["exits"]["lock_from_r"] = 0.0
        # Locked with the placeholder on every group; settings v5 (Dec 17) moved two groups to
        # climax_range_fade on purpose, so pin the strategies the fingerprints were taken with.
        for name, st in g["strategies"].items():
            st["enabled"] = name == "orb_placeholder"
    for over in p.get("symbols", {}).values():
        # settings v7 (Dec 22) turned strategies on and off for single ETFs (QQQ) on purpose; pin those too
        over.pop("strategies", None)
    r = run_backtest(bars, p)
    n, net, sha = LOCK[seed]
    assert (len(r.trades), round(sum(t.net_pnl for t in r.trades), 2), _fingerprint(r)) == (n, net, sha)


def _bars(days=25, seed=7):
    return synthetic.generate(list(UNIVERSE), date(2026, 1, 5), days, seed=seed)


def _rb(rows_by_group):
    rb = R.default_rulebook(P.default_params())
    rb["version"] = 1
    for g, rows in rows_by_group.items():
        rb["groups"][g]["rows"] = rows
    return rb


def test_block_rule_stops_entries_and_allow_list_filters():
    prm = P.default_params()
    bars = _bars()
    base = run_backtest(bars, prm)
    assert base.trades
    blocked = run_backtest(bars, prm, rulebook=_rb({g: [{"id": "off", "status": "paper", "when": [], "block": True}]
                                                     for g in ("equity_index", "sectors", "commodities")}))
    assert blocked.trades == []
    no_match = run_backtest(bars, prm, rulebook=_rb({g: [] for g in ("equity_index", "sectors", "commodities")}))
    assert no_match.trades == []


def test_size_mult_scales_the_risk_budget_down():
    prm = P.default_params()
    bars = _bars()
    base = run_backtest(bars, prm, symbols=["SPY", "QQQ", "IWM"])
    half = run_backtest(bars, prm, symbols=["SPY", "QQQ", "IWM"],
                        rulebook=_rb({"equity_index": [{"id": "half", "status": "paper", "when": [], "size_mult": 0.5}]}))
    assert half.trades and base.trades
    assert max(t.initial_risk_usd for t in half.trades) <= 50.0 + 1e-6
    assert max(t.initial_risk_usd for t in base.trades) > 50.0


def test_shadow_rows_never_change_trades_but_are_recorded():
    prm = P.default_params()
    bars = _bars(15)
    rb = _rb({"equity_index": [
        {"id": "trial-block-trend", "status": "shadow", "when": [{"feature": "minutes_since_open", "op": ">=", "value": 0}],
         "block": True},
        {"id": "otherwise", "status": "paper", "when": []}]})
    base = run_backtest(bars, prm)
    with_shadow = run_backtest(bars, prm, rulebook=rb, record_decisions=True)
    assert _fingerprint(base) == _fingerprint(with_shadow)
    recs = [d for d in with_shadow.decisions if d["s"] in ("SPY", "QQQ", "IWM") and d.get("row")]
    assert recs and all("trial-block-trend" in d["shadow"] for d in recs)


def test_every_bar_records_features_rule_and_versions():
    prm = P.default_params()
    bars = _bars(6)
    r = run_backtest(bars, prm, record_decisions=True)
    syms = {b.symbol for b in bars}
    bar_count = len([b for b in bars if b.symbol in syms])
    assert len(r.decisions) == bar_count
    d = next(x for x in r.decisions if x.get("sig"))
    for k in ("t", "s", "rb", "pv", "fsv", "fh", "f", "row", "shadow", "ok", "sig", "act"):
        assert k in d, k
    assert d["fh"] == features.digest(d["f"])
    assert d["rb"] == R.digest(R.default_rulebook(prm)) and d["fsv"] == R.FEATURE_SET_VERSION
    assert set(d["f"]) <= set(R.FEATURES)


def test_features_snapshot_uses_only_known_names_and_is_deterministic():
    prm = P.default_params()
    r1 = run_backtest(_bars(2), prm, record_decisions=True)
    r2 = run_backtest(_bars(2), prm, record_decisions=True)
    assert [d["fh"] for d in r1.decisions] == [d["fh"] for d in r2.decisions]


def _live_like_session(prm, rulebook=None, day_index=5, seed=7):
    """Drive one day the way the live runner does: snapshot after the morning setup, journal on."""
    from trading_agent.backtest.simulator import SimSession
    bars = _bars(day_index + 1, seed)
    return SimSession.run_day_with_journal(bars, prm, rulebook=rulebook)


def test_replay_reproduces_every_action_exactly():
    prm = P.default_params()
    snap, events, live_actions = _live_like_session(prm)
    assert events and live_actions, "the session should have traded"
    res = replay.check(snap, events)
    assert res["identical"], res["mismatches"][:3]
    assert res["events"] == len(events) and res["actions"] >= live_actions


def test_replay_flags_a_tampered_start_state():
    prm = P.default_params()
    snap, events, _ = _live_like_session(prm)
    import pickle
    eng = pickle.loads(snap)
    for s in eng.settings:
        eng.settings[s]["risk_per_trade_usd"] = 60  # as if the engine had other settings than logged
    res = replay.check(pickle.dumps(eng), events)
    assert not res["identical"] and res["mismatches"]


def test_replay_survives_a_round_trip_through_text_storage(tmp_path):
    from trading_agent.storage import LocalFileStore
    prm = P.default_params()
    snap, events, _ = _live_like_session(prm)
    files = LocalFileStore(tmp_path)
    replay.save(files, "2026-01-12", snap, events, meta={"params_version": 1})
    snap2, events2, meta = replay.load(files, "2026-01-12")
    assert replay.check(snap2, events2)["identical"] and meta["params_version"] == 1

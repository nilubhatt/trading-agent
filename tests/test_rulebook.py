"""Rule tables (rulebook.py): signed, versioned, first-match decision tables per group.

Written before the code (Nil: "TDD"). The rules a row may carry can only make the engine
pickier: pick among strategies that are already enabled and approved, block entries, or scale
size down. They can never loosen the risk gate, the sit-out filter or the guardrails.
"""

import copy
import json

import pytest

from trading_agent import params as P
from trading_agent import rulebook as R
from trading_agent.storage import LocalFileStore


def _rb_with(rows, group="equity_index", base=None):
    rb = copy.deepcopy(base or R.default_rulebook(P.default_params()))
    rb["groups"][group]["rows"] = rows
    rb["version"] = 1
    return rb


def test_default_rulebook_allows_every_enabled_strategy_at_full_size():
    prm = P.default_params()
    rb = R.default_rulebook(prm)
    R.validate(rb, prm)
    for g in ("equity_index", "sectors", "commodities"):
        d = R.evaluate(rb, g, lambda: {})
        assert d.row_id == "default" and d.allow == "all" and d.size_mult == 1.0 and not d.block
    assert not R.needs_features(rb, "equity_index")


def test_first_matching_paper_row_wins_and_shadow_rows_are_only_observed():
    rows = [
        {"id": "quiet-trend-off", "status": "shadow", "when": [{"feature": "regime", "op": "==", "value": "trend"}],
         "block": True, "note": "trial"},
        {"id": "half-size-early", "status": "paper", "when": [{"feature": "minutes_since_open", "op": "<", "value": 30}],
         "size_mult": 0.5, "note": "smaller in the first half hour"},
        {"id": "otherwise", "status": "paper", "when": [], "note": "normal"},
    ]
    rb = _rb_with(rows)
    R.validate(rb, P.default_params())
    d = R.evaluate(rb, "equity_index", lambda: {"regime": "trend", "minutes_since_open": 20})
    assert d.row_id == "half-size-early" and d.size_mult == 0.5 and not d.block
    assert d.shadow_rows == ["quiet-trend-off"]
    d = R.evaluate(rb, "equity_index", lambda: {"regime": "range", "minutes_since_open": 90})
    assert d.row_id == "otherwise" and d.size_mult == 1.0 and d.shadow_rows == []
    assert R.needs_features(rb, "equity_index")


def test_no_matching_paper_row_means_no_new_entries():
    rb = _rb_with([{"id": "only-trend", "status": "paper",
                    "when": [{"feature": "regime", "op": "==", "value": "trend"}]}])
    d = R.evaluate(rb, "equity_index", lambda: {"regime": "range"})
    assert d.block and d.row_id is None and "no rule" in d.reason


def test_a_missing_feature_never_matches():
    rb = _rb_with([{"id": "gap", "status": "paper", "when": [{"feature": "gap_pct", "op": ">", "value": 0.5}]},
                   {"id": "otherwise", "status": "paper", "when": []}])
    assert R.evaluate(rb, "equity_index", lambda: {}).row_id == "otherwise"


def test_ops_in_and_not_in_and_retired_rows_are_ignored():
    rb = _rb_with([
        {"id": "old", "status": "retired", "when": [], "block": True},
        {"id": "dir", "status": "paper", "when": [{"feature": "bias_direction", "op": "in", "value": ["up", "down"]}],
         "allow": ["orb_placeholder"]},
        {"id": "otherwise", "status": "paper", "when": [{"feature": "trend", "op": "not_in", "value": ["up"]}]},
    ])
    R.validate(rb, P.default_params())
    assert R.evaluate(rb, "equity_index", lambda: {"bias_direction": "up"}).row_id == "dir"
    d = R.evaluate(rb, "equity_index", lambda: {"bias_direction": "flat", "trend": "up"})
    assert d.block  # retired row skipped, no other row matched


@pytest.mark.parametrize("bad, why", [
    ({"id": "x", "status": "paper", "when": [], "size_mult": 1.5}, "size_mult"),
    ({"id": "x", "status": "paper", "when": [], "size_mult": 0}, "size_mult"),
    ({"id": "x", "status": "live", "when": []}, "status"),
    ({"id": "x", "status": "paper", "when": [{"feature": "made_up", "op": "==", "value": 1}]}, "feature"),
    ({"id": "x", "status": "paper", "when": [{"feature": "regime", "op": "~", "value": 1}]}, "op"),
    ({"id": "x", "status": "paper", "when": [], "allow": ["not_a_strategy"]}, "allow"),
    ({"id": "x", "status": "paper", "when": [], "risk_per_trade_usd": 500}, "unknown"),
    ({"id": "x", "status": "paper", "when": [{"feature": "minutes_since_open", "op": "<", "value": "soon"}]}, "number"),
])
def test_rows_that_could_loosen_anything_or_are_malformed_are_refused(bad, why):
    rb = _rb_with([bad])
    with pytest.raises(ValueError, match=why):
        R.validate(rb, P.default_params())


def test_duplicate_row_ids_are_refused():
    rb = _rb_with([{"id": "a", "status": "paper", "when": []}, {"id": "a", "status": "paper", "when": []}])
    with pytest.raises(ValueError, match="duplicate"):
        R.validate(rb, P.default_params())


def test_allow_list_cannot_turn_on_a_strategy_the_signed_settings_have_off():
    prm = P.default_params()
    rb = _rb_with([{"id": "tv", "status": "paper", "when": [], "allow": ["tradingview"]}])
    with pytest.raises(ValueError, match="not enabled"):
        R.validate(rb, prm)


def test_digest_is_stable_and_changes_with_any_edit():
    rb = R.default_rulebook(P.default_params())
    h = R.digest(rb)
    assert h == R.digest(json.loads(json.dumps(rb)))
    rb2 = copy.deepcopy(rb)
    rb2["groups"]["sectors"]["rows"][0]["note"] = "edited"
    assert R.digest(rb2) != h


def test_signed_rulebook_round_trip_and_tamper_falls_back_to_default(tmp_path):
    files = LocalFileStore(tmp_path)
    prm = P.default_params()
    rows = [{"id": "half", "status": "paper", "when": [], "size_mult": 0.5}]
    rb = _rb_with(rows)
    R.write_signed(files, rb, prm, "validator", "test")
    got, note = R.read_verified(files, prm)
    assert got["groups"]["equity_index"]["rows"][0]["id"] == "half" and "verified" in note
    text = files.read(R.RULEBOOK_PATH).replace("0.5", "0.9")
    files.write(R.RULEBOOK_PATH, text)
    got, note = R.read_verified(files, prm)
    assert got["groups"]["equity_index"]["rows"][0]["id"] == "default" and "ALERT" in note


def test_missing_rulebook_uses_default_without_alert(tmp_path):
    got, note = R.read_verified(LocalFileStore(tmp_path), P.default_params())
    assert got["source"] == "built-in default" and "ALERT" not in note


def test_shadow_variant_promotes_only_the_named_rows():
    rb = _rb_with([
        {"id": "trial", "status": "shadow", "when": [], "size_mult": 0.5},
        {"id": "otherwise", "status": "paper", "when": []},
    ])
    v = R.shadow_variant(rb, "equity_index", ["trial"])
    assert R.evaluate(v, "equity_index", lambda: {}).row_id == "trial"
    assert R.evaluate(rb, "equity_index", lambda: {}).row_id == "otherwise"
    assert rb["groups"]["equity_index"]["rows"][0]["status"] == "shadow"  # original untouched


def test_sign_rulebook_command_refuses_a_loosening_table_and_signs_a_good_one(tmp_path, monkeypatch):
    import json as _j
    from trading_agent import cli, signing
    from trading_agent.storage import LocalFileStore
    files = LocalFileStore(tmp_path)
    p = P.default_params()
    signing.write_signed(files, p, "nil", "x")
    rb = R.default_rulebook(p)
    rb["version"] = 1
    good = tmp_path / "rb.json"
    good.write_text(_j.dumps(rb))
    assert cli.main(["sign-rulebook", "--who", "nil", "--rulebook", str(good), "--repo", str(tmp_path)]) == 0
    live, note = R.read_verified(files, p)
    assert live["version"] == 1 and "ALERT" not in note
    rb["groups"]["sectors"]["rows"][0]["size_mult"] = 2.0
    good.write_text(_j.dumps(rb))
    assert cli.main(["sign-rulebook", "--who", "nil", "--rulebook", str(good), "--repo", str(tmp_path)]) == 1

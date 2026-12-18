"""Training dataset: records rebuilt by plain code from what the system wrote, each citing its source."""

from __future__ import annotations

import json

from trading_agent.knowledge import dataset, sme
from trading_agent.storage import LocalFileStore
from trading_agent.sync_paths import AWS_OWNED

from test_sme import FakeAgents, _store

SENIOR = {"ranked": [{"rank": 1, "title": "Failed breakout second entry",
                      "setup_ids": ["courses-brooks-second-entry-01", "books-nison-engulfing-01"],
                      "instruments": ["SPY"], "why": "w", "testable_rules": "r", "falsified_if": "f",
                      "time_of_day": "t", "regime": "g", "news": "n", "near_misses": "m",
                      "near_miss_ids": [], "status": "test now"}],
          "conflicts": [{"topic": "Confirmation", "setup_ids": ["books-nison-engulfing-01",
                                                                 "courses-brooks-second-entry-01"],
                         "follow": "Brooks", "why": "y"}],
          "set_aside": [], "notes": ""}

TRADE = {"symbol": "SPY", "side": "long", "qty": 100, "entry_ts": "2026-12-15T15:00:00Z", "entry_price": 600.0,
         "exit_ts": "2026-12-15T15:20:00Z", "exit_price": 599.7, "strategy": "orb_placeholder",
         "entry_reason": "opening range break", "exit_reason": "stop", "net_pnl": -31.2, "initial_risk_usd": 98.0,
         "decision": {"entry": {"atr": 1.1, "vwap": 599.9}}}


def _rows(f, name):
    return [json.loads(line) for line in (f.read(f"{dataset.OUT}/{name}") or "").splitlines()]


def _built(tmp_path):
    f = _store(tmp_path)
    f.write("data/trades/2026-12-15.json", json.dumps([TRADE]))
    f.write("review/reconcile/2026-12-15.json", json.dumps({"status": "matched"}))
    f.write("knowledge-base/research/patterns/trials.jsonl",
            '{"key":"C01a|GLD","n":40,"p":0.2}\nnot json\n{"key":"C01a|GLD","n":40,"p":0.2}\n')
    out = sme.run(f, FakeAgents(senior=SENIOR), budget_s=60)
    return f, out


def test_full_run_builds_every_file_with_sources(tmp_path):
    f, out = _built(tmp_path)
    assert out["dataset"]["counts"] == {"rules.jsonl": 3, "rulings.jsonl": 2, "trades.jsonl": 1,
                                        "tests.jsonl": 1, "qa.jsonl": 3 * 2 - 1 + 1 + 1}
    rules = {r["catalog_id"]: r for r in _rows(f, "rules.jsonl")}
    brooks = rules["courses-brooks-second-entry-01"]
    assert brooks["citation"] == "second entry short after a failed breakout"
    assert brooks["source"] == "knowledge-base/courses/brooks/second-entry.md"
    assert brooks["status"] == "untested" and brooks["senior_rank"] == 1
    assert brooks["confidence"]["agreeing_sources"] == 2  # the senior tied Brooks and Nison together
    assert all(sme.quote_in_source(r["citation"], f.read(r["source"])) for r in rules.values())

    rulings = _rows(f, "rulings.jsonl")
    conflict = next(g for g in rulings if g["kind"] == "conflict_ruling")
    assert conflict["follow"] == "Brooks" and set(conflict["rule_ids"]) <= {r["id"] for r in rules.values()}

    [trade] = _rows(f, "trades.jsonl")
    assert trade["reconciliation"] == "matched" and trade["decision_inputs"] == {"atr": 1.1, "vwap": 599.9}
    every_id = {r["id"] for name in ("rules.jsonl", "rulings.jsonl", "trades.jsonl") for r in _rows(f, name)}
    for q in _rows(f, "qa.jsonl"):
        assert q["cites"] and set(q["cites"]) <= every_id  # each answer points at a real record


def test_rebuild_is_stable_and_versioned_only_on_change(tmp_path):
    f, out = _built(tmp_path)
    first = {n: f.read(f"{dataset.OUT}/{n}") for n in ("rules.jsonl", "qa.jsonl", "manifest.json")}
    again = dataset.build(f)
    assert again["changed"] == [] and again["dataset_version"] == out["dataset"]["dataset_version"] == 1
    assert {n: f.read(f"{dataset.OUT}/{n}") for n in first} == first  # same bytes, clean git history

    f.write("data/trades/2026-12-16.json", json.dumps([{**TRADE, "entry_ts": "2026-12-16T15:00:00Z"}]))
    third = dataset.build(f)
    assert third["changed"] == ["trades.jsonl", "qa.jsonl"] and third["dataset_version"] == 2


def test_dataset_never_blocks_the_experts(tmp_path, monkeypatch):
    f = _store(tmp_path)
    monkeypatch.setattr(dataset, "build", lambda files: (_ for _ in ()).throw(ValueError("bad")))
    out = sme.run(f, FakeAgents(senior=SENIOR), budget_s=60)
    assert out["senior"]["status"] == "ranked" and out["dataset"] == {"error": "ValueError: bad"}


def test_empty_store_builds_empty_files(tmp_path):
    out = dataset.build(LocalFileStore(tmp_path))
    assert set(out["counts"].values()) == {0} and out["dataset_version"] == 1


def test_aws_owns_the_dataset_folder():
    assert "knowledge-base/dataset/" in AWS_OWNED

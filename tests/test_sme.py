"""Knowledge SMEs: analyst catalogs sources with real quotes; senior ranks only real catalog ids."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from trading_agent.knowledge import sme
from trading_agent.storage import LocalFileStore

BROOKS = """# Brooks: second entries

A second entry short after a failed breakout above the high of the day is a reliable setup.
Put the stop above the signal bar. Do not take it in a tight trading range.
"""
NISON = """# Nison: engulfing

A bearish engulfing pattern after an uptrend warns of a top; it needs a confirming lower close.
"""


def _store(tmp_path):
    f = LocalFileStore(tmp_path)
    f.write("knowledge-base/courses/brooks/second-entry.md", BROOKS)
    f.write("knowledge-base/books/nison/engulfing.md", NISON)
    f.write("knowledge-base/lessons.md", "# Lessons\n\nCutting losers early kept Monday's loss small.\n")
    f.write("knowledge-base/sme/ranked.md", "old output, never a source")
    f.write("config/params.json", '{"signed": true}')
    return f


def _item(name, quote, inst=("SPY",), kind="setup"):
    return {"kind": kind, "name": name, "instruments": list(inst), "timeframe": "5m", "context": "c",
            "entry": "e", "stop": "s", "exit": "x", "avoid": "a", "quote": quote}


class FakeAgents:
    """Stands in for the Claude API: answers by role and records every prompt."""

    def __init__(self, senior=None, fail_on=None):
        self.calls = []
        self.senior = senior
        self.fail_on = fail_on

    def __call__(self, role, prompt, schema):
        self.calls.append((role, prompt))
        if role == "kb_analyst":
            if self.fail_on and self.fail_on in prompt:
                raise RuntimeError("boom")
            if "second-entry" in prompt:
                items = [_item("Second entry short", "second entry short after a failed breakout"),
                         _item("Invented", "always buy the open on Fridays")]
            elif "engulfing" in prompt:
                items = [_item("Bearish engulfing", "bearish engulfing pattern after an uptrend warns of a top",
                               inst=("GLD", "TSLA"))]
            else:
                items = [_item("Cut losers", "Cutting losers early kept Monday's loss small", inst=(), kind="principle")]
            return json.dumps({"items": items, "gaps": ""}), "analyst (fake)"
        return json.dumps(self.senior), "senior (fake)"


def test_quotes_must_really_be_in_the_source():
    src = "Put the **stop** above the signal bar — always.\nDo not take it in a tight trading range."
    assert sme.quote_in_source("put the stop above the signal bar", src)
    assert sme.quote_in_source("Put the stop … in a tight trading range", src)
    assert not sme.quote_in_source("put the stop below the signal bar", src)
    assert not sme.quote_in_source("tight trading range … Put the stop", src)  # out of order
    assert not sme.quote_in_source("stop", src)  # too short to prove anything


def test_analyst_items_without_a_real_quote_are_dropped_and_ids_are_stable():
    value = {"items": [_item("ok", "second entry short after a failed breakout", inst=("spy", "TSLA")),
                       _item("made up", "buy every dip"), {**_item("bad kind", "Put the stop above"), "kind": "opinion"}]}
    kept, dropped = sme.check_analyst(value, BROOKS, "knowledge-base/courses/brooks/second-entry.md")
    assert dropped == 2
    assert [k["id"] for k in kept] == ["courses-brooks-second-entry-01"]
    assert kept[0]["instruments"] == ["SPY"]  # TSLA isn't one of our 8 ETFs


def test_senior_cannot_cite_missing_items_or_other_tickers():
    ids = {"a-01", "b-01"}
    value = {"ranked": [{"rank": 2, "title": "fine", "setup_ids": ["a-01"], "instruments": ["spy"], "why": "w",
                         "testable_rules": "r", "falsified_if": "f"},
                        {"rank": 1, "title": "ghost", "setup_ids": ["zz-09"], "instruments": ["SPY"], "why": "w",
                         "testable_rules": "r", "falsified_if": "f"},
                        {"rank": 3, "title": "tesla", "setup_ids": ["b-01"], "instruments": ["TSLA"], "why": "w",
                         "testable_rules": "r", "falsified_if": "f"}],
             "conflicts": [{"topic": "t", "setup_ids": ["a-01", "nope"], "follow": "x", "why": "y"}],
             "set_aside": [], "notes": ""}
    clean, problems = sme.check_senior(value, ids)
    assert [(r["rank"], r["title"]) for r in clean["ranked"]] == [(1, "fine")]
    assert clean["conflicts"] == []
    assert len(problems) == 3


def test_sources_cover_all_prior_knowledge_but_not_own_output_or_settings(tmp_path):
    f = _store(tmp_path)
    assert sme.list_sources(f) == ["knowledge-base/books/nison/engulfing.md",
                                   "knowledge-base/courses/brooks/second-entry.md", "knowledge-base/lessons.md"]


def test_full_run_writes_only_under_sme_and_ranks_from_the_catalog(tmp_path):
    f = _store(tmp_path)
    before = {p: p.read_text() for p in tmp_path.rglob("*") if p.is_file() and "/sme/" not in str(p) and "/dataset/" not in str(p)}
    senior = {"ranked": [{"rank": 1, "title": "Failed breakout second entry", "setup_ids":
                          ["courses-brooks-second-entry-01"], "instruments": ["SPY"], "time_of_day": "first hour",
                          "regime": "trend", "news": "no release", "why": "w", "testable_rules": "r",
                          "falsified_if": "f", "near_misses": "none tested", "near_miss_ids": [],
                          "status": "test now"}],
              "conflicts": [{"topic": "Confirmation", "setup_ids": ["books-nison-engulfing-01",
                                                                     "courses-brooks-second-entry-01"],
                             "follow": "Brooks", "why": "y"}],
              "set_aside": [], "notes": ""}
    agents = FakeAgents(senior=senior)
    out = sme.run(f, agents, budget_s=60)
    assert out["analyst"]["failed"] == [] and len(out["analyst"]["cataloged"]) == 3
    assert out["senior"]["status"] == "ranked"
    after = {p: p.read_text() for p in tmp_path.rglob("*") if p.is_file() and "/sme/" not in str(p) and "/dataset/" not in str(p)}
    assert after == before  # nothing outside knowledge-base/sme/ and dataset/ changed

    cat = json.loads(f.read("knowledge-base/sme/catalog/courses-brooks-second-entry.json"))
    assert cat["dropped_unquoted"] == 1 and [i["name"] for i in cat["items"]] == ["Second entry short"]
    senior_prompt = agents.calls[-1][1]
    assert agents.calls[-1][0] == "kb_senior"
    assert "Put the stop above the signal bar" not in senior_prompt  # senior never sees raw sources
    assert "courses-brooks-second-entry-01" in senior_prompt
    assert "1. Failed breakout second entry" in f.read("knowledge-base/sme/ranked.md")
    assert "Follow:** Brooks" in f.read("knowledge-base/sme/sources-reconciliation.md")


def test_incremental_unchanged_skipped_changed_reread_deleted_dropped(tmp_path):
    f = _store(tmp_path)
    senior = {"ranked": [], "conflicts": [], "set_aside": [], "notes": ""}
    sme.run(f, FakeAgents(senior=senior), budget_s=60)

    again = FakeAgents(senior=senior)
    out = sme.run(f, again, budget_s=60)
    assert again.calls == [] and out["senior"]["status"] == "catalog unchanged"

    f.write("knowledge-base/books/nison/engulfing.md", NISON + "\nMore text.\n")
    (tmp_path / "knowledge-base/lessons.md").unlink()
    changed = FakeAgents(senior=senior)
    out = sme.run(f, changed, budget_s=60)
    assert out["analyst"]["cataloged"] == ["knowledge-base/books/nison/engulfing.md"]
    assert [c[0] for c in changed.calls] == ["kb_analyst", "kb_senior"]
    names = [i["name"] for i in sme.load_catalog(f)]
    assert "Cut losers" not in names and "Bearish engulfing" in names


def _ranked_recently(f, hours_ago: float = 1.0) -> None:
    idx = json.loads(f.read(sme.INDEX))
    at = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
    idx["senior"] = {"catalog_hash": "old", "at": at.isoformat(timespec="seconds"), "ranked": 0}
    f.write(sme.INDEX, json.dumps(idx), "test")


def test_budget_stops_and_next_run_resumes_senior_waits(tmp_path):
    f = _store(tmp_path)
    ticks = iter([0, 0, 999, 999, 999])  # start, first source, then out of time
    out = sme.run_analyst(f, FakeAgents(), budget_s=10, clock=lambda: next(ticks))
    assert len(out["cataloged"]) == 1 and out["left"] == 2
    _ranked_recently(f)
    assert sme.run_senior(f, FakeAgents())["status"].startswith("waiting")
    out = sme.run_analyst(f, FakeAgents(), budget_s=60)
    assert len(out["cataloged"]) == 2 and out["left"] == 0


def test_one_failing_source_does_not_stop_the_rest_or_rank_early(tmp_path):
    f = _store(tmp_path)
    agents = FakeAgents(senior={"ranked": [], "conflicts": [], "set_aside": [], "notes": ""}, fail_on="engulfing")
    f.write(sme.INDEX, json.dumps({"sources": {}, "senior": {"catalog_hash": "old", "at": datetime.now(
        timezone.utc).isoformat(timespec="seconds")}}), "test")
    out = sme.run(f, agents, budget_s=60)
    assert out["analyst"]["failed"] == ["knowledge-base/books/nison/engulfing.md"]
    assert len(out["analyst"]["cataloged"]) == 2
    assert out["senior"]["status"].startswith("waiting")
    assert "boom" in f.read("knowledge-base/sme/log.jsonl")


def test_long_sources_are_split_at_headings():
    text = "# A\n" + "x" * 50 + "\n# B\n" + "y" * 50 + "\n"
    parts = sme.split_source(text, limit=70)
    assert len(parts) == 2 and parts[0].startswith("# A") and parts[1].startswith("# B")
    assert "".join(parts) == text


def test_sme_output_is_aws_owned_so_the_sync_keeps_it():
    from trading_agent import sync_paths
    assert "knowledge-base/sme/" in sync_paths.AWS_OWNED


def test_senior_reranks_nightly_while_sources_keep_landing(tmp_path):
    """New Brooks lessons land every day; the ranked list must not wait for the reading to end."""
    f = _store(tmp_path)
    ticks = iter([0, 0, 999, 999, 999])
    sme.run_analyst(f, FakeAgents(), budget_s=10, clock=lambda: next(ticks))  # sources still pending
    empty = {"ranked": [], "conflicts": [], "set_aside": [], "notes": ""}
    assert sme.run_senior(f, FakeAgents(senior=empty))["status"] == "ranked"  # never ranked: rank now
    _ranked_recently(f, hours_ago=2)
    assert sme.run_senior(f, FakeAgents(senior=empty))["status"].startswith("waiting")
    _ranked_recently(f, hours_ago=21)
    assert sme.run_senior(f, FakeAgents(senior=empty))["status"] == "ranked"


def test_senior_reads_setups_and_our_own_test_records_only():
    cat = [{"id": "a", "kind": "setup", "source": "knowledge-base/courses/x.md"},
           {"id": "b", "kind": "principle", "source": "knowledge-base/courses/x.md"},
           {"id": "c", "kind": "fact", "source": "knowledge-base/research/patterns/y.md"},
           {"id": "d", "kind": "fact", "source": "knowledge-base/courses/x.md"},
           {"id": "e", "kind": "risk", "source": "knowledge-base/strategies/z/README.md"}]
    assert [c["id"] for c in sme.senior_view(cat)] == ["a", "c", "e"]


def test_near_miss_ids_must_exist_too():
    value = {"ranked": [{"rank": 1, "title": "t", "setup_ids": ["a"], "instruments": ["SPY"],
                         "near_miss_ids": ["ghost"]}], "conflicts": [], "set_aside": [], "notes": ""}
    clean, problems = sme.check_senior(value, {"a"})
    assert clean["ranked"] == [] and problems

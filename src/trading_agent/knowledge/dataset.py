"""Training-ready knowledge dataset (Nil, Dec 16: "later we are going to use a local model to train
on this so that we can be live the whole time without depending on any other model. Create our own
repository of knowledge the way that we can train models.").

Plain code, no model calls. Rebuilt from what the system already records, so it can't invent
anything: every record points back to its source. Written to ``knowledge-base/dataset/`` in the
private repo, one JSON record per line, versioned by git. Page: knowledge-base/rules/training-dataset.md.

* rules.jsonl    each item in the knowledge analyst's catalog (quote checked against the source)
* rulings.jsonl  the senior trading expert's ranked setups and conflict rulings
* trades.jsonl   each recorded paper trade with its decision inputs, outcome and reconciliation
* tests.jsonl    each logged past-data trial
* qa.jsonl       question/answer pairs built from the records above, citing their ids
* manifest.json  schema version, counts, and a hash per file
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone

from . import sme

OUT = "knowledge-base/dataset"
SCHEMA_VERSION = 1
TRIAL_FILES = ("knowledge-base/research/patterns/trials.jsonl", "knowledge-base/experiments/trials.jsonl")


def _h(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()[:16]


def _jsonl(rows: list[dict]) -> str:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)


def _read_json(files, path: str, default):
    try:
        return json.loads(files.read(path) or "null") or default
    except Exception:  # noqa: BLE001
        return default


def _source_date(path: str) -> str | None:
    m = re.search(r"(\d{4}-\d{2}-\d{2})", path)
    return m.group(1) if m else None


def rules(files, ranked: dict) -> list[dict]:
    index = sme._load_index(files)
    catalog = sme.load_catalog(files, index)
    by_id = {c.get("id"): c for c in catalog}
    agree: dict[str, int] = {}
    tested_ranked: dict[str, int] = {}
    for r in ranked.get("ranked", []):
        srcs = {by_id[i].get("source") for i in r.get("setup_ids", []) if i in by_id}
        for i in r.get("setup_ids", []):
            agree[i] = max(agree.get(i, 1), len(srcs))
            tested_ranked[i] = r.get("rank")
    out, seen = [], set()
    for c in catalog:
        rid = "r-" + _h(c.get("source", ""), sme._norm(c.get("quote", "")))
        if rid in seen:
            continue  # the same quote from the same source, read twice
        seen.add(rid)
        out.append({
            "id": rid, "catalog_id": c.get("id"), "kind": c.get("kind", ""), "text": c.get("name", ""),
            "instruments": c.get("instruments", ""), "timeframe": c.get("timeframe", ""), "context": c.get("context", ""),
            "entry": c.get("entry", ""), "stop": c.get("stop", ""), "exit": c.get("exit", ""), "avoid": c.get("avoid", ""),
            "source": c.get("source", ""), "citation": c.get("quote", ""), "source_date": _source_date(c.get("source", "")),
            "added_at": (index.get("sources", {}).get(c.get("source", "")) or {}).get("at"),
            "confidence": {"quote_checked": True, "agreeing_sources": agree.get(c.get("id"), 1)},
            "status": "untested", "test_ids": [], "senior_rank": tested_ranked.get(c.get("id")),
            "supersedes": None,
        })
    return out


def rulings(ranked: dict, rule_ids: dict[str, str]) -> list[dict]:
    out = []
    at = ranked.get("at")
    for r in ranked.get("ranked", []):
        out.append({"id": "g-" + _h("rank", r.get("title", ""), ",".join(r.get("setup_ids", []))), "kind": "ranked_setup",
                    "rank": r.get("rank"), "text": r.get("title", ""), "instruments": r.get("instruments", []),
                    "why": r.get("why", ""), "testable_rules": r.get("testable_rules", ""),
                    "falsified_if": r.get("falsified_if", ""),
                    "context": {k: r.get(k, "") for k in ("time_of_day", "regime", "news")},
                    "near_misses": r.get("near_misses", ""), "senior_status": r.get("status", ""),
                    "rule_ids": [rule_ids[i] for i in r.get("setup_ids", []) if i in rule_ids], "at": at,
                    "status": "untested"})
    for c in ranked.get("conflicts", []):
        out.append({"id": "g-" + _h("conflict", c.get("topic", ""), ",".join(c.get("setup_ids", []))), "kind": "conflict_ruling",
                    "text": c.get("topic", ""), "follow": c.get("follow", ""), "why": c.get("why", ""),
                    "rule_ids": [rule_ids[i] for i in c.get("setup_ids", []) if i in rule_ids], "at": at})
    return out


def trades(files) -> list[dict]:
    out = []
    for path in sorted(p for p in files.list("data/trades") if p.endswith(".json")):
        day = path.rsplit("/", 1)[-1].removesuffix(".json")
        rec = _read_json(files, f"review/reconcile/{day}.json", {})
        recon = rec.get("status") if isinstance(rec, dict) else None
        for t in _read_json(files, path, []):
            out.append({
                "id": "t-" + _h(day, t.get("symbol", ""), str(t.get("entry_ts"))), "day": day,
                "symbol": t.get("symbol"), "side": t.get("side"), "qty": t.get("qty"),
                "strategy": t.get("strategy"), "entry_ts": t.get("entry_ts"), "entry_price": t.get("entry_price"),
                "exit_ts": t.get("exit_ts"), "exit_price": t.get("exit_price"),
                "entry_reason": t.get("entry_reason"), "exit_reason": t.get("exit_reason"),
                "net_pnl": t.get("net_pnl"), "initial_risk_usd": t.get("initial_risk_usd"),
                "decision_inputs": (t.get("decision") or {}).get("entry"),
                "review": f"knowledge-base/trade-reviews/{day}.md", "reconciliation": recon,
                "source": path,
            })
    return out


def tests(files) -> list[dict]:
    out, seen = [], set()
    for path in TRIAL_FILES:
        for line in (files.read(path) or "").splitlines():
            try:
                t = json.loads(line)
            except Exception:  # noqa: BLE001
                continue
            if not isinstance(t, dict):
                continue
            tid = "x-" + _h(path, json.dumps(t, sort_keys=True))
            if tid in seen:
                continue
            seen.add(tid)
            out.append({"id": tid, "source": path, **t})
    return out


def qa(rule_rows: list[dict], trade_rows: list[dict], ruling_rows: list[dict]) -> list[dict]:
    out = []
    for r in rule_rows:
        where = r["source"].removeprefix("knowledge-base/").removesuffix(".md")
        if r["kind"] == "setup" and (r["entry"] or r["stop"] or r["exit"]):
            a = "; ".join(f"{k}: {r[k]}" for k in ("context", "entry", "stop", "exit", "avoid") if r[k])
            out.append({"id": "q-" + _h(r["id"], "how"), "question": f"How is the setup '{r['text']}' traded, according to {where}?",
                        "answer": a, "cites": [r["id"]], "status": r["status"]})
        out.append({"id": "q-" + _h(r["id"], "quote"), "question": f"What does {where} say about '{r['text']}'?",
                    "answer": r["citation"], "cites": [r["id"]], "status": r["status"]})
    for g in ruling_rows:
        if g["kind"] == "conflict_ruling":
            out.append({"id": "q-" + _h(g["id"]), "question": f"Where the sources disagree on '{g['text']}', which do we follow?",
                        "answer": f"{g['follow']}. {g['why']}".strip(), "cites": [g["id"]] + g["rule_ids"]})
    for t in trade_rows:
        if t.get("entry_reason") is None:
            continue
        out.append({"id": "q-" + _h(t["id"]),
                    "question": f"Why did the system go {t['side']} {t['symbol']} on {t['day']}, and how did it end?",
                    "answer": (f"Entry: {t['entry_reason']}. Exit: {t.get('exit_reason')}. "
                               f"Net P&L ${t.get('net_pnl')} on ${t.get('initial_risk_usd')} risked."),
                    "cites": [t["id"]]})
    return out


def build(files) -> dict:
    ranked = _read_json(files, sme.RANKED_JSON, {})
    rule_rows = rules(files, ranked)
    rule_ids = {r["catalog_id"]: r["id"] for r in rule_rows}
    ruling_rows = rulings(ranked, rule_ids)
    trade_rows = trades(files)
    test_rows = tests(files)
    qa_rows = qa(rule_rows, trade_rows, ruling_rows)
    parts = {"rules.jsonl": rule_rows, "rulings.jsonl": ruling_rows, "trades.jsonl": trade_rows,
             "tests.jsonl": test_rows, "qa.jsonl": qa_rows}
    hashes, changed = {}, []
    for name, rows in parts.items():
        text = _jsonl(rows)
        hashes[name] = hashlib.sha256(text.encode()).hexdigest()[:16]
        if files.read(f"{OUT}/{name}") != text:  # rewrite only what changed, so git history stays useful
            files.write(f"{OUT}/{name}", text, f"Dataset: {name}")
            changed.append(name)
    old = _read_json(files, f"{OUT}/manifest.json", {})
    manifest = {"schema_version": SCHEMA_VERSION, "counts": {k: len(v) for k, v in parts.items()},
                "hashes": hashes, "built_at": old.get("built_at")}
    if changed or old.get("hashes") != hashes:
        manifest["built_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        manifest["dataset_version"] = int(old.get("dataset_version", 0)) + 1
        files.write(f"{OUT}/manifest.json", json.dumps(manifest, indent=1) + "\n", "Dataset manifest")
    else:
        manifest["dataset_version"] = old.get("dataset_version", 0)
    return {"changed": changed, **manifest}

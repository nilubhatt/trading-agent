"""The deterministic validator: the only step that can change the live settings.

No AI runs here. It reads the agents' files from ``review/inbox/<day>/`` and, for each proposal,
in order:

1. Shape: the answers match their schemas (bad files mean no change tonight).
2. Rules: the path is tunable, the value is inside its range, the scope matches the path, and
   there is at most one proposal per group and one account-wide.
3. Evidence: every cited metric and trade exists in tonight's facts table and matches it
   (``evidence.py``).
4. Critic: a veto from the critic agent throws the proposal out. A missing critique counts as
   a veto.
5. Discipline: the discipline auditor (``discipline.gate``) may hold a change back for recency
   bias (too little live evidence, too soon after the last change, today's trades only) or rule
   drift (a third same-direction tweak in a row, or too big a cumulative move). It can only hold;
   it never accepts a change or touches the risk gate.
6. Test: backtest baseline vs candidate on the group's own instruments, with held-back recent
   days (``experiment.py``). Group changes are tested independently against the current
   settings (they touch different instruments). An account-wide change is tested last, on all
   instruments, on top of any accepted group changes.

Accepted changes are written to ``config/params.json`` and signed (``signing.py``). A strategy
turned on by an accepted change gets ``approval: validation:<record>``. Everything is recorded:
experiment notes, change log, lessons, ``review/outcomes/<day>.json`` and the audit trail.
"""

from __future__ import annotations

import json
import re

from .. import params as params_mod
from .. import signing
from ..knowledge import journal
from ..universe import GROUPS, UNIVERSE
from . import audit, discipline, evidence, roles
from .experiment import ExperimentResult, load_recent_bars, run_experiment

WINDOW_DAYS = 60


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def _read_json(files, path: str, role: str):
    text = files.read(path)
    if text is None:
        return None, f"{path} missing"
    try:
        return roles.parse(role, text), ""
    except (ValueError, json.JSONDecodeError) as e:
        return None, f"{path} invalid: {e}"


def current_params(files) -> dict:
    """The settings the validator builds on: the last signed ones (falls back to defaults)."""
    params, _ = signing.read_verified(files)
    return params or params_mod.default_params()


def long_history_check(files, baseline: dict, candidate: dict, group: str, symbols: list[str], label: str,
                       time_budget_s: float) -> dict:
    """Step 7: the change must also hold up on Alpaca history since 2016 (``ladder.run_ladder``:
    walk-forward by year, random entries, deflated Sharpe, overfitting). With no full history in
    S3 yet, the change is held, never accepted on 60 days alone."""
    from .. import history
    from .ladder import run_ladder
    bars = history.load(files, symbols)
    years = {}
    for b in bars:
        years.setdefault(b.symbol, set()).add(b.ts.year)
    need = set(range(history.FIRST_YEAR, max((max(v) for v in years.values()), default=0) + 1))
    missing = [s for s in symbols if not need or not need <= years.get(s, set())]
    if not bars or missing:
        return {"passed": False, "hold": True,
                "reasons": [f"long history not loaded yet for {', '.join(missing or symbols)}; change held until it is"]}
    v = run_ladder(files, bars, baseline, candidate, group, symbols, label, time_budget_s=time_budget_s)
    v["hold"] = any("finished in time" in r for r in v["reasons"])
    return v


def validate_day(files, day: str, bars=None, who: str = "validator", long_check=None,
                 long_budget_s: float = 600.0) -> dict:
    inbox = f"review/inbox/{day}"
    facts = json.loads(files.read(f"{inbox}/facts.json") or "null")
    analysis, a_err = _read_json(files, f"{inbox}/analysis.json", "analyst")
    proposals, p_err = _read_json(files, f"{inbox}/proposals.json", "strategist")
    critiques, c_err = _read_json(files, f"{inbox}/critiques.json", "critic")

    outcome: dict = {"day": day, "results": [], "accepted": [], "errors": [e for e in (a_err, p_err, c_err) if e]}
    if facts is None:
        outcome.update(status="no facts for this day; nothing validated")
        return _finish(files, day, outcome, analysis)
    from .. import decision_loop, shadow
    try:
        outcome["pulled_back"] = shadow.check_live_rows(files, current_params(files), day)
    except Exception as e:  # never let the watch break the review
        outcome["errors"].append(f"live-row watch failed: {e}")
    from . import reconcile
    trusted, why = reconcile.trustworthy(files, day)
    if not trusted:
        # Today's records don't match Alpaca's, so they can't be evidence for any change.
        for i, p in enumerate((proposals or {}).get("proposals", [])):
            outcome["results"].append({"index": i, "scope": p["scope"], "path": p["path"],
                                       "proposed": p["proposed_value_json"], "hypothesis": p["hypothesis"],
                                       "status": "held", "stage": "reconciliation", "reason": why})
        outcome.update(status=f"reconciliation: {why}; every change held tonight")
        return _finish(files, day, outcome, analysis)
    if not decision_loop.replay_ok(files, day):
        # Today's decisions could not be reproduced from the logged inputs, so nothing learned from
        # them can be trusted to test a change. Hold everything until the mismatch is explained.
        for i, p in enumerate((proposals or {}).get("proposals", [])):
            outcome["results"].append({"index": i, "scope": p["scope"], "path": p["path"],
                                       "proposed": p["proposed_value_json"], "hypothesis": p["hypothesis"],
                                       "status": "held", "stage": "replay",
                                       "reason": "today's replay check did not match; changes wait"})
        outcome.update(status="replay check failed; every change held tonight")
        return _finish(files, day, outcome, analysis)
    if proposals is None:
        outcome.update(status="no usable proposals; settings unchanged")
        return _finish(files, day, outcome, analysis)

    params = current_params(files)
    verdicts = {c["index"]: c for c in (critiques or {}).get("critiques", [])}
    seen_scopes: set[str] = set()
    to_test: list[tuple[int, dict, dict, object]] = []

    for i, p in enumerate(proposals["proposals"]):
        r = {"index": i, "scope": p["scope"], "path": p["path"], "proposed": p["proposed_value_json"],
             "hypothesis": p["hypothesis"]}
        outcome["results"].append(r)
        try:
            value = json.loads(p["proposed_value_json"])
            true_scope = params_mod.scope_of(p["path"])
            params_mod.spec_for(p["path"])
            candidate = params_mod.with_change(params, p["path"], value)
        except (KeyError, ValueError, json.JSONDecodeError) as e:
            r.update(status="rejected", stage="rules", reason=f"not allowed: {e}")
            continue
        if true_scope != p["scope"]:
            r.update(status="rejected", stage="rules", reason=f"scope says {p['scope']} but the path belongs to {true_scope}")
            continue
        if true_scope in seen_scopes:
            r.update(status="rejected", stage="rules", reason=f"more than one proposal for {true_scope}")
            continue
        seen_scopes.add(true_scope)
        problems = evidence.check(p, facts)
        if problems:
            r.update(status="rejected", stage="evidence", reason="; ".join(problems))
            continue
        crit = verdicts.get(i)
        if crit is None or crit["verdict"] != "approve":
            why = "no critique (counts as a veto)" if crit is None else f"critic vetoed: {crit['reasons']}"
            r.update(status="rejected", stage="critic", reason=why)
            continue
        r["critic"] = crit["reasons"]
        held = discipline.gate(files, day, p, facts, params)
        if held:
            r.update(status="held", stage="discipline", reason=held)
            outcome.setdefault("discipline_holds", []).append(
                {"path": p["path"], "proposed": p["proposed_value_json"], "reason": held})
            journal.append_changelog(files, {
                "day": day, "path": p["path"], "old": params_mod.get_path(params, p["path"]),
                "new": p["proposed_value_json"], "decision": "held", "hypothesis": p["hypothesis"],
                "reviewer": "strategist + critic agents, discipline auditor", "baseline": "not tested",
                "candidate": "not tested", "decision_reason": held, "record": "none (held before testing)"})
            continue
        r["old"] = params_mod.get_path(params, p["path"])
        r["new"] = value
        to_test.append((i, p, r, value))

    if to_test and bars is None:
        bars = load_recent_bars(files, WINDOW_DAYS)

    new_params = params
    group_items = [t for t in to_test if t[1]["scope"] != "account"]
    account_items = [t for t in to_test if t[1]["scope"] == "account"]
    for i, p, r, value in group_items + account_items:
        scope = p["scope"]
        base = params if scope != "account" else new_params
        cand = params_mod.with_change(base, p["path"], value)
        symbols = list(UNIVERSE) if scope == "account" else list(GROUPS[scope])
        result = run_experiment(bars or [], base, cand, symbols)
        record = f"knowledge-base/experiments/{day}-{_slug(p['path'])}.md"
        r.update(status="accepted" if result.accepted else "rejected", stage="test", reason=result.reason,
                 record=record, experiment={"symbols": result.symbols, "days": result.days,
                                            "baseline": result.baseline, "candidate": result.candidate,
                                            "segments": result.segments})
        if result.accepted:
            check = long_check or long_history_check
            v = check(files, base, cand, scope, symbols, f"{day} {p['path']}={json.dumps(value)}",
                      long_budget_s / max(1, len(group_items) + len(account_items)))
            r["long_history"] = {k: v.get(k) for k in ("passed", "reasons", "steps", "first_day", "last_day",
                                                       "current_net", "candidate_net")}
            if not v["passed"]:
                result.accepted = False
                r.update(status="held" if v.get("hold") else "rejected", stage="long-history",
                         reason="; ".join(v["reasons"]))
        if result.accepted:
            new_params = params_mod.with_change(new_params, p["path"], value)
            if p["path"].endswith(".enabled") and value is True:
                strat_path = p["path"].rsplit(".", 1)[0]
                new_params = params_mod.approve(new_params, strat_path, f"validation:{record}", day)
            outcome["accepted"].append(p["path"])
        _write_experiment(files, day, record, p, r, result, who)

    if outcome["accepted"]:
        new_params["version"] = params["version"] + 1
        signing.write_signed(files, new_params, who,
                             f"Review {day}: accepted {', '.join(outcome['accepted'])}")
        outcome["params_version"] = new_params["version"]
        outcome["status"] = f"{len(outcome['accepted'])} change(s) accepted; live from the next session"
    else:
        outcome["status"] = "no change accepted; settings unchanged"
    return _finish(files, day, outcome, analysis)


def _write_experiment(files, day, record, p, r, result: ExperimentResult, who) -> None:
    body = [
        f"# Review {day}: {p['path']}",
        f"- Scope: {p['scope']} ({', '.join(result.symbols)})",
        f"- Status: **{r['status']}**, {r['reason']}",
        f"- Change: `{p['path']}` {json.dumps(r.get('old'))} -> {json.dumps(r.get('new'))}",
        "", "## Hypothesis (strategist)", p["hypothesis"],
        "", "## Expected effect", p["expected_effect"],
        "", "## Evidence cited", "```json", json.dumps(p["evidence"], indent=1), "```",
        "", "## Critic", r.get("critic", ""),
        "", "## Test", f"{result.days} sessions; last 30% held back.",
        f"- Baseline: {json.dumps(result.baseline)}", f"- Candidate: {json.dumps(result.candidate)}",
        *[f"- {s['segment']}: baseline {s['baseline_net']}, candidate {s['candidate_net']}" for s in result.segments],
        "", "## Long history (Alpaca data since 2016)",
        *(_long_lines(r["long_history"]) if r.get("long_history") else ["Not run (the 60-day test did not pass)."]),
        "", f"_Checked by {who} (plain code, no AI)._",
    ]
    journal.write_experiment(files, record, "\n".join(body) + "\n")
    journal.append_changelog(files, {
        "day": day, "path": p["path"], "old": r.get("old"), "new": r.get("new"), "decision": r["status"],
        "hypothesis": p["hypothesis"], "reviewer": "strategist + critic agents, validator",
        "baseline": json.dumps(result.baseline), "candidate": json.dumps(result.candidate),
        "decision_reason": r["reason"], "record": record,
    })


def _long_lines(v: dict) -> list[str]:
    out = [f"- Passed: {v.get('passed')}" + (f" ({v.get('first_day')} to {v.get('last_day')})" if v.get("first_day") else "")]
    out += [f"- Why not: {x}" for x in v.get("reasons") or []]
    st = v.get("steps") or {}
    if st:
        wf, rnd = st.get("walk_forward", {}), st.get("random_entry", {})
        out.append(f"- Years won: {wf.get('won')} of {wf.get('folds')}; random entries beaten: "
                   f"{rnd.get('beaten_frac')} over {rnd.get('runs')} runs")
        out.append(f"- Deflated Sharpe: {st.get('deflated_sharpe', {}).get('value')}; "
                   f"overfitting probability: {st.get('pbo', {}).get('value')}")
        out.append(f"- Net over the whole period: current {v.get('current_net')}, candidate {v.get('candidate_net')}")
    return out


def _trade_reviews(files, day: str, analysis: dict | None) -> list[dict]:
    """The analyst's verdict on each of today's trades (winners and losers), checked against the trades."""
    known = {f"{day}#{i}" for i in range(1, len(json.loads(files.read(f"data/trades/{day}.json") or "[]")) + 1)}
    out = []
    for r in (analysis or {}).get("trade_reviews") or []:
        if not isinstance(r, dict) or r.get("trade") not in known:
            continue
        out.append({k: str(r.get(k, ""))[:600] for k in
                    ("trade", "result", "what_drove_it", "what_worked", "what_went_wrong", "lesson")})
    return out


def _execution_learning(files, day: str) -> dict | None:
    """The learning expert's answer, keeping only items whose citations are real report items."""
    from . import reconcile
    raw, err = _read_json(files, f"review/inbox/{day}/learning.json", "learner")
    if raw is None:
        return None if err.endswith("missing") else {"error": err}
    rep = reconcile.load(files, day) or {}
    ids = {i["id"] for i in rep.get("items", [])}
    out: dict = {"lessons": [], "fixes_needed": [], "dropped": 0}
    for key, field in (("lessons", "lesson"), ("fixes_needed", "problem")):
        for item in raw.get(key, [])[:5]:
            cites = [str(c) for c in item.get("cites", [])]
            if cites and all(c in ids for c in cites):
                out[key].append({field: str(item[field])[:400], "cites": cites})
            else:
                out["dropped"] += 1
    return out


def _finish(files, day: str, outcome: dict, analysis: dict | None) -> dict:
    reviews = _trade_reviews(files, day, analysis)
    if reviews:
        outcome["trade_reviews"] = reviews
        body = [f"# Trade reviews {day}", "",
                "_The analyst agent's view of each trade, winners and losers. Opinions, not rules._", ""]
        for r in reviews:
            body += [f"## {r['trade']} ({r['result']})", "", f"- What drove it: {r['what_drove_it']}",
                     f"- What worked: {r['what_worked']}", f"- What went wrong: {r['what_went_wrong']}",
                     f"- Lesson: {r['lesson']}", ""]
        files.write(f"knowledge-base/trade-reviews/{day}.md", "\n".join(body), f"Trade reviews {day}")
    learned = _execution_learning(files, day)
    if learned:
        outcome["execution_learning"] = learned
        if learned["lessons"]:
            files.append("knowledge-base/lessons.md", "".join(
                f"- {day} (execution, {', '.join(l['cites'])}): {l['lesson']}\n" for l in learned["lessons"]),
                f"Execution lessons {day}")
    if analysis and analysis.get("lessons"):
        outcome["lessons"] = [str(l)[:400] for l in analysis["lessons"][:3]]
        files.append("knowledge-base/lessons.md",
                     "".join(f"- {day}: {l}\n" for l in analysis["lessons"][:3]), f"Lessons {day}")
    files.write(f"review/outcomes/{day}.json", json.dumps(outcome, indent=1, default=str) + "\n",
                f"Review outcome {day}")
    inbox = f"review/inbox/{day}"
    inputs = {name: files.read(f"{inbox}/{name}") or "" for name in
              ("facts.json", "learning.json", "analysis.json", "proposals.json", "critiques.json")}
    audit.record(files, day, "validator", who="validator (plain code)", inputs=inputs, output=outcome)
    return outcome

"""The nightly self-improvement loop. Same steps for both reviewers.

    observe -> hypothesize -> test one change -> keep it only if it wins -> record everything

Outputs (all through the FileStore, so they land in the repo):
* config/params.json                  updated only when a change is accepted
* knowledge-base/changelog.md         every proposal, accepted or not
* knowledge-base/experiments/...      the full record of the test
* knowledge-base/lessons.md           lessons the reviewer added
* review/outcomes/<day>.json          machine-readable outcome, used by the daily report
"""

from __future__ import annotations

import json
import re

from .. import params as params_mod
from ..knowledge import journal
from ..storage import FileStore
from .experiment import ExperimentResult, load_recent_bars, run_experiment
from .packet import build_packet
from .reviewers.base import Reviewer

WINDOW_DAYS = 40


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def current_params(files: FileStore) -> dict:
    return params_mod.merged(json.loads(files.read("config/params.json") or "{}"))


def prepare(files: FileStore, day: str) -> str:
    packet = build_packet(files, day, current_params(files))
    files.write(f"review/inbox/{day}/packet.md", packet, f"Review packet {day}")
    return packet


def run_review(files: FileStore, day: str, reviewer: Reviewer, bars=None) -> dict:
    params = current_params(files)
    packet = files.read(f"review/inbox/{day}/packet.md") or build_packet(files, day, params)
    proposal = reviewer.propose(packet, day)
    if proposal is None:
        return {"day": day, "status": "waiting for reviewer"}

    outcome: dict = {"day": day, "reviewer": proposal.reviewer, "proposal": proposal.to_dict()}

    if proposal.lessons:
        files.append("knowledge-base/lessons.md",
                     "".join(f"- {day}: {l}\n" for l in proposal.lessons), f"Lessons {day}")

    if proposal.action == "no_change":
        outcome.update(status="no change", decision="no change proposed")
        _record(files, day, outcome, None)
        return outcome

    try:
        old_value = params_mod.get_path(params, proposal.path)
        candidate = params_mod.with_change(params, proposal.path, proposal.proposed_value)
    except (KeyError, ValueError) as e:
        outcome.update(status="rejected", decision=f"not allowed: {e}")
        _record(files, day, outcome, None)
        return outcome

    if bars is None:
        bars = load_recent_bars(files, WINDOW_DAYS)
    result = run_experiment(bars, params, candidate)
    outcome.update(
        status="accepted" if result.accepted else "rejected",
        decision=result.reason, old=old_value, new=proposal.proposed_value,
        experiment={"baseline": result.baseline, "candidate": result.candidate,
                    "halves": result.halves, "days": result.days},
    )
    if result.accepted:
        files.write("config/params.json", params_mod.dumps(candidate),
                    f"Review {day}: {proposal.path} {old_value} -> {proposal.proposed_value}")
        outcome["params_version"] = candidate["version"]
    _record(files, day, outcome, result)
    return outcome


def _record(files: FileStore, day: str, outcome: dict, result: ExperimentResult | None) -> None:
    p = outcome["proposal"]
    record_path = f"knowledge-base/experiments/{day}-{_slug(p.get('path') or 'no-change')}.md"
    body = [
        f"# Review {day}",
        f"- Reviewer: {outcome['reviewer']}",
        f"- Status: **{outcome['status']}**, {outcome['decision']}",
        "", "## What the reviewer saw", p["observations"],
        "", "## Hypothesis", p["hypothesis"] or "_none_",
        "", "## Change", f"`{p['path']}`: {outcome.get('old')} -> {outcome.get('new')}" if p["path"] else "_none_",
        "", "## Expected effect", p["expected_effect"] or "_none_",
    ]
    if result is not None:
        body += ["", "## Test", f"Window: {result.days} sessions.",
                 f"- Baseline: {json.dumps(result.baseline)}", f"- Candidate: {json.dumps(result.candidate)}",
                 *[f"- {h['half']} half: baseline {h['baseline_net']}, candidate {h['candidate_net']}"
                   for h in result.halves]]
    journal.write_experiment(files, record_path, "\n".join(body) + "\n")
    if p["action"] == "change":
        journal.append_changelog(files, {
            "day": day, "path": p["path"], "old": outcome.get("old"), "new": outcome.get("new"),
            "decision": outcome["status"], "hypothesis": p["hypothesis"], "reviewer": outcome["reviewer"],
            "baseline": json.dumps(result.baseline) if result else "n/a",
            "candidate": json.dumps(result.candidate) if result else "n/a",
            "decision_reason": outcome["decision"], "record": record_path,
        })
    outcome["record"] = record_path
    files.write(f"review/outcomes/{day}.json", json.dumps(outcome, indent=1, default=str), f"Review outcome {day}")

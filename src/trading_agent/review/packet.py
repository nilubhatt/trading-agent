"""The review packet: everything a reviewer needs, as one Markdown document.

Both reviewers get the identical packet, so the in-channel and the API versions make
decisions from the same information.
"""

from __future__ import annotations

import json

from .. import params as params_mod
from ..storage import FileStore
from .proposal import PROPOSAL_SCHEMA

INSTRUCTIONS = """\
You are the nightly reviewer for a paper-trading agent that trades US ETFs intraday on
Alpaca's paper account ($100k). Your job is to improve it like a careful scientist.

Rules you must follow:
1. Read the knowledge base excerpts below before deciding. Respect earlier lessons.
2. Propose AT MOST ONE parameter change, chosen from the tunable list, inside its range.
   Or propose no change if the evidence is thin (few trades, or a change was made in the
   last 2 sessions and has not had time to show its effect).
3. You cannot change the guardrails (1% daily loss stop, 10% drawdown halt, flat by the
   close, paper only) or any code. Do not suggest it.
4. State a testable hypothesis: what you change, what you expect, and why, citing the
   trades or notes that led you there. Every change is backtested against the current
   settings before it goes live; it is kept only if it does better on both halves of the
   recent data.
5. Prefer changes that reduce losses and costs over ones that chase bigger wins.
6. Add 0-3 short lessons in plain language worth keeping in the knowledge base.

Answer with JSON only, matching this schema (proposed_value_json is the new value written
as JSON, e.g. "1.25", "true" or "\\"15:00\\""; use "" when action is no_change):
"""


def _tail(text: str | None, n_chars: int) -> str:
    if not text:
        return "_(empty)_"
    return text if len(text) <= n_chars else "...\n" + text[-n_chars:]


def build_packet(files: FileStore, day: str, params: dict, recent_days: int = 5) -> str:
    journals = [p for p in files.list("knowledge-base/journal") if p.endswith(".md") and "README" not in p]
    recent = journals[-recent_days:]

    tunables = []
    for path in params_mod.allowed_paths():
        spec = params_mod.spec_for(path)
        current = params_mod.get_path(params, path)
        rng = f"choices {list(spec.choices)}" if spec.choices else (
            "true/false" if isinstance(spec.default, bool) else f"range {spec.low} to {spec.high}")
        tunables.append(f"- `{path}` = {json.dumps(current)} ({rng}) {spec.help}")

    sections = [
        f"# Review packet for {day}",
        "## Instructions",
        INSTRUCTIONS + "```json\n" + json.dumps(PROPOSAL_SCHEMA, indent=1) + "\n```",
        "## Current parameters",
        "```json\n" + params_mod.dumps(params) + "```",
        "## Tunable parameters (the only things you may change)",
        "\n".join(tunables),
        "## Lessons so far",
        _tail(files.read("knowledge-base/lessons.md"), 6000),
        "## Recent changes (change log)",
        _tail(files.read("knowledge-base/changelog.md"), 6000),
        "## How exits work (trade management)",
        _tail(files.read("knowledge-base/trade-management/exits.md"), 5000),
        "## Strategy notes",
    ]
    for name, cfg in params["strategies"].items():
        if cfg.get("enabled"):
            sections.append(f"### {name}")
            sections.append(_tail(files.read(f"knowledge-base/strategies/{name}/README.md"), 4000))
            sections.append(_tail(files.read(f"knowledge-base/strategies/{name}/results.md"), 2000))
    sections.append("## Research and course notes index")
    for d in ("knowledge-base/research", "knowledge-base/courses", "knowledge-base/books", "knowledge-base/charts"):
        sections.append(f"- {d}: " + (", ".join(files.list(d)) or "none yet"))
    sections.append(f"## Trade journals (last {len(recent)} sessions)")
    for j in recent:
        sections.append(_tail(files.read(j), 8000))
    return "\n\n".join(sections) + "\n"

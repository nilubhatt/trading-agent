"""Runs the nightly review in a fixed order and logs every step. No step can skip another.

    end of day  -> prepare(): facts table + packet            (plain code)
    agents      -> analyst -> strategist -> critic             (AI, each separately; propose only)
    validator   -> validate_day(): rules, evidence, critic veto, backtest with held-back days,
                   sign accepted settings                       (plain code)
    report      -> daily report                                 (plain code)

In the API version ``run_agents`` makes three separate Claude API calls. In the in-channel
version a scheduled routine runs the same three roles as separate subagents and writes the same
three files (see docs/CHANNEL_ROUTINE.md); ``check_agent_file`` checks each before it is saved.
Either way the agents only ever write files in ``review/inbox/<day>/``.
"""

from __future__ import annotations

import json
from typing import Callable

from . import audit, discipline, roles
from .experiment import load_recent_bars
from .facts import build_facts
from .packet import build_packet
from .validator import WINDOW_DAYS, current_params

AgentCall = Callable[[str, str, dict], tuple[str, str]]  # (role, prompt, schema) -> (answer text, who)


def inbox(day: str) -> str:
    return f"review/inbox/{day}"


def prepare(files, day: str, bars=None) -> dict:
    params = current_params(files)
    if bars is None:
        bars = load_recent_bars(files, WINDOW_DAYS)
    facts = build_facts(files, day, params, bars)
    try:
        audit_out = discipline.audit_day(files, day, params)
        discipline.append_to_journal(files, day, audit_out)
    except Exception as e:  # the review still runs; the report says the audit failed
        audit_out = None
        files.write(f"review/discipline/{day}.json", json.dumps({"day": day, "error": f"{type(e).__name__}: {e}"}) + "\n",
                    f"Discipline audit failed {day}")
    packet = build_packet(files, day, params, facts)
    files.write(f"{inbox(day)}/facts.json", json.dumps(facts, indent=1) + "\n", f"Review facts {day}")
    files.write(f"{inbox(day)}/packet.md", packet, f"Review packet {day}")
    audit.record(files, day, "prepare", who="prepare (plain code)", inputs={}, output={
        "live_sessions": facts["live_sessions"], "backtest_sessions": facts["backtest_sessions"],
        "metrics": len(facts["metrics"]), "trades": len(facts["trades"]), "params_version": params.get("version")})
    return facts


def run_agents(files, day: str, call: AgentCall) -> dict:
    """Run analyst, strategist and critic in order; each gets only its own inputs."""
    packet = files.read(f"{inbox(day)}/packet.md")
    if not packet:
        raise RuntimeError(f"no packet for {day}; run prepare first")
    answers: dict[str, dict] = {}
    for role in ("analyst", "strategist", "critic"):
        prompt = roles.prompt_for(role, packet, analysis=answers.get("analyst"), proposals=answers.get("strategist"))
        text, who = call(role, prompt, roles.ROLES[role]["schema"])
        value = roles.parse(role, text)
        answers[role] = value
        files.write(f"{inbox(day)}/{roles.ROLES[role]['file']}", json.dumps(value, indent=1) + "\n",
                    f"Review {day}: {role}")
        audit.record(files, day, role, who=who, inputs={"prompt": prompt}, output=value)
    return answers


def check_agent_file(files, day: str, role: str, who: str) -> dict:
    """In-channel version: check an agent's file has the right shape and log it in the audit trail."""
    path = f"{inbox(day)}/{roles.ROLES[role]['file']}"
    text = files.read(path)
    if text is None:
        raise FileNotFoundError(path)
    value = roles.parse(role, text)
    audit.record(files, day, role, who=who, inputs={"packet": files.read(f"{inbox(day)}/packet.md") or ""},
                 output=value)
    return value

"""Checks that a proposal's cited evidence exists in the facts table and matches it.

A metric matches when the cited value is within 1% of the fact or within 0.01, whichever is
larger. A trade reference must name a trade in the facts table. A proposal must cite at least
one metric, and at least one cited metric or trade must be about the proposal's own scope
(its group, one of the group's symbols, or ``account`` for an account change).
"""

from __future__ import annotations

from ..universe import GROUPS


def _about_scope(key: str, scope: str) -> bool:
    if scope == "account":
        return True
    syms = GROUPS.get(scope, ())
    return f".group.{scope}." in f".{key}." or any(
        f".symbol.{s}." in f".{key}." or key.endswith(f".{s}") for s in syms)


def check(proposal: dict, facts: dict) -> list[str]:
    problems: list[str] = []
    ev = proposal.get("evidence") or {}
    metrics = ev.get("metrics") or []
    trades = ev.get("trades") or []
    scope = proposal.get("scope", "")
    if not metrics:
        problems.append("cites no metrics from the facts table")
    on_scope = False
    for m in metrics:
        key, value = m.get("key"), m.get("value")
        if key not in facts["metrics"]:
            problems.append(f"metric '{key}' is not in the facts table")
            continue
        fact = facts["metrics"][key]
        if not isinstance(value, (int, float)) or abs(value - fact) > max(0.01, abs(fact) * 0.01):
            problems.append(f"metric '{key}' cited as {value}, but the fact is {fact}")
            continue
        on_scope = on_scope or _about_scope(key, scope)
    for ref in trades:
        t = facts["trades"].get(ref)
        if t is None:
            problems.append(f"trade '{ref}' is not in the facts table")
            continue
        on_scope = on_scope or scope == "account" or t["symbol"] in GROUPS.get(scope, ())
    if metrics and not on_scope and not problems:
        problems.append(f"none of the cited evidence is about {scope}")
    return problems

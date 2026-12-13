"""A reviewer's proposal: exactly one parameter change, with the reasoning behind it."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict

# JSON schema the reviewer's answer must match (used for the Claude API's structured output
# and to validate the file the in-channel reviewer writes).
PROPOSAL_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["change", "no_change"]},
        "observations": {"type": "string"},
        "hypothesis": {"type": "string"},
        "path": {"type": "string"},
        "proposed_value_json": {"type": "string"},
        "expected_effect": {"type": "string"},
        "lessons": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["action", "observations", "hypothesis", "path", "proposed_value_json",
                 "expected_effect", "lessons"],
    "additionalProperties": False,
}


@dataclass
class Proposal:
    action: str  # "change" or "no_change"
    observations: str  # what the reviewer saw in today's trades
    hypothesis: str  # "If X then Y because Z"
    path: str  # dotted parameter path, e.g. risk.trail_atr_mult
    proposed_value: object
    expected_effect: str
    lessons: list[str]
    reviewer: str = ""

    @classmethod
    def from_json(cls, text: str, reviewer: str) -> "Proposal":
        d = json.loads(text)
        missing = [k for k in PROPOSAL_SCHEMA["required"] if k not in d]
        if missing:
            raise ValueError(f"proposal is missing {missing}")
        if d["action"] not in ("change", "no_change"):
            raise ValueError("action must be 'change' or 'no_change'")
        value = json.loads(d["proposed_value_json"]) if d["action"] == "change" else None
        return cls(d["action"], d["observations"], d["hypothesis"], d["path"], value,
                   d["expected_effect"], list(d.get("lessons") or []), reviewer)

    def to_dict(self) -> dict:
        return asdict(self)

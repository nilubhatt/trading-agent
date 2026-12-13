"""Audit trail: every agent's and checker's input and output, by day.

``audit/<day>/<step>.json`` holds who ran the step, when, the SHA-256 of what it read and what
it wrote, and the output itself. Inputs are stored as hashes plus the file paths they came
from, so the trail stays small but anyone can recompute the hash and confirm what an agent saw.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def record(files, day: str, step: str, *, who: str, inputs: dict[str, str], output, note: str = "") -> str:
    out_text = output if isinstance(output, str) else json.dumps(output, indent=1, default=str)
    entry = {
        "step": step, "who": who, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": {name: {"sha256": sha(text), "chars": len(text)} for name, text in inputs.items()},
        "output_sha256": sha(out_text), "note": note,
        "output": output if not isinstance(output, str) else out_text,
    }
    path = f"audit/{day}/{step}.json"
    files.write(path, json.dumps(entry, indent=1, default=str) + "\n", f"Audit {day} {step}")
    return path

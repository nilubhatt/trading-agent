"""The Claude API reviewer (AWS always-on version).

Needs the ``anthropic`` package and an API key in ``ANTHROPIC_API_KEY`` (set by the Lambda
from AWS Secrets Manager; never in code or the repo). The answer is constrained to the
proposal JSON schema, so it can be parsed without guesswork.
"""

from __future__ import annotations

import os

from ..proposal import PROPOSAL_SCHEMA, Proposal

DEFAULT_MODEL = "claude-opus-5-5"


class ClaudeApiReviewer:
    name = "claude-api"

    def __init__(self, model: str | None = None, effort: str = "high"):
        import anthropic  # imported here so the trading Lambda never needs it

        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
        self.model = model or os.environ.get("REVIEW_MODEL", DEFAULT_MODEL)
        self.effort = effort

    def propose(self, packet: str, day: str) -> Proposal | None:
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={
                "effort": self.effort,
                "format": {"type": "json_schema", "schema": PROPOSAL_SCHEMA},
            },
            messages=[{"role": "user", "content": packet}],
        )
        if response.stop_reason == "refusal":
            raise RuntimeError(f"review declined by the model: {getattr(response, 'stop_details', None)}")
        text = next(b.text for b in response.content if b.type == "text")
        return Proposal.from_json(text, f"{self.name}:{response.model}")

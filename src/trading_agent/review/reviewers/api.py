"""Claude API calls for the review agents (AWS always-on version).

The key is read from the environment (``ANTHROPIC_API_KEY``), which the Lambda fills from an
SSM Parameter Store SecureString at start-up; never from code or the repo. Each role is its own
API call with no shared history, and its answer is held to that role's JSON schema.
"""

from __future__ import annotations

import os

DEFAULT_MODEL = "claude-opus-5-5"


class ClaudeApiAgents:
    def __init__(self, model: str | None = None, effort: str = "high"):
        import anthropic  # imported here so the trading Lambda never needs it

        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("REVIEW_MODEL", DEFAULT_MODEL)
        self.effort = effort

    def __call__(self, role: str, prompt: str, schema: dict) -> tuple[str, str]:
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": self.effort, "format": {"type": "json_schema", "schema": schema}},
            messages=[{"role": "user", "content": prompt}],
        )
        if response.stop_reason == "refusal":
            raise RuntimeError(f"{role} declined by the model: {getattr(response, 'stop_details', None)}")
        text = next(b.text for b in response.content if b.type == "text")
        return text, f"{role} agent (claude-api:{response.model})"

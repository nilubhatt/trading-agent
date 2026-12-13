"""Reviewer interface. A reviewer reads the packet and returns one Proposal.

Two implementations share everything else in the loop:

* ChannelReviewer: for the "subscription" version. The packet is written to the repo; Claude
  in the Duet channel (a scheduled routine) reads it and writes ``proposal.json`` back.
* ClaudeApiReviewer: for the AWS always-on version. Calls the Claude API with a key stored
  in AWS Secrets Manager.
"""

from __future__ import annotations

from typing import Protocol

from ..proposal import Proposal


class Reviewer(Protocol):
    name: str

    def propose(self, packet: str, day: str) -> Proposal | None:
        """Return a Proposal, or None if the answer is not available yet."""

"""The in-channel reviewer (subscription version, no API key).

Flow, run by a scheduled routine in the Duet channel after the close:

1. ``trading-agent review prepare`` writes ``review/inbox/<day>/packet.md``.
2. Claude reads the packet and writes ``review/inbox/<day>/proposal.json`` (schema in the
   packet). Claude edits nothing else: no code, no params file.
3. ``trading-agent review run --reviewer channel`` picks up the proposal, backtests it, and
   applies it only if it passes, exactly as the API version does.
"""

from __future__ import annotations

from ...storage import FileStore
from ..proposal import Proposal


class ChannelReviewer:
    name = "claude-in-channel"

    def __init__(self, files: FileStore):
        self.files = files

    def inbox(self, day: str) -> str:
        return f"review/inbox/{day}"

    def write_packet(self, packet: str, day: str) -> str:
        path = f"{self.inbox(day)}/packet.md"
        self.files.write(path, packet, f"Review packet {day}")
        return path

    def propose(self, packet: str, day: str) -> Proposal | None:
        if self.files.read(f"{self.inbox(day)}/packet.md") is None:
            self.write_packet(packet, day)
        text = self.files.read(f"{self.inbox(day)}/proposal.json")
        if not text:
            return None
        return Proposal.from_json(text, self.name)

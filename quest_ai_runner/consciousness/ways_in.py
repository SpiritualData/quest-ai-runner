"""``take-in-the-world``: a person or a program reaches the runner from wherever they work and is understood the same way.

The area arm ``ways_in`` takes the ways in as typed seats and offers the area's one line, ``take_in(message)``: the channels its context
is fed from. The members are the live channel (Intake Sources), input that arrives while a run works (``receive-input-mid-run``) and the
sources that feed a card's context (``feed-context-sources``), each built on first use.
"""
from __future__ import annotations

from typing import Any, Mapping

from esoi import implementation
from esoi import Lazy

from quest_ai_runner.body.intake_sources.interface import ContextFeeding
from quest_ai_runner.consciousness.request_intake.interface import ChannelTransport
from quest_ai_runner.consciousness.request_intake.interface import InputInbox


@implementation("take-in-the-world", "ways_in")
class WaysIn:
    """``take_in`` returns the sources that feed a message's context; the other methods hand a request to the member that owns that way in."""
    REQUIRES = ()     # the seats it is handed

    def __init__(self, channels: Lazy[ChannelTransport], inbox: Lazy[InputInbox], feeds: Lazy[ContextFeeding]) -> None:
        self.channels, self.inbox, self.feeds = channels, inbox, feeds

    def take_in(self, message: str) -> Mapping[str, Any]:
        return {"sources": sorted(self.feeds.describe_sources())}

    def reply(self, reply: Any) -> Any:
        return self.channels.send(reply)

    def hold(self, conversation_id: str, message: str) -> None:
        self.inbox.push(conversation_id, message)

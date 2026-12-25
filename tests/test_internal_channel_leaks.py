"""The internal channel never carries the person's own words, and never fabricates a reply.

Round 2 of the leaking-chat-bubble fix. The first pass gave the four REPLY-producing calls a voice
contract (see test_reply_voice_separation.py), which killed the third-person narration inside the
answer. Two leaks survived it, because the answer stage does not produce them:

  1. THE META-ECHO ("Understood as: Hello. How can I help you with your Quests today?") comes from
     the goal-condition calls, ``_derive_goal_condition`` and ``_understand_input``. Those went out
     with NO system prompt, so a cheap model handed a bare "Hello" did the only thing it knows how to
     do with a greeting: it answered it. That answer became the turn's goal condition, and the goal
     condition is what the understanding event carries.

  2. THE VERBATIM CONVERSATION DUMP in the retrieval panel. A conversation-history card is titled
     with the raw user turn it came from (core/turn_context_store.py), and both the card titles and
     the source items rode out on EVENT_CONTEXT untouched, so a consumer that rendered them replayed
     the chat back at the person: "Hi", "User: Hi...", "Hello".

So: a greeting must cost no LLM call and emit no understanding event; the goal-condition calls must
carry GOAL_CONDITION_SYSTEM; and nothing leaving on EVENT_CONTEXT may quote the conversation.
"""
from typing import Any, List

from hubofhubs.api import ProgressEvent
from hubofhubs.api import EVENT_CONTEXT, EVENT_UNDERSTANDING
from hubofhubs.api import ModelRegistry
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import GOAL_CONDITION_SYSTEM

from .conftest import StubProvider, StubRetrieval


class _RecordingSink:
    def __init__(self) -> None:
        self.events: List[ProgressEvent] = []

    def update(self, event: ProgressEvent, mode: Any = None) -> None:
        self.events.append(event)

    def of_type(self, event_type: str) -> List[ProgressEvent]:
        return [e for e in self.events if e.type == event_type]


# ---------------------------------------------------------------------------
# 1. The meta-echo: a greeting has nothing to resolve
# ---------------------------------------------------------------------------


def test_understanding_contract_forbids_answering_the_message():
    """A future prompt edit must not silently drop the clauses that stop the model replying."""
    text = GOAL_CONDITION_SYSTEM.lower()
    assert "never answer the message" in text
    assert "never greet" in text
    assert "not in a conversation" in text
    assert "understood as" in text, "it must forbid emitting the preamble itself"
    assert "—" not in GOAL_CONDITION_SYSTEM, "brand voice: no em dashes"


# ---------------------------------------------------------------------------
# 2. The verbatim conversation dump on EVENT_CONTEXT
# ---------------------------------------------------------------------------


def orch_context_events(sink: _RecordingSink) -> List[ProgressEvent]:
    return sink.of_type(EVENT_CONTEXT)

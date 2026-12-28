"""The ``next_step_messages`` work source: send people the one templated message for the next step they have not taken.

Quest decides who is due and what may be sent (``/api/admin/next-step-messages``: audience, preferences, once a day, never twice for a step).
This source asks who is due before any model is asked, and it GATES the run: with nobody due, an autopilot that checks it is closed as skipped.
It is checked through an autopilot's ``also_checks``. A lane whose account may not use the API reads nothing due.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, List, Mapping, Sequence

from quest_ai_runner.intelligence.proactivity.autopilot_defaults import log
from quest_ai_runner.intelligence.proactivity.autopilot_sources import WorkSource, register_source

PATH = "/api/admin/next-step-messages/due"
SOURCE_NAME = "next_step_messages"

SCOPE = "move the people who are due onward with the one templated message for their next step, and learn which wording works."

RULES = """- The people listed below are the only ones to write to. Quest refuses anyone else; never try another route (no other mailer, no database write, no configuration or membership change).
- For each: read the person, preview the message, then send it, or leave them and say why in one line. At most one added sentence per person, only from what the read returned.
- A refusal from Quest is final for this run. Never retry it in another channel to get around a preference.
- Change a template only when its metrics give a reason, one change at a time, with the reason in its note.
- Anything beyond this (a wider audience, a new step, a claim about price or results) is a person's decision: raise ONE create_decision."""


def messages_due(client: Any) -> List[Mapping[str, Any]]:
    """Who is due, as work items. A failed read is logged and reads as nobody."""
    try:
        state = client.send_request("GET", PATH) or {}
    except Exception as error:  # noqa: BLE001 -- a failed read must not abort the pass
        log.warning("next_step_messages: could not read who is due: %s", error)
        return []
    return [{"id": str(p.get("user_id")), "what": f"user {p.get('user_id')}: next step {p.get('step')}"} for p in state.get("people") or []]


def next_step_purpose(client: Any) -> WorkSource:
    def due_items(now: datetime) -> Sequence[Mapping[str, Any]]:
        return messages_due(client)
    return WorkSource(SOURCE_NAME, SCOPE, RULES, due_items, gates_run=True)


def register_for(client: Any) -> WorkSource:
    """Register the source bound to this lane's Quest client (the autopilot pass does this once at construction)."""
    return register_source(next_step_purpose(client))

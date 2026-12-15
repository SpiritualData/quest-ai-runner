"""The ``get_schedule`` tool: what is on a person's schedule for one day, across every quest.

Role: one read-only registry tool over the Quest client's ``get_schedule(day)``. It answers "what is on my schedule tomorrow", "when am I free this
afternoon" and "what did I have yesterday", and it is read before a goal is placed at a time (``create_quest_goal`` and ``create_or_update_quest_goal``
take ``start_time``). The server writes the text for a model (timed items in order, the day's unscheduled goals and habits, external calendar events and
the free gaps), so the tool passes it through and adds nothing of its own. It is registered into the standard catalog when this module loads.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env, quest_credentials_present
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_OPERATION_BUILDERS, read_failure_reason


def get_schedule_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        day = str(args.get("day") or "").strip() or "today"
        client = factory()
        payload = client.get_schedule(day)
        if not isinstance(payload, dict) or payload.get("success") is False:
            reason = (str(payload.get("error") or "").strip() if isinstance(payload, dict) else "") or read_failure_reason(client)
            return ToolResult(ok=False, text=(
                f"The schedule for {day} could not be read just now ({reason}). Do not assume anything about it: do not say the day is free or "
                f"busy, and do not make up items or times; say the schedule could not be read."))
        return ToolResult(ok=True, data=payload, text=str(payload.get("text") or f"The schedule for {day} was read but has no text."))

    return ToolSpec(
        name="get_schedule",
        handler=handler,
        description=("Read one day of the person's schedule across all their quests: the timed items in order with start and end, the day's goals and habits "
                     "that have no time, external calendar events, and the free gaps between timed items. The day is read in the person's own time zone."),
        when_to_use=("The person asks what is on their schedule, calendar, agenda or plan for a day (today, tomorrow, yesterday or a date), when they are free "
                     "or busy, or what they had yesterday. ALSO BEFORE placing a new goal at a time: read the day first, then start it right after the end of "
                     "the item the person named, or in a gap long enough for it, and pass that start_time to create_quest_goal."),
        when_not_to_use="A quest's whole goal list with due days (use list_quest_goals).",
        parameters={"type": "object", "properties": {
            "day": {"type": "string", "default": "today",
                    "description": "today (the default), tomorrow, yesterday, or a date written YYYY-MM-DD, in the person's own time zone."}}},
        mutates=False, workflow_step=False, origin="standard",
        keywords=("schedule", "calendar", "agenda", "today", "tomorrow", "yesterday", "free", "busy", "time", "slot", "when", "morning", "afternoon",
                  "evening", "day", "plan"))


SCHEDULE_BUILDERS = {"get_schedule": lambda env: get_schedule_spec(env) if quest_credentials_present(env) else None}
STANDARD_TOOL_BUILDERS.update(SCHEDULE_BUILDERS)
QUEST_OPERATION_BUILDERS.update(SCHEDULE_BUILDERS)  # one list of Quest operations

"""Muscle Memory, QAR's arm: the practiced operations of Quest's standard tools, and the planner note that offers them.

Role: the hub's ``DeclaredOperations`` ranks a consumer's declared operations against a request (TF-IDF, no model call). This arm adds what knows Quest: the
default declaration of the standard tools (``STANDARD_OPERATIONS``, data), the filter that offers only an operation whose tools are in the turn's registry, and
the one planner-only note that tells the planner, before its first step, which practiced operation fits the request and exactly how to call it. The note is an
offer: the planner still decides (its structured decision is never second-guessed). Calls are written in the planner's own vocabulary: ``action "tool"`` with
``tool_calls`` of ``{"name": <tool>, "args": {...}}``. Env: ``QAR_MUSCLE_MEMORY=0`` turns it off (read in ``body/configuration/cli_config.py``).
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from hubofhubs.api import DeclaredOperations
from esoi import implementation

log = logging.getLogger("quest_ai_runner.muscle_memory")

#: How many practiced operations one turn is offered.
OFFER_LIMIT = 3

#: What each operation needs from the turn's registry (``tools``) is declared with it; ``examples`` are phrasings of requests it serves.
STANDARD_OPERATIONS: Sequence[Mapping[str, Any]] = (
    {
        "name": "get_schedule",
        "tools": ["get_schedule"],
        "when": "what is on my schedule, calendar or agenda for a day, when am I free or busy, what did I have yesterday, what do I have today or tomorrow",
        "examples": ["what's on my schedule tomorrow", "what do I have today", "am I free this afternoon", "what did I have yesterday",
                     "show my calendar for friday", "what is my agenda for the day"],
        "call": 'action "tool", tool_calls [{"name": "get_schedule", "args": {"day": "today|tomorrow|yesterday|YYYY-MM-DD"}}]',
        "parameters": {"day": "today (default), tomorrow, yesterday, or a date written YYYY-MM-DD, in the person's own time zone"},
        "response": ("the timed items in order with their start and end times, then the day's untimed goals and habits, and the free gaps between timed "
                     "items when the person asked when they are free"),
        "read_only": True,
    },
    {
        "name": "place_goal_at_time",
        "tools": ["get_schedule", "create_quest_goal"],
        "when": "add or schedule a goal or task at a time, right after another item, or in a free slot on a day",
        "examples": ["add a goal after my standup tomorrow", "schedule a 30 minute goal at 3pm", "put a goal in my free slot on friday",
                     "create a goal right after lunch", "block time for a goal tomorrow morning"],
        "call": ('first action "tool", tool_calls [{"name": "get_schedule", "args": {"day": "<the day>"}}]; then action "tool", tool_calls with ONE '
                 '{"name": "create_quest_goal", "args": {"quest_id": "<that goal\'s own quest>", "title": "<verb-first title>", "period": "<YYYY-MM-DD>", '
                 '"due_date": "<YYYY-MM-DD>", "start_time": "<HH:MM, 24-hour>", "duration_minutes": <minutes>}} per goal'),
        "parameters": {"start_time": "right after the end of the item the person named, or inside a free gap long enough for the goal",
                       "duration_minutes": "the length the person gave, else 30", "quest_id": "each goal goes on its own quest"},
        "response": "each goal named with its quest and the time it was placed at",
        "read_only": False,
    },
    {
        "name": "list_quest_goals",
        "tools": ["list_quest_goals"],
        "when": "which goals a quest has, what is due on a quest, a quest's open goals and their due days",
        "examples": ["what goals are on my quest", "what is due this week on the quest", "list the open goals", "which goals are overdue"],
        "call": 'action "tool", tool_calls [{"name": "list_quest_goals", "args": {"quest_id": "<the quest id>", "open_only": true}}]',
        "parameters": {"quest_id": "the quest's id (find_quest gives it from a name)", "due_within_days": "only goals due within this many days"},
        "response": "the quest's goals with their due days, soonest due first",
        "read_only": True,
    },
    {
        "name": "find_quest",
        "tools": ["find_quest"],
        "when": "which quest a name means, find a quest by its name or words from its outcome, the id of a quest",
        "examples": ["which quest is the subscribers one", "find my fitness quest", "what is the id of the launch quest"],
        "call": 'action "tool", tool_calls [{"name": "find_quest", "args": {"name": "<words from the quest\'s name>"}}]',
        "parameters": {"name": "words from the quest's name or outcome"},
        "response": "the matching quests with the ids to pass as quest_id to the other quest tools",
        "read_only": True,
    },
)


def default_practiced_operations() -> List[Dict[str, Any]]:
    """A copy of QAR's default declaration of Quest's standard tools, for a consumer that wants to extend it."""
    return [dict(operation) for operation in STANDARD_OPERATIONS]


def operations_in_registry(operations: Iterable[Mapping[str, Any]], tool_names: Optional[Iterable[str]]) -> List[Dict[str, Any]]:
    """The declared operations whose tools are all in the turn's registry (an operation that names no ``tools`` is kept); ``None`` names means no registry filter."""
    if tool_names is None:
        return [dict(operation) for operation in operations]
    have = set(tool_names)
    return [dict(operation) for operation in operations if set(operation.get("tools") or ()) <= have]


@implementation("muscle-memory", "quest_standard_tools")
class QuestPracticedOperations(DeclaredOperations):
    """The hub's declared-operations arm over Quest's standard tools, narrowed to the tools the turn's registry offers."""
    REQUIRES = ()

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None):
        declared = STANDARD_OPERATIONS if operations is None else operations
        super().__init__(operations_in_registry(declared, tool_names))


def practiced_operations_note(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], request: str) -> str:
    """The planner-only note for a request: one line per practiced operation that fits it, or ``""``. ``operations`` None is QAR's default declaration. Never raises."""
    try:
        if not str(request or "").strip():
            return ""
        fits = QuestPracticedOperations(operations, tool_names).recall(request, OFFER_LIMIT)
        if not fits:
            return ""
        lines = ["Practiced operations that fit this request (call directly; no discovery needed):"]
        for fit in fits:
            lines.append(f"- {fit['name']}: for {fit['when']}. Call: {fit['call']}. The reply contains: {fit['response']}.")
        return "\n".join(lines)
    except Exception:  # noqa: BLE001 -- an offer is a supporting step and never breaks a turn
        log.debug("practiced operations note failed", exc_info=True)
        return ""

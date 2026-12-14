"""Muscle Memory, QAR's arm: the practiced operations of Quest's standard tools, and the planner note that offers them.

Role: the hub's ``DeclaredOperations`` and ``LabeledExamples`` each rank a consumer's declared operations against a request (no model call); this module
adds what knows Quest: the default declaration of the standard tools (``STANDARD_OPERATIONS``, data) and the one planner-only note that tells the planner,
before its first step, which practiced operation fits the request and exactly how to call it (the hub's ``offer_note``). The note is an offer: the planner
still decides (its structured decision is never second-guessed). Calls are written in the planner's own vocabulary: ``action "tool"`` with ``tool_calls`` of
``{"name": <tool>, "args": {...}}``. Which arm offers operations in a turn is ``practiced_operations_recall`` (``wording``, the default, over
``DeclaredOperations``; ``labeled_examples``, over the hub's ``LabeledExamples``, in ``labeled_examples_store.py``). Env: ``QAR_MUSCLE_MEMORY=0`` turns Muscle
Memory off, ``QAR_PRACTICED_OPERATIONS_RECALL`` sets the recall arm (both read in ``body/configuration/cli_config.py``).
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import DeclaredOperations, available_operations, offer_note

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


#: The recall arm a config value names, to the implementation that offers it.
RECALL_WORDING = "wording"
RECALL_LABELED_EXAMPLES = "labeled_examples"


@implementation("muscle-memory", "quest_standard_tools")
class QuestPracticedOperations(DeclaredOperations):
    """The hub's declared-operations arm over Quest's standard tools, narrowed to the tools the turn's registry offers (the hub's ``available_operations``)."""
    REQUIRES = ()

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None):
        declared = STANDARD_OPERATIONS if operations is None else operations
        super().__init__(available_operations(declared, tool_names))


def recall_arm(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], recall: str) -> Any:
    """The Practicing arm ``recall`` names: ``labeled_examples`` for the hub's ``LabeledExamples`` over Quest's hosted vector store, else (``wording``, the
    default) QAR's ``DeclaredOperations`` arm. An unreachable labeled-examples store recalls nothing; it is never a reason to fall back to the other arm
    (that is a deliberate switch, made once this arm is measured at the same tier, never a per-turn fallback)."""
    if recall == RECALL_LABELED_EXAMPLES:
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import QuestLabeledExamples
        return QuestLabeledExamples(operations, tool_names)
    return QuestPracticedOperations(operations, tool_names)


def practiced_operations_note(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], request: str,
                               recall: str = RECALL_WORDING) -> str:
    """The planner-only note for a request: one line per practiced operation that fits it (the hub's ``offer_note``), or ``""``. ``operations`` None is
    QAR's default declaration. Never raises."""
    try:
        if not str(request or "").strip():
            return ""
        fits = recall_arm(operations, tool_names, recall).recall(request, OFFER_LIMIT)
        return offer_note(fits, call_label="Call")
    except Exception:  # noqa: BLE001 -- an offer is a supporting step and never breaks a turn
        log.debug("practiced operations note failed", exc_info=True)
        return ""

"""Muscle Memory, QAR's arm: the practiced operations of Quest's standard tools, carried out directly or offered to the planner.

Role: the hub's ``DeclaredOperations`` and ``LabeledExamples`` each rank a consumer's declared operations against a request (no model call); the hub's
``carry_out`` (``carried_out.py``) carries a confirmed one through, step by step, with no planner call at all. This module adds what knows Quest: the
default declaration of the standard tools (``STANDARD_OPERATIONS``, data, each with ``steps``/``repeat``/``reply`` for ``carry_out``) and the planner-only
note that tells the planner, before its first step, which practiced operation fits the request and exactly how to call it (the hub's ``offer_note``), for
when the direct path does not take it. Calls are written in the planner's own vocabulary: ``action "tool"`` with ``tool_calls`` of ``{"name": <tool>,
"args": {...}}``. Which arm offers operations in a turn is ``practiced_operations_recall`` (``wording``, the default, over ``DeclaredOperations`` alone;
``labeled_examples``, which tries the wording arm first and only when it recalls nothing asks the hub's ``LabeledExamples`` (``labeled_examples_store.py``)
over Quest's hosted vector store, confirmed by one fast-tier model call: nearness alone cannot tell a supported request from an unsupported one, so it is
never offered unconfirmed, and with no model call available (``ask`` is None) the labeled-examples arm is not consulted at all. Env: ``QAR_MUSCLE_MEMORY=0``
turns Muscle Memory off, ``QAR_PRACTICED_OPERATIONS_RECALL`` sets the recall arm, ``QAR_PRACTICED_OPERATIONS_DIRECT`` turns the direct path off (both read
in ``body/configuration/cli_config.py``).

Comprehensiveness (every standard tool is an entry, by one source): ``TOOL_PATHS`` (below) classifies every name in
``quest_ai_runner.world.tools.tools.STANDARD_TOOL_BUILDERS`` as ``direct`` (declared here, carried out directly once confirmed), ``ask_first`` (sends
something outward or needs a person's consent; never carried out directly, only ever offered) or ``planner`` (needs deliberation, open-ended work, or
judgement no fixed steps can cover; recalled only as an offer). ``practiced_operations_coverage()`` prints the audit a reviewer reads: every tool's path,
its reason, how many labeled examples a ``direct`` entry carries, and whether a case exercises it. Example inputs for a ``direct`` entry come from three
places, in this order of trust: (1) the tool's own ``when_to_use`` and ``keywords``, turned into neutral invented wordings (seed phrasings, written here);
(2) real asks, labelled by hand against an entry in a private cross-repo file this public repo never copies text from (see
``docs/how-to/practiced-operations-real-asks.md``); (3) learning from use, through the hub's ``learned_example``/``unlearned`` once a request is carried
out (or would have been) with nothing to correct it, written into the consumer's own labeled-example store (``labeled_examples_store.add_example``, kept
there because it is Quest's own store, not this module's).
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import DeclaredOperations, available_operations, offer_note

log = logging.getLogger("quest_ai_runner.muscle_memory")

#: How many practiced operations one turn is offered.
OFFER_LIMIT = 3
#: A ``direct`` entry carries at least this many labeled examples, varied in form (question, command, fragment).
MIN_EXAMPLES = 8

#: What each operation needs from the turn's registry (``tools``) is declared with it; ``examples`` are phrasings of requests it serves.
#: ``steps`` (``carry_out``'s ordered list), ``repeat`` and ``reply`` are read only on the direct path; the offer path (``offer_note``) reads only
#: ``name``, ``when``, ``call`` and ``response``, so neither reading is broken by fields the other does not use.
STANDARD_OPERATIONS: Sequence[Mapping[str, Any]] = (
    {
        "name": "get_schedule",
        "tools": ["get_schedule"],
        "when": "what is on my schedule, calendar or agenda for a day, when am I free or busy, what did I have yesterday, what do I have today or tomorrow",
        "examples": ["what's on my schedule tomorrow", "what do I have today", "am I free this afternoon", "what did I have yesterday",
                     "show my calendar for friday", "what is my agenda for the day", "when am I busy tomorrow", "my schedule for monday"],
        "call": 'action "tool", tool_calls [{"name": "get_schedule", "args": {"day": "today|tomorrow|yesterday|YYYY-MM-DD"}}]',
        "parameters": {"day": "today (default), tomorrow, yesterday, or a date written YYYY-MM-DD, in the person's own time zone"},
        "response": ("the timed items in order with their start and end times, then the day's untimed goals and habits, and the free gaps between timed "
                     "items when the person asked when they are free"),
        "read_only": True,
        "steps": [{"call": "get_schedule", "arguments": {"day": "today, tomorrow, yesterday, or YYYY-MM-DD; today if the day is not named"}, "from": "request"}],
        "reply": "result",
    },
    {
        "name": "find_quest",
        "tools": ["find_quest"],
        "when": "which quest a name means, find a quest by its name or words from its outcome, the id of a quest (people may call a quest a project or a plan)",
        "examples": ["which quest is the subscribers one", "find my fitness quest", "what is the id of the launch quest",
                     "which quest has the dentist goal", "what quest is about running", "which quest is my Spanish quest",
                     "which quest is the marathon one", "is there a quest about cooking"],
        "call": 'action "tool", tool_calls [{"name": "find_quest", "args": {"name": "<words from the quest\'s name>"}}]',
        "parameters": {"name": "words from the quest's name or outcome"},
        "response": "the matching quests with the ids to pass as quest_id to the other quest tools",
        "read_only": True,
        "steps": [{"call": "find_quest", "arguments": {"name": "the words the person used for the quest"}, "from": "request"}],
        "reply": "result",
    },
    {
        "name": "list_quest_goals",
        "tools": ["list_quest_goals"],
        "when": "which goals a quest has, what is due or still left to do on a quest, a quest's open goals and their due days (people may call a quest a project or a plan)",
        "examples": ["what goals are on my quest", "what is due this week on the quest", "list the open goals", "which goals are overdue",
                     "what is left on the fitness quest", "show the goals for this quest", "what's due on the subscribers quest",
                     "open goals on this quest"],
        "call": 'action "tool", tool_calls [{"name": "list_quest_goals", "args": {"quest_id": "<the quest id>", "open_only": true}}]',
        "parameters": {"quest_id": "the quest's id (find_quest gives it from a name)", "due_within_days": "only goals due within this many days"},
        "response": "the quest's goals with their due days, soonest due first",
        "read_only": True,
        "steps": [{"call": "list_quest_goals", "arguments": {"open_only": "true unless the person asked for done goals too"}, "from": "request"}],
        "reply": "result",
    },
    {
        "name": "current_goals",
        "tools": ["find_quest", "list_quest_goals"],
        "when": "what are my current, open or outstanding goals, with no one quest named (across every quest reached, not one)",
        "examples": ["what are my current goals", "what goals do I have", "what's on my plate right now", "what are my open goals",
                     "what do I still need to do", "list everything I have open", "what are my outstanding tasks across quests",
                     "what goals am I working on"],
        "call": ('two tool steps, never as a background task: first action "tool", tool_calls [{"name": "find_quest", "args": {"name": ""}}] to list '
                 'every reachable quest, then action "tool", tool_calls with ONE {"name": "list_quest_goals", "args": {"quest_id": "<id>", '
                 '"open_only": true}} per quest found'),
        "parameters": {},
        "response": "the open goals of every quest reached, grouped by quest",
        "read_only": True,
        "steps": [
            {"call": "find_quest", "arguments": {}, "from": "request"},
            {"call": "list_quest_goals", "arguments": {"quest_id": "one of the quest ids find_quest returned"}, "from": "results"},
        ],
        "repeat": True,
        "reply": "say",
    },
    {
        "name": "add_goal",
        "tools": ["find_quest", "create_quest_goal"],
        "when": "add, create or make a one-off goal or task, with no particular time (a quest is named by words, or the turn already has one pinned)",
        "examples": ["add 'call the dentist' to my Spanish quest today", "create a goal on the fitness quest to run 5k",
                     "add a task to the launch quest", "put 'book the flights' on my travel quest", "make a goal to read chapter 4 on my reading quest",
                     "add a goal to pay rent this week", "add a reminder to renew my passport on the admin quest", "create a one-off goal for tomorrow"],
        "call": ('two tool steps, never as a background task: first action "tool", tool_calls [{"name": "find_quest", "args": {"name": "<words from the '
                 'quest\'s name, or empty when the turn already has one pinned>"}}]; then action "tool", tool_calls with ONE {"name": "create_quest_goal", '
                 '"args": {"quest_id": "<found quest id>", "title": "<verb-first title>", "period": "<YYYY-MM-DD or this week>", '
                 '"due_date": "<YYYY-MM-DD, if the person gave a day>", "user_asked_for_this_field": true}}'),
        "parameters": {"title": "verb-first, from the person's own words", "period": "the day asked for, else this week"},
        "response": "the goal named with its quest and period",
        "read_only": False,
        "steps": [
            {"call": "find_quest", "arguments": {"name": "the words naming the quest, or the turn's own pinned quest when none are named"}, "from": "request"},
            {"call": "create_quest_goal", "arguments": {"title": "verb-first goal title from the request", "period": "the day named, else this week"},
             "from": "results"},
        ],
        "reply": "result",
    },
    {
        "name": "place_goal_at_time",
        "tools": ["get_schedule", "create_quest_goal"],
        "when": "add or schedule one or more goals at a time, right after another item, or in a free slot on a day",
        "examples": ["add a goal after my standup tomorrow", "schedule a 30 minute goal at 3pm", "put a goal in my free slot on friday",
                     "create a goal right after lunch", "block time for a goal tomorrow morning", "add 'read chapter 4' to monday at 9",
                     "put 'call the dentist' on my schedule at 2pm today", "schedule two goals tomorrow after my run"],
        "call": ('two tool steps, never as a background task: first action "tool", tool_calls [{"name": "get_schedule", "args": {"day": "<the day>"}}]; '
                 'then action "tool", tool_calls with ONE {"name": "create_quest_goal", "args": {"quest_id": "<that goal\'s own quest>", '
                 '"title": "<verb-first title>", "period": "<YYYY-MM-DD>", "due_date": "<YYYY-MM-DD>", "start_time": "<HH:MM, 24-hour>", '
                 '"duration_minutes": <minutes>}} per goal'),
        "parameters": {"start_time": "right after the end of the item the person named, or inside a free gap long enough for the goal",
                       "duration_minutes": "the length the person gave, else 30", "quest_id": "each goal goes on its own quest"},
        "response": "each goal named with its quest and the time it was placed at",
        "read_only": False,
        "steps": [
            {"call": "get_schedule", "arguments": {"day": "the day named"}, "from": "request"},
            {"call": "create_quest_goal",
             "arguments": {"title": "verb-first goal title", "due_date": "the day named", "start_time": "right after the named item or in a free gap",
                          "duration_minutes": "the length given, else 30"},
             "from": "results"},
        ],
        "repeat": True,
        "reply": "say",
    },
    {
        "name": "move_goal",
        "tools": ["get_schedule", "update_goal"],
        "when": "move, reschedule or retime an existing goal to a new day and/or time",
        "examples": ["move my long run tomorrow to after the conversation class", "reschedule my dentist goal to 3pm",
                     "push my standup goal to friday", "move the passport task to next monday morning", "retime my run to right after lunch",
                     "move today's call the dentist goal to tomorrow", "can you move my reading goal to this evening", "shift my goal to after my meeting"],
        "call": ('three tool steps, never as a background task: get_schedule for the goal\'s own day; get_schedule for the day it moves to (when '
                 'different); then action "tool", tool_calls [{"name": "update_goal", "args": {"goal_id": "<found on the schedule>", '
                 '"due_date": "<new day>", "start_time": "<right after the named item or in a free gap>", "duration_minutes": "<kept from the '
                 'goal, or the length given>"}}]'),
        "parameters": {"goal_id": "found by matching the item the person named against the schedule", "due_date": "the new day",
                       "start_time": "right after the named item's end, or in a free gap, on the new day"},
        "response": "the goal named with its new day and time",
        "read_only": False,
        "steps": [
            {"call": "get_schedule", "arguments": {"day": "the day the goal is on now"}, "from": "request"},
            {"call": "get_schedule", "arguments": {"day": "the day it moves to"}, "from": "request"},
            {"call": "update_goal",
             "arguments": {"goal_id": "the goal named in the request, matched against the schedules just read",
                          "due_date": "the new day", "start_time": "right after the named item's end, or in a free gap on the new day",
                          "duration_minutes": "kept the same unless the person gave a new length"},
             "from": "results"},
        ],
        "reply": "say",
    },
)

#: Every name in ``quest_ai_runner.world.tools.tools.STANDARD_TOOL_BUILDERS`` (59 on 2026-12-14), classified by what it does. ``direct``: declared above,
#: carried out without the planner once a model confirms it. ``ask_first``: sends something outward or needs a person's consent, so it is only ever
#: offered, never carried out. ``planner``: needs deliberation, open-ended judgement, or fixed steps cannot cover it; recalled only as an offer. A new
#: standard tool with no row here fails ``test_every_standard_tool_is_classified`` (comprehensiveness by test, not by care).
TOOL_PATHS: Mapping[str, Mapping[str, str]] = {
    # direct: declared operations above.
    "get_schedule": {"path": "direct", "reason": "a plain read of one day, declared above"},
    "find_quest": {"path": "direct", "reason": "a plain lookup by words, declared above"},
    "list_quest_goals": {"path": "direct", "reason": "a plain read of one quest's goals, declared above"},
    "create_quest_goal": {"path": "direct", "reason": "the write step of add_goal and place_goal_at_time, declared above"},
    "update_goal": {"path": "direct", "reason": "the write step of move_goal, declared above"},
    # ask_first: sends something outward, or affects or needs another person.
    "send_quest_email": {"path": "ask_first", "reason": "sends mail outward; email standards require review"},
    "file_email_draft": {"path": "ask_first", "reason": "files a draft for a person to review before anything goes out"},
    "assign_goal": {"path": "ask_first", "reason": "hands work to a teammate; they should know before it lands on them"},
    "create_decision": {"path": "ask_first", "reason": "raises a question of a person by design; the point is their consent"},
    "delete_quest_experiment": {"path": "ask_first", "reason": "permanent deletion, irreversible"},
    # planner: needs deliberation, judgement, or open-ended work no fixed steps cover.
    "update_quest_outcome": {"path": "planner", "reason": "rewording a quest's own outcome needs judgement about phrasing"},
    "update_quest_name": {"path": "planner", "reason": "renaming the quest is a structural, considered change"},
    "update_quest_purpose": {"path": "planner", "reason": "needs judgement about how to state the quest's purpose"},
    "update_quest_current_state": {"path": "planner", "reason": "needs judgement about what the current state now says"},
    "update_quest_preferences": {"path": "planner", "reason": "needs judgement about what the preference should say"},
    "update_quest_acceptance_criteria": {"path": "planner", "reason": "needs judgement about what counts as done"},
    "update_quest_scope": {"path": "planner", "reason": "needs judgement about what is now in or out of scope"},
    "add_quest_measurable_outcome": {"path": "planner", "reason": "defining a new outcome needs judgement, not a fixed template"},
    "add_quest_strategy": {"path": "planner", "reason": "a strategy's wording and scope need judgement"},
    "create_quest_habit": {"path": "planner", "reason": "a recurring definition (cadence, target) needs judgement"},
    "list_open_decisions_for_quest": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet; not a repeated plain request"},
    "list_asks": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet; not a repeated plain request"},
    "record_ask": {"path": "planner", "reason": "deciding what to record and how needs judgement"},
    "update_ask": {"path": "planner", "reason": "deciding the right status and note needs judgement"},
    "mark_insight_acted_on": {"path": "planner", "reason": "deciding what was done needs judgement"},
    "update_outcome_progress": {"path": "planner", "reason": "the percentage and its evidence need judgement"},
    "add_quest_note": {"path": "planner", "reason": "composing a note's content needs judgement"},
    "list_quest_notes": {"path": "planner", "reason": "a supporting read, not a request with a fixed reply shape of its own yet"},
    "list_quest_workflows": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet"},
    "create_quest_workflow": {"path": "planner", "reason": "designing a workflow's steps needs judgement"},
    "create_goal": {"path": "planner", "reason": "triggered by the AI's own standing instructions, not a plain request"},
    "create_task": {"path": "planner", "reason": "deciding what follow-up work to start needs judgement"},
    "complete_goal": {"path": "planner", "reason": "marking done can need a judgement call on partial or disputed completion"},
    "create_or_update_quest_goal": {"path": "planner", "reason": "keyed, idempotent writes for recurring goals need judgement about the key"},
    "list_intents": {"path": "planner", "reason": "structural navigation, not a repeated request with a fixed reply shape yet"},
    "get_spec": {"path": "planner", "reason": "specification work, exploratory"},
    "refresh_spec": {"path": "planner", "reason": "writing a specification from context needs judgement"},
    "edit_spec_record": {"path": "planner", "reason": "which fields change and how needs judgement"},
    "read_spec_records": {"path": "planner", "reason": "needs a table and record id chosen with judgement"},
    "apply_spec_edit": {"path": "planner", "reason": "a specification edit is consequential and needs judgement"},
    "place_quest": {"path": "planner", "reason": "deciding where a quest belongs needs judgement"},
    "create_sub_intent": {"path": "planner", "reason": "structural, needs judgement about naming and scope"},
    "read_metric_source": {"path": "planner", "reason": "which source and how to read it needs judgement"},
    "keep_milestone_deliverable": {"path": "planner", "reason": "deciding what the deliverable now is needs judgement"},
    "find_specs": {"path": "planner", "reason": "open-ended specification search"},
    "related_specs": {"path": "planner", "reason": "open-ended specification search"},
    "intent_specs": {"path": "planner", "reason": "structural navigation, not a fixed-shape repeated request"},
    "show_spec": {"path": "planner", "reason": "which record and tier needs judgement"},
    "search_cards_and_specs": {"path": "planner", "reason": "open-ended ranked search"},
    "record_metric_result": {"path": "planner", "reason": "stating a measured value and its context needs judgement"},
    "get_metric_card": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet"},
    "propose_metric_value": {"path": "planner", "reason": "evidence and a proposed value need judgement"},
    "find_quest_experiments": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet"},
    "create_quest_experiment": {"path": "planner", "reason": "designing a question and its context needs judgement"},
    "update_quest_experiment": {"path": "planner", "reason": "which details change needs judgement"},
    "investigate_for_quest": {"path": "planner", "reason": "open-ended research"},
    "find_earlier_quest_investigations": {"path": "planner", "reason": "a dev/ops read with no fixed reply shape yet"},
    "mark_quest_investigation_item": {"path": "planner", "reason": "deciding what changed and why needs judgement"},
    "search_scientific_literature": {"path": "planner", "reason": "open-ended research"},
}


def default_practiced_operations() -> List[Dict[str, Any]]:
    """A copy of QAR's default declaration of Quest's standard tools, for a consumer that wants to extend it."""
    return [dict(operation) for operation in STANDARD_OPERATIONS]


def practiced_operations_coverage(case_tools: Optional[Iterable[str]] = None) -> List[Dict[str, Any]]:
    """The comprehensiveness audit, one row per standard tool: ``tool``, ``path``, ``reason``, ``examples`` (labeled examples of the ``direct`` entry
    that uses it, 0 for anything else) and ``exercised`` (``case_tools`` names a tool a live or offline evaluation case already exercises; ``None``
    when the caller did not say). Never raises; a tool missing from ``TOOL_PATHS`` is reported with an empty path, which the comprehensiveness test
    fails on so a new standard tool cannot ship unclassified."""
    exercised = set(case_tools) if case_tools is not None else None
    examples_by_tool: Dict[str, int] = {}
    for operation in STANDARD_OPERATIONS:
        count = len(operation.get("examples") or ())
        for tool in operation.get("tools") or ():
            examples_by_tool[tool] = examples_by_tool.get(tool, 0) + count
    from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS
    rows: List[Dict[str, Any]] = []
    for name in STANDARD_TOOL_BUILDERS:
        row = TOOL_PATHS.get(name, {})
        rows.append({
            "tool": name,
            "path": row.get("path", ""),
            "reason": row.get("reason", ""),
            "examples": examples_by_tool.get(name, 0),
            "exercised": (name in exercised) if exercised is not None else None,
        })
    return rows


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


def recall_arm(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], recall: str,
                ask: Optional[Callable[[str], str]] = None,
                search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None) -> Any:
    """The Practicing arm ``recall`` names. ``wording`` (the default): QAR's ``DeclaredOperations`` arm alone, no model call. ``labeled_examples``: the
    hub's ``ConfirmedRecall`` over two proposers, the wording arm and the hub's ``LabeledExamples`` over Quest's hosted vector store; one fast-tier
    model call (``ask``, put to the hub's ``confirm_by_model``) names the candidate the request asks for, or none. Neither shared words nor nearness
    can tell a supported request from an unsupported one, so in this mode nothing is offered unconfirmed, and with no ``ask`` the wording arm alone
    answers as in the default mode. ``search`` overrides the vector search (a test's stub). An unreachable store only removes its candidates.
    ``operations`` (the declared list this call is built from) is passed straight through to the labeled-examples arm, never a hard-coded catalog
    inside the search, so whatever is synced into the store is always the same list this function recalls over."""
    wording = QuestPracticedOperations(operations, tool_names)
    if recall != RECALL_LABELED_EXAMPLES:
        return wording
    if ask is None:
        return wording
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import QuestLabeledExamples
    from hubofhubs.api import confirm_by_model
    from hubofhubs.api import ConfirmedRecall
    labeled = QuestLabeledExamples(operations, tool_names, search=search)
    declared = STANDARD_OPERATIONS if operations is None else operations
    return ConfirmedRecall([wording, labeled], confirm_by_model(ask), operations=available_operations(declared, tool_names))


def practiced_operations_note(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], request: str,
                               recall: str = RECALL_WORDING, ask: Optional[Callable[[str], str]] = None) -> str:
    """The planner-only note for a request: one line per practiced operation that fits it (the hub's ``offer_note``), or ``""``. ``operations`` None is
    QAR's default declaration. ``ask`` is the fast-tier model call the ``labeled_examples`` mode confirms its nearness candidate with; the default
    ``wording`` mode never calls a model. Never raises."""
    try:
        if not str(request or "").strip():
            return ""
        fits = recall_arm(operations, tool_names, recall, ask).recall(request, OFFER_LIMIT)
        return offer_note(fits, call_label="Call")
    except Exception:  # noqa: BLE001 -- an offer is a supporting step and never breaks a turn
        log.debug("practiced operations note failed", exc_info=True)
        return ""


def carry_out_request(request: str, operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]],
                      ask: Optional[Callable[[str], str]], run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]],
                      context: str = "") -> Dict[str, Any]:
    """Carry a request out directly through the hub's ``carry_out``, over the ``wording`` candidates arm (never ``labeled_examples``: a fast nearness
    search is for recall, not for a safety decision, and ``carry_out`` already pays for its own confirming call). ``run_step`` is the caller's governed
    tool path. Never raises; see ``hubofhubs.api.carry_out`` for the result shape."""
    from hubofhubs.api import carry_out
    try:
        if not str(request or "").strip():
            return {"direct": False, "why": "empty request", "candidate": ""}
        candidates = QuestPracticedOperations(operations, tool_names)
        return carry_out(request, candidates, ask, run_step, context=context)
    except Exception as error:  # noqa: BLE001 -- the direct path never breaks a turn
        log.debug("carry_out_request failed", exc_info=True)
        return {"direct": False, "why": f"carry_out failed: {error}", "candidate": ""}

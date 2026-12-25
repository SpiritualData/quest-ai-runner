"""Muscle Memory, QAR's arm: the practiced operations of Quest's standard tools, carried out directly, recognised and routed, or offered to the planner.

Role: the hub's ``DeclaredOperations`` and ``LabeledExamples`` each rank a consumer's declared operations against a request (``LabeledExamples`` through
Example Matching's voted arm); the hub's ``carry_out`` (``carried_out.py``) carries a confirmed one through, step by step, with no planner call at all. This
module adds what knows Quest: the declaration of the standard tools (``standard_operations()``: data, each entry with ``steps``/``repeat``/``reply``) and the
planner-only note that tells the planner, before its first step, which practiced operation fits the request and exactly how to call it (the hub's
``offer_note``), for when the direct path does not take it.

Comprehensiveness (every standard tool is an entry, by one source): ``tool_entries.generated_entries()`` builds one entry per name in
``quest_ai_runner.world.tools.tools.STANDARD_TOOL_BUILDERS`` from the tool's own ToolSpec, with the hand-written text of ``operation_catalog.py``, and this
module adds the hand-declared composites (``HAND_ENTRIES``: a fixed order of several tools, or steps a ToolSpec cannot say). Each entry has a ``property``:
``read`` (changes nothing: carried out directly when the request asks only for that read), ``write_stated`` (a write whose arguments the person states:
carried out directly once confirmed and every argument is filled from the request), ``ask_first`` (sends outward, involves another person or cannot be
undone) and ``composed`` (its content must be written or researched). The last two are recognised and routed at once, never carried out directly.
``practiced_operations_coverage()`` prints the audit a reviewer reads. Example inputs for an entry come from three places, in this order of trust: (1)
neutral invented wordings written with the catalog; (2) real asks, labelled and reworded neutrally by a private script that never copies their text into
this repository; (3) learning from use: a read or stated write the direct path carried out well adds
its request wording through ``labeled_examples_store.add_example``, off the reply path.

Which arm finds the direct path's candidates is ``practiced_operations_recall`` (``labeled_examples``: Quest's hosted vector store searched through
Example Matching's voted arm, pooled with the wording arm; ``wording``: the wording arm alone). The candidates are only proposals: ``carry_out``'s own
confirming call decides, so a request that is not one operation is never carried out. Env: ``QAR_MUSCLE_MEMORY=0`` turns Muscle Memory off,
``QAR_PRACTICED_OPERATIONS_RECALL`` sets the recall arm, ``QAR_PRACTICED_OPERATIONS_DIRECT`` turns the direct path off (all read in
``body/configuration/cli_config.py``).
"""
from __future__ import annotations

import contextvars
import json
import logging
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import DeclaredOperations, available_operations, elicit, follow_up_operations, offer_note

from quest_ai_runner.body.hands.quest_operations.tools_quest_records import ADDABLE_TEXTS, QUEST_TEXTS
from quest_ai_runner.body.muscle_memory.operation_catalog import ASK_FIRST, COMPOSED, READ, TEXT, WRITE_STATED
from quest_ai_runner.body.muscle_memory.operation_examples import EXTRA_EXAMPLES
from quest_ai_runner.body.muscle_memory.operation_wordings import REAL_ASK_WORDINGS
from quest_ai_runner.body.muscle_memory.operation_actions import defaults_for, original_of
from quest_ai_runner.body.muscle_memory.argument_provenance import apply_to_outcome
from quest_ai_runner.body.muscle_memory.practiced_actions import Kit
from quest_ai_runner.body.muscle_memory.reply_presentation import Names, clock_words, has_internal_id, not_for_a_person, periods_now, plain_text
from quest_ai_runner.body.muscle_memory.tool_entries import (
    FIND_QUEST, NEEDS_COLLECTIONS, NEEDS_GOALS, NEEDS_QUESTS, QUEST_ID_FROM_KNOWN, QUEST_IDS_FOR_READ, ROUTE_STEP, generated_entries, is_direct, property_of, standard_specs)

log = logging.getLogger("quest_ai_runner.muscle_memory")

#: How many practiced operations one turn is offered.
OFFER_LIMIT = 3
#: How many candidates the direct path puts in front of its one confirming call from each arm: the vector arm's nearest four, then the wording arm's two best
#: not already among them (on Quest's cases the wording arm finds many an entry that nearness ranks lower: the right entry is among the six for 93 requests
#: in 100, against 80 for the vector arm's four alone). With the wording arm alone, its best four.
VECTOR_CANDIDATES, WORDING_CANDIDATES, WORDING_ONLY_CANDIDATES = 4, 2, 4
#: An entry the direct path may carry out (a read or a stated write) carries at least this many labeled examples, varied in form (question, command, fragment).
MIN_EXAMPLES = 8
#: A request longer than this many characters is never learned as an example.
LEARN_LIMIT = 200

#: The hand-declared entries: a fixed order of several tools, or steps a ToolSpec cannot say. ``property`` is declared (a tool-named entry's is the same as
#: its tool's); ``steps`` (``carry_out``'s ordered list), ``repeat`` and ``reply`` are read only on the direct path; the offer path (``offer_note``) reads only
#: ``name``, ``when``, ``call`` and ``response``, so neither reading is broken by fields the other does not use.
QUEST_ID = QUEST_ID_FROM_KNOWN
QUEST_ID_FOR_EVERY_QUEST = QUEST_IDS_FOR_READ
HAND_ENTRIES: Sequence[Mapping[str, Any]] = (
    {
        "name": "get_schedule",
        "property": "read",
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
        "property": "read",
        "tools": ["find_quest"],
        "when": "which quest a name means, find or locate a quest by its name or words from its outcome or topic, the id of a quest (people may call a quest a project or a plan); never cards or specification records",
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
        "property": "read",
        "tools": ["list_quest_goals"],
        "when": "which goals a quest has, what is due or still left to do on a quest, a quest's open goals and their due days (people may call a quest a project or a plan); only the goals: a request that also asks for the quest's notes, outcomes or state, or for a judgment of what to do, is more than this operation",
        "examples": ["what goals are on my quest", "what is due this week on the quest", "list the open goals", "which goals are overdue",
                     "what is left on the fitness quest", "show the goals for this quest", "what's due on the subscribers quest",
                     "open goals on this quest"],
        "call": 'action "tool", tool_calls [{"name": "list_quest_goals", "args": {"quest_id": "<the quest id>", "open_only": true}}]',
        "parameters": {"quest_id": "the quest's id (find_quest gives it from a name)", "due_within_days": "only goals due within this many days"},
        "response": "the quest's goals with their due days, soonest due first",
        "read_only": True,
        "steps": [{"call": "list_quest_goals", "arguments": {"quest_id": QUEST_ID, "open_only": "true unless the person asked for done goals too"}, "from": "request"}],
        "needs": ["quests"],
        "reply": "result",
    },
    {
        "name": "recent_changes",
        "property": "read",
        "tools": ["list_quest_goals", "list_quest_notes"],
        "when": "what changed, moved or happened on a quest over a stated period (this week, the last few days, since a day): the goals marked done or added and the notes written in it; this operation itself reads both, so a request for what changed is all of it",
        "examples": ["what has moved on this quest over the last few days", "what got finished on the quest in the past week", "catch me up on what is new here since monday",
                     "what happened on the fitness quest over the last seven days", "anything that changed on my launch quest lately",
                     "which goals were completed and which notes were written this week", "what progress was made on this quest in the last couple of days",
                     "what is different on the quest compared with a week ago"],
        "call": ('action "tool", tool_calls [{"name": "list_quest_goals", "args": {"quest_id": "<the quest id>", "open_only": false, "changed_within_days": <days>}}, '
                 '{"name": "list_quest_notes", "args": {"quest_id": "<the quest id>", "since_days": <days>}}]'),
        "parameters": {"quest_id": "the quest's id (find_quest gives it from a name)", "days": "how many days the period spans (this week 7, the last few days 3, since monday the days since it)"},
        "response": "the goals marked done or added in the period and the notes written in it, each with its date",
        "read_only": True,
        "steps": [{"call": "list_quest_goals", "arguments": {"quest_id": QUEST_ID, "open_only": "false", "changed_within_days": "the number of days the period spans: this week 7, the last few days 3, lately 7"}, "from": "request"},
                  {"call": "list_quest_notes", "arguments": {"quest_id": QUEST_ID, "since_days": "the same number of days"}, "from": "request"}],
        "needs": ["quests"],
        "reply": "say",
    },
    {
        "name": "current_goals",
        "property": "read",
        "tools": ["find_quest", "list_quest_goals"],
        "when": "what are my current, open or outstanding goals or tasks, with no one quest named (across every quest reached, not one); only goals and tasks: a request about asks, decisions, notes, habits or experiments is not this, even when it says open",
        "examples": ["what are my current goals", "what goals do I have", "what's on my plate right now", "what are my open goals",
                     "what do I still need to do", "list everything I have open", "what are my outstanding tasks across quests",
                     "what goals am I working on"],
        "call": ('two tool steps, never as a background task: first action "tool", tool_calls [{"name": "find_quest", "args": {"name": ""}}] to list '
                 'every reachable quest, then action "tool", tool_calls with ONE {"name": "list_quest_goals", "args": {"quest_id": "<id>", '
                 '"open_only": true}} per quest found'),
        "parameters": {},
        "response": "the open goals of every quest reached, grouped by quest",
        "read_only": True,
        "steps": [{"call": "list_quest_goals", "arguments": {"quest_id": QUEST_IDS_FOR_READ}, "from": "request"}],
        "needs": ["quests"],
        "repeat": True,
        "reply": "say",
    },
    {
        "name": "add_goal",
        "property": "write_stated",
        "tools": ["find_quest", "create_quest_goal"],
        "when": "add, create or make a one-off goal or task with no time of day, no position among the day's items and no request for a free or non-clashing time stated (a quest is named by words, or the turn already has one pinned); a request that gives no title for the goal is still this operation, and the title is then asked of the person. A month, quarter or year named for it is its period. Several goals listed in one message are this same operation, one call each. When the person says how to tell it is done, or wants that to be clear, add criteria (what can be checked, with their numbers) and description (one line of what the goal is, with their numbers) to the same call",
        "examples": ["add 'call the dentist' to my Spanish quest today", "create a goal on the fitness quest to run 5k",
                     "add a task to the launch quest", "put 'book the flights' on my travel quest", "make a goal to read chapter 4 on my reading quest",
                     "add a goal to pay rent this week", "add a reminder to renew my passport on the admin quest", "create a one-off goal for tomorrow",
                     "add a goal to my Spanish quest", "make a new goal on my fitness quest", "I want to add a goal to the launch quest", "create a goal on this quest"],
        "call": ('two tool steps, never as a background task: first action "tool", tool_calls [{"name": "find_quest", "args": {"name": "<words from the '
                 'quest\'s name, or empty when the turn already has one pinned>"}}]; then action "tool", tool_calls with ONE {"name": "create_quest_goal", '
                 '"args": {"quest_id": "<found quest id>", "title": "<verb-first title>", "period": "<YYYY-MM-DD or this week>", '
                 '"due_date": "<YYYY-MM-DD, if the person gave a day>", "user_asked_for_this_field": true}}'),
        "parameters": {"title": "verb-first, from the person's own words", "period": "the day asked for, else this week"},
        "response": "the goal named with its quest and period",
        "read_only": False,
        "steps": [{"call": "create_quest_goal",
                   "arguments": {"quest_id": QUEST_ID, "title": "the goal's title in the person's own words, verb first; EMPTY when the person did not say what the goal is (the words \"a goal\" are not a title)",
                                 "period": "the day named as YYYY-MM-DD; a month named (or this month) as YYYY_MM; a quarter as YYYY_Q#; else the week as YYYY_W## (its ISO week number)",
                                 "user_asked_for_this_field": "true, because the person asked for this goal"},
                   "from": "request"}],
        "needs": ["quests"],
        "reply": "template",
        "repeat": True,
        "template": "Added '{title}' to {quest_id} for {period}.[ It is done when: {criteria}]",
    },
    {
        "name": "update_quest_preferences",
        "property": "write_stated",
        "tools": ["remember_preference", "update_quest_preferences"],
        "when": "set, add to or change what a quest's preferences say, as the person states it, naming the quest or speaking of the open one; what is already saved is kept unless they ask to replace it",
        "examples": ["set my quest preferences to: short sessions, no early mornings", "preferences should say I like audio lessons over reading",
                     "change the preferences to prefer free tools", "update preferences: no apps that need a subscription",
                     "add to the quest preferences that I want weekends off", "the preference is to work in 25 minute blocks, set it",
                     "set preferences to handwritten notes over typing", "preferences: keep it simple, one metric at a time"],
        "call": 'action "tool", tool_calls with ONE {"name": "remember_preference", "args": {"quest_id": "<quest id>", "text": "<what they prefer>", "about": "quest"}}',
        "parameters": {"text": "what the person prefers, in their words"},
        "response": "what was saved and where",
        "read_only": False,
        "steps": [{"call": "remember_preference",
                   "arguments": {"quest_id": QUEST_ID, "text": "what they prefer, in their words, everything they said of it", "about": "quest",
                                 "replace": "true only when they ask to replace or overwrite what is saved; else leave out"},
                   "from": "request"}],
        "needs": ["quests"],
        "reply": "result",
    },
    {
        "name": "add_missing_goal",
        "property": "write_stated",
        "tools": ["find_quest", "create_quest_goal"],
        "when": "the person says that a goal the conversation said was added is not there (they looked and cannot find it), and no known goal is it: it is added once, now, with the title and period the conversation gave. When a known goal is it, this is not this operation",
        "examples": ["its not there, i just looked", "i don't see it anywhere", "that goal never showed up", "you said you added it but it isn't there",
                     "i can't find the goal you just made", "nothing new in my goals, did it save?", "checked the list and it's missing", "where is it? it never appeared",
                     "it didn't save, the goal isn't on my list", "not seeing that one in the app"],
        "call": 'first action "tool" list_quest_goals to check the goal is missing; then, only when it is, tool_calls with ONE create_quest_goal of the title and period the conversation gave',
        "parameters": {"title": "the title the conversation gave", "period": "the period the conversation gave"},
        "response": "that it had not been saved, and that it is added now",
        "read_only": False,
        "steps": [{"call": "create_quest_goal",
                   "arguments": {"quest_id": QUEST_ID, "title": "the title of the goal the conversation said was added",
                                 "period": "the period the conversation gave: the day as YYYY-MM-DD, a month named (or this month) as YYYY_MM, a quarter as YYYY_Q#, else the week as YYYY_W##",
                                 "user_asked_for_this_field": "true, because the person asked for this goal"},
                   "from": "request"}],
        "needs": ["quests", "goals"],
        "reply": "template",
        "template": "It was not there: it had not been saved. I added '{title}' to {quest_id} for {period} just now.",
    },
    {
        "name": "place_goal_at_time",
        "property": "write_stated",
        "tools": ["get_schedule", "create_quest_goal"],
        "when": "add or schedule one or more goals when the request gives a time of day, a free slot, a place right after another item on a day, or asks for a time that clashes with nothing already on the day (a goal with none of these is add_goal); several goals in one request, each with its own placement (one right after a named item, another at a free time), are all this one operation; this operation itself reads the day, picks each time and creates each goal, so a request to place goals at times is all of it",
        "examples": ["add a goal after my standup tomorrow", "for today, put 'sort the receipts' on my taxes quest and 'water the ferns' on my plants quest, each at a time that does not overlap anything I already have", "put 'water the ferns' on my plants quest right after my pottery class, and 'sort the receipts' on my taxes quest at a free time that afternoon",
                     "schedule a 30 minute goal at 3pm", "tomorrow put 'plan the picnic menu' straight after the farmers market and 'label the jam jars' wherever I am free that evening",
                     "put a goal in my free slot on friday",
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
             "arguments": {"quest_id": QUEST_ID, "title": "the goal's title in the person's own words, verb first; EMPTY when the person did not say what the goal is", "period": "the day named as YYYY-MM-DD",
                          "due_date": "the day named as YYYY-MM-DD", "start_time": "HH:MM, 24-hour: the time they gave for this goal itself (asked for after another item, the time that item ends), even when something is on the day then (they are told); only when they gave none, right after the named item or in a free gap",
                          "duration_minutes": "the length given, else 30", "user_asked_for_this_field": "true, because the person asked for this goal"},
             "from": "results"},
        ],
        "needs": ["quests"],
        "repeat": True,
        "reply": "template",
        "template": "Added '{title}' to {quest_id} for {due_date}[ at {start_time}].[ {clash}]",
    },
    {
        "name": "move_goal",
        "property": "write_stated",
        "tools": ["get_schedule", "update_goal"],
        "when": "move, reschedule or retime an existing goal to a named day and/or time (to a week or a month with no day is move_goal_to_period); this operation itself reads the days, finds the goal, picks a time that overlaps nothing and updates the goal, so a request to move a goal is all of it",
        "examples": ["move my long run tomorrow to after the conversation class", "reschedule my dentist goal to 3pm",
                     "push my standup goal to friday", "move the passport task to next monday morning", "retime my run to right after lunch",
                     "move today's call the dentist goal to tomorrow", "can you move my reading goal to this evening", "shift my goal to after my meeting"],
        "call": ('tool steps, never as a background task: get_schedule for the goal\'s own day; get_schedule for the day it moves to (when '
                 'different); list_quest_goals with text_contains (one call per quest) to find the goal\'s id; then action "tool", tool_calls [{"name": "update_goal", '
                 '"args": {"goal_id": "<the id list_quest_goals showed>", "due_date": "<new day>", "start_time": "<right after the named item or in a '
                 'free gap>", "duration_minutes": "<kept from the goal, or the length given>"}}]'),
        "parameters": {"goal_id": "found by listing the quests' goals for the words the person used", "due_date": "the new day",
                       "start_time": "right after the named item's end, or in a free gap, on the new day"},
        "response": "the goal named with its new day and time",
        "read_only": False,
        "steps": [
            {"call": "get_schedule", "arguments": {"day": "the day the goal is on now as YYYY-MM-DD (the day the request says it is on; when it does not say, the day it moves to)"}, "from": "request"},
            {"call": "get_schedule", "arguments": {"day": "the day it moves to, as YYYY-MM-DD"}, "from": "request"},
            {"call": "update_goal",
             "arguments": {"goal_id": "the id (the first word of its line) of the one goal listed as already known that the person named",
                          "due_date": "the new day as YYYY-MM-DD", "start_time": "HH:MM, 24-hour: the time they gave for this goal itself (asked for after another item, the time that item ends), even when something is on the day then (they are told); only when they gave none, right after the named item's end, or in a free gap on the new day, within the part of the day the "
                                                                                   "request names (morning before 12:00, afternoon 12:00 to 17:00, evening after 17:00) "
                                                                                   "(one you choose never overlaps an item on that day's schedule)",
                          "duration_minutes": "kept the same as the goal's own length unless the person gave a new length"},
             "from": "results"},
        ],
        "needs": ["quests", "goals"],
        "reply": "template",
        "template": "Moved '{goal_id}' to {due_date}[ at {start_time}].[ {clash}]",
    },
    {
        "name": "move_goal_to_period",
        "property": "write_stated",
        "tools": ["update_goal"],
        "when": "move an existing goal to another week, month, quarter or year, with no one day or time named (next week, next month, to January)",
        "examples": ["move my tempo run goal to next week, I am not going to get to it", "push the reading goal to next week", "move the pricing goal to next month",
                     "shift my taxes goal to January", "can you bump the garden goal to next quarter", "roll the newsletter goal over to the week after",
                     "not this week: put the invoicing goal in next week", "defer my passport goal to February"],
        "call": ('tool steps, never as a background task: list_quest_goals with text_contains to find the goal\'s id; then action "tool", tool_calls '
                 '[{"name": "update_goal", "args": {"goal_id": "<that id>", "period": "<YYYY_W## or YYYY_MM>"}}]'),
        "parameters": {"goal_id": "found by listing the quests' goals for the words the person used", "period": "the week, month, quarter or year it moves to"},
        "response": "the goal named with the week or month it moved to",
        "read_only": False,
        "steps": [{"call": "update_goal",
                   "arguments": {"goal_id": "the id (the first word of its line) of the one goal listed as already known that the person named",
                                 "period": "where it moves, counted from today: a week as YYYY_W## (ISO week number; next week is the week after the current one), a month as YYYY_MM, a quarter as YYYY_Q#, a year as YYYY"},
                   "from": "request"}],
        "needs": ["quests", "goals"],
        "reply": "template",
        "template": "Moved '{goal_id}' to {period}.",
    },
)



#: Declared scope of every stated write: it changes the one thing its tools write inside Quest, so a request that names another place or recipient for the
#: item (a calendar, an email, a message) asks for something beyond it. The confirming call reads this with the entry, so the decision stays structured.
WRITE_SCOPE = ("It writes only inside the person's quests, through the tools it lists: a request that names another target for the item (a calendar, "
               "an email or a message to someone) asks for something beyond it, and is none of these operations")

#: Why each hand-declared entry has the property it has (a tool-named entry takes its tool's reason from its ToolSpec).


def text_entry(field: str, label: str) -> Dict[str, Any]:
    """The quick operation on one of a quest's own texts: the words added to what is there, or set whole, with an undo either way."""
    name, declared = f"update_quest_{field}", TEXT[f"update_quest_{field}"]
    addable = field in ADDABLE_TEXTS
    # No human_statement argument: it repeats the request, which the direct path reads as no value at all, and the whole operation would be dropped.
    change = ('"add" when they say add, also or include, or give one more thing that stands beside what is there; "replace" only when they give the words as the whole new '
              'text ("set it to", "change it to", "it should now read") or ask to replace it; "merge" when the words are news that changes something the text may already '
              'say ("update it: the date slipped"), because the text then has to be rewritten around the news' if addable else '"replace"')
    return {
        "name": name, "property": WRITE_STATED, "tools": [f"quick_write_{field}", name],
        "when": declared["when"] + (", or add to what it says, keeping what is there" if addable else ""),
        "examples": list(declared["examples"]),
        "call": f'action "tool", tool_calls with ONE {{"name": "quick_write_{field}", "args": {{"quest_id": "<quest id>", "value": "<their words>", "change": "add or replace"}}}}',
        "parameters": {"value": f"the words for the {label}, in their words"},
        "response": "what was written and where",
        "read_only": False,
        "steps": [{"call": f"quick_write_{field}",
                   "arguments": {"quest_id": QUEST_ID, "value": f"only the words they gave for the {label} (what to add, or the whole new text), never text they did not say",
                                 "change": change, "user_asked_for_this_field": "true, because the person asked for this change"},
                   "from": "request"}],
        "needs": ["quests"],
        "reply": "result",
    }


HAND_ENTRIES = (*HAND_ENTRIES, *(text_entry(field, label) for field, label in QUEST_TEXTS.items()))

HAND_REASONS: Mapping[str, str] = {
    "current_goals": "reads only: every quest's open goals, one find_quest then one list_quest_goals per quest",
    "recent_changes": "reads only: the quest's goals marked done or added in the period and its notes written in it, two reads of one quest",
    "add_goal": "the person states the title, the day and the quest; one goal is created",
    "update_quest_preferences": "the person states the preference; it is added to what the quest's preferences say",
    **{f"update_quest_{field}": "the person states the words; added or set, the earlier text is kept for an undo" for field in QUEST_TEXTS},
    "add_missing_goal": "the person asked for this goal earlier and says it is not there; it is checked and made once",
    "place_goal_at_time": "the person states the goals and the day; the times come from the day's schedule just read",
    "move_goal": "the person names the goal and where it goes; the new time comes from the schedules just read",
    "move_goal_to_period": "the person names the goal and the week or month it goes to; only its period changes",
}
#: Standard tools whose entry is a hand-declared one above, so no generated entry is made for them.
HAND_TOOLS = ("get_schedule", "find_quest", "list_quest_goals", "create_quest_goal", "update_quest_preferences",
              *(f"{prefix}_{field}" for prefix in ("update_quest", "quick_write") for field in QUEST_TEXTS))

cache: Dict[str, List[Dict[str, Any]]] = {}


def documentation_of(tools: Iterable[str], specs: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """The named documents of the tools an entry uses, each once, in the order the tools are named (the spec is the source, so they cannot drift)."""
    seen: set = set()
    out: List[Dict[str, Any]] = []
    for tool in tools:
        for document in getattr(specs.get(tool), "documentation", ()) or ():
            if document["name"] not in seen:
                seen.add(document["name"])
                out.append(dict(document))
    return out


def standard_operations() -> List[Dict[str, Any]]:
    """QAR's declaration of Quest's standard tools: the hand-declared entries, then one generated entry for every other standard tool (built once). Every
    entry has ``name``, ``tools``, ``property``, ``reason``, ``when``, ``examples``, ``call``, ``parameters``, ``response``, ``read_only``, ``steps``, ``reply``."""
    if "entries" not in cache:
        specs = standard_specs()
        hand: List[Dict[str, Any]] = []
        for declared in HAND_ENTRIES:
            made = dict(declared)
            made["reason"] = HAND_REASONS.get(str(made["name"])) or property_of(str(made["name"]), specs[str(made["name"])])["reason"]
            hand.append(made)
        entries = hand + generated_entries(skip={name: True for name in HAND_TOOLS})
        from quest_ai_runner.body.muscle_memory.operation_actions import decorate
        for made in entries:
            decorate(made, specs.get(str(made["name"])))
            documents = documentation_of(made.get("tools") or (), specs)
            if documents:       # the entry declares the documents of its tools: what a reader needs to use the operation well travels with it
                made["documentation"] = documents
                made["documentation_limit"] = max(int(getattr(specs[tool], "documentation_limit", 0) or 0) for tool in made["tools"] if tool in specs)
            if str(made.get("property")) == WRITE_STATED:
                made["when"] = f"{str(made['when']).rstrip('. ')}. {WRITE_SCOPE}"
            made["examples"] = list(made["examples"]) + list(EXTRA_EXAMPLES.get(str(made["name"]), ())) + list(REAL_ASK_WORDINGS.get(str(made["name"]), ()))
        cache["entries"] = entries
    return cache["entries"]


def __getattr__(name: str) -> Any:
    """``STANDARD_OPERATIONS`` is the declaration, built on first use (it needs every tool's spec, which the importing package registers)."""
    if name == "STANDARD_OPERATIONS":
        return standard_operations()
    raise AttributeError(name)


def default_practiced_operations() -> List[Dict[str, Any]]:
    """A copy of QAR's default declaration of Quest's standard tools, for a consumer that wants to extend it."""
    return [dict(operation) for operation in standard_operations()]


def practiced_operations_coverage(case_tools: Optional[Iterable[str]] = None) -> List[Dict[str, Any]]:
    """The comprehensiveness audit, one row per standard tool: ``tool``, ``property`` and ``reason`` (derived from its spec and the catalog), ``entries``
    (the names of the entries that use it), ``examples`` (labeled examples of those entries), ``direct`` (whether the direct path may carry one out) and
    ``exercised`` (``case_tools`` names a tool a live or offline evaluation case already exercises; ``None`` when the caller did not say). A tool no entry
    uses is reported with an empty property, which the comprehensiveness test fails on, so a new standard tool cannot ship without an entry."""
    exercised = set(case_tools) if case_tools is not None else None
    operations = standard_operations()
    rows: List[Dict[str, Any]] = []
    for tool in standard_specs():
        used = [operation for operation in operations if tool in (operation.get("tools") or ())]
        own = next((operation for operation in used if operation["name"] == tool), used[0] if used else {})
        rows.append({
            "tool": tool, "property": own.get("property", ""), "reason": own.get("reason", ""), "entries": [operation["name"] for operation in used],
            "examples": sum(len(operation.get("examples") or ()) for operation in used), "direct": any(is_direct(operation) for operation in used),
            "exercised": (tool in exercised) if exercised is not None else None,
        })
    return rows


#: The recall arm a config value names, to the implementation that offers it.
RECALL_WORDING = "wording"
RECALL_LABELED_EXAMPLES = "labeled_examples"


@implementation("answer-requests-with-practiced-operations", "quest_standard_tools")
class QuestPracticedOperations(DeclaredOperations):
    """The hub's declared-operations arm over Quest's standard tools, narrowed to the tools the turn's registry offers (the hub's ``available_operations``)."""
    REQUIRES = ()

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None):
        declared = standard_operations() if operations is None else operations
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
    declared = standard_operations() if operations is None else operations
    return ConfirmedRecall([wording, labeled], confirm_by_model(ask), operations=available_operations(declared, tool_names))


@implementation("answer-requests-with-practiced-operations", "quest_wording_then_confirmed")
def quest_wording_then_confirmed(operations: Optional[Sequence[Mapping[str, Any]]] = None, tool_names: Optional[Iterable[str]] = None, *,
                                 ask: Optional[Callable[[str], str]] = None, search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None) -> Any:
    """The practiced operations found by wording and by meaning, one fast model call confirming which the request asks for (``recall_arm`` in its
    ``labeled_examples`` mode): the implementation the records select. With no ``ask`` the wording arm alone answers."""
    return recall_arm(operations, tool_names, RECALL_LABELED_EXAMPLES, ask, search)


def practiced_operations_offer(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], request: str,
                               recall: str = RECALL_WORDING, ask: Optional[Callable[[str], str]] = None) -> Tuple[str, List[str]]:
    """What the planner is offered for a request: ``(the note, the tools those operations call)``. The note is one line per practiced operation that fits (the hub's
    ``offer_note``); the tools are the ones the offered operations name that this chat has, so the planner can be shown them (a tool that is only offered on request,
    such as the one that moves a goal, is not in its tool list otherwise and the note would name a tool it cannot see). ``("", [])`` when nothing fits. Never raises."""
    try:
        if not str(request or "").strip():
            return "", []
        fits = recall_arm(operations, tool_names, recall, ask).recall(request, OFFER_LIMIT)
        return offer_note(fits, call_label="Call"), tools_of_fits(fits, tool_names)
    except Exception:  # noqa: BLE001 -- an offer is a supporting step and never breaks a turn
        log.debug("practiced operations note failed", exc_info=True)
        return "", []


def tools_of_fits(fits: Iterable[Mapping[str, Any]], tool_names: Optional[Iterable[str]]) -> List[str]:
    """The tools the offered operations call, in order, once each, only those the chat has (all of them when ``tool_names`` is None)."""
    offered = None if tool_names is None else set(tool_names)
    out: List[str] = []
    for fit in fits or ():
        for tool in [str(step.get("call") or "") for step in fit.get("steps") or () if isinstance(step, Mapping)] or list(fit.get("tools") or ()):
            if tool and tool not in out and (offered is None or tool in offered):
                out.append(str(tool))
    return out


def practiced_operations_note(operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], request: str,
                               recall: str = RECALL_WORDING, ask: Optional[Callable[[str], str]] = None) -> str:
    """The planner-only note for a request: one line per practiced operation that fits it (the hub's ``offer_note``), or ``""``. ``operations`` None is
    QAR's default declaration. ``ask`` is the fast-tier model call the ``labeled_examples`` mode confirms its nearness candidate with; the default
    ``wording`` mode never calls a model. Never raises."""
    return practiced_operations_offer(operations, tool_names, request, recall, ask)[0]


#: The first line of the note offered for a request of several parts, whose parts the direct path's candidates are near: the planner picks the ones that are exactly a part.
PARTS_OFFER_HEAD = "Practiced operations near parts of this request (use one only where a part of the request is exactly what it does; the rest of the request is yours to plan):"


class PracticedCandidates:
    """The candidates the direct path puts before ``carry_out``'s confirming call: the entries nearest the request in meaning (the hub's ``LabeledExamples``,
    which ranks through Example Matching's voted arm, over Quest's hosted vector store) first, then the wording arm's for any room left. Only proposals: the
    one confirming call decides, so a nearness that cannot tell a supported request from an unsupported one carries nothing out. An unreachable store only
    removes its candidates. ``search`` overrides the vector search (a test's stub); ``recall`` ``wording`` skips the vector arm."""

    def __init__(self, operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]], recall: str = RECALL_WORDING,
                 search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None):
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import QuestLabeledExamples
        self.wording = QuestPracticedOperations(operations, tool_names)
        self.labeled = QuestLabeledExamples(operations, tool_names, search=search) if recall == RECALL_LABELED_EXAMPLES else None

    def candidates(self, request: str, limit: int = 0) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for arm, room in ((self.labeled, VECTOR_CANDIDATES), (self.wording, WORDING_CANDIDATES if self.labeled is not None else WORDING_ONLY_CANDIDATES)):
            if arm is None:
                continue
            try:
                found = arm.recall(request, room + len(rows)) or ()
            except Exception:  # noqa: BLE001 -- a supporting step never fails a turn
                found = ()
            added = 0
            for row in found:
                if added >= room:
                    break
                if not any(row.get("name") == kept.get("name") for kept in rows):
                    rows.append(dict(row))
                    added += 1
        return rows


def practiced_candidates(request: str, operations: Optional[Sequence[Mapping[str, Any]]], recall: str = RECALL_WORDING,
                         search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None) -> List[Dict[str, Any]]:
    """The candidates for a request, found with no model call (the vector search over the labeled examples, then the wording arm). Empty when none is close
    enough, or on a failure: a request with no candidate is one the direct path cannot take, so the caller starts its other work at once."""
    try:
        return PracticedCandidates(operations, None, recall, search).candidates(request)
    except Exception:  # noqa: BLE001 -- a supporting step never fails a turn
        log.debug("practiced candidates failed", exc_info=True)
        return []


#: Where a request of several parts is cut into its parts, and the most parts looked at.
PART_BREAKS = re.compile(r"[,.;!?\n]+|\b(?:and|then|also|plus)\b", re.IGNORECASE)
PARTS_LIMIT = 6


def candidates_of_parts(request: str, operations: Optional[Sequence[Mapping[str, Any]]]) -> List[Dict[str, Any]]:
    """The nearest operation of each part of a request of several parts, found with no model call. A search over the whole message lets the words of one part
    crowd out another's operation, so a part's tool would be missing from the planner's list. Empty for a request of one part."""
    parts = [part.strip() for part in PART_BREAKS.split(str(request or "")) if len(part.split()) >= 3]
    if len(parts) < 2:
        return []
    return [row for part in parts[:PARTS_LIMIT] for row in practiced_candidates(part, operations)[:1]]


class FixedCandidates:
    """Candidates already found, handed to ``carry_out`` as its candidates arm."""

    def __init__(self, rows: Sequence[Mapping[str, Any]]):
        self.rows = [dict(row) for row in rows]

    def candidates(self, request: str, limit: int = 0) -> List[Dict[str, Any]]:
        return [dict(row) for row in self.rows]


KNOWN_QUESTS_LIMIT = 4000
#: The quests are read ahead only when this many best candidates (the first) name a quest. An entry the model picks below them that then asks "which quest?" gets
#: the list read and one more confirming call (``carry_out_request``), so a request is never asked for a quest the person's quests already name.
KNOWN_QUESTS_FOR = 1
#: The collections are read ahead when a candidate writes into one (never for a request whose best candidate names a goal): without their field names a value read from a
#: receipt has no field to go in. A habit entry among this many best candidates reads them too.
KNOWN_COLLECTIONS_FOR = 3


def known_quests(run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], quest_id: Optional[str]) -> Optional[str]:
    """What is already known about the person's quests, for the one confirming call: the list ``find_quest`` returns (a read, no model call) and the quest this
    chat is about. ``None`` when the list cannot be read (the direct path then stops: an entry that names a quest must not guess its id)."""
    try:
        listed = run_step(FIND_QUEST, {})
    except Exception:  # noqa: BLE001
        return None
    if not listed.get("ok"):
        return None
    text = str(listed.get("text") or "")[:KNOWN_QUESTS_LIMIT]
    own = f"This chat is about the quest with id {quest_id}. " if quest_id else (
        "No quest is pinned to this chat. When the words for a quest or a goal fit more than one of theirs, or none, and nothing else said settles which, "
        "leave its id out so it is asked: never pick one. ")
    return f"{own}The person's quests (as find_quest lists them):\n{text}"


GOALS_SHOWN = 10
STOP_WORDS = frozenset("the and for with that this from into onto your mine goal task mark done move make put set add".split())


def request_words(request: str) -> set:
    words = (word.strip("'") for word in re.findall(r"[a-z0-9']+", str(request).lower()))      # quotes around a name are not part of its words
    return {word for word in words if len(word) > 2 and word not in STOP_WORDS}


def known_goals(run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], quests_text: str, request: str, include_done: bool = False) -> str:
    """The goals a request may name, for the confirming call: one ``list_quest_goals`` per quest (reads, no model call), bounded to the ``GOALS_SHOWN`` lines
    that share the most words with the request (goals are unbounded, never all handed to a model), and a count of those left out. Each line ends with the quest it
    belongs to, so a goal named in the request also says which quest the request is about. ``include_done`` adds the done goals (a named thing may be a goal that is finished)."""
    quest_ids = re.findall(r"^- (\S+?)(?: \(completed\))?:", quests_text, re.MULTILINE)[:30]
    lines: List[str] = []
    for quest_id in quest_ids:
        try:
            listed = run_step("list_quest_goals", {"quest_id": quest_id, "open_only": not include_done})
        except Exception:  # noqa: BLE001
            continue
        if listed.get("ok"):
            lines += [f"{line} (quest {quest_id})" for line in str(listed.get("text") or "").splitlines() if line.startswith("- ")]
    wanted = request_words(request)
    scored = sorted(((len(wanted & request_words(line)), line) for line in lines), key=lambda pair: -pair[0])
    shown = [line for score, line in scored[:GOALS_SHOWN] if score > 0]
    left = len(lines) - len(shown)
    kind = "Goals" if include_done else "Open goals"
    if not shown:
        return f"No {kind.lower()} share a word with the request ({len(lines)} {kind.lower()} in all)."
    return f"{kind} that may be the one named (id first, then the quest it belongs to):\n" + "\n".join(shown) + (f"\n({left} others not shown)" if left else "")


COLLECTIONS_LIMIT = 3000


def known_collections(run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]]) -> str:
    """The person's collections and their field names, for the confirming call (one read, no model call); ``""`` when they cannot be read."""
    try:
        listed = run_step("read_collection", {})
    except Exception:  # noqa: BLE001
        return ""
    return f"The person's collections and their fields:\n{str(listed.get('text') or '')[:COLLECTIONS_LIMIT]}" if listed.get("ok") else ""


#: A message this short may only answer what was just said ("yes", "ok do that, 10 minutes"), so the operation is looked for in that too.
SHORT_REPLY_WORDS = 14
PRIOR_KEPT, PRIOR_SEARCHED = 1500, 600
PRIOR_NOTE = ("The conversation just before this message, which a short answer such as a yes answers. Take values from this message, from that conversation "
              "(only what was offered or agreed there) and from what is known, never invent one. "
              "A habit the conversation shows was already made is changed, never made again:")
#: The operations that set up or change a habit: the confirming call is given the habits the person has, and the quest's newest notes (a start condition lives there).
HABIT_OPERATIONS = ("create_quest_habit", "update_quest_habit")
NOTES_KEPT = 1500


def known_notes(run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], quest_id: Optional[str]) -> str:
    """The quest's newest notes, for the confirming call (one read, no model call); ``""`` when there is no quest or they cannot be read."""
    if not quest_id:
        return ""
    try:
        listed = run_step("list_quest_notes", {"quest_id": quest_id})
    except Exception:  # noqa: BLE001
        return ""
    told = f"The newest notes on this quest:\n{str(listed.get('text') or '')[:NOTES_KEPT]}" if listed.get("ok") else ""
    try:
        logged = run_step("read_collection", {"quest_logs": quest_id})
    except Exception:  # noqa: BLE001
        return told
    return "\n".join(part for part in (told, f"The newest entries of this quest's logs:\n{str(logged.get('text') or '')[:NOTES_KEPT]}" if logged.get("ok") else "") if part)


def with_reads(outcome: Dict[str, Any], known: str) -> Dict[str, Any]:
    """A request the direct path did not take, with what it already read (the person's quests, and the goals that may be the thing named) as ``reads``: the normal path is handed
    them (``{"locator", "text"}``, the shape of a caller's ``pre_reads``), so the reads are kept and not made twice, and what the request asks beyond them is read next."""
    if known.strip():
        outcome["reads"] = [{"locator": "quests_and_goals_read_by_the_direct_path", "text": known.strip()}]
    return outcome


def with_clash(call: str, arguments: Mapping[str, Any], result: Any, days: Dict[str, Any]) -> Any:
    """``result`` with ``data["clash"]``, a sentence naming what a goal just placed at a time overlaps on the day this turn read (``days`` keeps each day read) and the next
    time that is free. Found by comparing times, so the person always hears of it and no model has to notice. A result with no clash is returned as it is."""
    from quest_ai_runner.body.hands.quest_operations.tools_quest_schedule import clash_at
    data = (result or {}).get("data")
    if call == "get_schedule" and isinstance(data, Mapping) and data.get("day"):
        days[str(data["day"])] = data.get("scheduled")
    if call not in ("create_quest_goal", "update_goal") or not (result or {}).get("ok") or not arguments.get("start_time"):
        return result
    clash = clash_at(days.get(str(arguments.get("due_date") or "")), arguments["start_time"], arguments.get("duration_minutes"))
    if not clash:
        return result
    named = ", ".join(f"{name} ({clock_words(start)} to {clock_words(end)})" for name, start, end in clash["items"])
    free = f" The next free time is {clock_words(clash['free'])}, if you want me to move it." if clash["free"] else " Tell me another time if you want it moved."
    return {**result, "data": {**(data if isinstance(data, Mapping) else {}), "clash": f"It overlaps {named}.{free}"}}


#: With no quest pinned, these writes run only on an id that was listed to the direct path: a name, or an id nobody listed, is asked about instead.
LISTED_ID_WRITES = {"remember_preference": "quest_id", "update_goal": "goal_id", "complete_goal": "goal_id", "create_quest_goal": "quest_id", "add_quest_note": "quest_id"}
ASKED_AT_MOST = 4
GOAL_ROW = re.compile(r"^- (?P<id>\S+?):? (?:\[.*? for [^:]*: )?(?P<name>.*?)(?: \(added [^)]*\))?(?: \|.*?)?(?: \(quest (?P<quest>\S+?)\))?$", re.MULTILINE)
QUEST_ROW = re.compile(r"^- (?P<id>\S+?)(?: \(completed\))?: (?P<name>.+)$", re.MULTILINE)


class ListedOnly:
    """``run_step`` for a chat with no quest pinned: it never lets a write land on a quest or goal that was not listed, so nothing is written on a guess.
    ``question`` is then what to ask the person, from what was listed."""

    def __init__(self, run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], request: str, *held: str):
        self.run_step, self.wanted, self.held = run_step, request_words(request), [text for text in held if text]
        self.quests = ""
        self.goals: List[str] = []
        self.question, self.wrote = "", False

    def __call__(self, call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        field = LISTED_ID_WRITES.get(call)
        value = str(arguments.get(field) or "") if field else ""
        if value and field == "quest_id" and not self.quests and not self.listed(value):
            self("find_quest", {})      # their quests were not read for this request: read them now (no model call) before judging the id
        if value and not self.listed(value):
            self.question = self.ask_which(field)
            return {"ok": False, "text": "which one is meant is not settled"}
        result = self.run_step(call, arguments)
        text = str((result or {}).get("text") or "")
        if call == FIND_QUEST:
            self.quests = text
        elif call == "list_quest_goals":      # each line with its quest, which tells two goals of one name apart
            self.goals.append(re.sub(r"(?m)^(- .*)$", lambda line: f"{line.group(1)} (quest {arguments.get('quest_id')})", text))
        else:
            self.held.append(text)
        self.wrote = self.wrote or bool(field and (result or {}).get("ok"))
        return result

    def listed(self, value: str) -> bool:
        if " " in value:
            return False
        rows = [match.group("id") for text in [self.quests, *self.goals, *self.held] for match in re.finditer(r"^- (?P<id>[^\s:\[(]+)", text, re.MULTILINE)]
        return value in rows or any(re.search(rf"(?<![\w-]){re.escape(value)}(?![\w-])", text) for text in self.held)

    def ask_which(self, field: str) -> str:
        kind = "goal" if field == "goal_id" else "quest"
        names = {match.group("id"): match.group("name") for match in QUEST_ROW.finditer(self.quests)}
        if kind == "goal":
            found = [(match.group("name"), names.get(match.group("quest") or "", "")) for text in self.goals for match in GOAL_ROW.finditer(text)]
            options = [(name, f"{name} ({quest})" if quest else name) for name, quest in found]
        else:
            options = [(name, name) for name in names.values()]
        ranked = sorted(((len(self.wanted & request_words(label)), label) for _, label in options), key=lambda pair: -pair[0])
        shown = list(dict.fromkeys(label for score, label in ranked if score > 0 or kind == "quest"))[:ASKED_AT_MOST]
        which = f" {'; '.join(shown)}." if shown else ""
        return f"Which {kind} do you mean?{which} Nothing has been changed."


def carry_out_request(request: str, operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]],
                      ask: Optional[Callable[[str], str]], run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]],
                      context: str = "", recall: str = RECALL_WORDING,
                      search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None, quest_id: Optional[str] = None,
                      approve: str = "never", last_operation: Optional[Mapping[str, Any]] = None, pending: Optional[Mapping[str, Any]] = None,
                      found: Optional[Sequence[Mapping[str, Any]]] = None, conversation: str = "", split: bool = True) -> Dict[str, Any]:
    """``carry_out_over``, where with no quest pinned a write runs only on a quest or goal that was listed (``ListedOnly``): otherwise the person is asked which one."""
    given: Dict[str, Any] = dict(context=context, recall=recall, search=search, quest_id=quest_id, approve=approve, last_operation=last_operation, pending=pending,
                                 found=found, conversation=conversation, split=split)
    if quest_id:
        return carry_out_over(request, operations, tool_names, ask, run_step, **given)
    guard = ListedOnly(run_step, request, context, conversation, str(last_operation or ""), str(pending or ""))
    outcome = carry_out_over(request, operations, tool_names, ask, guard, **given)
    if not guard.question:
        return outcome
    if guard.wrote and outcome.get("direct"):
        return {**outcome, "reply": f"{outcome.get('reply') or ''} {guard.question}".strip()}
    return {"direct": True, "state": "asking", "operation": str(outcome.get("operation") or outcome.get("candidate") or ""), "reply": guard.question,
            "steps": [], "model_calls": int(outcome.get("model_calls") or 1)}


def carry_out_over(request: str, operations: Optional[Sequence[Mapping[str, Any]]], tool_names: Optional[Iterable[str]],
                   ask: Optional[Callable[[str], str]], run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]],
                   context: str = "", recall: str = RECALL_WORDING,
                   search: Optional[Callable[[str, int], Sequence[Mapping[str, Any]]]] = None, quest_id: Optional[str] = None,
                   approve: str = "never", last_operation: Optional[Mapping[str, Any]] = None, pending: Optional[Mapping[str, Any]] = None,
                   found: Optional[Sequence[Mapping[str, Any]]] = None, conversation: str = "", split: bool = True) -> Dict[str, Any]:
    """Carry a request out directly through the hub's ``carry_out``, over ``PracticedCandidates`` (``recall``: ``labeled_examples`` adds the vector arm,
    ``wording`` is the wording arm alone). ``carry_out`` pays for its own confirming call, so nearness only proposes. When a candidate needs the person's
    quests (``needs``) is the best candidate, the list of quests is read once first (``find_quest``, no model call) and given to that call as what is already known, so a quest
    named in the request is filled with its id in the same call. ``context`` is what the caller already knows (the date and time). ``run_step`` is the caller's
    governed tool path. ``approve`` (``never`` or ``writes``) says whether a change waits for the person's yes first (the conversation's "Allow all" is off);
    ``last_operation`` is the record of the conversation's last direct operation (the two follow-up entries, correct and undo, then act on it) and ``pending`` the
    record of one that waits for a value or a yes (the person's message may answer it); the result carries ``practiced`` (the screen's object) and, for a follow-up,
    ``practiced_target`` (the earlier operation's updated record and view). ``found`` is the candidates the caller already looked up with ``practiced_candidates`` (the lookup is
    then not made twice). An entry that is ``ask_first`` or ``composed`` is recognised but never run: the result is ``{"direct": False, "candidate": <entry>,
    "route": <its property>}`` so the normal path offers it to the planner at once. ``conversation`` is what was said before this message, when there was anything. A message of
    several changes that do not depend on each other is carried out part by part (``split``; ``carry_out_parts``). Never raises; see ``hubofhubs.api.carry_out`` for the
    result shape."""
    from hubofhubs.api import carry_out
    routed: Dict[str, str] = {}

    offered = None if tool_names is None else set(tool_names)
    names = Names(context)

    days: Dict[str, Any] = {}
    seen: List[str] = [context, str(last_operation or ""), str(pending or "")]      # where a goal's id can honestly come from
    unread = {"goals": False}
    goals_read = False

    def noting(call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        """``run_step`` that keeps the names (quests, goals) in each structured result, to word the reply with, and says what a goal placed at a time overlaps."""
        result = with_clash(call, arguments, run_step(call, arguments), days)
        names.note(call, (result or {}).get("data"), str((result or {}).get("text") or ""))
        seen.append(str((result or {}).get("text") or ""))
        return result

    def guarded(call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        if call == "create_quest_habit" and str(arguments.get("duration")) == "0" and isinstance(arguments, dict):
            arguments["duration"] = None          # a habit with no length in time: no minutes are stored or said
        if call.startswith(ROUTE_STEP):
            routed["entry"] = call[len(ROUTE_STEP):].strip()
            return {"ok": False, "text": "recognised, not carried out directly"}
        if offered is not None and call not in offered:
            return {"ok": False, "text": f"{call} is not offered in this chat"}      # nothing is run for an entry whose tool this chat lacks
        goal_id = str(arguments.get("goal_id") or "")
        if goal_id and not goals_read and (goal_id.lower() in request.lower() or not any(goal_id in text for text in seen)):      # a title is not an id
            unread["goals"] = True          # the confirmed operation needs the goals and they were not read: nothing is run on a guessed goal
            return {"ok": False, "text": "the goals were not read yet"}
        return noting(call, arguments)

    try:
        if not str(request or "").strip():
            return {"direct": False, "why": "empty request", "candidate": ""}
        # Every declared entry is a candidate, offered in this chat or not: when the entry a request really asks for is missing here, the confirming call
        # must say "this one, not available" (which stops the direct path) rather than take the nearest entry that is available.
        rows = list(found) if found is not None else practiced_candidates(request, operations, recall, search)
        own = {str(row.get("name")) for row in rows}
        words = len(str(request).split())
        prior = str(conversation or "").strip()[-PRIOR_KEPT:] if words <= SHORT_REPLY_WORDS else ""
        if prior:
            rows = list(rows) + [row for row in practiced_candidates(prior[-PRIOR_SEARCHED:], operations, recall, search) if str(row.get("name")) not in own]
        if last_operation and last_operation.get("state") in ("done", "corrected"):      # a short follow-up may be a correction or an undo of it
            rows = list(rows) + [dict(row) for row in follow_up_operations() if not any(row["name"] == kept.get("name") for kept in rows)]
        if not rows and not pending:
            return {"direct": False, "why": "no practiced operation close enough", "candidate": ""}
        declared = {str(op.get("name", "")): op for op in (standard_operations() if operations is None else operations)}
        known = ""
        if any(NEEDS_QUESTS in (declared.get(str(row.get("name")), {}).get("needs") or ()) for row in rows[:KNOWN_QUESTS_FOR]):
            known = known_quests(noting, quest_id)
            if known is None:
                return {"direct": False, "why": "the person's quests could not be listed", "candidate": ""}
            if NEEDS_GOALS in (declared.get(str(rows[0].get("name")), {}).get("needs") or ()):
                known += "\n" + known_goals(noting, known, f"{request}\n{prior}" if prior else request)      # a short message names its goal in what came before
                goals_read = True
        collections = ""
        first_needs = (declared.get(str(rows[0].get("name")), {}).get("needs") or ()) if rows else ()
        if NEEDS_GOALS not in first_needs and any(NEEDS_COLLECTIONS in (declared.get(str(row.get("name")), {}).get("needs") or ()) for row in rows):
            collections = known_collections(guarded)
        if prior and any(str(row.get("name")) in HABIT_OPERATIONS for row in rows):          # making and changing a habit are offered together after a conversation
            rows = list(rows) + [dict(declared[name]) for name in HABIT_OPERATIONS if name in declared and not any(row.get("name") == name for row in rows)]
        if any(str(row.get("name")) in HABIT_OPERATIONS for row in rows[:KNOWN_COLLECTIONS_FOR]):
            if not collections:
                collections = known_collections(guarded)
            collections = "\n".join(part for part in (collections, known_notes(guarded, quest_id)) if part)
        if prior:
            collections = "\n".join(part for part in (collections, f"{PRIOR_NOTE}\n{prior}") if part)
        kit = Kit(noting, names)

        def carry(known_text: str) -> Dict[str, Any]:
            kit.read_quests, kit.read_goals = bool(known_text), goals_read          # what this turn already read is not read again for the screen's names and options
            seen.append(known_text)
            return carry_out(request, FixedCandidates(unheld(rows, declared)), ask, guarded, context="\n".join(part for part in (context.strip(), periods_now(names.today), known_text, collections) if part),
                             show=kit.show, plain=plain_text, unfit=not_for_a_person, approve=approve, last_operation=last_operation, pending=pending,
                             choices=kit.choices, elicit=elicit, capture=original_of, defaults=defaults_for(names.today),
                             **({"conversation": conversation} if conversation else {}))

        outcome = carry(known)

        confirmed = declared.get(str(outcome.get("operation") or outcome.get("candidate") or ""), {})
        lacks_goal = NEEDS_GOALS in (confirmed.get("needs") or ()) and outcome.get("state", "") != "done" and (
            outcome.get("state") in ("asking", "awaiting_approval") or "goal_id" in str(outcome.get("why") or ""))
        if (unread["goals"] or lacks_goal) and not goals_read and not pending:
            # The operation the model confirmed names a goal and the best candidate did not, so the goals were not read: read them (no model call) and fill again.
            quests = known or known_quests(noting, quest_id) or ""
            if quests:
                goals_read = True
                known = f"{quests}\n{known_goals(noting, quests, request)}"
                extra = int(outcome.get("model_calls") or 0)
                outcome = carry(known)
                outcome["model_calls"] = int(outcome.get("model_calls") or 0) + extra

        def asks_for_quest(result: Mapping[str, Any]) -> bool:
            return bool(result.get("direct") and result.get("state") == "asking" and "quest_id" in (result.get("missing") or ()))

        if asks_for_quest(outcome) and not known and not pending:
            # The best candidate named no quest, so the list was not read, and the entry the model chose below it needs one: nothing has run (an asking result runs
            # no step), so read the quests (no model call) and confirm again with them, rather than ask for a quest the person's own quests already name.
            known = known_quests(noting, quest_id) or ""
            if known:
                extra = int(outcome.get("model_calls") or 0)
                outcome = carry(known)
                outcome["model_calls"] = int(outcome.get("model_calls") or 0) + extra
        if asks_for_quest(outcome) and known and not goals_read and not pending:
            # No quest is named, but a thing may be ("my next step for the wax supplier"): the goals of the person's quests that share words with the request are read
            # (no model call, done ones too) and the call confirms once more with each goal's quest beside it, before the person is asked which quest.
            named = known_goals(noting, known, request, include_done=True)
            if not named.startswith("No "):
                goals_read = True
                extra = int(outcome.get("model_calls") or 0)
                outcome = carry(f"{known}\n{named}")
                outcome["model_calls"] = int(outcome.get("model_calls") or 0) + extra
                known = f"{known}\n{named}"
        if asks_for_quest(outcome) and known and "may be the one named" in known and not pending and not quest_id:
            # A goal that shares the request's words was found among the person's quests, yet the confirming call named no quest: asking "which quest?" here is asking what the
            # person's own records may already settle. The normal path places the request on a quest from what it holds (the reads are handed to it, not made twice) and asks only
            # when it cannot.
            return with_reads({"direct": False, "why": "no quest is named: the normal path places the request on one", "candidate": str(outcome.get("operation") or "")}, known)
        if outcome.get("direct"):
            if prior and (words <= 6 or str(outcome.get("operation") or "") not in own):
                outcome["from_conversation"] = True          # its wording means nothing without what came before: never learned
            kit.prime(outcome.get("record") or {})       # the quests are read once, for the names the labels compare with and the screen shows
            apply_to_outcome(outcome, request, names, quest_id, last_operation, pending)        # where each argument came from, decided by comparing it with the request
            outcome["practiced"] = practiced_of(outcome, kit) if outcome.get("record") else None
            if outcome.get("target"):
                outcome["practiced_target"] = {"record": outcome["target"], "view": practiced_of({"record": outcome["target"]}, kit)}
                confirmation = follow_up_confirmation(outcome, last_operation, outcome["practiced_target"]["view"])
                if confirmation:
                    outcome["practiced_target"]["content"] = outcome["reply"]      # the earlier message now reads as the full statement of what it is
                    outcome["reply"] = confirmation                                  # the follow-up's own reply is the short confirmation
        if routed:
            kind = str((declared.get(routed["entry"]) or {}).get("property") or COMPOSED)
            return with_reads({"direct": False, "why": f"recognised as {kind} work: the normal path takes it", "candidate": routed["entry"], "route": kind}, known)
        if split and not outcome.get("direct") and approve == "never" and not pending and ask is not None and str(outcome.get("why") or "") in SEVERAL_WHY:
            several = carry_out_parts(request, operations, offered, ask, run_step, context=context, recall=recall, search=search, quest_id=quest_id,
                                      conversation=conversation)
            if several is not None:
                several["model_calls"] += int(outcome.get("model_calls") or 1)
                return several
        return outcome if outcome.get("direct") else with_reads(outcome, known)
    except Exception as error:  # noqa: BLE001 -- the direct path never breaks a turn
        log.debug("carry_out_request failed", exc_info=True)
        return {"direct": False, "why": f"carry_out failed: {error}", "candidate": ""}


#: Why the one confirming call did not take a message that may still be several changes, each of them one practiced operation.
SEVERAL_WHY = ("no practiced operation confirmed", "the request asks for more than this operation does")
PARTS_AT_ONCE = 5
LOG_NOTE = "Something to log goes into the one of their collections whose fields hold it: name that collection."
LIST_NOTE = "A list the person names is their collection of that name when there is one: read it, not a quest's goals."

SPLIT_PROMPT = """A person wrote one message to an assistant. It may ask for several separate things.

Message: {request}

If it asks for two or more things that can each be done without the result of another, list each as its own request, in the person's words, made complete enough to be read alone
(keep every value, name and date that belongs to it, add nothing they did not say, such as what kind of ride, run or meeting it was, and name what a word such as "it" or "there" stands for). Leave out nothing the person asked for.
Otherwise (one thing, or things that depend on each other, or anything that is not a request) give an empty list.
"changes" is true for one that asks to add, change, remove, mark, move or send something, and false for one that only asks something.

Reply with JSON only, no markdown, and use no em dashes: {{"requests": [{{"request": "...", "changes": true}}]}}"""


def split_request(request: str, ask: Callable[[str], str]) -> List[Tuple[str, bool]]:
    """The separate requests of a message, each with whether it changes something; [] when there is one, or when none changes anything (questions alone are answered
    together by the normal path). One model call; an unreadable reply is []."""
    try:
        raw = str(ask(SPLIT_PROMPT.format(request=request)))
        rows = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])["requests"]
        parts = [(str(row["request"]).strip(), row.get("changes") is not False) for row in rows if str(row.get("request") or "").strip()]
    except Exception:  # noqa: BLE001
        return []
    return parts if 2 <= len(parts) <= PARTS_AT_ONCE and any(changes for _, changes in parts) else []


def carry_out_parts(request: str, operations: Optional[Sequence[Mapping[str, Any]]], offered: Optional[set], ask: Callable[[str], str],
                    run_step: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], **given: Any) -> Optional[Dict[str, Any]]:
    """A message of several separate things, each one practiced operation, carried out as those operations; None when it is not that. Every part is first
    confirmed and filled with every step that writes held back, so nothing changes unless all of them can be done."""
    from hubofhubs.body.muscle_memory.operation_records import run_proposed
    if len(candidates_of_parts(request, operations)) < 2:
        return None
    parts = split_request(request, ask)
    if not parts:
        return None

    # A question may name a list that is one of their collections rather than goals: its confirming call is shown the collections and may read one.
    # A part to log names what was done, seldom the log: it is shown them too, so it need not be asked for.
    lists = known_collections(run_step)
    reading = [dict(op) for op in (standard_operations() if operations is None else operations) if op.get("name") == "read_collection"]

    def held(part: Tuple[str, bool]) -> Dict[str, Any]:
        text, changes = part
        with_lists = dict(given)
        if not changes and lists:
            rows = practiced_candidates(text, operations, given.get("recall") or "", given.get("search"))
            with_lists["found"] = rows + [row for row in reading if not any(row["name"] == kept.get("name") for kept in rows)]
            with_lists["context"] = "\n".join(part for part in (str(given.get("context") or ""), lists, LIST_NOTE) if part)
        elif lists:
            with_lists["context"] = "\n".join(part for part in (str(given.get("context") or ""), lists, LOG_NOTE) if part)
        return carry_out_request(text, operations, offered, ask, run_step, approve="always", split=False, **with_lists)

    with ThreadPoolExecutor(max_workers=len(parts)) as pool:
        waiting = [future.result() for future in [pool.submit(contextvars.copy_context().run, held, part) for part in parts]]
    # A change is held back until every part is known to be possible; a question only reads, so it may be answered already.
    if not all(one.get("direct") and (one.get("state") == "awaiting_approval" or (not changes and one.get("state", "done") == "done")) for one, (_, changes) in zip(waiting, parts)):
        log.info("several requests not carried out as operations: %s", "; ".join(f"{one.get('candidate') or one.get('operation') or 'none'}: "
                                                                                f"{one.get('state') or one.get('why') or ''}" for one in waiting))
        return None
    names = Names(str(given.get("context") or ""))

    def noting(call: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        result = run_step(call, arguments)
        names.note(call, (result or {}).get("data"), str((result or {}).get("text") or ""))
        return result

    kit = Kit(noting, names)
    replies, steps, calls = [], [], 1
    for one in waiting:
        if one.get("state", "done") == "done":
            steps += list(one.get("steps") or [])
            calls += int(one.get("model_calls") or 0)
            replies.append(str(one.get("reply") or ""))
            continue
        kit.prime(one.get("record") or {})
        ran = run_proposed(one, {}, noting, ask, kit.show, plain_text, not_for_a_person, capture=original_of, defaults=defaults_for(names.today))
        steps += list(ran.get("steps") or ran.get("done") or [])
        calls += int(one.get("model_calls") or 0) + int(ran.get("model_calls") or 0)
        replies.append(str(ran.get("reply") or "") if ran.get("direct") else f"I could not do this part: {str(one.get('request') or '').rstrip('.?! ')}.")
    return {"direct": True, "state": "done", "operation": "several_operations", "parts": True, "steps": steps, "reply": " ".join(replies), "model_calls": calls}


def unheld(rows: Sequence[Mapping[str, Any]], declared: Mapping[str, Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """The candidates for the hub's ``carry_out``, with an entry that is only routed to the Mind (``ask_first``, ``composed``) marked read only, so the hub's approval hold
    (``approve="writes"``) never turns its route step into a "Ready to run" card the person could press: that step runs nothing, it only names the entry, and the
    normal path then takes the request with the entry offered to the planner."""
    return [dict(row, read_only=True) if str((declared.get(str(row.get("name"))) or {}).get("property")) in (ASK_FIRST, COMPOSED) else dict(row) for row in rows]


def follow_up_confirmation(outcome: Mapping[str, Any], last_operation: Optional[Mapping[str, Any]], view: Mapping[str, Any]) -> str:
    """The short reply of a follow-up that changed an earlier operation: ``Undone.`` for an undo, ``Changed the start time to 3:00 PM.`` for a correction (each
    parameter whose value differs from the earlier record's, by its label and what a person reads for it). ``""`` when nothing can be said short (the full reply stands)."""
    if outcome.get("follow_up") == "undo":
        return "Undone."
    if outcome.get("follow_up") != "correct" or not last_operation:
        return ""
    earlier = last_operation.get("arguments") or {}
    parts = [f"the {str(p.get('label') or p.get('name')).lower()} to {p.get('display') or p.get('value')}" for p in view.get("parameters") or ()
             if p.get("value") not in (None, "") and (earlier.get(p.get("name")) or {}).get("value") != p.get("value")]
    if not parts:
        return ""
    reply = "Changed " + (", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0]) + "."
    return "Done." if has_internal_id(reply) else reply


def practiced_of(outcome: Mapping[str, Any], kit: Kit) -> Dict[str, Any]:
    """The screen's object for the record a direct result carries (``kit`` reads a quest or goal list only when it was not read this turn)."""
    from hubofhubs.api import practiced_view
    return practiced_view(outcome["record"], kit.prime(outcome["record"]).show, kit.choices)


def count_outcome(outcome: Mapping[str, Any]) -> None:
    """Count what a direct result is (an action carried out, a correction, an undo) for the metric, and unlearn the wording an undone operation was carried out for."""
    from quest_ai_runner.body.muscle_memory.practiced_actions import finished, unlearn
    kind = outcome.get("follow_up")
    target = outcome.get("target") or {}
    if kind == "correct":
        finished(str(target.get("operation", "")), "corrected")
    elif kind == "undo":
        finished(str(target.get("operation", "")), "undone")
        unlearn(target)
    elif not kind and outcome.get("state") in ("done",):
        finished(str(outcome.get("operation", "")), "direct")


def learnable_wording(request: str, outcome: Mapping[str, Any]) -> str:
    """The request wording a direct turn may learn, or ``""``: only a turn that finished (every step succeeded), only a request of at most ``LEARN_LIMIT``
    characters, and never the content of a write: each argument value the request carries verbatim is replaced by an ellipsis, so what is kept is how the
    person asked, not what they asked to be written. Nothing a tool returned is ever kept."""
    text = " ".join(str(request or "").split())
    steps = list(outcome.get("steps") or ())
    if outcome.get("parts") or outcome.get("from_conversation") or not outcome.get("direct") or not text or len(text) > LEARN_LIMIT or not steps or not all(step.get("ok") for step in steps):
        return ""
    entry = next((op for op in standard_operations() if op["name"] == str(outcome.get("operation") or "")), {})
    if entry.get("property") == READ:
        return text                       # a read writes nothing: how the person asked it is the whole wording
    for step in steps:
        for value in (step.get("arguments") or {}).values():
            word = " ".join(str(value or "").split())
            if len(word) >= 3 and not word.isdigit() and word.lower() in text.lower() and word.lower() != text.lower():
                start = text.lower().find(word.lower())
                text = f"{text[:start]}...{text[start + len(word):]}"
    return text


def learn_from_direct_turn(request: str, outcome: Mapping[str, Any]) -> Optional[threading.Thread]:
    """Learning from use: a direct turn that finished well adds its request wording to its entry's labeled examples (``labeled_examples_store.add_example``),
    in a background thread so the reply never waits. Returns the thread (a test joins it), or ``None`` when nothing is learned. Never raises."""
    try:
        wording = learnable_wording(request, outcome)
        operation = str(outcome.get("operation") or "")
        if not wording or not operation:
            return None
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import add_example

        def keep() -> None:
            try:
                add_example(operation, wording)
            except Exception:  # noqa: BLE001
                log.debug("learning a practiced example failed", exc_info=True)

        thread = threading.Thread(target=keep, name="practiced-example-learning", daemon=True)
        thread.start()
        return thread
    except Exception:  # noqa: BLE001
        return None


def unlearn_from_direct_turn(request: str, outcome: Mapping[str, Any]) -> Optional[threading.Thread]:
    """The reverse of ``learn_from_direct_turn``: a person undid the operation, so the wording it was carried out for is removed from the learned examples, in a
    background thread. Returns the thread (a test joins it), or ``None`` when nothing was learned for it. Never raises."""
    try:
        wording = learnable_wording(request, outcome)
        operation = str(outcome.get("operation") or "")
        if not wording or not operation:
            return None
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import remove_example

        def drop() -> None:
            try:
                remove_example(operation, wording)
            except Exception:  # noqa: BLE001
                log.debug("unlearning a practiced example failed", exc_info=True)

        thread = threading.Thread(target=drop, name="practiced-example-unlearning", daemon=True)
        thread.start()
        return thread
    except Exception:  # noqa: BLE001
        return None

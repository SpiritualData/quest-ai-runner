"""Muscle Memory, QAR's declaration of what a person can do with a practiced operation after it ran: see its parameters, correct them, undo it.

Role: the hub's ``operation_records`` reads, on each operation, ``title``, ``fields`` (the parameters a person sees and edits), ``will`` (what is about to happen,
when approval comes first), ``question`` (what to ask when a value is missing), ``correct`` (steps that apply changed values to the item the operation made) and
``undo`` (steps that reverse it). The fields of every generated entry are READ from its tool's own ToolSpec here (name, type, required), so they cannot drift from
it; what a spec cannot say (a correction, an undo, the sentence for "about to") is the table ``ACTIONS`` below, by hand and only for the operations that can honestly
be corrected or undone with the standard tools:

``add_goal`` and ``place_goal_at_time``: correct renames or retimes the goal in place (``update_goal``); undo removes it (``delete_quest_goal``). ``move_goal``:
correct moves it again, undo moves it back to the day and time it had (recorded before the move: ``original_of``). ``complete_goal``: undo reopens it. ``update_goal``:
correct changes it again; it has no undo (its earlier values are not recorded). ``add_quest_note``: neither (the note tools can neither edit nor remove a note).
The collection and settings writes undo from what their own write returned (``record_original``: the
entry removed or put back, the new field taken off, the earlier setting set, a booking link put back or turned off); their correction is the hub's own undo and write again.
A read is corrected by running it again with the new values. Every other write has fields and nothing else: it is neither correctable nor undoable, and says so.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence

from quest_ai_runner.body.hands.quest_operations.tools_quest_records import QUEST_TEXTS

#: Arguments a person never sees: the governed ones (the person's own request is the authority) and plumbing.
HIDDEN = frozenset({"user_asked_for_this_field", "human_statement", "open_only", "rep_id", "everything", "limit", "offset", "of_no_quest"})
DATE_NAMES = frozenset({"due_date", "date", "start_date", "end_date", "target_date", "scheduled_date", "new_day"})
LABELS = {"quest_id": "Quest", "goal_id": "Goal", "parent_goal_id": "Parent goal", "related_goal_id": "Related goal", "period": "Day or week", "due_date": "Day", "start_time": "Start time", "duration_minutes": "Length in minutes",
          "title": "Title", "text": "Text", "day": "Day", "description": "Details", "criteria": "How to tell it is done"}


def humanize(name: str) -> str:
    return LABELS.get(name) or str(name).replace("_", " ").strip().capitalize()


def type_of(name: str, schema: Mapping[str, Any]) -> str:
    """The field type of an argument: from its name (a quest, a goal, a day, a time) and then its schema type."""
    if name == "quest_id":
        return "quest"
    if name == "environment":
        return "environment"
    if name.endswith("goal_id") and name != "parent_goal_id":
        return "goal"
    if name in DATE_NAMES or name.endswith("_date"):
        return "date"
    if name in ("start_time", "time") or name.endswith("_time"):
        return "time"
    kind = str(schema.get("type") or "string")
    if kind == "boolean":
        return "boolean"
    if kind in ("integer", "number"):
        return "number"
    return "text"


def fields_for(spec: Any, arguments: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """The editable parameters of an entry: its request-filled arguments that a person may see, typed from the tool's own parameter schema."""
    properties = (spec.parameters or {}).get("properties", {}) if spec is not None else {}
    required = set((spec.parameters or {}).get("required", [])) if spec is not None else set()
    out: List[Dict[str, Any]] = []
    for name in arguments:
        if name in HIDDEN:
            continue
        schema = properties.get(name) or {}
        out.append({"name": name, "label": humanize(name), "type": type_of(name, schema), "required": name in required or name == "quest_id"})
    return out


QUEST_AND_TITLE = [{"name": "title", "label": "Title", "type": "text", "required": True}, {"name": "quest_id", "label": "Quest", "type": "quest", "required": True}]
UNDO_GOAL = {"for_each": "create_quest_goal", "template": "Removed '{title}' from {quest_id}.",
             "steps": [{"call": "delete_quest_goal", "arguments": {"goal_id": "{id}", "user_asked_for_this_field": True}}]}

def text_action(label: str, operation: str) -> Dict[str, Any]:
    """A quick change of one of a quest's own texts: shown, correctable by undo and write again, undone from the server's copy."""
    return {"title": f"Change the quest's {label}", "question": f"What should the {label} say, and on which quest?",
            "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True}, {"name": "value", "label": humanize(label), "type": "text", "required": True},
                       {"name": "change", "label": "Add or replace", "type": "text", "required": False, "default": []}],
            "will": f"I will change the {label}: {{value}}",
            "undo": {"for_each": operation, "requires": ["before.revision_id"], "template": "Put the earlier text back.",
                     "steps": [{"call": "revert_quest_text", "arguments": {"revision_id": "{before.revision_id}"}}]}}


#: What a person can do after each hand-declared or generated operation that supports more than "see".
ACTIONS: Mapping[str, Dict[str, Any]] = {
    **{f"update_quest_{field}": text_action(label, f"update_quest_{field}") for field, label in QUEST_TEXTS.items()},
    "add_goal": {
        "title": "Add a goal", "question": "What should the goal be called? Which quest is it on?",
        "questions": {"title": "What should the goal be called?", "quest_id": "Which quest is it on?"},
        "fields": QUEST_AND_TITLE + [{"name": "period", "label": "Day, week or month", "type": "text", "required": False},
                                     {"name": "criteria", "label": "How to tell it is done", "type": "text", "required": False, "default": []},
                                     {"name": "description", "label": "Details", "type": "text", "required": False, "default": []}],
        "will": "I will add '{title}' to {quest_id} for {period}.",
        "correct": {"for_each": "create_quest_goal", "changes": ["title"], "template": "Renamed the goal to '{title}'.",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{id}", "title": "{title}"}}]},
        "undo": UNDO_GOAL},
    "add_missing_goal": {
        "title": "Add the goal that was missing", "question": "What should the goal be called? Which quest is it on?",
        "questions": {"title": "What should the goal be called?", "quest_id": "Which quest is it on?"},
        "fields": QUEST_AND_TITLE + [{"name": "period", "label": "Day, week or month", "type": "text", "required": False}],
        "will": "I will add '{title}' to {quest_id} for {period}.",
        "correct": {"for_each": "create_quest_goal", "changes": ["title"], "template": "Renamed the goal to '{title}'.",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{id}", "title": "{title}"}}]},
        "undo": UNDO_GOAL},
    "remember_preference": {
        "title": "Remember a preference", "question": "What should be remembered?",
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": False, "default": []}, {"name": "text", "label": "Preference", "type": "text", "required": True},
                   {"name": "about", "label": "About", "type": "text", "required": False, "default": []},
                   {"name": "replace", "label": "Replace what is saved", "type": "text", "required": False, "default": []}],
        "will": "I will save: {text}",
        "undo": {"for_each": "remember_preference", "requires": ["before.revision_id"], "template": "Took that preference out again.",
                 "steps": [{"call": "revert_quest_text", "arguments": {"revision_id": "{before.revision_id}"}}]}},
    "update_quest_preferences": {
        "title": "Change a quest's preferences", "question": "What should be remembered?",
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True}, {"name": "text", "label": "Preference", "type": "text", "required": True},
                   {"name": "about", "label": "About", "type": "text", "required": False, "default": []},
                   {"name": "replace", "label": "Replace what is saved", "type": "text", "required": False, "default": []}],
        "will": "I will save: {text}",
        "undo": {"for_each": "update_quest_preferences", "requires": ["before.revision_id"], "template": "Took that preference out again.",
                 "steps": [{"call": "revert_quest_text", "arguments": {"revision_id": "{before.revision_id}"}}]}},
    "create_quest_habit": {
        "title": "Add a habit", "question": "What should the habit be? Which quest is it on?",
        "questions": {"name": "What should the habit be?", "quest_id": "Which quest is it on?", "duration": "How many minutes each time?"},
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True}, {"name": "name", "label": "Name", "type": "text", "required": True},
                   {"name": "frequency", "label": "How often", "type": "text", "required": False, "default": "daily"},
                   {"name": "duration", "label": "Minutes each time", "type": "number", "required": True},
                   {"name": "days", "label": "Days", "type": "text", "required": False, "default": []}, {"name": "time", "label": "Time", "type": "time", "required": False, "default": []},
                   {"name": "description", "label": "When it is done", "type": "text", "required": False, "default": []},
                   {"name": "start_date", "label": "Starts", "type": "date", "required": False, "default": []}]},
    "propose_quest": {
        "title": "Start a new quest", "question": "What is the quest for, and by when?", "questions": {"outcome": "What is the quest for, and by when?"},
        "fields": [{"name": "outcome", "label": "What it is for", "type": "text", "required": True}, {"name": "end_date", "label": "End date", "type": "date", "required": False, "default": []},
                   {"name": "area_of_life", "label": "Area of life", "type": "text", "required": False, "default": []}],
        "will": "I will create a new quest: '{outcome}'."},
    "update_quest_habit": {
        "title": "Change a habit", "question": "Which habit, and what should change?",
        "fields": [{"name": "habit", "label": "Habit", "type": "text", "required": True}, {"name": "duration", "label": "Minutes each time", "type": "number", "required": False, "default": []},
                   {"name": "days", "label": "Days", "type": "text", "required": False, "default": []}, {"name": "time", "label": "Time", "type": "time", "required": False, "default": []},
                   {"name": "frequency", "label": "How often", "type": "text", "required": False, "default": []}, {"name": "cue", "label": "When it is done", "type": "text", "required": False, "default": []},
                   {"name": "new_name", "label": "New name", "type": "text", "required": False, "default": []}],
        "will": "I will change the habit '{habit}'.",
        "undo": {"for_each": "update_quest_habit", "requires": ["before.habit_id"], "template": "Put the habit back as it was.",
                 "steps": [{"call": "revert_quest_habit", "arguments": {"habit_id": "{before.habit_id}", "restore": "{before.restore}"}}]}},
    "place_goal_at_time": {
        "title": "Place a goal at a time", "question": "What should the goal be called? Which quest is it on? What time should it start?",
        "questions": {"title": "What should the goal be called?", "quest_id": "Which quest is it on?", "start_time": "What time should it start?", "due_date": "Which day is it for?"},
        "fields": QUEST_AND_TITLE + [{"name": "due_date", "label": "Day", "type": "date", "required": True},
                                     {"name": "start_time", "label": "Start time", "type": "time", "required": True},
                                     {"name": "duration_minutes", "label": "Length in minutes", "type": "number", "required": False}],
        "will": "I will add '{title}' to {quest_id} for {due_date}[ at {start_time}].",
        "correct": {"for_each": "create_quest_goal", "changes": ["title", "due_date", "start_time", "duration_minutes"],
                    "template": "Changed '{title}' to {due_date}[ at {start_time}].",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{id}", "title": "{title}", "due_date": "{due_date}", "start_time": "{start_time}",
                                                                   "duration_minutes": "{duration_minutes}"}}]},
        "undo": UNDO_GOAL},
    "move_goal": {
        "title": "Move a goal", "question": "Which goal should move? To which day should it move?",
        "questions": {"goal_id": "Which goal should move?", "due_date": "To which day should it move?"},
        "fields": [{"name": "goal_id", "label": "Goal", "type": "goal", "required": True}, {"name": "due_date", "label": "New day", "type": "date", "required": True},
                   {"name": "start_time", "label": "New start time", "type": "time", "required": False},
                   {"name": "duration_minutes", "label": "Length in minutes", "type": "number", "required": False}],
        "will": "I will move '{goal_id}' to {due_date}[ at {start_time}].",
        "correct": {"for_each": "update_goal", "changes": ["due_date", "start_time", "duration_minutes"], "template": "Moved '{goal_id}' to {due_date}[ at {start_time}].",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{goal_id}", "due_date": "{due_date}", "start_time": "{start_time}",
                                                                   "duration_minutes": "{duration_minutes}"}}]},
        "undo": {"for_each": "update_goal", "requires": ["before.due_date"], "template": "Moved '{goal_id}' back to where it was.",
                 "steps": [{"call": "update_goal", "arguments": {"goal_id": "{goal_id}", "due_date": "{before.due_date}", "start_time": "{before.start_time}",
                                                                "duration_minutes": "{before.duration_minutes}"}}]}},
    "move_goal_to_period": {
        "title": "Move a goal to a week or month", "question": "Which goal should move, and to which week or month?",
        "fields": [{"name": "goal_id", "label": "Goal", "type": "goal", "required": True}, {"name": "period", "label": "New week or month", "type": "text", "required": True}],
        "will": "I will move '{goal_id}' to {period}.",
        "correct": {"for_each": "update_goal", "changes": ["period"], "template": "Moved '{goal_id}' to {period}.",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{goal_id}", "period": "{period}"}}]}},
    "update_quest_settings": {
        "title": "Change a quest's settings", "question": "Which quest, and what should change?",
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True}, {"name": "timeline_days", "label": "Timeline in days", "type": "number", "required": False, "default": []},
                   {"name": "end_date", "label": "End date", "type": "date", "required": False, "default": []},
                   {"name": "start_date", "label": "Start date", "type": "date", "required": False, "default": []}, {"name": "area_of_life", "label": "Area of life", "type": "text", "required": False, "default": []}],
        "will": "I will change the settings of {quest_id}.",
        "undo": {"for_each": "update_quest_settings", "requires": ["before.quest_id"], "template": "Put the quest back as it was.",
                 "steps": [{"call": "revert_quest_settings", "arguments": {"quest_id": "{before.quest_id}", "restore": "{before.restore}"}}]}},
    "complete_goal": {
        "title": "Mark a goal done", "question": "Which goal should be marked done?", "fields": [{"name": "goal_id", "label": "Goal", "type": "goal", "required": True}],
        "will": "I will mark '{goal_id}' done.",
        "undo": {"for_each": "complete_goal", "template": "Reopened '{goal_id}'.",
                 "steps": [{"call": "complete_goal", "arguments": {"goal_id": "{goal_id}", "completed": False}}]}},
    "update_goal": {
        "title": "Change a goal", "question": "Which goal should change? What should it say?",
        "fields": [{"name": "goal_id", "label": "Goal", "type": "goal", "required": True}, {"name": "due_date", "label": "Day", "type": "date", "required": False},
                   {"name": "description", "label": "Details", "type": "text", "required": False}, {"name": "criteria", "label": "How to tell it is done", "type": "text", "required": False}],
        "will": "I will change '{goal_id}'.",
        "correct": {"for_each": "update_goal", "template": "Changed '{goal_id}' again.",
                    "steps": [{"call": "update_goal", "arguments": {"goal_id": "{goal_id}", "due_date": "{due_date}", "description": "{description}", "criteria": "{criteria}"}}]}},
    "list_quest_notes": {
        "title": "Read the notes",
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True},
                   {"name": "since_days", "label": "Days back", "type": "number", "required": False, "default": "0"}]},      # 0: no window, the newest notes
    "add_quest_note": {
        "title": "Add a note", "question": "What should the note say? Which quest is it for?",
        "fields": [{"name": "quest_id", "label": "Quest", "type": "quest", "required": True}, {"name": "text", "label": "Note", "type": "text", "required": True}],
        "will": "I will add a note to {quest_id}: {text}"},
    "add_collection_entry": {
        "title": "Log an entry", "question": "Which collection should it go in?",
        "fields": [{"name": "collection", "label": "Collection", "type": "text", "required": True}, {"name": "values", "label": "Values", "type": "text", "required": False, "default": {}},
                   {"name": "date", "label": "Day", "type": "date", "required": False}, {"name": "status", "label": "Ticked", "type": "text", "required": False},
                   {"name": "minutes", "label": "Minutes", "type": "number", "required": False}],
        "will": "I will add an entry to {collection}[ for {date}][: {values}][, marked {status}].",
        "undo": {"for_each": "add_collection_entry", "requires": ["before.undo_mode"], "template": "Undone: {collection} is as it was.",
                 "steps": [{"call": "revert_collection_entry", "arguments": {"collection_id": "{collection_id}", "entry_id": "{entry_id}",
                                                                              "mode": "{before.undo_mode}", "restore": "{before.restore}"}}]}},
    "update_collection_entry": {
        "title": "Change an entry", "question": "Which entry should change, and to what?",
        "fields": [{"name": "collection", "label": "Collection", "type": "text", "required": True}, {"name": "where", "label": "Which entry", "type": "text", "required": False, "default": {}},
                   {"name": "date", "label": "Day", "type": "date", "required": False}, {"name": "values", "label": "New values", "type": "text", "required": False},
                   {"name": "status", "label": "Ticked", "type": "text", "required": False}],
        "will": "I will change the entry in {collection}[ for {date}][ with {where}][ to {values}][, marked {status}].",
        "undo": {"for_each": "update_collection_entry", "requires": ["before.undo_mode"], "template": "Put the entry in {collection} back as it was.",
                 "steps": [{"call": "revert_collection_entry", "arguments": {"collection_id": "{collection_id}", "entry_id": "{entry_id}",
                                                                              "mode": "{before.undo_mode}", "restore": "{before.restore}"}}]}},
    "remove_collection_entry": {
        "title": "Remove an entry", "question": "Which entry should go?",
        "fields": [{"name": "collection", "label": "Collection", "type": "text", "required": True}, {"name": "where", "label": "Which entry", "type": "text", "required": False, "default": {}},
                   {"name": "date", "label": "Day", "type": "date", "required": False}],
        "will": "I will remove the entry in {collection}[ for {date}][ with {where}].",
        "undo": {"for_each": "remove_collection_entry", "requires": ["before.undo_mode"], "template": "Put the entry back in {collection}.",
                 "steps": [{"call": "revert_collection_entry", "arguments": {"collection_id": "{collection_id}", "entry_id": "{entry_id}",
                                                                              "mode": "{before.undo_mode}", "restore": "{before.restore}"}}]}},
    "add_collection_field": {
        "title": "Add a field", "question": "Which collection? What is the field called?",
        "fields": [{"name": "collection", "label": "Collection", "type": "text", "required": True}, {"name": "name", "label": "Field name", "type": "text", "required": True},
                   {"name": "type", "label": "Type", "type": "text", "required": False, "default": "text"}, {"name": "options", "label": "Options", "type": "text", "required": False, "default": []}],
        "will": "I will add a field called {name} to {collection}[ ({type})].",
        "undo": {"for_each": "add_collection_field", "requires": ["before.field_id"], "template": "Removed the field {name} from {collection}.",
                 "steps": [{"call": "remove_collection_field", "arguments": {"collection_id": "{collection_id}", "field_id": "{before.field_id}"}}]}},
    "change_account_setting": {
        "title": "Change a setting", "question": "Which setting should change, and to what?",
        "fields": [{"name": "setting", "label": "Setting", "type": "text", "required": True}, {"name": "value", "label": "New value", "type": "text", "required": True}],
        "will": "I will set {setting} to {value}.",
        "correct": {"for_each": "change_account_setting", "changes": ["value"], "template": "Set {setting} to {value}.",
                    "steps": [{"call": "change_account_setting", "arguments": {"setting": "{setting}", "value": "{value}"}}]},
        "undo": {"for_each": "change_account_setting", "requires": ["before.key"], "template": "Put {setting} back as it was.",
                 "steps": [{"call": "revert_account_setting", "arguments": {"key": "{before.key}", "value": "{before.old}", "devices": "{before.devices}"}}]}},
    "create_scheduling_link": {
        "title": "Create a booking link", "question": "What should the booking link be called?",
        "fields": [{"name": "title", "label": "Title", "type": "text", "required": False, "default": []}, {"name": "duration_minutes", "label": "Length in minutes", "type": "number", "required": False, "default": []},
                   {"name": "days", "label": "Days", "type": "text", "required": False, "default": []}, {"name": "start", "label": "From", "type": "text", "required": False, "default": []},
                   {"name": "end", "label": "Until", "type": "text", "required": False, "default": []}, {"name": "description", "label": "Page text", "type": "text", "required": False, "default": []}],
        "will": "I will create a booking link[ called {title}][, {duration_minutes} minutes][, on {days}].",
        "undo": {"for_each": "create_scheduling_link", "requires": ["before.link_id"], "template": "Turned the booking link[ {title}] off.",
                 "steps": [{"call": "revert_scheduling_link", "arguments": {"link_id": "{before.link_id}", "restore": "{before.restore}"}}]}},
    "update_scheduling_link": {
        "title": "Change a booking link", "question": "Which booking link should change, and to what?",
        "fields": [{"name": "link", "label": "Link", "type": "text", "required": True}, {"name": "title", "label": "New title", "type": "text", "required": False, "default": []},
                   {"name": "duration_minutes", "label": "Length in minutes", "type": "number", "required": False, "default": []}, {"name": "days", "label": "Days", "type": "text", "required": False, "default": []},
                   {"name": "start", "label": "From", "type": "text", "required": False, "default": []}, {"name": "end", "label": "Until", "type": "text", "required": False, "default": []},
                   {"name": "active", "label": "On or off", "type": "text", "required": False, "default": []}, {"name": "description", "label": "Page text", "type": "text", "required": False, "default": []}],
        "will": "I will change the booking link {link}.",
        "undo": {"for_each": "update_scheduling_link", "requires": ["before.link_id"], "template": "Put the booking link back as it was.",
                 "steps": [{"call": "revert_scheduling_link", "arguments": {"link_id": "{before.link_id}", "restore": "{before.restore}"}}]}},
}


def defaults_for(today: Any):
    """The ``defaults(name, field)`` the hub asks for a value a person did not give: a goal with no day is a goal for this week (``YYYY_W##``), never a question."""
    def default(name: str, field: Mapping[str, Any]) -> Any:
        if name == "period":
            iso = today.isocalendar()
            return f"{iso[0]}_W{iso[1]:02d}"
        return None
    return default


def decorate(entry: Dict[str, Any], spec: Any = None) -> Dict[str, Any]:
    """``entry`` with the fields, title and (where declared) the question, will, correct and undo of its operation. A declared ``ACTIONS`` row wins; otherwise
    the fields come from the tool's spec. An entry that is routed to the Mind (ask first, composed) is left as it is."""
    if str(entry.get("property")) in ("ask_first", "composed"):
        return entry
    row = ACTIONS.get(str(entry.get("name")))
    if row:
        entry.update({key: value for key, value in row.items()})
        return entry
    request_arguments: Dict[str, Any] = {}
    for step in entry.get("steps") or ():
        if str(step.get("from", "request")) == "request":
            request_arguments.update(step.get("arguments") or {})
    entry["title"] = str(entry.get("title") or humanize(str(entry.get("name", ""))).capitalize())
    entry["fields"] = fields_for(spec, request_arguments) if spec is not None else [{"name": n, "label": humanize(n), "type": "text"} for n in request_arguments if n not in HIDDEN]
    if entry.get("read_only"):
        # A read that lacks a typed-in lookup key (a source's name) is not a question to put to the person ("What is the name?"): the request may not be a read of
        # this kind at all, and the planner, which can search, takes it. A missing quest or goal is still asked for (it has a list to choose from).
        for field in entry["fields"]:
            if field.get("type") == "text":
                field["required"] = False
    return entry


# ---------------------------------------------------------------- what a change recorded before it changed

RECORD_OPERATIONS = ("add_collection_entry", "update_collection_entry", "remove_collection_entry", "add_collection_field", "change_account_setting",
                     "create_scheduling_link", "update_scheduling_link", "update_quest_settings", "update_quest_habit",
                     "remember_preference", "update_quest_preferences", *(f"update_quest_{field}" for field in QUEST_TEXTS))
#: A record cuts longer strings and lists than these, and a cut value put back would not be the earlier value: the undo is then withheld.
KEPT_LENGTH, KEPT_ITEMS = 400, 20


def kept_whole(value: Any) -> bool:
    if isinstance(value, str):
        return len(value) <= KEPT_LENGTH
    if isinstance(value, Mapping):
        return len(value) <= 2 * KEPT_ITEMS and all(kept_whole(item) for item in value.values())
    if isinstance(value, list):
        return len(value) <= KEPT_ITEMS and all(kept_whole(item) for item in value)
    return True


def record_original(operation: str, done: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """What the undo of a collection or settings write needs, from the data the write itself returned (nothing for a write that changed nothing)."""
    field = operation.removeprefix("update_quest_")
    call = "remember_preference" if field == "preferences" else f"quick_write_{field}" if field in QUEST_TEXTS else operation
    written = [entry.get("data") for entry in done if entry.get("call") == call and isinstance(entry.get("data"), Mapping)]
    data = written[0] if written else {}
    if len(written) > 1 and not all(row.get("undo_mode") == "delete" for row in written):
        return {}      # one undo takes back every entry the same way, so it is offered only when every one of them was newly added
    if call == "remember_preference" or call.startswith("quick_write_"):      # the server keeps the earlier text whole: only its id is kept here
        return {"revision_id": data["revision_id"]} if data.get("revision_id") else {}
    if operation == "add_collection_field":
        return {"field_id": data["field_id"]} if data.get("field_id") else {}
    if operation == "change_account_setting":
        if not data.get("key") or data.get("old") in (None, "") or not kept_whole(data.get("devices") or {}):
            return {}
        return {"key": data["key"], "old": data["old"], **({"devices": data["devices"]} if data.get("devices") else {})}
    if operation == "update_quest_habit":
        return {"habit_id": data["habit_id"], "restore": data["restore"]} if data.get("restore") and kept_whole(data["restore"]) else {}
    if operation == "update_quest_settings":
        return {"quest_id": data["quest_id"], "restore": data["restore"]} if data.get("restore") else {}
    if operation in ("create_scheduling_link", "update_scheduling_link"):
        return {"link_id": data["link_id"], "restore": data["restore"]} if data.get("restore") and kept_whole(data["restore"]) else {}
    if not data.get("undo_mode") or not kept_whole(data.get("restore") or {}):
        return {}
    return {"undo_mode": data["undo_mode"], **({"restore": data["restore"]} if data.get("restore") else {})}

def original_of(operation: str, arguments: Mapping[str, Any], done: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """What to remember from before a change, for an undo that restores it. For a move: the day and time the goal had, read from the schedule step that ran before the
    move (the item with the goal's id: its day, start and length). Nothing for another operation, or when the goal is not in what was read (the undo is then
    withheld: it declares ``requires``)."""
    if operation in RECORD_OPERATIONS:
        return record_original(operation, done)
    if operation != "move_goal":
        return {}
    goal_id = next((str((entry.get("arguments") or {}).get("goal_id") or "") for entry in done if entry.get("call") == "update_goal"), "")
    if not goal_id:
        return {}
    for entry in done:
        data = entry.get("data")
        if entry.get("call") != "get_schedule" or not isinstance(data, Mapping):
            continue
        for item in data.get("scheduled") or ():
            if isinstance(item, Mapping) and str(item.get("id")) == goal_id:
                return {key: value for key, value in {"due_date": data.get("day"), "start_time": item.get("start"), "duration_minutes": item.get("duration_minutes")}.items()
                        if value not in (None, "")}
        for item in data.get("unscheduled") or ():
            if isinstance(item, Mapping) and str(item.get("id")) == goal_id:
                return {"due_date": data.get("day")} if data.get("day") else {}
    return {}

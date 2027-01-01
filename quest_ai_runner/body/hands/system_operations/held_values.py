"""What stood before a change, under the change's own input names, so the card that shows the new value keeps the old one with it.

Role: ``standing`` reads it while a change waits for a yes (and before one that is made at once); ``gave_back`` takes it from a step that ran, since the
tools that change a setting, a habit or a text say what was there. What is not known is left out: a card never shows a guessed old value."""
from __future__ import annotations

import logging
from typing import Any, Dict, Mapping

from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import find_collection, pick
from quest_ai_runner.body.hands.quest_operations.tools_quest_records import QUEST_TEXTS, find_link, quest_of_person

log = logging.getLogger(__name__)

#: Inputs of a goal change and the field of a goal that holds what each replaces.
GOAL_FIELDS = {"due_date": "scheduled_date", "start_time": "scheduled_start", "duration_minutes": "scheduled_duration", "title": "title", "description": "description"}
#: Inputs of a habit change and where the habit's schedule holds them.
HABIT_SCHEDULE = {"duration": ("duration_minutes", "durationMinutes"), "days": ("days", ""), "time": ("time", ""), "frequency": ("type", "")}
#: Inputs of a quest settings change and where the quest holds them (the area by its name, which is what a person reads).
QUEST_SETTINGS = {"timeline_days": ("timeline_days", "timelineDays"), "start_date": ("start_date", "startDate"), "area_of_life": ("category", "")}
#: A quest's texts, where the quest's state holds them.
TEXT_KEYS = {"outcome": "vision_statement"}


def known(values: Mapping[str, Any]) -> Dict[str, Any]:
    return {key: value for key, value in values.items() if value not in (None, "", [])}


def goal_values(inputs: Mapping[str, Any], goal: Mapping[str, Any]) -> Dict[str, Any]:
    held = {key: goal.get(field) or (goal.get("name") if key == "title" else None) for key, field in GOAL_FIELDS.items() if inputs.get(key) not in (None, "")}
    if held.get("start_time"):
        held["start_time"] = str(held["start_time"]).split("T")[-1][:5]
    if held.get("due_date"):
        held["due_date"] = str(held["due_date"])[:10]
    return known(held)


def standing(client_factory: Any, operation: str, inputs: Mapping[str, Any], quest_id: str, goal: Mapping[str, Any] | None = None) -> Dict[str, Any]:
    """``{input name: value now}`` for the inputs of a call that changes something already there. ``goal``: the goal row when it was read already."""
    if not client_factory:
        return {}
    given = {key for key, value in inputs.items() if value not in (None, "", [])}
    try:
        if operation == "update_goal":
            if goal is None:
                from quest_ai_runner.body.hands.system_operations.cards import goal_row      # it builds on this module
                goal = goal_row(client_factory, inputs, quest_id)
            return goal_values(inputs, goal) if goal else {}
        if operation == "update_quest_habit":
            habit = find_collection(client_factory(), inputs.get("habit"), habits_first=True)
            schedule = habit.get("frequency") or {}
            held = {key: pick(schedule, *where) for key, where in HABIT_SCHEDULE.items() if key in given}
            if "new_name" in given:
                held["new_name"] = habit.get("name")
            if "cue" in given:
                held["cue"] = next((line[len("When: "):] for line in str(habit.get("description") or "").splitlines() if line.startswith("When: ")), None)
            return known(held)
        if operation == "update_quest_settings":
            quest = quest_of_person(client_factory(), quest_id)
            wanted = given | ({"timeline_days"} if "end_date" in given else set())      # an end date replaces the timeline
            return known({key: pick(quest, *where) for key, where in QUEST_SETTINGS.items() if key in wanted})
        if operation == "update_scheduling_link":
            link = find_link(client_factory(), inputs.get("link"))
            return known({key: pick(link, key, camel) for key, camel in (("title", ""), ("description", ""), ("duration_minutes", "durationMinutes")) if key in given})
        field = operation.removeprefix("quick_write_").removeprefix("update_quest_")
        if field in QUEST_TEXTS and "value" in given and not str(inputs.get("change") or "").startswith(("add", "merge")):
            if field not in ("outcome", "name") and not str(inputs.get("change") or "").startswith("replace"):
                return {}      # words added to a long text replace nothing
            quest = quest_of_person(client_factory(), quest_id)
            return known({"value": quest.get(TEXT_KEYS.get(field, field))})
    except Exception as error:      # noqa: BLE001  the card stands all the same, with no earlier value told
        log.warning("earlier value not read for %s: %s: %s", operation, type(error).__name__, error)
    return {}


def gave_back(step: Mapping[str, Any]) -> Dict[str, Any]:
    """``{input name: value before}`` as a step that ran says it: the goal's row read before the call, or what the tool returned as ``old``."""
    data = step.get("data") if isinstance(step.get("data"), Mapping) else {}
    old = data.get("old")
    if isinstance(old, Mapping):
        old = {("new_name" if key == "name" else key): value for key, value in old.items()}
        old.pop("area_of_life", None)      # an id, and the card shows names
    elif old not in (None, "") and str(step.get("call") or "").startswith(("quick_write_", "update_quest_", "change_account_setting")):
        old = {"value": old}
    else:
        old = {}
    given = step.get("arguments") or {}
    return known({key: value for key, value in {**old, **(step.get("before") or {})}.items() if given.get(key) not in (None, "", [])})

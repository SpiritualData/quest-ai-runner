"""What is now true of a goal after a change of it, as a person reads it: title, quest, day, time, and what each changed value was before.

Role: a receipt that says all of this needs no second read before it is repeated, and a reply made of it is true by construction. The values come from the goal as
it stood before the call, the row the write gave back and the call's own inputs, never from a text written for a model."""
from __future__ import annotations

from datetime import date
from typing import Any, List, Mapping, Optional

from quest_ai_runner.body.hands.quest_operations.goal_links import period_days
from quest_ai_runner.body.hands.system_operations.sentences import shown

#: A goal's field as a row keeps it, under the names a call gives it.
ROW_FIELDS = {"title": ("title", "name"), "due_date": ("scheduled_date",), "start_time": ("scheduled_start",), "duration_minutes": ("scheduled_duration",),
              "description": ("description",), "criteria": ("criteria",), "period": ("period",)}
LABELS = {"title": "title", "due_date": "day", "start_time": "time", "duration_minutes": "length", "description": "description", "criteria": "completion check",
          "period": "period", "target_date": "deadline", "outcome_id": "outcome", "parent_goal_id": "parent goal"}
#: Changes said by their label alone, since their value is long or an id.
UNQUOTED = ("description", "outcome_id", "parent_goal_id")
GOAL_OPERATIONS = ("create_quest_goal", "create_goal", "update_goal", "complete_goal", "delete_quest_goal")


def value_in(row: Mapping[str, Any], name: str) -> Any:
    return next((row[key] for key in ROW_FIELDS.get(name, (name,)) if row.get(key) not in (None, "")), None)


def day_words(value: Any) -> str:
    """``Thursday 24 December 2026``; the text itself when it names no single day."""
    try:
        day = date.fromisoformat(str(value)[:10])
    except ValueError:
        return str(value)
    return f"{day:%A} {day.day} {day:%B %Y}"


def clock_words(value: Any) -> str:
    """``3 pm`` or ``3:30 pm`` for ``15:00``, ``15:30`` or a date-time."""
    clock = str(value).split("T")[-1][:5]
    hour, _, minute = clock.partition(":")
    if not (hour.isdigit() and minute.isdigit()):
        return str(value)
    short = int(hour) % 12 or 12
    return f"{short}{'' if minute == '00' else ':' + minute} {'am' if int(hour) < 12 else 'pm'}"


def period_words(value: Any) -> str:
    text = str(value)
    if len(text) >= 10:
        return day_words(text)
    year, _, part = text.partition("_")
    if part.startswith("W"):
        days = period_days(text)
        return f"the week of {day_words(days[0].isoformat())}" if days else text
    if part.startswith("Q"):
        return f"quarter {part[1:]} of {year}"
    return f"{date(int(year), int(part), 1):%B %Y}" if part.isdigit() and year.isdigit() else text


def said_value(name: str, value: Any) -> str:
    if name in ("due_date", "target_date"):
        return day_words(value)
    if name == "start_time":
        return clock_words(value)
    if name == "duration_minutes":
        return f"{int(float(value))} minutes" if str(value).replace(".", "", 1).isdigit() else str(value)
    return period_words(value) if name == "period" else f"\u201c{shown(value)}\u201d"


def when_words(row: Mapping[str, Any]) -> str:
    """When a goal is: its day and time, else its period; empty when the row holds neither."""
    day, start, length = value_in(row, "due_date"), value_in(row, "start_time"), value_in(row, "duration_minutes")
    day = day or (str(start)[:10] if "T" in str(start or "") else None)
    words = day_words(day) if day else period_words(value_in(row, "period")) if value_in(row, "period") else ""
    if start:
        words = f"{words} at {clock_words(start)}" if words else f"at {clock_words(start)}"
        words += f" for {said_value('duration_minutes', length)}" if length else ""
    return words


def goal_sentence(operation: str, inputs: Mapping[str, Any], row: Mapping[str, Any], before: Optional[Mapping[str, Any]], quest: str) -> str:
    """What one change of a goal left so. ``row`` is the goal the write gave back, ``before`` the goal as it stood, each {} or None when not known.
    Empty when the goal can't be named."""
    before = before or {}
    given = {key: value for key, value in inputs.items() if value not in (None, "")}
    now = {**before, **row}
    for name, keys in ROW_FIELDS.items():
        if name in given:
            now = {**now, keys[0]: given[name]}
    title = value_in(now, "title")
    if not title:
        return ""
    goal = f"The goal \u201c{shown(title)}\u201d"
    when = when_words(now)
    if operation in ("create_quest_goal", "create_goal"):
        check = value_in(now, "criteria")
        return f"{goal} is on {quest}" + (f", {when}." if when else ".") + (f" It is done when this holds: {said_value('criteria', check)}." if check else "")
    if operation == "delete_quest_goal":
        return f"{goal} is removed from {quest}" + (f" (it was {when_words(before)})." if when_words(before) else ".")
    if operation == "complete_goal":
        done = "done" if str(given.get("completed", True)).lower() not in ("false", "0", "no") else "not done"
        return f"{goal} on {quest} is marked {done}" + (f" ({when})." if when else ".")
    changes: List[str] = []
    for name, value in given.items():
        if name not in LABELS:
            continue
        was = value_in(before, name)
        if was is not None and said_value(name, was) == said_value(name, value):
            continue
        if name in UNQUOTED:
            changes.append(f"its {LABELS[name]} is updated")
        else:
            changes.append(f"its {LABELS[name]} is now {said_value(name, value)}" + (f" (was {said_value(name, was)})" if was is not None else ""))
    if not changes:
        return f"{goal} on {quest} was already so" + (f": {when}." if when else ".")
    return f"{goal} on {quest} is changed: {', '.join(changes)}." + (f" It is set {'' if when.startswith('at ') else 'for '}{when}." if when else "")

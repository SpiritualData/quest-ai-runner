"""Muscle Memory, how a direct reply reads to a person: names instead of ids, dates and times as people say them, and a guard for identifiers.

Role: the consumer's side of the hub's ``carry_out`` reply (its ``show``, ``plain`` and ``unfit`` hooks). A quest id becomes the quest's name and a goal id the goal's
title (from what the turn already read: ``find_quest`` and ``list_quest_goals`` results), a date reads "today, Monday, December 14", a time reads on a 12-hour clock,
and no reply a person sees may carry an internal id (a quest, task or goal id, a UUID or a database id): ``unfit`` says one does, and ``plain`` takes ids out of a text a
model words a reply from. No model call here.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Any, Dict, Iterable, Mapping, Optional

from quest_ai_runner.consciousness.request_intake.local_time import PERSON_ZONE, person_today

#: An internal identifier: a prefixed id (quest_..., task_..., goal_..., atask_...), a UUID, or a 24-character database id.
INTERNAL_ID = re.compile(r"\b(?:[a-z]*(?:quest|task|goal|dec|col|note|user)_[0-9a-zA-Z]{6,}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{24})\b")
#: A line of a goal list as the read tool prints it for a machine (``- <id> [<state>] due <day> for <who>: <title>``): a person is never shown it as the reply.
RAW_LIST_LINE = re.compile(r"^\s*- \S+ \[[^\]\n]{2,20}\] due \S+", re.MULTILINE)
LONG_DATE = re.compile(r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),? (January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}),? (\d{4})")
ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
WEEK_PERIOD = re.compile(r"^(\d{4})_W(\d{2})$")
DATE_KEYS = frozenset({"period", "due_date", "day", "date", "scheduled_date", "new_day"})
TIME_KEYS = frozenset({"start_time", "time", "start"})
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def has_internal_id(text: str) -> bool:
    """Whether ``text`` carries an internal identifier, which no reply a person reads may."""
    return INTERNAL_ID.search(str(text or "")) is not None


#: A tool's own status line as a machine prints it: a tool name (two or more snake_case parts) opening the text, alone or after ``ok:`` ("ok: update_goal", "get_schedule: nothing to show").
RAW_TOOL_LINE = re.compile(r"^\s*(?:ok:\s*)?[a-z]+(?:_[a-z0-9]+)+\b\s*(?::|$)", re.IGNORECASE)


#: The line a read tool opens its list of quests with, addressed to the model that calls it ("Quests you can reach (pass the id as quest_id): ..."): never a reply, whatever the ids look like.
RAW_QUEST_LIST_HEADER = re.compile(r"\(pass the id as quest_id\)", re.IGNORECASE)


def not_for_a_person(text: str) -> bool:
    """Whether ``text`` must not be shown as a reply: it carries an internal identifier or is a tool's own lines, not words said to a person."""
    return (has_internal_id(text) or RAW_LIST_LINE.search(str(text or "")) is not None or RAW_TOOL_LINE.match(str(text or "").strip()) is not None
            or RAW_QUEST_LIST_HEADER.search(str(text or "")) is not None)


def plain_text(text: str) -> str:
    """``text`` with internal identifiers taken out (a list line's leading id included), for a model to word a reply from."""
    cleaned = re.sub(r"^(\s*- )" + INTERNAL_ID.pattern + r" ", r"\1", str(text or ""), flags=re.MULTILINE)
    return re.sub(r"[ \t]{2,}", " ", INTERNAL_ID.sub("", cleaned))


def today_from(context: str) -> date:
    """The day a turn's own context names (its ``Month D, YYYY`` or ISO date), else the day it is where the person is."""
    found = LONG_DATE.search(context or "")
    if found:
        return date(int(found.group(3)), MONTHS.index(found.group(1)) + 1, int(found.group(2)))
    found = ISO_DATE.search(context or "")
    if found:
        try:
            return date(int(found.group(1)), int(found.group(2)), int(found.group(3)))
        except ValueError:
            pass
    return person_today()


def periods_now(today: date) -> str:
    """The goal periods around ``today`` as Quest writes them, worked out here: a model counting weeks took the week after the 52nd for the first of next year in a year of 53."""
    def week(ahead: int) -> str:
        monday = today + timedelta(days=7 * ahead - today.weekday())
        year, number, _ = monday.isocalendar()
        return f"{year}_W{number:02d} ({monday.isoformat()} to {(monday + timedelta(days=6)).isoformat()})"

    after = date(today.year + today.month // 12, today.month % 12 + 1, 1)
    return f"Periods: this week {week(0)}; next week {week(1)}; the week after {week(2)}; this month {today.year}_{today.month:02d}; next month {after.year}_{after.month:02d}."


def day_words(day: date, today: date, near: bool = True) -> str:
    """A day as a person says it: ``today, Monday, December 14`` (or ``tomorrow``, ``yesterday``), the weekday and date alone for any other and where it is not known which day it is
    for them (``near`` false)."""
    stem = f"{day.strftime('%A')}, {MONTHS[day.month - 1]} {day.day}" + ("" if day.year == today.year else f", {day.year}")
    relative = {0: "today", 1: "tomorrow", -1: "yesterday"}.get((day - today).days)
    return f"{relative}, {stem}" if near and relative else stem


def clock_words(value: str) -> str:
    """``14:30`` as ``2:30 PM``; a value that is not a time is returned as it is."""
    try:
        moment = datetime.strptime(str(value).strip()[-5:], "%H:%M")
    except ValueError:
        return str(value)
    return f"{moment.hour % 12 or 12}:{moment.minute:02d} {'AM' if moment.hour < 12 else 'PM'}"


def named_kind(key: str) -> str:
    """``quest`` or ``goal`` when argument ``key`` holds the id of one (``goal_id``, ``parent_goal_id``, ``related_goal_id``), else ""."""
    return "quest" if key == "quest_id" else "goal" if key.endswith("goal_id") else ""


class Names:
    """What a turn has already read, kept to name things in its reply: the quests (``find_quest`` rows) and the goals (``list_quest_goals`` rows)."""

    def __init__(self, context: str = ""):
        self.quests: Dict[str, str] = {}
        self.goals: Dict[str, str] = {}
        self.today = today_from(context)
        self.knows_the_day = PERSON_ZONE.get() is not None or bool(LONG_DATE.search(context or "") or ISO_DATE.search(context or ""))

    def note(self, call: str, data: Any, text: str = "") -> None:
        """Keep the names in a step's result: its structured rows, else the lines of its text (``- <quest id>: <name> (<outcome>)`` and
        ``- <goal id> [<state>] due ... for <who>: <title> | <text>``)."""
        rows = [row for row in (data if isinstance(data, list) else []) if isinstance(row, Mapping)]
        for row in rows:
            if call == "find_quest" and (row.get("quest_id") or row.get("id")):
                name = str(row.get("name") or row.get("title") or row.get("outcome") or "").strip()    # the quest's name, else its title, only then its outcome
                if name:
                    self.quests[str(row.get("quest_id") or row.get("id"))] = name
            elif call == "list_quest_goals" and row.get("id") and row.get("title"):
                self.goals[str(row["id"])] = str(row["title"]).strip()
        if rows:
            return
        for line in str(text or "").splitlines():
            if call == "find_quest":
                found = re.match(r"^- (\S+?)(?: \(completed\))?: (.+)$", line)
                if found:
                    self.quests[found.group(1)] = found.group(2).split(" (")[0].strip()
            elif call == "list_quest_goals":
                found = re.match(r"^- (\S+) \[[^\]]*\] .*? for [^:]*: (.+?)(?: \| .*)?$", line)
                if found:
                    self.goals[found.group(1)] = found.group(2).strip()

    def show(self, key: str, value: Any) -> Optional[str]:
        """What a person reads for argument ``key`` with ``value``, or None to show the value as it is."""
        text = str(value)
        if isinstance(value, (list, tuple)):
            return ", ".join(self.show(key, one) or str(one) for one in value) or None
        if isinstance(value, Mapping):
            return "; ".join(f"{name}: {held}" for name, held in value.items()) or None
        if named_kind(key):
            return (self.quests if named_kind(key) == "quest" else self.goals).get(text)
        if key in DATE_KEYS:
            found = ISO_DATE.search(text)
            if found:
                try:
                    return day_words(date(int(found.group(1)), int(found.group(2)), int(found.group(3))), self.today, self.knows_the_day)
                except ValueError:
                    return None
            month = re.match(r"^(\d{4})_(\d{2})$", text)
            if month and 1 <= int(month.group(2)) <= 12:
                return f"{MONTHS[int(month.group(2)) - 1]} {month.group(1)}"
            week = WEEK_PERIOD.match(text)
            if week:
                this = self.today.isocalendar()
                return "this week" if (int(week.group(1)), int(week.group(2))) == (this[0], this[1]) else f"week {int(week.group(2))} of {week.group(1)}"
            return None
        if key in TIME_KEYS:
            return clock_words(text)
        return None

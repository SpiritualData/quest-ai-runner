"""Muscle Memory, where each argument of a direct operation came from, decided in code.

Role: the hub's ``carry_out`` labels an argument ``stated`` or ``inferred`` from the confirming model's own list of what it chose, which is not stable (the same start
time came back once stated and once inferred, and "tomorrow" or a pinned quest came back inferred). This module settles it after the call, by comparing each argument's
value with what the turn holds. No model call, and no word list applied to a model's output: only the request's own text is read, for the value or the phrase the value
was resolved from.

The rule, for an argument that has a value and was not defaulted by the hub:
- ``stated``: the request says it in any wording (the value itself, a relative day such as "tomorrow" or a weekday that resolves to the value's day, a time of day that
  resolves to the value, a quoted or plain title, the words of a quest or goal's name);
- ``known``: it is the quest this chat is pinned to (the turn's context), and the request does not name another;
- ``inferred``: the model chose it with nothing in the request or the context to fix it (a free slot picked from the schedule, a default length).
A value kept unchanged from an earlier record keeps the source it had.
"""
from __future__ import annotations

import copy
import re
from datetime import date, datetime, timedelta
from typing import Any, Dict, Mapping, Optional, Set

from quest_ai_runner.body.muscle_memory.reply_presentation import MONTHS, Names

STATED, KNOWN, INFERRED = "stated", "known", "inferred"
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
SHORT_MONTHS = {name[:3].lower(): index + 1 for index, name in enumerate(MONTHS)}
TIME_AMPM = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\b\.?", re.IGNORECASE)
TIME_CLOCK = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
TIME_AT = re.compile(r"\bat (\d{1,2})\b(?!\s*(?:min|minute|hour|hr))", re.IGNORECASE)
MINUTES = re.compile(r"\b(\d{1,3})\s*(?:-|\s)?(minutes?|mins?|hours?|hrs?|h)\b", re.IGNORECASE)
MONTH_DAY = re.compile(r"\b(?:(" + "|".join(m[:3] for m in MONTHS) + r")[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?|(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(" + "|".join(m[:3] for m in MONTHS) + r")[a-z]*)\b", re.IGNORECASE)
ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
STOP = frozenset("the and for with that this from into onto your mine goal task quest mark done move make put set add reach my".split())


def words_of(text: str) -> Set[str]:
    return {word for word in re.findall(r"[a-z0-9']+", str(text).lower()) if len(word) > 2 and word not in STOP}


def plain(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9']+", str(text).lower()))


def days_in(request: str, today: date) -> Set[str]:
    """The days (ISO) and weeks (``YYYY_W##``) the request's own words name, resolved against ``today``."""
    text = str(request).lower()
    found: Set[str] = set(ISO.findall(text))
    offsets = [(r"\b(?:today|tonight|this morning|this afternoon|this evening)\b", 0), (r"\btomorrow\b", 1), (r"\byesterday\b", -1), (r"\bday after tomorrow\b", 2)]
    for pattern, offset in offsets:
        if re.search(pattern, text):
            found.add((today + timedelta(days=offset)).isoformat())
    for index, name in enumerate(WEEKDAYS):
        if re.search(r"\b" + name + r"\b", text):
            ahead = (index - today.weekday()) % 7
            found |= {(today + timedelta(days=ahead)).isoformat(), (today + timedelta(days=ahead + 7)).isoformat()}
    for found_date in MONTH_DAY.finditer(text):
        month_key = (found_date.group(1) or found_date.group(4) or "")[:3].lower()
        day = int(found_date.group(2) or found_date.group(3))
        for year in (today.year, today.year + 1):
            try:
                found.add(date(year, SHORT_MONTHS[month_key], day).isoformat())
            except (KeyError, ValueError):
                continue
    for label, weeks in (("this week", 0), ("next week", 1), ("last week", -1)):
        if label in text:
            iso = (today + timedelta(weeks=weeks)).isocalendar()
            found.add(f"{iso[0]}_W{iso[1]:02d}")
    return found


def times_in(request: str) -> Set[str]:
    """The times of day (``HH:MM``, 24-hour) the request's own words name."""
    text = str(request).lower()
    found: Set[str] = set()
    for hour, minute, half in TIME_AMPM.findall(text):
        value = int(hour) % 12 + (12 if half.lower() == "p" else 0)
        found.add(f"{value:02d}:{minute or '00'}")
    for hour, minute in TIME_CLOCK.findall(text):
        found.add(f"{int(hour):02d}:{minute}")
    for hour in TIME_AT.findall(text):
        for value in {int(hour) % 24, (int(hour) % 12) + 12}:
            found.add(f"{value:02d}:00")
    if re.search(r"\bnoon\b", text):
        found.add("12:00")
    if re.search(r"\bmidnight\b", text):
        found.add("00:00")
    return found


def minutes_in(request: str) -> Set[int]:
    """The lengths in minutes the request's own words name."""
    text = str(request).lower()
    found = {int(n) * (60 if unit.startswith(("h")) else 1) for n, unit in MINUTES.findall(text)}
    if re.search(r"\bhalf an hour\b|\bhalf hour\b", text):
        found.add(30)
    if re.search(r"\ban hour\b|\bone hour\b", text):
        found.add(60)
    return found


def day_of(value: Any) -> str:
    text = str(value).strip()
    found = ISO.search(text)
    return found.group(0) if found else text


def time_of(value: Any) -> str:
    text = str(value).strip()
    found = re.search(r"(\d{1,2}):(\d{2})", text)
    return f"{int(found.group(1)):02d}:{found.group(2)}" if found else text


def stated_in(kind: str, name: str, value: Any, request: str, names: Names) -> bool:
    """Whether the request says ``value`` (of a field of type ``kind``) in any wording."""
    if kind == "date":
        return day_of(value) in days_in(request, names.today)
    if kind == "time":
        return time_of(value) in times_in(request)
    if kind == "number":
        try:
            return int(float(value)) in minutes_in(request) or str(int(float(value))) in re.findall(r"\d+", str(request))
        except (TypeError, ValueError):
            return False
    if kind == "quest" or kind == "goal":
        label = (names.quests if kind == "quest" else names.goals).get(str(value), "")
        mine = words_of(label)
        return bool(mine) and bool(mine & words_of(request)) or bool(label) and plain(label) in plain(request)
    if name == "period" or kind == "text" and re.fullmatch(r"\d{4}(?:-\d{2}-\d{2}|_W\d{2})", str(value)):
        return day_of(value) in days_in(request, names.today)
    text = plain(value)
    if not text:
        return False
    return text in plain(request) or words_of(value) <= words_of(request) and bool(words_of(value))


def source_of(field: Mapping[str, Any], value: Any, request: str, names: Names, quest_id: Optional[str]) -> str:
    """``stated``, ``known`` or ``inferred`` for one argument value (see the module's rule)."""
    kind, name = str(field.get("type") or "text"), str(field.get("name") or "")
    if stated_in(kind, name, value, request, names):
        return STATED
    if kind == "quest" and quest_id and str(value) == str(quest_id):
        return KNOWN
    return INFERRED


def classified(record: Mapping[str, Any], request: str, names: Names, quest_id: Optional[str] = None, previous: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """A copy of ``record`` whose argument sources are decided by ``source_of``. An argument the hub defaulted keeps ``default``; one whose value equals the
    ``previous`` record's keeps the source it had there (a follow-up's short words say nothing about what an earlier request stated)."""
    out = copy.deepcopy(dict(record))
    fields = {str(f.get("name")): f for f in (out.get("declared") or {}).get("fields") or () if isinstance(f, Mapping)}
    for name, entry in (out.get("arguments") or {}).items():
        if not isinstance(entry, dict) or entry.get("value") in (None, "") or entry.get("source") == "default":
            continue
        before = (previous or {}).get(name) or {}
        if before and before.get("value") == entry.get("value") and before.get("source"):
            entry["source"] = before["source"]
        else:
            entry["source"] = source_of(fields.get(name) or {"name": name}, entry["value"], request, names, quest_id)
    return out


def apply_to_outcome(outcome: Dict[str, Any], request: str, names: Names, quest_id: Optional[str], last_operation: Optional[Mapping[str, Any]], pending: Optional[Mapping[str, Any]]) -> None:
    """Re-label the arguments of the record a ``carry_out`` result carries (and its follow-up target) in place."""
    text = f"{request} {pending.get('request', '')}" if pending else request
    if isinstance(outcome.get("record"), Mapping):
        before = (pending or {}).get("arguments") if pending else None
        outcome["record"] = classified(outcome["record"], text, names, quest_id, before)
        outcome["arguments"] = outcome["record"].get("arguments", outcome.get("arguments"))
    if isinstance(outcome.get("target"), Mapping) and last_operation:
        outcome["target"] = classified(outcome["target"], request, names, quest_id, last_operation.get("arguments"))

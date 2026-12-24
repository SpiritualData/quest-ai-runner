"""The ``get_schedule`` tool: what is on a person's schedule for one day, across every quest.

Role: one read-only registry tool over the Quest client's ``get_schedule(day)``. It answers "what is on my schedule tomorrow", "when am I free this
afternoon" and "what did I have yesterday", and it is read before a goal is placed at a time (``create_quest_goal`` and ``create_or_update_quest_goal``
take ``start_time``). The server writes the text for a model (timed items in order, the day's unscheduled goals and habits, external calendar events and
the free gaps), so the tool passes it through and adds one line of its own: the overlaps between timed items, found here by comparing their start and end, so the
model that answers "do any of these conflict" reads the answer and never has to judge it. It is registered into the standard catalog when this module loads.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Tuple

from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env, quest_credentials_present
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_OPERATION_BUILDERS, read_failure_reason


MAX_OVERLAPS_LISTED = 20
DEFAULT_MINUTES = 30        # the length of a goal placed without one


def minute_of(clock: Any) -> Optional[int]:
    """Minutes after midnight of an ``HH:MM`` text, or None."""
    match = re.fullmatch(r"\s*(\d{1,2}):([0-5]\d)\s*", str(clock or ""))
    return int(match.group(1)) * 60 + int(match.group(2)) if match and int(match.group(1)) <= 24 else None


def spans_of(scheduled: Any) -> List[Tuple[int, int, str]]:
    """``(start, end, name)`` in minutes of every timed item that takes the person's time (one the calendar marks free does not), in start order."""
    spans = []
    for item in scheduled if isinstance(scheduled, list) else []:
        if not isinstance(item, dict) or item.get("transparent"):
            continue
        start, end = minute_of(item.get("start")), minute_of(item.get("end"))
        if start is not None and end is not None and end > start:
            spans.append((start, end, str(item.get("name") or "Untitled").strip()))
    return sorted(spans)


def clash_at(scheduled: Any, start_time: Any, minutes: Any) -> Optional[Dict[str, Any]]:
    """What a new item at ``start_time`` for ``minutes`` would overlap: ``{"items": [(name, start, end)], "free": the first start after them that overlaps nothing}``
    (``free`` None when none is left before midnight), or None when it overlaps nothing."""
    start = minute_of(start_time)
    if start is None:
        return None
    try:
        length = max(1, int(float(minutes or DEFAULT_MINUTES)))
    except (TypeError, ValueError):
        length = DEFAULT_MINUTES
    spans = spans_of(scheduled)
    hit = [span for span in spans if span[0] < start + length and start < span[1]]
    if not hit:
        return None
    free = max(end for _start, end, _name in hit)
    for begins, ends, _name in spans:
        if begins < free + length and free < ends:
            free = ends
    return {"items": [(name, clock_of(begins), clock_of(ends)) for begins, ends, name in hit], "free": clock_of(free) if free + length <= 24 * 60 else None}


def clock_of(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def overlaps_of(scheduled: Any) -> List[str]:
    """One text per pair of timed items whose spans share time, in start order: ``Long run 07:00-08:30 with Team call 08:00-08:30``. Items that only touch (one ends as the
    next starts) do not overlap; an item the calendar marks free (``transparent``) or one with no readable start and end is left out."""
    spans = [(start, end, f"{name} {clock_of(start)}-{clock_of(end)}") for start, end, name in spans_of(scheduled)]
    found = [f"{a[2]} with {b[2]}" for i, a in enumerate(spans) for b in spans[i + 1:] if b[0] < a[1]]
    return found


def schedule_text(payload: Dict[str, Any], day: str) -> str:
    """The server's text for the day, then one ``Overlaps:`` line (``Overlaps: none`` when no two timed items share time). A text that already states its own is left as it is."""
    text = str(payload.get("text") or f"The schedule for {day} was read but has no text.")
    if payload.get("success") is True and isinstance(payload.get("scheduled"), list) and isinstance(payload.get("unscheduled"), list) and not any(payload.get(key) for key in ("scheduled", "unscheduled", "all_day_events")):
        # A read that found nothing says so plainly (an empty day is a fact, not a failed read), with the free time when the server gave it.
        free = next((line for line in text.splitlines() if line.startswith("Free between items")), "")
        label = str(payload.get("label") or day).strip()
        return f"Nothing is scheduled for {label}" + (f" ({payload['relative']})" if payload.get("relative") else "") + "." + (f"\n{free}" if free else "")
    if not isinstance(payload.get("scheduled"), list) or re.search(r"(?m)^Overlaps:", text):
        return text
    found = overlaps_of(payload["scheduled"])
    shown = "; ".join(found[:MAX_OVERLAPS_LISTED]) + (f"; and {len(found) - MAX_OVERLAPS_LISTED} more" if len(found) > MAX_OVERLAPS_LISTED else "")
    return text + "\nOverlaps: " + (shown if found else "none")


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
        return ToolResult(ok=True, data=payload, text=schedule_text(payload, day))

    return ToolSpec(
        name="get_schedule",
        handler=handler,
        description=("Read one day of the person's schedule across all their quests: the timed items in order with start and end, the day's goals and habits "
                     "that have no time, external calendar events, the free gaps between timed items and an Overlaps line naming every pair of timed items that share time "
                     "(or saying none do). The day is read in the person's own time zone."),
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

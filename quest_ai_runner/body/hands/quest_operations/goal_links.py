"""What a goal write needs beyond a title and a period: an owner, and the links to the quest's specification.

Role: shared by the ``create_quest_goal`` tool (plain creation) and the ``create_or_update_quest_goal`` tool (ensure one goal by exact title).
It turns a person's name into a member of the quest, builds the optional link arguments the Quest client sends, and carries out the
ensure-one rule: look for a goal with exactly that title on the quest, create it when absent, change only what differs when present, and say which
of created, updated or unchanged happened. It imports no tool registry, so both tool modules can use it.
"""
from __future__ import annotations

import datetime
import re
from typing import Any, Dict, List, Mapping, Optional, Tuple

from quest_ai_runner.consciousness.request_intake.local_time import person_today

#: The optional arguments that link a goal to the quest's specification, and the schema the planner sees for them.
LINK_KEYS = ("spec_solution_id", "spec_metric_id", "metric_target_value")
LINK_PARAMS: Dict[str, Any] = {
    "assignee": {"type": "string",
                 "description": ("Who owns the goal: a member of this quest by name (or part of it), email or user id. "
                                 "A name that matches nobody, or more than one person, creates nothing and lists the members.")},
    "due_date": {"type": "string", "description": "The day it is due, YYYY-MM-DD (inside the period); optional."},
    "start_time": {"type": "string",
                   "description": ("Place the goal at a time: HH:MM, 24-hour, the person's own local time. The goal becomes a DAY goal on due_date (or on the period when that is a day); "
                                   "a day is needed. Read the day with get_schedule first so it starts after the item it follows or in a free gap.")},
    "duration_minutes": {"type": "integer", "description": "How long a goal placed at start_time lasts, 5 to 1440 minutes (default 30). Needs start_time."},
    "spec_solution_id": {"type": "string",
                         "description": ("The quest strategy (specification solution record id, esr_...) this goal serves, "
                                         "from get_spec or read_spec_records. Quest refuses an id that is not on the quest.")},
    "spec_metric_id": {"type": "string",
                       "description": "The metric record id (esr_...) of that strategy which this goal moves; a milestone only."},
    "metric_target_value": {"type": "number",
                            "description": "The metric's target value by this goal's date; needs spec_metric_id."},
}
#: Fields the ensure form may change on a goal that already exists (each is sent to ``PUT /api/planning/goals/{id}``).
UPDATABLE = ("description", "criteria", "period", "target_value", "target_unit", "scheduled_date", "scheduled_start", "scheduled_duration", *LINK_KEYS)


SCOPES = ("day", "week", "month", "quarter", "year")
WEEK_OF = re.compile(r"(?:the )?week of (\d{4}-\d{2}-\d{2})")
PERIOD = re.compile(r"(\d{4})(?:_(?:W(\d{2})|(\d{2})|Q([1-4])))?")


def period_of(scope: str, day: datetime.date) -> str:
    """The period of ``scope`` that holds ``day``, as Quest writes it."""
    year, week, _ = day.isocalendar()
    return {"day": day.isoformat(), "week": f"{year}_W{week:02d}", "month": f"{day.year}_{day.month:02d}", "quarter": f"{day.year}_Q{(day.month - 1) // 3 + 1}", "year": str(day.year)}[scope]


def period_days(period: Any) -> Optional[Tuple[datetime.date, datetime.date]]:
    """The first and last day of a period as Quest writes it (a week starts on Monday), or None for what is none."""
    text = str(period or "").strip()
    try:
        if len(text) == 10:
            return (datetime.date.fromisoformat(text),) * 2
        found = PERIOD.fullmatch(text)
        if not found:
            return None
        year, week, month, quarter = (int(part) if part else None for part in found.groups())
        if week:
            first = datetime.date.fromisocalendar(year, week, 1)
            return first, first + datetime.timedelta(days=6)
        start, length = (month, 1) if month else ((quarter - 1) * 3 + 1, 3) if quarter else (1, 12)
        after = start + length
        return datetime.date(year, start, 1), datetime.date(year + after // 13, (after - 1) % 12 + 1, 1) - datetime.timedelta(days=1)
    except ValueError:
        return None


def normalize_period(value: Any, today: Optional[datetime.date] = None) -> str:
    """A period in Quest's formats, worked out here so that nobody has to number a week. A scope word alone or with "this" is the current one, with "next" the one after, "week of" a
    day the week that holds it, and nothing this week: a next step is a week's goal. A day or any valid period passes through unchanged."""
    day = today or person_today()
    text = " ".join(str(value or "week").strip().lower().replace("_", " ").split())
    week_of = WEEK_OF.fullmatch(text)
    if week_of:
        return period_of("week", datetime.date.fromisoformat(week_of.group(1)))
    if text in ("today", "tomorrow"):
        return (day + datetime.timedelta(days=text == "tomorrow")).isoformat()
    which, _, scope = text.rpartition(" ")
    if scope in SCOPES and which in ("", "this", "next"):
        current = period_of(scope, day)
        return current if which != "next" else period_of(scope, period_days(current)[1] + datetime.timedelta(days=1))
    return str(value).strip()


def over(period: str, today: Optional[datetime.date] = None) -> str:
    """Why nothing is planned for ``period``: it is over. Empty for one that is not, and for a single day, which may hold what was done on it."""
    days, day = period_days(period), today or person_today()
    if not days or days[0] == days[1] or days[1] >= day:
        return ""
    scope = "week" if "W" in period else "quarter" if "Q" in period else "month" if "_" in period else "year"
    now = period_of(scope, day)
    first, last = period_days(now)
    return f"{period} ({days[0].isoformat()} to {days[1].isoformat()}) is over. This {scope} is {now} ({first.isoformat()} to {last.isoformat()})"


def planned_period(value: Any, today: Optional[datetime.date] = None) -> Tuple[str, str]:
    """``(period, "")`` for a new goal's period as Quest writes it, or ``(period, why)`` when nothing can be planned in it: it is over, or it names no period. Every tool that makes a
    goal reads its period here, so words that work in one work in all."""
    period = normalize_period(value, today)
    if not period_days(period):
        return period, (f"{period!r} names no period: write this week, next month, week of YYYY-MM-DD, a day as YYYY-MM-DD, or YYYY_W##, YYYY_MM, YYYY_Q# or YYYY")
    return period, over(period, today)


def link_fields(args: Mapping[str, Any]) -> Dict[str, Any]:
    """The optional goal fields the person-facing arguments name, with empty ones dropped. A ``start_time`` that ``placement`` accepts adds the goal's scheduled start, length and day."""
    names = ("description", "criteria", "target_value", "target_unit", *LINK_KEYS)
    out = {k: args[k] for k in names if args.get(k) not in (None, "")}
    if args.get("due_date"):
        out["scheduled_date"] = str(args["due_date"]).strip()
    placed, _ = placement(args, args.get("period"))
    if placed:
        out.update({k: v for k, v in placed.items() if k != "period"})
    return out


CLOCK_TIME = re.compile(r"^(\d{1,2}):(\d{2})$")
MIN_MINUTES, MAX_MINUTES, DEFAULT_MINUTES = 5, 1440, 30


def placement(args: Mapping[str, Any], period: Any = None) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Where a goal placed at a time goes: ``({period, scheduled_date, scheduled_start, scheduled_duration}, None)``, ``(None, None)`` when no time is asked for, or ``(None, why)``
    when it cannot be written (the caller refuses with ``why`` and writes nothing). The day is ``due_date``, else ``period`` when that is a YYYY-MM-DD day; the start is written as
    ``YYYY-MM-DDTHH:MM:00`` in the person's local time with no zone, as the app stores it."""
    start, minutes = args.get("start_time"), args.get("duration_minutes")
    if start in (None, ""):
        if minutes not in (None, ""):
            return None, "duration_minutes needs start_time (HH:MM, 24-hour); nothing was written"
        return None, None
    clock = CLOCK_TIME.match(str(start).strip())
    if not clock or int(clock.group(1)) > 23 or int(clock.group(2)) > 59:
        return None, f"start_time {str(start)!r} is not a time: write it as HH:MM on the 24-hour clock, for example 07:30; nothing was written"
    length = DEFAULT_MINUTES if minutes in (None, "") else minutes
    if isinstance(length, bool) or not isinstance(length, (int, float, str)):
        return None, "duration_minutes must be a whole number of minutes from 5 to 1440; nothing was written"
    try:
        length = int(str(length).strip()) if isinstance(length, str) else (int(length) if float(length).is_integer() else None)
    except ValueError:
        length = None
    if length is None or not MIN_MINUTES <= length <= MAX_MINUTES:
        return None, f"duration_minutes {minutes!r} is not allowed: use a whole number of minutes from {MIN_MINUTES} to {MAX_MINUTES}; nothing was written"
    for candidate in (args.get("due_date"), period):
        day = str(candidate or "").strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            try:
                datetime.date.fromisoformat(day)
            except ValueError:
                return None, f"{day!r} is not a real day; nothing was written"
            return {"period": day, "scheduled_date": day, "scheduled_duration": length,
                    "scheduled_start": f"{day}T{int(clock.group(1)):02d}:{clock.group(2)}:00"}, None
    return None, "a goal at a time needs a day: give due_date (YYYY-MM-DD) or a day period; nothing was written"


def resolve_assignee(client: Any, quest_id: str, who: Any) -> Tuple[Optional[str], Optional[str]]:
    """``(user_id, None)`` for a member of the quest named by id, email or name, else ``(None, why)`` listing who is on it."""
    from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import resolve_member
    members = client.list_assignable_members(quest_id) or []
    if not members:
        return None, f"the members of quest {quest_id} could not be read, so {who!r} could not be matched to a person"
    user_id, why = resolve_member(who, members)
    return user_id, ("assignee: " + why) if why else None


def all_goals(client: Any, quest_id: str) -> Optional[List[Dict[str, Any]]]:
    """Every goal on the quest as the listing carries it (with its ``spec_solution_id``, ``spec_metric_id`` and assignee); ``None`` when the goals could not be read."""
    listing = client.list_quest_goals(quest_id)
    groups = listing.get("period_groups") if isinstance(listing, dict) else None
    if groups is None:
        return None
    return [g for group in groups for g in group.get("goals") or []]


def existing_goals(client: Any, quest_id: str, title: str) -> Optional[List[Dict[str, Any]]]:
    """The goals on the quest titled exactly ``title`` and not abandoned; ``None`` when the quest's goals could not be read (so nothing may be assumed)."""
    goals = all_goals(client, quest_id)
    if goals is None:
        return None
    return [g for g in goals if str(g.get("name") or "").strip() == title and not g.get("abandoned")]


KEYED_NEXT_STEP = re.compile(r"\bnext step: week of \d{4}-\d{2}-\d{2}\s*$")


def is_keyed_next_step(title: Any) -> bool:
    """True for a title this tool's own flow writes: "<milestone title> next step: week of YYYY-MM-DD" (the legacy "P<n> next step: week of ..." has the same ending). Only such a
    goal may ever be taken over, renamed, re-described or re-dated by an adoption; a goal with any other title belongs to a person and is never touched."""
    return bool(KEYED_NEXT_STEP.search(str(title or "")))


MARKER = "Kept by Quest AI:"


def with_marker(description: Any) -> str:
    """The description this tool writes, beginning with the marker that says the goal is one Quest AI keeps. Without the marker (or a keyed next-step title) a goal is a person's."""
    text = str(description or "").strip()
    return text if text.startswith(MARKER) else (f"{MARKER} {text}" if text else MARKER)


def is_owned(goal: Mapping[str, Any]) -> bool:
    """True when this tool earlier wrote the goal: its title ends in the keyed "next step: week of YYYY-MM-DD" pattern, or its description begins with the marker. Only such a goal may ever be
    updated, renamed, re-described, re-dated or reassigned by this tool; a goal that merely shares words with a request, or is a person's, is never touched."""
    title = goal.get("name") if goal.get("name") is not None else goal.get("title")
    text = goal.get("description") if goal.get("description") is not None else goal.get("text")
    return is_keyed_next_step(title) or str(text or "").strip().startswith(MARKER)


def is_link_refusal(error: Any) -> bool:
    """True when Quest refused a write because of the strategy or metric link on it (its 400 says the id is not a strategy of the quest, or not the strategy's metric)."""
    text = str(error).lower()
    return "refused" in text and ("not a strategy" in text or "not the metric" in text or "metric target" in text)


def refusal_reason(text: str) -> str:
    """Quest's own words for a refusal, without the wrapper and without record ids."""
    import re as regex
    detail = str(text).split("):", 1)[-1] if "):" in str(text) else str(text)
    return " ".join(regex.sub(r"\b[a-z]+_[0-9a-f]{6,}\b", "it", detail).split()).strip(" .")


def linked_open_goal(goals: List[Dict[str, Any]], solution_id: str, title: str) -> Optional[str]:
    """The id of the open goal already linked to ``solution_id``, the one whose name shares the longest start with ``title`` when several are: code decides this, no model."""
    import os.path
    linked = [g for g in goals if str(g.get("spec_solution_id") or "") == solution_id and not g.get("completed") and not g.get("abandoned")
              and is_owned(g)]
    if not linked:
        return None
    best = max(linked, key=lambda g: len(os.path.commonprefix([str(g.get("name") or ""), title])))
    return str(best.get("id"))


SEEN_FIELDS = ("name", "assigned_to_user_id", "spec_solution_id", "spec_metric_id", "period", "description")


def fetch_goal(client: Any, quest_id: str, goal_id: Optional[str], title: str) -> Optional[Dict[str, Any]]:
    """The goal as the quest lists it now, found by id and else by exact title; ``None`` only when the goals could not be read or the goal is not there."""
    goals = all_goals(client, quest_id)
    if goals is None:
        return None
    return next((g for g in goals if goal_id and str(g.get("id")) == str(goal_id)), None) or next((g for g in goals if str(g.get("name") or "").strip() == title), None)


def differs(before: Optional[Mapping[str, Any]], after: Mapping[str, Any]) -> bool:
    """True when what the quest holds for the goal now is not what it listed before the write (a goal with no before is new)."""
    return before is None or any(before.get(f) != after.get(f) for f in SEEN_FIELDS)


def from_write(write: Any) -> Optional[Dict[str, Any]]:
    """The goal as the backend's own write response returns it (the saved goal, camelCase), in the listing's field names; ``None`` when the response carries no goal.
    This is the authoritative read-back: the backend keeps a per-process cache of a quest's goal list, so a listing read right after a write can still show the old goal."""
    data = getattr(write, "data", None)
    if not isinstance(data, Mapping) or not (data.get("id") or data.get("title")):
        return None
    pick = lambda *names: next((data.get(n) for n in names if data.get(n) not in (None, "")), None)
    return {"id": data.get("id"), "name": pick("title", "name"), "assigned_to_user_id": pick("assignedToUserId", "assigned_to_user_id"),
            "spec_solution_id": pick("specSolutionId", "spec_solution_id"), "spec_metric_id": pick("specMetricId", "spec_metric_id"),
            "period": pick("period"), "description": pick("description"), "scheduled_date": pick("scheduledDate", "scheduled_date")}


def verified(client: Any, quest_id: str, outcome: Mapping[str, Any], title: str, wanted: Mapping[str, Any], assignee_id: Optional[str]) -> Dict[str, Any]:
    """The write checked against what the backend returned and the quest lists. The goal as the last write returned it (else as listed) must show every link that was asked
    for; when it does not, the links are written alone, once, so a refusal comes back with its own words, and that response is read. Returns ``{state, goal, problems, read}``:
    ``state`` is created, updated (only when the goal now differs from before) or unchanged, ``goal`` what is shown, ``problems`` each asked-for thing not shown, and ``read`` False
    when nothing could be read at all."""
    if outcome["state"] == "left_alone":
        return {"state": "left_alone", "goal": outcome.get("before"), "problems": [], "read": True}
    listed = fetch_goal(client, quest_id, outcome.get("goal_id"), title)
    written = next((g for g in (from_write(w) for w in reversed(outcome.get("writes") or [])) if g), None)
    goal = written or listed
    if goal is None:
        return {"state": outcome["state"], "goal": None, "problems": [], "read": False}
    links = {k: wanted[k] for k in ("spec_solution_id", "spec_metric_id") if wanted.get(k)}
    problems: List[str] = []
    if any(goal.get(k) != v for k, v in links.items()) or (listed is not None and written is None and any(listed.get(k) != v for k, v in links.items())):
        try:
            again = from_write(client.update_goal(str(goal.get("id") or outcome.get("goal_id")), links))
            goal = again or goal
        except Exception as error:  # noqa: BLE001  the refusal's own words are the reason
            problems.append(f"the link was refused by Quest ({str(error)[:200]})")
    for k, label in (("spec_solution_id", "solution"), ("spec_metric_id", "metric")):
        if links.get(k) and goal.get(k) != links[k]:
            problems.append(f"the {label} link is not on the goal as read back")
    if assignee_id and goal.get("assigned_to_user_id") != assignee_id:
        problems.append("the owner is not on the goal as read back")
    state = "created" if outcome["state"] == "created" else ("updated" if differs(outcome.get("before"), goal) else "unchanged")
    return {"state": state, "goal": goal, "problems": problems, "read": True}


def read_back_text(client: Any, quest_id: str, check: Mapping[str, Any]) -> str:
    """The read-back in words, only what the quest shows: the owner by name, the solution and metric ids it holds, the period; and each thing asked for that it does not show."""
    goal = check.get("goal")
    if not check.get("read"):
        return "Read back: the goals could not be read again, so the owner and links are not confirmed."
    if goal is None:
        return "Read back: the goal was not found when read again."
    assignee = goal.get("assigned_to_user_id")
    names = {str(m.get("user_id")): str(m.get("name") or "") for m in (client.list_assignable_members(quest_id) or []) if m.get("user_id")}
    who = (names.get(str(assignee)) or f"user {assignee}") if assignee else "nobody (unassigned)"
    seen = [f"assigned to {who}"]
    seen.append(f"linked to solution {goal['spec_solution_id']}" if goal.get("spec_solution_id") else "not linked to a solution")
    seen.append(f"metric {goal['spec_metric_id']}" if goal.get("spec_metric_id") else "no metric link")
    seen.append(f"period {goal.get('period') or 'none'}")
    text = f"Read back from the quest: goal {goal.get('name')!r} is " + ", ".join(seen) + "."
    if check.get("problems"):
        text += " NOT confirmed: " + "; ".join(check["problems"]) + "."
    return text


def goal_changes(goal: Mapping[str, Any], wanted: Mapping[str, Any]) -> Dict[str, Any]:
    """The wanted fields that differ from the goal as the quest lists it. A field the listing does not carry counts as different (sending it is safe)."""
    return {k: v for k, v in wanted.items() if k in UPDATABLE and goal.get(k) != v}


def ensure_goal(client: Any, quest_id: str, title: str, period: str, fields: Mapping[str, Any],
                assignee_id: Optional[str], adopt_goal_id: Optional[str] = None, link_match: bool = False, clear_assignee: bool = False) -> Dict[str, Any]:
    """Make exactly one goal titled ``title`` exist on the quest with these fields. Returns ``{state, goal_id, changed, writes, copies}`` where ``state`` is
    ``created``, ``updated``, ``unchanged`` or ``unknown`` (the quest's goals could not be read, nothing was written). ``writes`` are the client results,
    for the caller to read a held or refused one from. A client that raises on a refused write propagates; the caller reports it."""
    goals = all_goals(client, quest_id)
    if goals is None:
        return {"state": "unknown", "goal_id": None, "changed": [], "writes": [], "copies": 0}
    found = [g for g in goals if str(g.get("name") or "").strip() == title and not g.get("abandoned")]
    if not found and link_match and fields.get("spec_solution_id"):
        # Idempotent in code: a goal already linked to this strategy is the goal, updated in place, before any create. The model's pick below is only for older goals with no link.
        adopt_goal_id = linked_open_goal(goals, str(fields["spec_solution_id"]), title) or adopt_goal_id
    # The marker rides on a description this call writes. A call that names no description leaves a kept goal's description alone (writing the bare marker over it would make a
    # repeat with nothing new an update); a goal created or adopted below always gets the marker, so it is recognised as one Quest AI keeps.
    wants_description = bool(str(fields.get("description") or "").strip())
    fields = dict(fields, description=with_marker(fields.get("description")))
    if adopt_goal_id and not is_owned(next((g for g in goals if str(g.get("id")) == str(adopt_goal_id)), {})):
        adopt_goal_id = None       # never take over a goal this tool did not write: it is a person's, and stays exactly as it is
    if not found and adopt_goal_id:
        # The same work already exists under an older title: it is updated in place (renamed to the key, linked, moved to the period), never duplicated.
        before = next((dict(g) for g in goals if str(g.get("id")) == str(adopt_goal_id)), None)
        write = client.update_goal(str(adopt_goal_id), {"title": title, "period": period, **{k: v for k, v in fields.items() if k in UPDATABLE}})
        writes = [write]
        changed = ["title", "period", *sorted(k for k in fields if k in UPDATABLE)]
        if assignee_id:
            writes.append(client.assign_goal(str(adopt_goal_id), assignee_id))
            changed.append("assignee")
        elif clear_assignee and (before or {}).get("assigned_to_user_id"):
            writes.append(client.assign_goal(str(adopt_goal_id), None))
            changed.append("assignee cleared")
        return {"state": "updated", "goal_id": str(adopt_goal_id), "changed": changed, "writes": writes, "copies": 0, "before": before}
    if not found:
        write = client.create_goal(title, period=period, quest_id=quest_id, assigned_to_user_id=assignee_id, **fields)
        goal_id = getattr(write, "id", "") or (getattr(write, "data", None) or {}).get("id")
        try:        # a dry run lets a goal this same run created be changed again; nothing else
            from quest_ai_runner.world.tools import dry_run_writes
            if dry_run_writes.active() and goal_id:
                dry_run_writes.RECORDER.created_goal(str(goal_id))
        except Exception:  # noqa: BLE001 -- bookkeeping of the test harness never breaks a write
            pass
        return {"state": "created", "goal_id": goal_id, "changed": [], "writes": [write], "copies": 0, "before": None}
    goal = found[0]
    before = dict(goal)      # as listed before any write
    if not is_owned(goal):
        # A goal with this exact title that this tool did not write is a person's: it is left exactly as it is (no field, no owner, no period, no link), whatever the request says.
        return {"state": "left_alone", "goal_id": str(goal.get("id")), "changed": [], "writes": [], "copies": len(found) - 1, "before": before}
    goal_id = str(goal.get("id"))
    wanted = {**fields, "period": period}
    if not wants_description:
        wanted.pop("description", None)
    changes = goal_changes(goal, wanted)
    writes: List[Any] = []
    changed = sorted(changes)
    if changes:
        writes.append(client.update_goal(goal_id, changes))
    if assignee_id and goal.get("assigned_to_user_id") != assignee_id:
        writes.append(client.assign_goal(goal_id, assignee_id))
        changed.append("assignee")
    elif clear_assignee and not assignee_id and goal.get("assigned_to_user_id"):
        writes.append(client.assign_goal(goal_id, None))          # the owner the record names could not be set: the goal is left unassigned, not with someone the record does not name
        changed.append("assignee cleared")
    return {"state": "updated" if writes else "unchanged", "goal_id": goal_id, "changed": changed, "writes": writes,
            "copies": len(found) - 1, "before": before}

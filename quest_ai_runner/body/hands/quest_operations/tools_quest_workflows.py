"""The quest workflow tools: ``list_quest_workflows`` (read a quest's workflows, their steps and what is late) and ``create_quest_workflow`` (make one, once).

Role: the workflow group of the Quest operations, split from ``tools_quest_ops`` to keep that module under the size limit. A workflow is a routine of steps with owners
and times; the read shows a page of steps with their windows and the write lists first, so a routine that already exists is reported and never made twice. Both are
registered into the standard catalog when this module loads, beside the other Quest operations.
"""
from __future__ import annotations

import datetime as dt
import re
import threading
from datetime import timedelta
from typing import Any, Dict, List, Mapping, Optional

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import (
    NO_QUEST, QUEST_ID_PARAM, QUEST_OPERATION_BUILDERS, quest_id_of, read_failure_reason, resolve_member, trim, with_credentials)
from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, data_of, quest_client_from_env, write_failed
from quest_ai_runner.world.tools.tools_status import ToolStatus


#: ``list_quest_workflows`` output cap: a workflow can hold dozens of steps, so a call shows one page.
WORKFLOW_STEPS_DEFAULT_LIMIT = 30
WORKFLOW_STEPS_MAX_LIMIT = 100


def step_actor_name(actor: Mapping[str, Any], names: Mapping[str, str]) -> str:
    """Who a workflow step belongs to, in words: a person's name, an AI rep, or a seat."""
    user = str(actor.get("userId") or "")
    if user:
        return names.get(user) or actor.get("label") or user
    if actor.get("repId"):
        return actor.get("label") or "an AI rep"
    return actor.get("label") or actor.get("seat") or "nobody named"


WEEKDAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
UNIT_WORDS = {"daily": ("day", "daily"), "weekly": ("week", "weekly"), "monthly": ("month", "monthly"), "yearly": ("year", "yearly")}


def repeat_words(repeat: Optional[Mapping[str, Any]]) -> str:
    """A step's repeat in plain words from its structured fields, never guessed: ``none`` when it has no repeat; else ``weekly on Thursday``, ``every 2 weeks on Monday and Friday``,
    ``daily``, ``monthly``, with the zone when the repeat names one."""
    if not repeat or not repeat.get("freq"):
        return "none"
    freq = str(repeat["freq"])
    unit, adverb = UNIT_WORDS.get(freq, (freq, freq))
    interval = int(repeat.get("interval") or 1)
    days = repeat.get("byWeekday") or []
    days = days if isinstance(days, (list, tuple)) else [days]
    named = [WEEKDAY_NAMES[int(d)] for d in days if str(d).lstrip("-").isdigit() and 0 <= int(d) <= 6]
    text = adverb if interval == 1 else f"every {interval} {unit}s"
    if named:
        text += " on " + (named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1])
    return text + (f" ({repeat['tz']})" if repeat.get("tz") else "")


def step_rows(workflow: Mapping[str, Any], names: Mapping[str, str]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for step in workflow.get("steps") or []:
        if not isinstance(step, dict):
            continue
        actor = step.get("actor") or {}
        window = step.get("window") or {}
        rows.append({
            "workflow_id": workflow.get("workflowId"), "workflow_title": workflow.get("title") or "",
            "step_id": step.get("stepId"), "title": step.get("title") or "",
            "instructions": step.get("instructions") or "",
            "actor_kind": actor.get("kind"), "assignee_user_id": actor.get("userId"),
            "assignee_name": step_actor_name(actor, names),
            "status": str(step.get("status") or ""), "window_starts": window.get("startsAt"),
            "due": window.get("endsAt") or window.get("startsAt"),
            "timing_kind": (step.get("timing") or {}).get("kind"),
            "starts_at": (step.get("timing") or {}).get("startsAt") or (step.get("timing") or {}).get("runAt"), "ends_at": (step.get("timing") or {}).get("endsAt"),
            "repeats": repeat_words((step.get("timing") or {}).get("repeat")), "repeat": (step.get("timing") or {}).get("repeat"),
            "completed_at": step.get("completedAt")})
    return rows


def step_line(row: Mapping[str, Any]) -> str:
    window = f"{row.get('window_starts') or '?'} to {row.get('due') or '?'}"
    timing = f", timing {row['timing_kind']} {row.get('starts_at') or '?'} to {row.get('ends_at') or '?'}" if row.get("timing_kind") else ""
    return (f"- {row['step_id']} [{row['status'] or 'unknown'}] for {row['assignee_name']}, window {window}{timing}, repeats: {row.get('repeats') or 'none'}: "
            f"{trim(row['title'], 120)}")


def quest_outcome_label(client: Any, quest_id: str) -> str:
    """A short plain name for a quest, from its outcome (the first clause, at most 60 characters); "" when it cannot be read. Never its id."""
    try:
        outcome = str(((client.get_my_quest(quest_id) or {}).get("state") or {}).get("outcome") or "")
    except Exception:  # noqa: BLE001  a label is a convenience; without it the sentence names no quest
        return ""
    text = " ".join(outcome.split())
    cut = re.search(r"[.;:](\s|$)", text[:60])
    return (text[:cut.start()] if cut else text[:60]).strip()


def list_quest_workflows_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = quest_id_of(args, ctx)
        if not quest_id:
            return NO_QUEST
        client = factory()
        workflows = client.list_quest_workflows(quest_id)
        if workflows is None:
            return ToolResult(ok=False, text=(
                f"The workflows of quest {quest_id} could not be read just now "
                f"({read_failure_reason(client)}). Do not assume it has none, and do not state any "
                f"step as fact: say they could not be read."))
        if not workflows:
            return ToolResult(ok=True, data=[], text=f"Quest {quest_id} has no workflows.")
        names = {str(m.get("user_id")): str(m.get("name") or "")
                 for m in (client.list_assignable_members(quest_id) or []) if m.get("user_id")}
        rows = [r for wf in workflows for r in step_rows(wf, names)]
        label = quest_outcome_label(client, quest_id)
        for r in rows:
            r["quest_name"] = label
        total = len(rows)
        if args.get("open_only", True):
            rows = [r for r in rows if r["status"] != "done"]
        if args.get("status"):
            wanted = {w.strip().lower() for w in str(args["status"]).split(",") if w.strip()}
            rows = [r for r in rows if r["status"].lower() in wanted]
        who = str(args.get("assignee") or "").strip().lower()
        if who:
            rows = [r for r in rows if who == str(r["assignee_user_id"] or "").lower()
                    or who in r["assignee_name"].lower()]
        needle = str(args.get("text_contains") or "").strip().lower()
        if needle:
            rows = [r for r in rows if needle in f"{r['step_id']}\n{r['title']}\n{r['instructions']}".lower()]
        rows.sort(key=lambda r: (r["due"] is None, r["due"] or "", str(r["step_id"])))
        limit = max(1, min(int(args.get("limit") or WORKFLOW_STEPS_DEFAULT_LIMIT), WORKFLOW_STEPS_MAX_LIMIT))
        offset = max(0, int(args.get("offset") or 0))
        page = rows[offset:offset + limit]
        if not rows:
            return ToolResult(ok=True, data=[], text=(
                f"No workflow steps on quest {quest_id} match ({total} steps in all, before filters)."))
        more = len(rows) - offset - len(page)
        head = (f"{len(rows)} matching workflow steps on quest {quest_id} ({total} in all); showing "
                f"{offset + 1}-{offset + len(page)}, soonest due first"
                + (f". {more} more: call again with offset={offset + len(page)}." if more > 0 else "."))
        return ToolResult(ok=True, data=page, text=head + "\n" + "\n".join(step_line(r) for r in page))

    return ToolSpec(
        name="list_quest_workflows",
        handler=handler,
        description=("List the steps of the workflows on a quest: step id, title, who it belongs to "
                     "(a name), its window, how it repeats in words (\"weekly on Thursday\", \"none\"), its status (pending, open, done, late or missed) and "
                     "when it is due. A step that says it repeats is recurring: never say it does not. Filter by person, status or words; one page at a time."),
        when_to_use=("You need what a workflow still asks of someone: the approvals or steps waiting "
                     "on a person, what is late or due soon, or a step found by its words. Read it "
                     "BEFORE writing any message that says what is waiting."),
        when_not_to_use=("Asks raised for people (list_open_decisions_for_quest), goals "
                         "(list_quest_goals), or changing a workflow."),
        parameters={"type": "object", "properties": {
            "quest_id": QUEST_ID_PARAM,
            "assignee": {"type": "string",
                         "description": "Only steps for this person: part of their name, or their user id."},
            "open_only": {"type": "boolean",
                          "description": "Hide done steps (default true). Pending and not-yet-started steps stay."},
            "status": {"type": "string",
                       "description": "Only these statuses, comma separated (pending, open, late, missed, done)."},
            "text_contains": {"type": "string",
                              "description": "Only steps whose id, title or instructions contain this "
                                             "(case-insensitive), for example approve_."},
            "limit": {"type": "integer",
                      "description": f"Page size (default {WORKFLOW_STEPS_DEFAULT_LIMIT}, at most "
                                     f"{WORKFLOW_STEPS_MAX_LIMIT})."},
            "offset": {"type": "integer", "description": "Skip this many matches (next page)."}}},
        mutates=False, workflow_step=False, origin="standard",
        keywords=("workflow", "workflows", "steps", "step", "approval", "approvals", "waiting", "late",
                  "missed", "pending", "due", "assigned", "window", "schedule", "cadence", "remind", "reminder",
                  "reminders", "recurring", "every", "monday", "morning", "check"),
        context_args={"quest_id": "quest_id"})


CREATE_LOCK = threading.Lock()


def squash(text: Any) -> str:
    return re.sub(r"\W+", " ", str(text or "")).strip().lower()


def schedule_of(timing: Mapping[str, Any]) -> tuple:
    repeat = (timing or {}).get("repeat") or {}
    days = repeat.get("byWeekday") or ()
    days = days if isinstance(days, (list, tuple)) else (days,)
    return (repeat.get("freq"), tuple(days), repeat.get("interval") or 1) if repeat else (None, (), 1)


#: Two step titles on the same schedule name the same routine when this share of their words is common to both (Jaccard): "Check how the 100 members are
#: doing" and "Check how the 100 paying members are doing" do; "Monday standup" and "Check the members" do not.
SAME_ROUTINE_WORDS = 0.6


def title_words(text: Any) -> frozenset:
    return frozenset(re.findall(r"[a-z0-9]+", str(text or "").lower()))


def same_routine(first: Any, second: Any) -> bool:
    a, b = title_words(first), title_words(second)
    return bool(a and b) and len(a & b) / len(a | b) >= SAME_ROUTINE_WORDS


def workflow_already_there(workflows: List[Mapping[str, Any]], title: str, steps: List[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    """The workflow on the quest that already does what a new one would: it has the same title, or every new step is in it on the same schedule (the
    weekday and frequency of its repeat) under the same step title or one worded nearly the same (``same_routine``). Whose step it is does not matter;
    the same routine twice is a duplicate."""
    for workflow in workflows:
        if squash(workflow.get("title")) == squash(title):
            return workflow
        have = [(s.get("title"), schedule_of(s.get("timing") or {})) for s in workflow.get("steps") or []]
        if steps and all(any(when == schedule_of(s.get("timing") or {}) and (squash(name) == squash(s.get("title")) or same_routine(name, s.get("title")))
                             for name, when in have) for s in steps):
            return workflow
    return None


def all_day_window(weekday: int, zone: str, now: Optional[dt.datetime] = None) -> "tuple[str, str]":
    """``(starts_at, ends_at)`` of the whole next day that falls on ``weekday`` (0 Monday), in ``zone`` (UTC when none): today counts when it is that day. A weekly step with a
    weekday and no clock time is this window, repeated."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(zone) if zone else dt.timezone.utc
    today = (now or dt.datetime.now(dt.timezone.utc)).astimezone(tz).date()
    day = today + timedelta(days=(int(weekday) - today.weekday()) % 7)
    return (dt.datetime.combine(day, dt.time(0, 0), tzinfo=tz).isoformat(), dt.datetime.combine(day, dt.time(23, 59), tzinfo=tz).isoformat())


def workflow_step_body(index: int, raw: Mapping[str, Any], members: List[Mapping[str, Any]], zone: str = "",
                       now: Optional[dt.datetime] = None) -> "tuple[Optional[Dict[str, Any]], Optional[str]]":
    """One step in the wire shape. A human step (``assignee``) has a window (``starts_at`` to
    ``ends_at``); an AI step (``rep_id``) runs at ``run_at``. Either may repeat. A weekly step that names its weekday but no clock time is the whole of that day, in the
    step's ``tz`` else the quest's ``zone``: a missing clock time never blocks a recurring step."""
    title = str(raw.get("title") or "").strip()
    label = f"step {index + 1}"
    if not title:
        return None, f"{label} needs a title"
    repeat = None
    if raw.get("repeat"):
        repeat = {"freq": str(raw["repeat"]), "interval": 1}
        if raw.get("by_weekday") is not None:
            days = raw["by_weekday"]
            repeat["byWeekday"] = [int(d) for d in (days if isinstance(days, (list, tuple)) else [days])]     # one day may arrive as a bare number
        if raw.get("tz"):
            repeat["tz"] = str(raw["tz"])
    if raw.get("rep_id"):
        if not raw.get("run_at"):
            return None, f"{label} ({title!r}) is an AI step and needs run_at"
        actor = {"kind": "ai", "repId": str(raw["rep_id"])}
        timing: Dict[str, Any] = {"kind": "at", "runAt": str(raw["run_at"]), "repeat": repeat}
    else:
        user_id, why = resolve_member(raw.get("assignee"), members)
        if why:
            return None, f"{label} ({title!r}): {why}"
        starts, ends = str(raw.get("starts_at") or ""), str(raw.get("ends_at") or "")
        if not (starts and ends):
            days = (repeat or {}).get("byWeekday")
            if not (repeat and repeat.get("freq") == "weekly" and days):
                return None, (f"{label} ({title!r}) is a person's step and needs starts_at and ends_at (ISO date-times with a zone); "
                              "a weekly step may give repeat weekly and by_weekday instead, and is then the whole day")
            try:
                starts, ends = all_day_window(days[0], str(raw.get("tz") or zone), now)
            except Exception as error:  # noqa: BLE001  an unknown zone name is said with its cause
                return None, f"{label} ({title!r}): the time zone {raw.get('tz') or zone!r} is not one this lane knows ({type(error).__name__})"
            if raw.get("tz") or zone:
                repeat.setdefault("tz", str(raw.get("tz") or zone))
        actor = {"kind": "human", "userId": user_id}
        timing = {"kind": "window", "startsAt": starts, "endsAt": ends, "repeat": repeat}
    return {"stepId": f"s{index + 1}", "title": title, "actor": actor,
            "instructions": str(raw.get("instructions") or ""), "timing": timing}, None


def create_quest_workflow_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = quest_id_of(args, ctx)
        if not quest_id:
            return NO_QUEST
        title = str(args.get("title") or "").strip()
        raw_steps = args.get("steps")
        if not title or not isinstance(raw_steps, list) or not raw_steps:
            return ToolResult(ok=False, text="A workflow needs a title and at least one step.")
        client = factory()
        members = client.list_assignable_members(quest_id) or []
        zone = ""
        if any(isinstance(r, dict) and not (r.get("starts_at") and r.get("ends_at")) for r in raw_steps) and hasattr(client, "get_quest_autopilot"):
            zone = str((((client.get_quest_autopilot(quest_id) or {}).get("autopilot")) or {}).get("run_timezone") or "")      # the quest's own zone, for a step with a weekday and no clock time
        steps: List[Dict[str, Any]] = []
        for i, raw in enumerate(raw_steps):
            body, why = workflow_step_body(i, raw if isinstance(raw, dict) else {}, members, zone)
            if why:
                return ToolResult(ok=False, text=f"Nothing was created: {why}.")
            steps.append(body)
        edges = ([{"fromStepId": a["stepId"], "toStepId": b["stepId"]} for a, b in zip(steps, steps[1:])]
                 if args.get("chain") else [])
        lister = getattr(client, "list_quest_workflows", None)
        with CREATE_LOCK:     # the read and the create are one step in this process: two calls cannot both find nothing and both create
            return create_unless_there(client, lister, quest_id, title, steps, edges, args)

    def create_unless_there(client, lister, quest_id, title, steps, edges, args):
        if lister is not None:
            existing = lister(quest_id)
            if existing is None:
                return ToolResult(ok=False, status=ToolStatus.UNKNOWN, text=(
                    f"Nothing was created: the workflows of quest {quest_id} could not be read, so it is not known whether {title!r} already exists. Try again."))
            there = workflow_already_there(existing, title, steps)
            if there is not None:
                return ToolResult(ok=True, status=ToolStatus.NOOP, data=dict(there), text=(
                    f"Already there: the workflow {there.get('title')!r} ({there.get('workflowId')}) on quest {quest_id} already has "
                    f"{'this' if squash(there.get('title')) == squash(title) else 'every one of these steps, on this schedule'}. Nothing was created; "
                    "say it is already set and where (the quest's Workflows page), in one or two short sentences, and ask for nothing."))
        try:
            made = client.create_quest_workflow(quest_id, title, steps, edges=edges,
                                                status=str(args.get("status") or "") or None)
        except Exception as e:  # noqa: BLE001 -- QuestWriteError: refused, failed, or sent and not answered
            return write_failed(e, "Nothing was created")
        ident = (data_of(made) or {}).get("workflowId")
        if not ident:
            return ToolResult(ok=False, status=ToolStatus.FAILED, text="Nothing was created: Quest returned no workflow.")
        return ToolResult(ok=True, data=data_of(made), text=(
            f"Created the workflow {title!r} ({ident}) on quest {quest_id} with {len(steps)} steps. "
            f"It is on the Workflows page for the quest's members. Reply in one or two short sentences: what now exists and where, and ask for nothing."))

    return ToolSpec(
        name="create_quest_workflow",
        handler=handler,
        description=("Create a workflow on a quest, the entry that appears on the Workflows page: a "
                     "title and ordered steps, each for a named person (a human step with a window) or "
                     "an AI rep (an AI step that runs at a time), optionally repeating daily or weekly. A recurring reminder "
                     "for a person is a one-step workflow: a human step for them that repeats."),
        when_to_use=("A person asks for a workflow, routine, recurring reminder or repeating process on a quest. "
                     "List the quest's workflows first and do not make a second with the same title. Name people "
                     "as they are named on the quest (a first name is enough); assign a step to the owner the quest's records name for it, and to the requester only when they name nobody; read it back afterwards with "
                     "list_quest_workflows."),
        when_not_to_use=("A goal, habit or one-off task (create_quest_goal, create_task). Changing or "
                         "deleting a workflow that exists."),
        parameters={"type": "object", "required": ["title", "steps"], "properties": {
            "quest_id": QUEST_ID_PARAM,
            "title": {"type": "string", "description": "The workflow's name."},
            "status": {"type": "string", "enum": ["draft"],
                       "description": "draft keeps it from notifying anyone until someone sets it live; "
                                      "leave out to create it live."},
            "chain": {"type": "boolean",
                      "description": "Draw an arrow from each step to the next, in the order given."},
            "steps": {"type": "array", "description": (
                "Ordered steps. A person's step: title, assignee (a name, email or user id of a quest "
                "member), starts_at and ends_at (ISO date-times with a zone). An AI step: title, rep_id "
                "and run_at. Both may carry instructions, repeat (daily, weekly or monthly), by_weekday "
                "(0 Monday to 6 Sunday, weekly only) and tz (IANA zone). A weekly step may leave out starts_at and ends_at: it is then the whole of its weekday, "
                "so a missing clock time is never a reason to ask."), "items": {
                    "type": "object", "required": ["title"], "properties": {
                        "title": {"type": "string"}, "instructions": {"type": "string"},
                        "assignee": {"type": "string"}, "rep_id": {"type": "string"},
                        "starts_at": {"type": "string"}, "ends_at": {"type": "string"},
                        "run_at": {"type": "string"}, "repeat": {"type": "string"},
                        "by_weekday": {"type": "array", "items": {"type": "integer"}},
                        "tz": {"type": "string"}}}}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("workflow", "workflows", "create", "routine", "process", "steps", "repeat", "daily",
                  "weekly", "assistant", "schedule", "cadence", "remind", "reminder", "reminders", "recurring",
                  "every", "monday", "morning", "check", "recur"),
        context_args={"quest_id": "quest_id"}, timeout_seconds=60.0, reads_first=("list_quest_workflows",))


#: Registered into the standard catalog (``tools.STANDARD_TOOL_BUILDERS``) when this module loads.
WORKFLOW_BUILDERS = {
    "list_quest_workflows": with_credentials(list_quest_workflows_spec),
    "create_quest_workflow": with_credentials(create_quest_workflow_spec),
}
STANDARD_TOOL_BUILDERS.update(WORKFLOW_BUILDERS)
QUEST_OPERATION_BUILDERS.update(WORKFLOW_BUILDERS)      # one list of Quest operations

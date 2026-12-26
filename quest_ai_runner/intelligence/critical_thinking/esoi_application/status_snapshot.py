"""A status snapshot, composed by code before the writer, for any turn that asks where things stand (a step of ESOI Application's ensure flow).

Role: a status question ("where are we", "what is my priority", a summary to read out on a call) is answered from one dated snapshot of the quest, not from whatever the
planner happens to read or from older notes. The snapshot holds, each from one read: (1) the quest's key measure read live (``status_reading``); (2) the active priorities: the
quest's open goals that are a keyed next step or are linked to a solution of the quest's plan, ordered by the order the plan's solution records give and then by due day, each
with its due day and its ``Current value:`` line when it holds one; (3) for a question about the asker's own work, the asker's open goals on the quest, soonest due first
(overdue ones lead); (4) the quest's goals at a glance (``overview``): the counts, the overdue goals and the goals due soon, read in one call that keeps "no goals yet" apart from "not read", so a new quest gets a true answer instead of the planner's guess. A request to lay out a coming period (the analyser's ``plans_period`` report, "plan my week") is answered from the same snapshot with ``plan=True``. Whether a turn is status-shaped is the request analyser's structured report (``asks_status``), never words. Nothing here estimates a value; a part that
cannot be read is left out, and a snapshot with no part at all is None (the turn then goes the ordinary way).

A question about the asker's quests TOGETHER ("which goal should I work on first this week", the analyser's ``across_quests`` report) has no one quest to read: ``portfolio`` reads
the open goals of every quest the asker can reach, in one dated snapshot, so the reply is written from the goals themselves and never asks the person to paste them.
"""
from __future__ import annotations

import logging
import re
from datetime import date, timedelta
from typing import Any, Dict, List, Mapping, Optional

from hubofhubs.api import ScopedThreadPoolExecutor, said_done
from quest_ai_runner.consciousness.request_intake.local_time import person_day, person_today
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue, status_reading
from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_wording import AIM_HEAD, aim_outcome, record_words, LEAD_NUMBER, LEAD_TITLE, restates_goal_counts

log = logging.getLogger("quest-ai-runner.status-snapshot")
# A turn's one-sentence call reports on the orchestrator's log, the one the server shows (this module's own is not routed there)
turn_log = logging.getLogger("quest-ai-runner.orchestrator")
LOCATOR = "status_snapshot"
PRIORITY_MAX = 5
OWN_MAX = 8
PAGE = 100
PAGES = 10
PAGES_TOGETHER = 3      # pages of one goal list read at the same time (a quest with hundreds of goals was read a page at a time)
HEAD = "STATUS SNAPSHOT READ JUST NOW (every figure carries its own date; nothing older is part of it)"
PORTFOLIO_HEAD = ("STATUS SNAPSHOT READ JUST NOW OF THE ASKER'S QUESTS TOGETHER (each quest with its open goals, soonest due first; nothing older is part of it; "
                  "the question is about all of these quests, so the reply covers each quest that has an open goal, by its most pressing goal and that goal's due day, "
                  "and says which to start with, and it names no quest or goal that is not listed)")
PORTFOLIO_NEXT_HEAD = ("STATUS SNAPSHOT READ JUST NOW OF THE ASKER'S QUESTS TOGETHER (each quest with its open goals, soonest due first, and its newest notes; nothing older "
                       "is part of it. The question is what to do first: name ONE thing, with the dated fact that puts it first, then at most two more in order, each with its "
                       "date. A note can change what comes first: a window that closes, someone's availability, a moved date, something already done or not allowed now. A goal's "
                       "due day alone is the weakest reason when several goals share it. Name no quest, goal or date that is not listed)")
PORTFOLIO_NOTES_HEAD = ("SNAPSHOT READ JUST NOW OF THE ASKER'S QUESTS TOGETHER (each quest with its open goals, soonest due first, and its newest notes; nothing older is part of it. "
                        "Name no quest, goal or date that is not listed)")
PORTFOLIO_PLAN_HEAD = ("PLANNING SNAPSHOT READ JUST NOW OF THE ASKER'S QUESTS TOGETHER (no quest is open in this chat: each quest with its open goals, soonest "
                       "due first; lay the plan out from these goals only, naming each goal's quest, name no goal that is not listed, and save nothing)")
PLAN_HEAD = ("PLANNING SNAPSHOT READ JUST NOW (the quest's open work for the period asked about; lay the plan out from these goals only, name no goal that is not "
             "listed, and save nothing)")
OVERVIEW_WINDOW_DAYS = 7
OVERVIEW_MAX = 8
PORTFOLIO_QUESTS = 8
PORTFOLIO_GOALS = 6
PORTFOLIO_NOTES = 5
STANDS_CHARS = 500


def stands_text(row: Mapping[str, Any]) -> str:
    """What the person wrote of where the quest stands: its caps and conditions are kept there. Cut at a sentence, so no figure is shown by half."""
    held = row.get("state") if isinstance(row.get("state"), Mapping) else {}
    text = " ".join(str(row.get("current_state") or held.get("current_state") or "").split())
    if len(text) <= STANDS_CHARS:
        return text
    head = text[:STANDS_CHARS]
    return head.rpartition(". ")[0] or head.rpartition(" ")[0] or head      # a list has no sentence break: cut at a word


def reachable_quests(registry: Any) -> List[Dict[str, str]]:
    """The quests the asker can reach, as the placement judge takes them (``{"quest_id", "title", "state"}``), from the lane's ``find_quest`` tool. [] when the lane has none."""
    from quest_ai_runner.world.tools.tools import ToolContext
    if registry is None or registry.get("find_quest") is None:
        return []
    try:
        result = registry.invoke("find_quest", {"name": ""}, ToolContext())
    except Exception as error:      # noqa: BLE001
        log.info("quests not listed: %s: %s", type(error).__name__, error)
        return []
    rows = (result.data or []) if result.ok else []
    from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import quest_label
    return [{"quest_id": str(r.get("quest_id") or r.get("id")), "title": quest_label(r), "name": str(r.get("name") or "").strip(),
             "outcome": " ".join(str(r.get("outcome") or "").split()), "state": "", "stands": stands_text(r), "started": str(r.get("created_at") or r.get("start_date") or "")}
            for r in rows if isinstance(r, Mapping) and (r.get("quest_id") or r.get("id"))]


def goal_rows(registry: Any, quest_id: str, **args: Any) -> List[Mapping[str, Any]]:
    """The goals the tool lists for ``args``, all of them in ONE read (the tool re-reads the whole quest for every page it is asked for, so paging a quest of hundreds of goals
    cost one full read per page). [] when they could not be read."""
    from quest_ai_runner.world.tools.tools import ToolContext
    if registry is None or registry.get("list_quest_goals") is None:
        return []
    try:
        result = registry.invoke("list_quest_goals", {"quest_id": quest_id, "everything": True, **args}, ToolContext(quest_id=quest_id))
    except Exception as error:      # noqa: BLE001
        log.info("goals not read: %s: %s", type(error).__name__, error)
        return []
    return [g for g in (result.data or []) if isinstance(g, Mapping)] if result.ok else []


def all_goal_rows(registry: Any, quest_id: str) -> Optional[List[Mapping[str, Any]]]:
    """Every goal of the quest, done ones included, from one read, or None when the goals could not be read. Unlike ``goal_rows`` this keeps "the quest has no goals" (a read that
    succeeded with nothing in it) apart from "the goals were not read": the first is a fact the reply states, the second is never presented as one. The goals are counted and
    filtered by code here; a model is only ever shown the bounded slices built from them (``overview``, ``priorities``, the insight prompts)."""
    from quest_ai_runner.world.tools.tools import ToolContext
    if registry is None or registry.get("list_quest_goals") is None:
        return None
    try:
        result = registry.invoke("list_quest_goals", {"quest_id": quest_id, "everything": True, "open_only": False}, ToolContext(quest_id=quest_id))
    except Exception as error:      # noqa: BLE001
        log.info("goals not read: %s: %s", type(error).__name__, error)
        return None
    if not getattr(result, "ok", False):
        return None
    if not isinstance(result.data, list):
        # A read that came back with text and no goal rows is a read that did not give the goals (a tool that answers in lines only): it is never an empty
        # list, so "no goals yet" is never said from it (measured: a quest with two goals was told it had none).
        return None
    return [g for g in result.data if isinstance(g, Mapping)]


def overview(rows: List[Mapping[str, Any]], today: date, window_days: int = OVERVIEW_WINDOW_DAYS, plan: bool = False) -> str:
    """The quest's goals at a glance, from ``all_goal_rows``: the counts (done, open, overdue, due in the window), the overdue goals oldest first, the goals due in the
    window soonest first, and for a plan the open goals with no date. An empty list is said as what it is: the quest has no goals yet."""
    head = f"Goals at a glance (today is {today.isoformat()}):"
    if not rows and plan:
        # Measured 2026-11-11: told only that the list is empty, the writer offered to propose goals ("Should I propose them?") instead of writing them; and with
        # no day of the period in the snapshot, the dates it gave its proposals were cut as stated by nothing, leaving broken list lines.
        days = [today + timedelta(days=n) for n in range(max(0, window_days) + 1)]
        return (f"{head} this quest has no goals yet. The goal list was read just now and is empty: say so plainly as a fact about the quest, never as a read "
                "that failed, and never ask to read it again. Then write out, in this reply, up to three proposed first goals that move the quest's outcome, "
                "as day lines of this period like \"- Thursday 12 November: Choose a first piece to learn\", the first for today or tomorrow: never only offer "
                "to propose them. When the reply's first sentence is written by code, it already says these are proposals: no line says it again.\n"
                "The days of this period: " + ", ".join(said_day(d) for d in days) + ".")
    if not rows:
        return (f"{head} this quest has no goals yet. The goal list was read just now and is empty: say so plainly as a fact about the quest, never as a read "
                "that failed, and never ask to read it again.")
    done = [g for g in rows if g.get("completed")]
    open_rows = [g for g in rows if not g.get("completed") and not g.get("abandoned")]
    last = today + timedelta(days=max(0, window_days))
    overdue = sorted((g for g in open_rows if g.get("due") and str(g.get("due")) < today.isoformat()), key=lambda g: str(g.get("due")))
    soon = sorted((g for g in open_rows if g.get("due") and today.isoformat() <= str(g.get("due")) <= last.isoformat()), key=lambda g: str(g.get("due")))
    undated = [g for g in open_rows if not g.get("due")]
    lines = [f"{head} {len(rows)} goals: {len(done)} done, {len(open_rows)} open, {len(overdue)} overdue, {len(soon)} due by {last.day} {last.strftime('%B')}."]       # a person's date: an ISO date here was copied into replies (2026-11-11)
    if done and not plan:
        # Measured 2026-11-11 ("How is this quest going?" on a quest with one goal done): the status never named what was already achieved, so it read as
        # only a list of what is late. The done goals are named so progress can be said, not just the backlog.
        lines.append("Done so far (up to three of the completed goals):\n" + "\n".join(f"- {g.get('title')}" for g in done[-3:]))
    if overdue:
        lines.append("Overdue, oldest first:\n" + "\n".join(goal_line(g, today) for g in overdue[:OVERVIEW_MAX]) + (f"\n(and {len(overdue) - OVERVIEW_MAX} more overdue)" if len(overdue) > OVERVIEW_MAX else ""))
    if soon:
        lines.append(f"Due from today through {last.isoformat()}, soonest first:\n" + "\n".join(goal_line(g) for g in soon[:OVERVIEW_MAX])
                     + (f"\n(and {len(soon) - OVERVIEW_MAX} more)" if len(soon) > OVERVIEW_MAX else ""))
    later = sorted((g for g in open_rows if g.get("due") and str(g.get("due"))[:10] > last.isoformat()), key=lambda g: str(g.get("due")))
    if not plan and (later or undated):
        # Every open goal is in a status read, not only the week's: measured live 2026-11-11, "Set up the shop page" (due 30 November) was "not listed
        # among this quest's goals in the status read", and the code-written 'After that, "Choose the illustrator" is due 31 December.' was cut as
        # stating a date nothing read held.
        lines.append(f"Due after {last.day} {last.strftime('%B')}, soonest first, then those with no date:\n"
                     + "\n".join(goal_line(g) for g in (later + undated)[:OVERVIEW_MAX])
                     + (f"\n(and {len(later) + len(undated) - OVERVIEW_MAX} more)" if len(later) + len(undated) > OVERVIEW_MAX else ""))
    if plan:
        # The days of the period, so a plan's day lines ("Thursday 12 November") rest on a date the turn holds: the reply check drops a clause whose date
        # is in nothing read, and before this it cut every day label out of the plan and left fragments.
        days = [today + timedelta(days=n) for n in range(max(0, window_days) + 1)]
        lines.append("The days of this period: " + ", ".join(said_day(d) for d in days) + ".")
        layout = day_layout(open_rows, today, window_days)
        if layout:
            lines.append("Day layout worked out by code (every overdue goal and every goal due in the period has a day, on or before its due day, at most "
                         f"{PLAN_PER_DAY} a day while there is room; write the plan from this layout, keeping each goal on its day):\n" + layout)
    if plan and undated:
        lines.append("Open goals with no date:\n" + "\n".join(goal_line(g) for g in undated[:OVERVIEW_MAX]) + (f"\n(and {len(undated) - OVERVIEW_MAX} more)" if len(undated) > OVERVIEW_MAX else ""))
    if not open_rows:
        lines.append("Every goal on this quest is done or set aside: there is no open goal.")
    return "\n".join(lines)


PLAN_PER_DAY = 2


def said_date(value: Any) -> str:
    """A due day as a person reads it ("8 November"), from an ISO date; the value as it is when it is not one. The snapshot says dates this way
    because the reply check holds every date of a reply to what the turn read: listed only as 2026-11-12, "Thursday 12 November" in a week plan read
    as in nothing read, and the repair round that followed rewrote the plan and named a goal twice in one line (measured live 2026-11-11)."""
    try:
        d = date.fromisoformat(str(value)[:10])
    except ValueError:
        return str(value)
    return f"{d.day} {d.strftime('%B')}"


def said_day(d: date) -> str:
    """A day of a period as a person reads it, with its ISO date for the record: "Thursday 12 November (2026-11-12)"."""
    return f"{d.strftime('%A')} {d.day} {d.strftime('%B')} ({d.isoformat()})"


WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def named_day(g: Mapping[str, Any], days: List[date], limit: date) -> Optional[date]:
    """The day of the period a goal's own name sets ("Long run of 12 km on Saturday" is Saturday's), when that day falls in the period on or before
    ``limit``; else None. Measured 2026-11-11: the earliest-day rule put a Saturday long run on Thursday."""
    words = set(re.findall(r"[a-z]+", str(g.get("title") or "").lower()))
    said = [w for w in WEEKDAYS if w in words]
    if len(said) != 1:
        return None
    return next((d for d in days if d <= limit and d.strftime("%A").lower() == said[0]), None)


def day_layout(open_rows: List[Mapping[str, Any]], today: date, window_days: int = OVERVIEW_WINDOW_DAYS) -> str:
    """The plan's days as code places them: the overdue goals first (oldest first), then the goals due in the period (soonest first), each on the earliest
    day with room (``PLAN_PER_DAY``) that is not after its due day, and when there is no such day, on its due day anyway; then the open goals with no date
    fill the days left empty. Measured 2026-11-11: left to the writer, week plans on busy quests dropped overdue goals ("Run 10 customer interviews") and
    put two days' work under one label. "" when there is nothing to place."""
    days = [today + timedelta(days=n) for n in range(max(0, window_days) + 1)]
    last = days[-1]
    overdue = sorted((g for g in open_rows if g.get("due") and str(g.get("due"))[:10] < today.isoformat()), key=lambda g: str(g.get("due")))
    due = sorted((g for g in open_rows if g.get("due") and today.isoformat() <= str(g.get("due"))[:10] <= last.isoformat()), key=lambda g: str(g.get("due")))
    undated = [g for g in open_rows if not g.get("due")]
    placed: Dict[date, List[str]] = {d: [] for d in days}
    unplaced: List[Mapping[str, Any]] = []
    for g in overdue + due:
        limit = date.fromisoformat(str(g.get("due"))[:10]) if str(g.get("due"))[:10] >= today.isoformat() else last
        named = named_day(g, days, limit)
        room = named or next((d for d in days if d <= limit and len(placed[d]) < PLAN_PER_DAY), None)
        if room is None and g in due:
            room = limit
        if room is None:
            unplaced.append(g)
            continue
        late = days_overdue(g, today)
        placed[room].append(f"{g.get('title')} (" + (f"overdue, due {said_date(g.get('due'))}" if late else f"due {said_date(g.get('due'))}")
                            + (f"; carried over from {g.get('carried_from')}" if g.get("carried_from") else "") + ")")
    for g in undated:
        empty = next((d for d in days if not placed[d]), None)
        if empty is None:
            break
        placed[empty].append(f"{g.get('title')} (no date)")
    if not any(placed.values()):
        return ""
    out = [f"- {d.strftime('%A')} {d.day} {d.strftime('%B')}: " + "; ".join(placed[d]) for d in days if placed[d]]
    if unplaced:
        out.append(f"(and {len(unplaced)} more overdue goals with no room this period: " + "; ".join(str(g.get("title")) for g in unplaced[:OVERVIEW_MAX]) + ")")
    return "\n".join(out)


def lead_sentence(rows: List[Mapping[str, Any]], today: date, quest_name: str = "", aim: str = "", next_step: bool = False, started: str = "") -> str:
    """The status reply's first sentence, written by code from the goal counts ("As of 11 November, none of the quest's 25 goals is done yet, and 7 are
    overdue."), so the overall picture is always stated and stated right. "" for a quest with no goals (the reply says that itself). ``quest_name`` names
    the quest in it ("1 of the 4 goals in \"Run my first half marathon\" is done"): measured 2026-11-11, a reply that opened "the quest's 2 goals" never
    named the quest at all on two of four test accounts, and one called its outcome "The quest 'I sell 20 pieces online'"."""
    if not rows:
        return no_goals_lead(quest_name, outcome=aim_outcome(aim), next_step=next_step, started=started, today=today)
    if next_step:
        return next_step_lead(rows, today, quest_name, aim_outcome(aim))
    done = sum(1 for g in rows if g.get("completed"))
    open_rows = [g for g in rows if not g.get("completed") and not g.get("abandoned")]
    late = sum(1 for g in open_rows if g.get("due") and str(g.get("due"))[:10] < today.isoformat())
    when = f"{today.day} {today.strftime('%B')}"
    total = f"{len(rows)} goal" + ("" if len(rows) == 1 else "s")
    name = " ".join(str(quest_name or "").split()).replace('"', "'")
    of = f"the {total} in \"{name}\"" if name else f"the quest's {total}"
    head = (f"As of {when}, none of {of} is done yet" if done == 0 else
            f"As of {when}, all of {of} are done" if done == len(rows) else f"As of {when}, {done} of {of} " + ("is" if done == 1 else "are") + " done")
    finished = [" ".join(str(g.get("title") or "").split()).replace('"', "'") for g in rows if g.get("completed") and g.get("title")]
    if finished and done < len(rows):
        # What is done is named, so a status says progress, not only the backlog (measured live 2026-11-11: told to name one, the writer did not).
        head += f" (\"{finished[0]}\")" if done == 1 else f", including \"{finished[-1]}\""
    last = today + timedelta(days=OVERVIEW_WINDOW_DAYS)
    soon = sum(1 for g in open_rows if g.get("due") and today.isoformat() <= str(g.get("due"))[:10] <= last.isoformat())
    # The goals due in the coming week are counted here too: measured live 2026-11-11, a writer restated every count of the lead only to add "2 due this week".
    late_part = "none is overdue" if late == 0 else "1 is overdue" if late == 1 else f"{late} are overdue"
    soon_part = f"{soon} " + ("is" if soon == 1 else "are") + f" due by {last.day} {last.strftime('%B')}"
    tail = "" if done == len(rows) else (f", {late_part}, and {soon_part}." if soon else f", and {late_part}.")
    oldest = sorted((g for g in open_rows if days_overdue(g, today)), key=lambda g: str(g.get("due")))
    start = ""
    if oldest:
        # The longest-overdue goal is named by code too: left to the writer, a status named a later goal as "the most overdue" (measured 2026-11-11).
        g = oldest[0]
        due = date.fromisoformat(str(g.get("due"))[:10])
        # "so start there": the lead says what to do first itself, so an answer whose writer's sentences were all repeats (or were cut by a later check)
        # still says it, and a writer's "Then ..." follows something (measured live 2026-11-11: a reply that was the lead alone, and one opening "Then").
        late_by = days_overdue(g, today)
        start = f"The longest overdue is \"{g.get('title')}\", due {due.day} {due.strftime('%B')}, " + ("1 day" if late_by == 1 else f"{late_by} days") + " ago."
    else:
        upcoming = sorted((g for g in open_rows if g.get("due") and str(g.get("due"))[:10] >= today.isoformat()), key=lambda g: str(g.get("due")))
        if upcoming and tail:
            # With nothing overdue, the goal due soonest is named by code the same way: left to the writer, a status said "The first goal is due
            # 15 November" and never said which goal (measured live 2026-11-11, "Launch my pottery shop").
            g = upcoming[0]
            due = date.fromisoformat(str(g.get("due"))[:10])
            start = f"The soonest due is \"{g.get('title')}\", due {due.day} {due.strftime('%B')}."
    # ``aim`` (aim_sentence: the outcome in the person's words and a strategy with no goal) goes between the counts and the goal to start with
    return " ".join(x for x in (head + (tail or "."), aim, start) if x)
def aim_sentence(outcome: str, tables: Mapping[str, Any], rows: Optional[List[Mapping[str, Any]]], today: Optional[date] = None) -> str:
    """The status reply's sentence on what the quest works toward, written by code: its outcome in the person's own words and, when the plan has a
    strategy no goal is linked to, that strategy by name ('The quest works toward "I finish a half marathon in under 2:15 by 14 March", and the plan's
    strategy "Build a weekly running base" has no goal linked to it yet.'). Measured live 2026-11-11 (runs 14 to 17): asked to say progress toward the
    outcome, the writer did on some turns and on others wrote nothing past the counts, or only "the first sentence is written for you". "" without an outcome."""
    text = " ".join(str(outcome or "").split()).replace('"', "'").rstrip(".")
    if not text:
        return ""
    idle = next((" ".join(str(row.get("name")).split()) for rid, row in (tables.get("solutions") or {}).items()
                 if isinstance(row, Mapping) and str(row.get("name") or "").strip()
                 and not any(str(g.get("spec_solution_id") or "") == str(rid) for g in rows or [])), "")
    left = time_left(text, today) if today else ""
    return (f"{AIM_HEAD} \"{text}\"" + (f", {left}" if left else "")
            + (f", and the plan's strategy \"{idle}\" has no goal linked to it yet" if idle else "") + ".")


MONTH_NAMES = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december")
_MONTH = "(" + "|".join(MONTH_NAMES) + ")"
OUTCOME_DAY = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)? " + _MONTH + r"\b(?:,? (\d{4}))?|\b" + _MONTH + r" (\d{1,2})(?:st|nd|rd|th)?\b(?:,? (\d{4}))?", re.I)


def outcome_day(outcome: str, today: date) -> Optional[date]:
    """The day an outcome names in its own words ("by 14 March", "on March 14, 2027"), or None when it names no day of a month ("by June" names none).
    A day with no year is the next one on or after ``today``."""
    m = OUTCOME_DAY.search(outcome or "")
    if not m:
        return None
    day, month, year = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(5), m.group(4), m.group(6))
    try:
        d = date(int(year) if year else today.year, MONTH_NAMES.index(month.lower()) + 1, int(day))
        if not year and d < today:
            d = d.replace(year=today.year + 1)
    except ValueError:  # no such day, or "29 February" with no year read after it in a leap year (next year has none)
        return None
    return d


def time_left(outcome: str, today: date) -> str:
    """How far off the day the outcome names is, counted by code ("17 weeks from today"), so a status says how much time the quest has without the writer
    counting: measured live 2026-11-11, "How is this quest going?" on an outcome dated 14 March never said how near it was. "" when it names no day or
    the day is past."""
    d = outcome_day(outcome, today)
    if d is None or d < today:
        return ""
    days = (d - today).days
    if days == 0:
        return "which is today"
    if days < 14:
        return "1 day from today" if days == 1 else f"{days} days from today"
    return f"{days // 7} weeks from today"


def next_step_lead(rows: List[Mapping[str, Any]], today: date, quest_name: str = "", outcome: str = "") -> str:
    """The first sentence of a reply to "What should I do next?", written by code: the ONE goal to do next and why it is first, from its dates alone
    ('In "Run my first half marathon", do "Book the race entry" next: it was due 8 November, 3 days ago, the longest overdue of its open goals.').
    Measured live 2026-11-11: "What should I do next?" and "How is this quest going?" got the same reply, word for word, on two of four accounts,
    because both opened with the goal counts. A next-step reply names no counts and no outcome: those answer how the quest is going."""
    name = " ".join(str(quest_name or "").split()).replace('"', "'")
    where = f"In \"{name}\", " if name else ""
    open_rows = [g for g in rows if not g.get("completed") and not g.get("abandoned") and g.get("title")]
    if not open_rows:
        toward = " ".join(str(outcome or "").split()).replace('"', "'").rstrip(".")
        return ((f"Every goal in \"{name}\" is done" if name else "Every goal of the quest is done")
                + (f", so the next step is to set the goal that brings \"{toward}\" closer." if toward else ", so the next step is to set its next goal."))
    overdue = sorted((g for g in open_rows if days_overdue(g, today)), key=lambda g: str(g.get("due")))
    coming = sorted((g for g in open_rows if g.get("due") and not days_overdue(g, today)), key=lambda g: str(g.get("due")))
    g = next_goal(rows, today) or open_rows[0]
    title = " ".join(str(g.get("title")).split()).replace('"', "'")
    head = (where[0].upper() + where[1:] if where else "") + (f"do \"{title}\" next" if where else f"Do \"{title}\" next")
    if overdue:
        late = days_overdue(g, today)
        why = f"it was due {said_date(g.get('due'))}, " + ("1 day" if late == 1 else f"{late} days") + " ago" + (", the longest overdue of its open goals" if len(overdue) > 1 else "")
    elif coming:
        why = f"it is due {said_date(g.get('due'))}" + (", the soonest of its open goals" if len(open_rows) > 1 else "")
    else:
        why = "none of its open goals has a due day yet"
    return f"{head}: {why}."


def follow_sentence(rows: Optional[List[Mapping[str, Any]]], today: date) -> str:
    """The goal after the one the lead says to start with, by name with its due day ('After that, "Long run of 12 km" is due 15 November.'), in the
    lead's own order (overdue oldest first, then soonest due, then undated). It closes a status reply whose writer added nothing of its own: measured
    live 2026-11-11, "What should I do next?" came back as the counts alone on two of four accounts, and a steered rewrite returned the counts again.
    "" when there is no second open goal."""
    open_rows = [g for g in rows or [] if not g.get("completed") and not g.get("abandoned") and g.get("title")]
    overdue = sorted((g for g in open_rows if days_overdue(g, today)), key=lambda g: str(g.get("due")))
    coming = sorted((g for g in open_rows if g.get("due") and not days_overdue(g, today)), key=lambda g: str(g.get("due")))
    order = overdue + coming + [g for g in open_rows if not g.get("due")]
    if len(order) < 2:
        return ""
    g = order[1]
    title = " ".join(str(g.get("title")).split()).replace('"', "'")
    return f"After that, \"{title}\" " + (f"is due {said_date(g.get('due'))}." if g.get("due") else "has no due day yet.")


ASK_KIND_PROMPT = ("A person asked this about their quest:\n\n{question}\n\nFirst: does it name one particular thing, person, supplier, purchase or item in the quest, "
                   "and ask about that (ABOUT)? A question about the next step of that one thing is ABOUT, not NEXT. Otherwise: does it ask what they should do next, first "
                   "or now across the quest (NEXT), for the list of their goals or what is on their plate or due (LIST), or how the quest is going, where it stands or how far "
                   "it has come (STATUS)? Answer with one word on the last line: ABOUT, NEXT, LIST or STATUS.")


def ask_kind(question: str, decide: Any, reported: bool = False) -> str:
    """What a status-shaped question asks, from one forced-choice cheap call: "about" (one particular thing in the quest: the reply answers that, with no
    opening, no counts and no advice the question did not ask for; measured 2026-12-15, "what is my next step for the wax supplier?" got the next goal of
    another part of the quest), "next" (what to do next, its own opening and directive), "list" (the goals
    themselves, "what are my open goals this week?", "what is on my plate today?") or "status" (how the quest is going). Measured live 2026-11-11: the
    request analyser's optional ``asks_next_step`` key, one of a dozen, was set for "How is this quest going?" and the status got the next-step reply.
    Measured in the browser 2026-11-19: "What are my open goals this week?" got the status lead (counts and the soonest goal) and never the list, and
    the turn stopped at its try limit. ``reported`` (that key) decides only when the call cannot be made or gives no kind word."""
    fallback = "next" if reported else "status"
    if decide is None or not str(question or "").strip():
        return fallback
    try:
        lines = [line.strip().upper() for line in str(decide(ASK_KIND_PROMPT.format(question=str(question).strip()[:600])) or "").splitlines() if line.strip()]
    except Exception as error:      # noqa: BLE001  the analyser's report stands
        log.info("next-step check not made: %s: %s", type(error).__name__, error)
        return fallback
    last = re.sub(r"[^A-Z]", "", lines[-1]) if lines else ""
    return {"NEXT": "next", "LIST": "list", "STATUS": "status", "ABOUT": "about"}.get(last, fallback)


PLAN_NEEDS_PERSON_PROMPT = ("A person asked for a plan of their coming days:\n\n{question}\n\nThe goals read for them:\n\n{goals}\n\n"
                            "Does a good plan depend on a fact only the person can say (the times of something they already do, who does what, a limit, a preference) "
                            "that the message does not give and the goals do not state? Answer with one word on the last line: YES or NO. Write no em dashes.")


def plan_turns_on_person(question: str, snapshot: Mapping[str, Any], decide: Any) -> bool:
    """Whether the plan asked for turns on a fact only the person holds that neither the message nor the goals read give, from one forced-choice cheap call
    (measured 2026-12-15: "plan my week around training and my kid's school runs" got a plan with assumed school-run times). True hands the turn to the
    planner, which reads the notes and the schedule and asks one question when they hold nothing; False (or a call that cannot be made) keeps the code-built plan."""
    if decide is None or not str(question or "").strip():
        return False
    try:
        lines = [line.strip().upper() for line in str(decide(PLAN_NEEDS_PERSON_PROMPT.format(question=str(question).strip()[:600], goals=str(snapshot.get("text") or "")[:2500])) or "").splitlines() if line.strip()]
    except Exception as error:      # noqa: BLE001  the code-built plan stands
        log.info("plan fact check not made: %s: %s", type(error).__name__, error)
        return False
    return bool(lines) and re.sub(r"[^A-Z]", "", lines[-1]) == "YES"


def asks_next_step(question: str, decide: Any, reported: bool = False) -> bool:
    """Whether a status-shaped question asks what to do next (``ask_kind`` is "next")."""
    return ask_kind(question, decide, reported) == "next"


def list_sentence(rows: List[Mapping[str, Any]], today: date) -> str:
    """The open goals named one by one, written by code, for a question that asks for the list: overdue first (oldest first), then by due date, then those
    with no date, at most ``OVERVIEW_MAX``. "" when no goal is open."""
    open_rows = [g for g in rows if not g.get("completed") and not g.get("abandoned") and g.get("title")]
    if not open_rows:
        return ""
    ordered = sorted(open_rows, key=lambda g: (not g.get("due"), str(g.get("due") or "")))
    def one(g: Mapping[str, Any]) -> str:
        title = " ".join(str(g.get("title")).split()).replace('"', "'")
        try:
            due = date.fromisoformat(str(g.get("due"))[:10]) if g.get("due") else None
        except ValueError:      # a malformed due day reads as no date, never a failed snapshot
            due = None
        if due is None:
            return f"\"{title}\" (no date)"
        return f"\"{title}\" (" + ("overdue, " if days_overdue(g, today) else "") + f"due {due.day} {due.strftime('%B')})"
    named = [one(g) for g in ordered[:OVERVIEW_MAX]]
    more = len(ordered) - len(named)
    body = named[0] if len(named) == 1 else ", ".join(named[:-1]) + (", " if more else " and ") + named[-1]
    return ("Your open goal is " if len(open_rows) == 1 else "Your open goals are ") + body + (f", and {more} more." if more else ".")


def said_finished(finished: str) -> str:
    return f"The person just said they finished this: {finished}. It is done, also where a goal for it is still open below: never tell them to do it."


def goals_said_done(question: str, rows: Optional[List[Mapping[str, Any]]], decide: Any) -> List[str]:
    """The titles of the open goals the person's own message says are finished (the hub's ``said_done`` over the quest's open goals)."""
    titles = [str(g["title"]) for g in rows or [] if not g.get("completed") and not g.get("abandoned") and g.get("title")]
    return [titles[n] for n in said_done(question, titles, decide)]


def next_goal(rows: Optional[List[Mapping[str, Any]]], today: date) -> Optional[Mapping[str, Any]]:
    """The one open goal to do next: the longest overdue, else the soonest due, else the first open goal. None when no goal is open."""
    open_rows = [g for g in rows or [] if not g.get("completed") and not g.get("abandoned") and g.get("title")]
    overdue = sorted((g for g in open_rows if days_overdue(g, today)), key=lambda g: str(g.get("due")))
    coming = sorted((g for g in open_rows if g.get("due") and not days_overdue(g, today)), key=lambda g: str(g.get("due")))
    return (overdue or coming or open_rows or [None])[0]


# The one sentence a status or next-step reply exists for, written by one narrow model call and checked by code. Measured live 2026-11-11: told in
# a long directive to give the first action or the progress toward the outcome, the reply writer restated the counts on every account, its sentences
# were cut as repeats, and "What should I do next?" ended as the code's opening and the goal after it, with no action at all.
INSIGHT_MAX_WORDS = 40
INSIGHT_TRIES = 3       # a sentence that fails a check is asked for once more (the model's wording varies turn to turn)
NO_DASHES = "Never use an em dash or an en dash."
NEXT_ACTION_PROMPT = (
    "A person's quest is named \"{quest}\"{toward}. The goal they will do now is \"{goal}\"{due}.\n{known}\n"
    "Write ONE sentence of at most 30 words telling them the first concrete action to take on that goal today: a specific step that does part of "
    "the goal itself, small enough to start within the hour, drawn from the goal's own words and the outcome's (never a step about the goal, such as "
    "bookmarking, planning or scheduling it). When what is known shows part of the goal already done, the step is the next part that is not done. Name only people, "
    "places, tools and things the text above names: when it does not say who or what, say it generally, and never suppose a customer, a contact, a supplier or an earlier "
    "event it does not state. Start with a verb. Name no date, deadline or day: they were just told them. Refer to the goal by a few of its words, "
    "never its full name in quotation marks. Name no other goal. Use no number, date or price that is not in the text above, no percentage, and never "
    "say that one thing depends on, blocks or unblocks another. No question and no offer. " + NO_DASHES + " Write only the sentence.")
PROGRESS_PROMPT = (
    "A person's quest is named \"{quest}\" and works toward \"{outcome}\"{left}.\nDone goals: {done}.\nOpen goals: {open}.\n{known}\n"
    "Write ONE sentence of at most 35 words saying how far the quest has come toward that outcome and the biggest piece still missing, in "
    "plain words a coach would say, using the current state and the notes when they are given as well as the goals. When nothing is done and nothing else is "
    "known, say what the first real progress toward the outcome will be. Refer to goals by a few of their "
    "words, never their full names in quotation marks. They were already told the goal counts, the time left and which goal is overdue or due "
    "soonest: say none of those again, and no due dates. Use no number, date or price that is not in the text above, no percentage, and "
    "never say that one thing depends on, blocks or unblocks another. No question and no offer. " + NO_DASHES + " Write only the sentence.")
FIRST_GOAL_PROMPT = (
    "A person just started a quest named \"{quest}\"{toward}, and it has no goals yet.\n\n"
    "Propose its first goal: concrete, small enough to finish this week, drawn from the outcome's own words. Write exactly two lines and nothing else.\n"
    "Line 1: the goal, at most 10 words, starting with a verb.\n"
    "Line 2: one sentence of at most 25 words on how finishing it moves the quest toward its outcome.\n"
    "Use no number, date or price that is not in the text above, and never the words depends, blocks or unblocks. No question and no offer. " + NO_DASHES)


def checked_sentence(text: str, allowed: str, max_words: int = INSIGHT_MAX_WORDS, min_words: int = 5) -> str:
    """One model-written sentence as a reply may carry it, or "" when it fails a check: no question, percentage, dependency claim or the word
    "snapshot"; between ``min_words`` and ``max_words`` words; every number in it is in ``allowed`` (the records the prompt gave). Dashes become commas."""
    s = " ".join(str(text or "").split()).strip().strip('"\u201c\u201d').strip()
    s = re.sub(r"\s*[\u2014\u2013]\s*", ", ", s)
    why = ("empty" if not s else "a question, percentage, dependency claim or offer"
           if "?" in s or "%" in s or re.search(r"\bpercent|\bdepend|\bblock|\bunblock|\bsnapshot\b|\bI can\b|\blet me\b", s, re.I)
           else f"{len(s.split())} words" if not (min_words <= len(s.split()) <= max_words)
           else "a figure in no record" if not set(LEAD_NUMBER.findall(s)) <= set(LEAD_NUMBER.findall(allowed or "")) else "")
    if why:
        turn_log.info("Status insight sentence dropped (%s): %r", why, s[:300])
        return ""
    s = s[0].upper() + s[1:]
    return s if re.search(r"[.!][\"\u201d)]*$", s) else s + "."


def said_lines(text: str) -> List[str]:
    """A model reply's non-empty lines, list marks and "Line 1:" labels taken off."""
    out = []
    for line in str(text or "").splitlines():
        line = re.sub(r"^\s*(?:[-*\u2022]|\d+[.)]|line \d+\s*:)\s*", "", line, flags=re.I).strip().strip("*").strip()
        if line:
            out.append(line)
    return out


def insight(decide: Any, quest_name: str, outcome: str, rows: Optional[List[Mapping[str, Any]]], today: date, next_step: bool = False, held: str = "") -> str:
    """The sentence a status or next-step reply exists for, from one narrow model call, checked by ``checked_sentence``: for "What should I do next?" the
    first concrete action on the goal the opening names; for "How is this quest going?" how far the done goals take the quest toward its outcome; for a
    quest with no goals, a proposed first goal in bold and how it moves the outcome. "" when there is no call to make, it fails, or its text fails a check
    (the reply then closes on the goal after, as before)."""
    if decide is None or rows is None:
        return ""
    name = " ".join(str(quest_name or "").split()).replace('"', "'")
    aim = " ".join(str(outcome or "").split()).replace('"', "'").rstrip(".")
    toward = f" and works toward \"{aim}\"" if aim else ""
    # the numbers a sentence may hold: those of the records the prompt gave (never the prompt's own word limits)
    facts = " ".join([name, aim, held] + [f"{g.get('title')} {said_date(g.get('due')) if g.get('due') else ''}" for g in rows or []])
    try:
        if not rows:
            if not name:
                return ""
            prompt = FIRST_GOAL_PROMPT.format(quest=name, toward=toward)
            for _ in range(INSIGHT_TRIES):
                lines = said_lines(decide(prompt))
                goal = checked_sentence(lines[-2], facts, max_words=12, min_words=2).rstrip(".") if len(lines) >= 2 else ""
                why = checked_sentence(lines[-1], facts, max_words=30) if goal else ""
                if goal and why:
                    return f"A first goal to set: **{goal}.** {why}"
            return ""
        if next_step:
            g = next_goal(rows, today)
            if g is None:
                return ""
            title = " ".join(str(g.get("title")).split()).replace('"', "'")
            due = f", due {said_date(g.get('due'))}" if g.get("due") else ""
            prompt = NEXT_ACTION_PROMPT.format(quest=name or "this quest", toward=toward, goal=title, due=due,
                                               known=f"What is known about the quest now:\n{held}\n" if held else "")
            for _ in range(INSIGHT_TRIES):
                got = said_lines(decide(prompt))
                # numbers only from the goal's own name ("12 km", "ten pieces") and what is known, which the snapshot shows the reply check too: measured live 2026-11-11, "select an event that falls before
                # 14 March" (the race IS on 14 March) was removed by the reply check and the reply was left with no action
                said = checked_sentence(without_goal_name(got[-1], title), title + " " + held) if got else ""
                if said:
                    return said
            return ""
        if not aim:
            return ""
        done = [" ".join(str(g.get("title")).split()) for g in rows if g.get("completed") and g.get("title")][:6]
        open_rows = [g for g in rows if not g.get("completed") and not g.get("abandoned") and g.get("title")]
        open_rows.sort(key=lambda g: (g.get("due") is None, str(g.get("due") or "")))
        left = time_left(aim, today)
        prompt = PROGRESS_PROMPT.format(quest=name or "this quest", outcome=aim, left=f" ({left})" if left else "",
                                        done="; ".join(done) or "none yet", known=(f"What else is known about the quest now: {held}\n" if held else ""),
                                        open="; ".join(" ".join(str(g.get("title")).split()) + (f" (due {said_date(g.get('due'))})" if g.get("due") else "")
                                                       for g in open_rows[:8]) or "none")
        for _ in range(INSIGHT_TRIES):
            got = said_lines(decide(prompt))
            said = checked_sentence(without_count_clause(got[-1], rows), facts + " " + left) if got else ""
            if said:
                return said
        return ""
    except Exception as error:      # noqa: BLE001  the sentence is an addition; the reply stands without it
        turn_log.info("Status insight not written: %s: %s", type(error).__name__, error)
        return ""


def without_count_clause(sentence: str, rows: List[Mapping[str, Any]]) -> str:
    """The progress sentence without a clause that only says the goal counts the opening gave ("None of the 2 goals in ... is done yet, and 1 is
    overdue, so the first real progress will be ...", measured live 2026-11-11 on two of four accounts): the clauses before ", so" or "; " that talk of
    goals being done or overdue with no number but the counts are cut, and what is left starts the sentence."""
    total = len(rows or [])
    done = sum(1 for g in rows or [] if g.get("completed"))
    late = sum(1 for g in rows or [] if not g.get("completed") and days_overdue(g, person_today()))
    held = {str(total), str(done), str(late), str(total - done)}
    if done == 0:
        held.add("0")
    parts = re.split(r"(,\s+so\s+|;\s+)", str(sentence or ""), maxsplit=1)
    if len(parts) == 3 and restates_goal_counts(parts[0], held):
        rest = parts[2].strip()
        return rest[0].upper() + rest[1:] if rest else sentence
    return sentence


def without_goal_name(sentence: str, title: str) -> str:
    """The action sentence without the goal's full quoted name, which the opening already said: what follows a colon after it ('Start the overdue "Book the
    race entry" goal today: open the race's registration page ...', measured live 2026-11-11), else the name with its quotation marks taken off."""
    s = str(sentence or "")
    quoted = re.search(r"[\"\u201c]" + re.escape(title) + r"[\"\u201d]", s, re.I)
    if not quoted:
        return s
    after = s[quoted.end():]
    if ":" in after:
        rest = after.split(":", 1)[1].strip()
        if len(rest.split()) >= 5:
            return rest[0].upper() + rest[1:]
    return s[:quoted.start()] + title[0].lower() + title[1:] + s[quoted.end():]


def with_insight(insight_text: str, follow: str) -> str:
    """What follows a status or next-step opening when ``insight`` wrote its sentence: that sentence, then the goal after (``follow``) unless the
    sentence already names it. The reply writer's own text is not used then: it restated the opening on every account measured (2026-11-11)."""
    named = LEAD_TITLE.search(follow or "")
    if follow and named and named.group(1).lower() in (insight_text or "").lower():
        return insight_text
    return " ".join(x for x in (insight_text, follow) if x).strip()


NO_GOALS_STEP = "A good first step is to add one small goal for this week that starts it."


def no_goals_lead(quest_name: str = "", plan: bool = False, outcome: str = "", next_step: bool = False, started: str = "",
                  today: Optional[date] = None) -> str:
    """The first sentence for a quest with no goals at all, written by code so it always names the quest: measured live 2026-11-11, "What should I do
    next?" on such a quest opened "This quest has no goals yet" and never said which quest. A plan's says that the lines under it are proposals, so no
    line has to carry the word (a writer asked to mark each one wrote "Here are three proposed first goals, each one for this period:" and
    "1. Proposal, Wednesday 11 November: ..."). "" without a name: the writer says it then."""
    name = " ".join(str(quest_name or "").split()).replace('"', "'")
    if not name:
        return ""
    # Not a plan: the sentence says a first goal follows, so the writer proposes one instead of asking the person for details (measured live
    # 2026-11-11: "What should I do next?" answered "Which piece do you want to learn, and how many days a week can you practice?").
    if plan:
        return f"\"{name}\" has no goals yet, so here are proposed first goals for this week."
    # The outcome is said by code too: "How is this quest going?" on a quest with only a name is answered by what it works toward and a first step.
    toward = " ".join(str(outcome or "").split()).replace('"', "'").rstrip(".")
    # It promises nothing the writer must deliver: measured live 2026-11-11 (run 22), "so here is a proposed first goal" stood alone when the writer's
    # step was cut. The proposal is the writer's (a first goal in bold), asked for by the status directive.
    # The first step is said by code too (run 24: the writer's own step was cut on two of three prompts, leaving only "has no goals yet"): a small goal
    # for this week is always a valid first move, and it names no fact the records do not hold.
    aim = f" It works toward \"{toward}\"." if toward else ""
    if next_step:
        return f"\"{name}\" has no goals yet, so the next step is to set its first one, small enough to finish this week." + aim
    # "How is this quest going?" says how long it has run with nothing to measure yet (the quest's own start day), then the outcome.
    day = started_day(started, today) if today else ""
    return (f"\"{name}\" was started {day} and has no goals yet, so there is no progress to measure." if day
            else f"\"{name}\" has no goals yet, so there is no progress to measure.") + aim + " " + NO_GOALS_STEP


def started_day(started: str, today: date) -> str:
    """The day a quest was started as a person says it ("today", "on 2 November"), from its record's ISO timestamp; "" when it holds none."""
    try:
        d = date.fromisoformat(person_day(started))
    except ValueError:
        return ""
    if d > today:
        return ""
    return "today" if d == today else "yesterday" if (today - d).days == 1 else f"on {d.day} {d.strftime('%B')}"


def plan_lead(open_rows: List[Mapping[str, Any]], today: date, window_days: int = OVERVIEW_WINDOW_DAYS, across: int = 0, quest_name: str = "") -> str:
    """A plan reply's first sentence, written by code from the open goals: how many are overdue and how many more fall due in the period ("As of 11 November,
    8 open goals are overdue, and 1 more is due by 18 November."). ``across`` (the number of quests, for a plan over the asker's quests together) names
    the quests. Measured 2026-11-11: written by the model, the count was wrong ("Five goals are overdue" with eight laid out) or cut with the opening.
    "" when there is no open goal."""
    if not open_rows:
        return ""
    last = today + timedelta(days=max(0, window_days))
    late = sum(1 for g in open_rows if days_overdue(g, today))
    due = sum(1 for g in open_rows if g.get("due") and today.isoformat() <= str(g.get("due"))[:10] <= last.isoformat())
    name = " ".join(str(quest_name or "").split()).replace('"', "'")
    where = f" across your {across} quests" if across > 1 else (f" in \"{name}\"" if name else "")       # ``quest_name``: the plan names its quest (see lead_sentence)
    first = (f"no open goal{where} is overdue" if late == 0 else f"1 open goal{where} is overdue" if late == 1 else f"{late} open goals{where} are overdue")
    more = "more " if late else ""
    # "nothing else", not "none more" (read live 2026-11-11: "1 open goal ... is overdue, and none more is due by 18 November")
    second = (f"{'nothing else' if late else 'none'} is due by {last.day} {last.strftime('%B')}" if due == 0 else
              f"1 {more}is due by {last.day} {last.strftime('%B')}" if due == 1 else f"{due} {more}are due by {last.day} {last.strftime('%B')}")
    return f"As of {today.day} {today.strftime('%B')}, {first}, and {second}."


def ladder(tables: Mapping[str, Any]) -> Dict[str, int]:
    """``{solution id: rank}`` in the order the quest's solution records list them (the plan's own priority order)."""
    return {rid: i for i, rid in enumerate((tables.get("solutions") or {}))}


def priorities(registry: Any, quest_id: str, tables: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    """The open goals that are a keyed next step or are linked to a solution of the plan, in ladder order then soonest due; at most ``PRIORITY_MAX``."""
    from quest_ai_runner.body.hands.quest_operations.goal_links import is_keyed_next_step
    rows = goal_rows(registry, quest_id, open_only=True) + goal_rows(registry, quest_id, open_only=True, text_contains="next step")
    seen, kept = set(), []
    for g in rows:
        key = str(g.get("id"))
        if key in seen or g.get("completed") or g.get("abandoned"):
            continue
        seen.add(key)
        if g.get("spec_solution_id") or is_keyed_next_step(g.get("title")):
            kept.append(g)
    rank = ladder(tables)
    kept.sort(key=lambda g: (rank.get(str(g.get("spec_solution_id") or ""), len(rank)), g.get("due") is None, str(g.get("due") or "")))
    return kept[:PRIORITY_MAX]


def collapse_carried(rows: List[Mapping[str, Any]]) -> List[Mapping[str, Any]]:
    """The goals as a person counts them: a goal Quest carried over to a later week is ONE goal, not one per week. Open rows with the same title (case and
    spacing aside) collapse to the one with the latest due day, which also carries ``carried_from`` (the earliest due day, when it differs). Done and set-aside
    rows, rows with no title and rows with no due day are left as they are. Measured 2026-11-11 on a four-goal quest: the status said "7 goals, 2 overdue" and
    listed "Run one tempo session per week" twice, once per week it had been carried through."""
    latest: Dict[str, Mapping[str, Any]] = {}
    earliest: Dict[str, str] = {}
    for g in rows:
        key = " ".join(str(g.get("title") or "").split()).casefold()
        due = str(g.get("due") or "")[:10]
        if g.get("completed") or g.get("abandoned") or not key or not due:
            continue
        if key not in latest or due > str(latest[key].get("due"))[:10]:
            latest[key] = g
        if key not in earliest or due < earliest[key]:
            earliest[key] = due
    out: List[Mapping[str, Any]] = []
    for g in rows:
        key = " ".join(str(g.get("title") or "").split()).casefold()
        if key in latest and not g.get("completed") and not g.get("abandoned") and str(g.get("due") or ""):
            if g is not latest[key]:
                continue
            first = earliest[key]
            out.append(dict(g, carried_from=first) if first < str(g.get("due"))[:10] else g)
        else:
            out.append(g)
    return out


def days_overdue(g: Mapping[str, Any], today: Optional[date]) -> int:
    """Whole days a goal is past its due day as of ``today`` (0 when it is not overdue, has no date, or ``today`` is not given)."""
    try:
        return max(0, (today - date.fromisoformat(str(g.get("due"))[:10])).days) if today and g.get("due") else 0
    except ValueError:
        return 0


def goal_line(g: Mapping[str, Any], today: Optional[date] = None) -> str:
    """One goal as the snapshot lists it. With ``today``, an overdue goal also carries how many days late it is: a reply that says "10 days overdue" then states
    a figure the turn read (measured 2026-11-11: computed by the writer, the figure was in no evidence and the reply check cut the whole sentence with its date)."""
    value = milestone_cue.value_line_of(str(g.get("text") or ""))
    owner = g.get("assignee_name") or ""
    late = days_overdue(g, today)
    return (f"- {g.get('title')} (due {said_date(g.get('due')) if g.get('due') else 'no date'}" + (f"; {late} days overdue" if late else "") + (f"; owner {owner}" if owner else "")
            + (f"; carried over from {g.get('carried_from')}" if g.get("carried_from") else "")
            + (f"; {value}" if value else "") + ")")


ABOUT_PROMPT = ("A person asked this in their quest's chat:\n\n{question}\n\nThese are milestones of the quest:\n{listing}\n\nIs the question about where one of these "
                "milestones stands? First write one short line saying what the question is about, without any id. Then, on the last line, write only that milestone's id "
                "exactly as listed, or NONE when it asks about none of them in particular.")


def milestone_asked_about(tables: Mapping[str, Any], question: str, decide: Any) -> Optional[str]:
    """The milestone a status question is about, from the model-free candidates and one cheap judgment read from its last line; None when none is."""
    ids = [rid for rid in milestone_cue.candidates(tables, question) if rid in dict(milestone_cue.solutions_of(tables))]
    if not ids or decide is None:
        return None
    solutions = dict(milestone_cue.solutions_of(tables))
    listing = "\n".join(f"{rid}: {solutions[rid].get('name')} | done when: {milestone_cue.clip(solutions[rid].get('milestones'), milestone_cue.VALUE_CHARS)}" for rid in ids)
    lines = [line for line in str(decide(ABOUT_PROMPT.format(question=str(question).strip()[:1500], listing=listing)) or "").splitlines() if line.strip()]
    settled, chosen = milestone_cue.judged_option(lines[-1] if lines else "", ids, {rid: str(solutions[rid].get("name") or "") for rid in ids})
    return chosen if settled else None


def milestone_part(registry: Any, quest_id: str, tables: Mapping[str, Any], rid: str) -> str:
    """The milestone a status question is about, as its records hold it (the metric record's dated text, which carries what blocks it, and the owners its text names),
    with its open next-step goals (due day, owner, value line)."""
    row = dict(milestone_cue.solutions_of(tables)).get(rid) or {}
    steps = [g for g in milestone_cue.linked_goals(goal_rows(registry, quest_id, open_only=True), rid) if not g.get("completed") and not g.get("abandoned")]
    text = "The milestone the question is about, as its records hold it:\n" + milestone_cue.records_read(tables, rid, row)
    return text + ("\nIts open next steps:\n" + "\n".join(goal_line(g) for g in steps) if steps else "\nIt has no open next-step goal.")


STRATEGY_MAX = 6


def outcome_part(outcome: str, tables: Mapping[str, Any], rows: Optional[List[Mapping[str, Any]]]) -> str:
    """What the quest works toward, so a status says progress toward it and not only the goal counts: the outcome in the person's words, and the
    strategies of the quest's plan in its order, each with how many goals are linked to it and how many of those are done. Measured live
    2026-11-11: "How is this quest going?" on a quest with an outcome dated 14 March and a strategy answered with the counts and the overdue goal
    only, never how far the quest had come toward finishing the race. "" when the quest has neither."""
    lines: List[str] = []
    text = " ".join(str(outcome or "").split())
    if text:
        lines.append(f"The outcome this quest works toward, in the person's own words: \"{text}\".")
    strategies = [(rid, row) for rid, row in (tables.get("solutions") or {}).items() if isinstance(row, Mapping) and str(row.get("name") or "").strip()]
    if strategies:
        out = []
        for rid, row in strategies[:STRATEGY_MAX]:
            linked = [g for g in rows or [] if str(g.get("spec_solution_id") or "") == str(rid)]
            done = sum(1 for g in linked if g.get("completed"))
            approach = " ".join(str(row.get("approach") or row.get("description") or "").split())[:160]
            out.append(f"- {' '.join(str(row.get('name')).split())}" + (f" ({approach})" if approach else "")
                       + (f": {len(linked)} goal" + ("" if len(linked) == 1 else "s") + f" linked, {done} done" if linked else ": no goal is linked to it yet"))
        lines.append("Strategies on the quest's plan, in its order:\n" + "\n".join(out))
    return "\n".join(lines)


def snapshot_records(quest_id: str, quest_name: str, rows: Optional[List[Mapping[str, Any]]], outcome: str = "",
                     tables: Optional[Mapping[str, Any]] = None) -> List[Dict[str, str]]:
    """The records the snapshot read, as the work trail names them (``{"ref", "label", "kind"}``): the quest by its name, its outcome in the
    person's words (kind ``outcome``), each strategy of its plan by name (kind ``strategy``, at most ``STRATEGY_MAX``, as ``outcome_part`` reads
    them), then each goal by its title. The trail shows only those the finished reply draws on. Measured live 2026-11-11: a status answer read every
    goal of the quest in code and its reply showed no "See context I used" at all; then, once it did, the panel listed the quest and its goals but
    not the outcome and strategy the answer quoted, so nothing showed which parts of the quest's structure the answer was built on."""
    out = [{"ref": str(quest_id), "label": " ".join(str(quest_name or "").split()), "kind": "quest"}] if quest_name else []
    aim = " ".join(str(outcome or "").split())
    if aim:
        out.append({"ref": f"{quest_id}#outcome", "label": aim, "kind": "outcome"})
    strategies = [(rid, row) for rid, row in ((tables or {}).get("solutions") or {}).items() if isinstance(row, Mapping) and str(row.get("name") or "").strip()]
    for rid, row in strategies[:STRATEGY_MAX]:
        out.append({"ref": str(rid), "label": " ".join(str(row.get("name")).split()), "kind": "strategy"})
    for g in rows or []:
        if g.get("id") and g.get("title"):
            out.append({"ref": str(g.get("id")), "label": " ".join(str(g.get("title")).split()), "kind": "goal"})
    return out


STATE_LABEL = re.compile(r"^\s*Current state:\s*(.*)$", re.I)
STATE_MAX_CHARS = 500


def quest_state_lines(context: str) -> str:
    """The quest's own "Current state" as the turn's context states it (the line, or the line after a label that stands alone), clipped; "" when the context has
    none. A status reply says where the quest stands from this as well as from its goals: it was in the context and the one-sentence read never saw it
    (measured 2026-12-15, "give me a read on how this quest stands" never used the quest's best time or its injury)."""
    lines = str(context or "").splitlines()
    for i, line in enumerate(lines):
        m = STATE_LABEL.match(line)
        if m:
            text = m.group(1).strip() or next((x.strip() for x in lines[i + 1:i + 4] if x.strip()), "")
            return ("Current state: " + " ".join(text.split()))[:STATE_MAX_CHARS] if text else ""
    return ""


def about_goals(rows: Optional[List[Mapping[str, Any]]], question: str, today: date) -> str:
    """The goals a question about one particular thing is about: those whose title or text shares a content word with the question (the person's own words read
    against the records, to choose what to SHOW), each with its state and due day. The quest's other goals are not shown, only how many there are, so a reply
    answers the question and offers none of them (measured 2026-12-15: "what is my next step for the wax supplier?" was answered with the photo goal's step)."""
    from quest_ai_runner.world.tools.tool_guards import content_words
    words = content_words(question)
    shown = [g for g in rows or [] if words & content_words(f"{g.get('title') or ''} {g.get('text') or ''}")]
    lines = [f"- {g.get('title')} ({'done' if g.get('completed') else 'abandoned' if g.get('abandoned') else 'open'}" + (f", due {said_date(g.get('due'))}" if g.get("due") else "") + ")"
             for g in shown[:6]]
    other = len(rows or []) - len(shown)
    head = "Goals of this quest that the question is about:\n" + "\n".join(lines) if lines else "No goal of this quest matches what the question is about."
    return head + (f"\n({other} other goal{'s' if other != 1 else ''} of the quest {'are' if other != 1 else 'is'} not about it and not shown; do not offer {'them' if other != 1 else 'it'}.)" if other > 0 else "")


def recent_notes(registry: Any, quest_id: str, limit: int = 6) -> str:
    """The quest's newest notes as the notes read gives them (one code read, no model call); "" when the lane has no such read or it returns nothing. A status
    reply states where the quest stands from its notes as well as its goals, and the notes are read here once so no later planner step repeats the read."""
    if registry is None or not quest_id or registry.get("list_quest_notes") is None:
        return ""
    try:
        from quest_ai_runner.world.tools.tools import ToolContext
        result = registry.invoke("list_quest_notes", {"quest_id": quest_id, "limit": limit}, ToolContext(quest_id=quest_id))
        return str(result.text or "").strip() if result.ok else ""
    except Exception as error:      # noqa: BLE001  the notes are an addition; the snapshot stands without them
        log.info("status snapshot: notes not read: %s: %s", type(error).__name__, error)
        return ""


def build(registry: Any, quest_id: str, asker_user_id: str = "", own: bool = False, question: str = "", decide: Any = None,
          window_days: int = OVERVIEW_WINDOW_DAYS, plan: bool = False, today: Optional[date] = None, quest_title: str = "",
          quest_name: str = "", quest_outcome: str = "", next_step: bool = False, started: str = "",
          list_goals: bool = False, bare: bool = False, held: str = "", one_day: bool = False, recorded: str = "",
          finished: str = "", match: Any = None) -> Optional[Dict[str, Any]]:
    """The snapshot as one gathered read (locator ``status_snapshot``), or None when no part could be read. With ``question`` and ``decide``, a question about one
    milestone also gets that milestone's records (what blocks it, who owns it, its next step and date). ``plan`` (a request to lay out a coming period, ``window_days``
    long) adds the open goals with no date to the goals at a glance. ``quest_title`` (its name and outcome, ``quest_label``) heads the snapshot, so the reply
    names the quest by name: without it a quest with no name was written as its id (measured 2026-11-11). ``one_day`` (the period is a single day) makes the period
    today alone and states no counts line. ``recorded`` (for a next step) is what the quest's logs and open asks hold, so the step starts from what is already done and
    supposes nothing. ``finished`` is what the person just said they finished, in their words, and ``match`` the model that tells which open goals those are: a goal they
    have done is never the one to do next, though nobody has ticked it. Never raises."""
    if registry is None or not quest_id:
        return None
    window_days = 0 if (plan and one_day) else window_days
    try:
        today = today or person_today()
        parts: List[str] = []
        tables: Mapping[str, Any] = {}
        try:
            tables, _ = milestone_cue.read_through(registry, quest_id)
        except milestone_cue.LaneGap:
            tables = {}
        if tables and question:
            try:
                about = milestone_asked_about(tables, question, decide)
                if about:
                    parts.append(milestone_part(registry, quest_id, tables, about))
            except Exception as error:      # noqa: BLE001  the milestone part is an addition; the rest of the snapshot stands
                log.info("status snapshot: the milestone part was not read: %s: %s", type(error).__name__, error)
        measure = status_reading.observation(registry, quest_id)
        if measure is not None:
            parts.append(measure["text"])
        active = priorities(registry, quest_id, tables)
        everything = all_goal_rows(registry, quest_id)
        if everything is not None:
            everything = collapse_carried(everything)
        gone = set(goals_said_done(finished or question, everything, match or decide)) if (next_step or plan) else set()
        if gone:
            everything = [dict(g, completed=True) if str(g.get("title")) in gone else g for g in everything or []]      # standards-waive: bounded-model-context marks rows in code, no prompt is built here
            active = [g for g in active if str(g.get("title")) not in gone]
            parts.append("The person's message says these are done, though their goals are still open in the quest: " + "; ".join(f'"{t}"' for t in sorted(gone))
                         + ". Take them as done: never tell the person to do them.")
        elif finished:
            parts.append(said_finished(finished))
        if active:
            parts.append("Active priorities, most important first:\n" + "\n".join(goal_line(g, today) for g in active))
        lead = ""
        if bare:
            parts = [about_goals(everything, question, today)]      # only the goals the question is about: the others are not shown, so none is offered unasked
        aim = "" if bare else outcome_part(quest_outcome, tables, everything)
        if aim:
            parts.append(aim)
        said_aim = aim_sentence(quest_outcome, tables, everything, today) if not plan else ""
        if everything is not None and not bare:
            parts.append(overview(list(everything), today, window_days, plan=plan))
            open_rows = [g for g in everything if not g.get("completed") and not g.get("abandoned")]
            lead = (("" if one_day else plan_lead(open_rows, today, window_days, quest_name=quest_name) if everything else no_goals_lead(quest_name, plan=True)) if plan
                    else lead_sentence(list(everything), today, quest_name=quest_name, aim=said_aim, next_step=next_step, started=started))
            if list_goals and not plan and not next_step and everything:
                # The list is the answer to a question that asks for it, so code names every open goal after the counts (see ``ask_kind``).
                lead = " ".join(x for x in (lead, list_sentence(list(everything), today)) if x)
        notes = "" if plan else recent_notes(registry, quest_id)      # a question about one thing is often answered only by a note (a date someone gave)
        if notes:
            parts.append("The quest's newest notes:\n" + notes)
        recorded = str(recorded or "").strip() if (next_step and not plan) else ""
        if recorded:
            parts.append("What the quest's own records hold:\n" + recorded)
        if own and asker_user_id:
            mine = [g for g in goal_rows(registry, quest_id, open_only=True, assignee_user_id=asker_user_id) if not g.get("completed") and not g.get("abandoned")][:OWN_MAX]
            if mine:
                parts.append("The asker's own open goals on this quest, soonest due first (overdue ones lead):\n" + "\n".join(goal_line(g, today) for g in mine))
        if not parts:
            return None
        # The name apart from the outcome: given "Learn to play the cello (I play a simple piece on the cello)" as "this name", a reply called the quest
        # by its outcome (measured live 2026-11-11).
        name = " ".join(str(quest_name or "").split())
        named = (f"The quest is named \"{name}\" (name and outcome: {quest_title.strip() or name}). Call it \"{name}\", never by its outcome or its "
                 "id.\n\n" if name else f"The quest: {quest_title.strip()} (call it by this name; never write its id).\n\n" if quest_title.strip() else "")
        # Said as what the person was already told, not as "an opening written by code": told about an opening, writers wrote about it ("The opening
        # line above already names your next step", "The first sentence is written for you", measured live 2026-11-11).
        opening = (f"THE PERSON HAS ALREADY BEEN TOLD, word for word: \"{lead}\" Continue straight on from it. Never repeat it or any of its counts, "
                   "the outcome it quotes, the strategy it names, the goal it names, or that the quest has no goals, and never mention that "
                   "anything was said before.\n\n" if (lead and not bare) else "")
        if bare:
            lead = ""      # a question about one thing is answered about that thing: no counts, no goal after, no advice it did not ask for
        known = "\n".join(x for x in (str(held or "").strip(), notes, recorded) if x)
        said = insight(decide, quest_name, quest_outcome, list(everything) if everything is not None else None, today, next_step=next_step, held=known) if not (plan or bare) else ""
        if said and not everything:
            lead = lead.replace(" " + NO_GOALS_STEP, "")      # the proposed first goal says it, concretely
        asked = ("THE PERSON ASKED WHAT TO DO NEXT: the goal to do now is the one they were told. Say how to start it today, not how the quest is going.\n\n"
                 if next_step and not plan else "")
        return {"kind": "query", "locator": LOCATOR, "text": (PLAN_HEAD if plan else HEAD) + ":\n\n" + named + opening + asked + "\n\n".join(parts), "lead": lead,
                "next_step": bool(next_step and not plan), "insight": said,
                "follow": "" if (plan or bare) else follow_sentence(everything, today), "records": snapshot_records(quest_id, quest_name, everything, quest_outcome, tables),
                "stems": record_words([quest_name, quest_outcome] + [g.get("title") for g in everything or []]),
                "layout": day_layout([g for g in everything or [] if not g.get("completed") and not g.get("abandoned")], today, window_days) if plan else ""}
    except Exception as error:      # noqa: BLE001  a snapshot is an addition; its failure never stops the turn
        log.info("status snapshot not built: %s: %s", type(error).__name__, error)
        return None


def portfolio(registry: Any, quests: List[Mapping[str, str]], plan: bool = False, window_days: int = OVERVIEW_WINDOW_DAYS, one_day: bool = False,      # standards-waive: logic-in-its-layer reads quests, goals and notes through Quest's own tools
              next_step: bool = False, ask_one: bool = True, finished: str = "") -> Optional[Dict[str, Any]]:
    """The asker's quests together as one gathered read (locator ``status_snapshot``): per quest (at most ``PORTFOLIO_QUESTS``) its outcome and its open goals, soonest due
    first (at most ``PORTFOLIO_GOALS``), each with its due day, owner and value line. ``quests`` is ``reachable_quests``. None when no quest has an open goal to show.
    With ``plan`` (a request to lay out a coming period in a chat with no quest open) it is a planning snapshot that also lists the days of the period.
    With ``one_day`` (the period is a single day) the period is today alone, with no counts line and no day layout: the goals are listed with their due days for the
    writer to place only where they fit.
    With ``next_step`` ("what should I do first?") each quest also gives its newest notes, where the dated facts that decide an order are kept (a booking window, a moved
    deadline, an order that slipped); ``ask_one`` False keeps the notes and leaves out the order to name one thing, for any other question. ``finished`` is what the person just said they finished. Never raises."""
    if registry is None or not quests:
        return None
    window_days = 0 if (plan and one_day) else window_days
    try:
        blocks: List[str] = [said_finished(finished)] if finished else []
        today = person_today()
        notes: Dict[str, str] = {}
        if next_step and not plan:
            shown = [str(q.get("quest_id") or "") for q in quests[:PORTFOLIO_QUESTS] if q.get("quest_id")]
            with ScopedThreadPoolExecutor(max_workers=max(1, len(shown))) as pool:
                notes = dict(zip(shown, pool.map(lambda q: recent_notes(registry, q, PORTFOLIO_NOTES), shown)))
        every: List[Mapping[str, Any]] = []      # every quest's open goals, each title carrying its quest, for a plan's day layout
        for quest in quests[:PORTFOLIO_QUESTS]:
            quest_id = str(quest.get("quest_id") or "")
            if not quest_id:
                continue
            rows = [g for g in goal_rows(registry, quest_id, open_only=True) if not g.get("completed") and not g.get("abandoned")]
            rows.sort(key=lambda g: (g.get("due") is None, str(g.get("due") or "")))
            title = str(quest.get("title") or "").strip() or "Untitled quest"
            every.extend(dict(g, title=f"{g.get('title')} [{title}]") for g in rows)
            if rows:
                # The quest's own counts, dated, so a reply that says "7 overdue as of 11 November" states what the turn read (measured 2026-11-11: with no
                # counts the writer counted for itself, and the date check cut the sentence and the goals' dates with it).
                late = sum(1 for g in rows if days_overdue(g, today))
                counts = f"{len(rows)} open goal" + ("" if len(rows) == 1 else "s") + f" as of {today.isoformat()}, {late} of them overdue."
                blocks.append(f"Quest: {title}\n{counts}\n" + "\n".join(goal_line(g, today) for g in rows[:PORTFOLIO_GOALS]) + (f"\n(and {len(rows) - PORTFOLIO_GOALS} more open goals)" if len(rows) > PORTFOLIO_GOALS else ""))
            else:
                blocks.append(f"Quest: {title}\nNo open goals.")
            if next_step and not plan and quest.get("stands"):
                blocks[-1] += f"\nWhere it stands, as last written on the quest (a newer note wins; a cap or limit here still holds): {quest['stands']}"
            if notes.get(quest_id):
                blocks[-1] += "\nNewest notes:\n" + notes[quest_id]
        if not every:
            return None
        lead = ""
        if plan and one_day:
            blocks.append(f"Today is {today.isoformat()}. The period asked about is one day: {said_day(today)}.")
        elif plan:
            lead = plan_lead(every, today, window_days, across=len({str(g.get("title")).rsplit(" [", 1)[-1] for g in every}))
            days = [today + timedelta(days=n) for n in range(max(0, window_days) + 1)]
            blocks.append(f"Today is {today.isoformat()}. The days of this period: " + ", ".join(said_day(d) for d in days) + ".")
            # Measured 2026-11-11: shown six goals a quest, the writer said it could "only see the first six" and laid out no week. The layout is placed by
            # code from every open goal of every quest, the quest in brackets after each goal.
            layout = day_layout(every, today, window_days)
            if layout:
                blocks.append("Day layout across these quests, worked out by code from all their open goals (every overdue goal and every goal due in the period "
                              f"has a day, on or before its due day, at most {PLAN_PER_DAY} a day while there is room; the quest is in brackets after each goal; "
                              "write the plan from this layout, keeping each goal on its day and naming its quest):\n" + layout)
        else:
            blocks.append(f"Today is {today.isoformat()}.")
        opening = (f"THE PERSON HAS ALREADY BEEN TOLD, word for word: \"{lead}\" Continue straight on from it: never repeat its counts, and never "
                   "mention that anything was said before.\n\n" if lead else "")
        return {"kind": "query", "locator": LOCATOR, "text": (PORTFOLIO_PLAN_HEAD if plan else PORTFOLIO_NEXT_HEAD if next_step and ask_one else PORTFOLIO_NOTES_HEAD if next_step else PORTFOLIO_HEAD) + ":\n\n" + opening + "\n\n".join(blocks), "lead": lead}
    except Exception as error:      # noqa: BLE001  a snapshot is an addition; its failure never stops the turn
        log.info("portfolio snapshot not built: %s: %s", type(error).__name__, error)
        return None

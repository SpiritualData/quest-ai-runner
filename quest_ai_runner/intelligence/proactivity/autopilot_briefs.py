"""The text of autopilot work: last-run summaries, next steps and the batch brief.

Split out of ``autopilot.py`` by definition; that module re-exports every name here.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime

from quest_ai_runner.intelligence.higher_mind.objectives.quest_folder_sync import NextSteps
from hubofhubs.api import prompt_budget
from quest_ai_runner.intelligence.proactivity.autopilot_defaults import (
    AUTOPILOT_BRIEF_TOKEN_BUDGET, AUTOPILOT_PASS_KIND, AUTOPILOT_WORK_KIND, LAST_RUN_CUT_MARKER, LAST_RUN_OUTPUT_MAX_CHARS, PROPOSAL_TEXT_PREFIX,
    _LADDER_SCOPE_LABELS, _MD_TITLE_FURNITURE_RE, log)
from quest_ai_runner.intelligence.proactivity.autopilot_periods import _parse_dt
from quest_ai_runner.world.tools.readable_guard import READABLE_NAMES_RULE
from quest_ai_runner.intelligence.proactivity.autopilot_units import AUTOPILOT_RUN_KIND


def _summarize_previous(previous: Dict[str, Any]) -> str:
    """The "what happened last period" block, or a plain statement that nothing did.

    Saying so explicitly matters: an absent section reads as "no information", while "no recorded
    activity" is itself the signal that the previous period produced nothing and the plan may need
    re-sequencing rather than continuing as written.
    """
    period = previous.get("period") or "the previous period"
    lines = [f"What happened in the previous period ({period}):"]
    done_goals = [g for g in previous.get("goals") or [] if g.get("completed")]
    open_goals = [g for g in previous.get("goals") or [] if not g.get("completed")]
    tasks = previous.get("tasks") or []
    if done_goals:
        lines.append("  Goals completed: "
                     + "; ".join((g.get("name") or "?").strip() for g in done_goals))
    if open_goals:
        lines.append("  Goals left INCOMPLETE (carry them or re-sequence, do not silently drop "
                     "them): " + "; ".join((g.get("name") or "?").strip() for g in open_goals))
    dismissed_any = False
    for t in tasks:
        title = (t.get("title") or t.get("text") or "").strip().splitlines()
        label = (title[0] if title else "(untitled task)")[:90]
        outcome = str(t.get("result") or "").strip().replace("\n", " ")
        # A dismissal is the person saying this run was not worth their attention. It is the only
        # unprompted signal the feed produces, and it is cheap for them to give, so it is worth
        # more than its size: several dismissals in a row say the work itself is off, not that the
        # summary was long.
        dismissed = " [they cleared this from their feed]" if t.get("dismissed_at") else ""
        dismissed_any = dismissed_any or bool(dismissed)
        lines.append(f"  Task [{t.get('status')}] {label}{dismissed}"
                     + (f" -> {outcome[:280]}" if outcome else ""))
    if dismissed_any:
        lines.append("  A cleared run is feedback, not a failure and not a request: they saw it "
                     "and did not want it. Treat it as a signal about what to surface, and never "
                     "as work to redo, re-send or ask them about.")
    if not (done_goals or open_goals or tasks):
        lines.append("  No recorded activity. Treat the plan's schedule as untouched, and if that "
                     "is because work slipped, say so rather than repeating the same instruction.")
    return "\n".join(lines)


def select_last_run_output(tasks: List[Dict[str, Any]], autopilot_id: str = "") -> Optional[Dict[str, Any]]:
    """The task whose result IS this quest's own last run, with no period window at all.

    ``_previous_period_summary`` answers "what finished in the previous calendar period", which is
    the wrong question for a quest whose scope label is coarser than a day: a week/month/quarter/
    year-scoped quest's own PREVIOUS period is last week/month/quarter/year, so a pass that ran on
    this quest YESTERDAY sits inside the CURRENT period and never appears there at all. An
    unscoped quest fares worse: ``_previous_period_summary`` returns ``None`` outright, so it gets
    no continuity whatsoever. This function answers a different, simpler question instead -- "what
    is the most recent thing this quest's own runner output actually said", full stop, independent
    of any period boundary -- which is answerable for every quest, scoped or not.

    Selection, in order:

      1. Only ``AUTOPILOT_PASS_KIND``/``AUTOPILOT_WORK_KIND`` rows with a non-empty stripped
         ``result`` are candidates at all. Anything else (an ordinary deep-run task, a row that has
         not finished yet) is not this quest's autopilot history.
      2. A goal proposal is never a candidate. Its ``text`` (not its ``result``) starts with
         ``PROPOSAL_TEXT_PREFIX``, and a proposal is a question waiting on the person, not a piece
         of produced work -- carrying it forward as "what the last run produced" would hand the
         next run its own unanswered question back as though it were an answer.
      3. Recency is the ONLY ordering, by ``worked_at`` or ``updated_at`` or ``created_at``
         (``_parse_dt``, same field precedence ``_previous_period_summary`` already uses, so the
         two never disagree about when a task happened). A candidate with no parseable timestamp is
         dropped rather than sorted arbitrarily.
      4. If the most recent candidate is a WORK row, and its ``parent_task_id`` names a PASS row
         that is ALSO present in ``tasks`` and ALSO carries a non-empty result, the PASS row is
         returned instead of the WORK row. This is not a tie-break, it is recognizing the SAME
         work under two names: quest-backend's ``autopilot_rollup.roll_up_onto_pass`` writes a
         finished work task's output back onto its parent pass row once it reaches a terminal
         status (see that module's docstring), specifically so the pass ends up holding the work
         itself rather than its own "Created N task(s)" bookkeeping. Once that rollup has run, the
         pass row is the more complete of the two -- a pass with several children carries ALL of
         their outputs, not just the one that happens to have finished most recently -- so it is
         preferred whenever it is available.

    ``autopilot_id`` (a named autopilot's id) keeps only that autopilot's own runs among the ``autopilot_run`` rows.

    Returns ``None`` when nothing qualifies (a fresh quest, or a quest whose only rows are
    proposals, empty, or unparseable).
    """
    by_id: Dict[str, Dict[str, Any]] = {}
    dated: List[Tuple[datetime, Dict[str, Any]]] = []
    for t in tasks:
        task_id = str(t.get("id") or t.get("task_id") or "").strip()
        if task_id:
            by_id[task_id] = t
        if t.get("task_kind") not in (AUTOPILOT_PASS_KIND, AUTOPILOT_WORK_KIND, AUTOPILOT_RUN_KIND):
            continue
        # A run of a named autopilot is that autopilot's own history: with ``autopilot_id`` given, another autopilot's run is not "the last run".
        if autopilot_id and t.get("task_kind") == AUTOPILOT_RUN_KIND and str(t.get("autopilot_id") or "") != autopilot_id:
            continue
        if str(t.get("text") or "").lstrip().startswith(PROPOSAL_TEXT_PREFIX):
            continue
        if not str(t.get("result") or "").strip():
            continue
        when = _parse_dt(t.get("worked_at") or t.get("updated_at") or t.get("created_at"))
        if when is None:
            continue
        dated.append((when, t))
    if not dated:
        return None
    dated.sort(key=lambda pair: pair[0])
    latest = dated[-1][1]
    if latest.get("task_kind") == AUTOPILOT_WORK_KIND:
        parent_id = str(latest.get("parent_task_id") or "").strip()
        parent = by_id.get(parent_id) if parent_id else None
        if (parent is not None and parent.get("task_kind") == AUTOPILOT_PASS_KIND
                and str(parent.get("result") or "").strip()):
            latest = parent
    return latest


def render_last_run_output(task: Dict[str, Any]) -> str:
    """Render ``task`` (from ``select_last_run_output``) as the batch's last-run-output block.

    The framing sentence says what this IS and what to do with it, on purpose: without it, a run
    reading a block of unlabeled prior output has no way to tell whether it is looking at
    instructions, at somebody else's work, or at its own quest's history, and the natural failure
    mode is to treat it as more work to do on top of rather than a foundation to build on or
    correct. So the sentence names it plainly (this is what the last run on this quest actually
    produced), gives the instruction that follows from that (build on it, do not restart from
    zero), and gives the escape hatch a continuity feature always needs (if it was wrong or has
    been overtaken, say so in THIS run's own result rather than silently contradicting it, since a
    silent contradiction reads to the person as the assistant not knowing what it said last time).

    The date and status ride in the same sentence because they change what the block below means:
    a run that ended ``done`` is a finished answer, while one that ended ``needs_you`` or
    ``failed`` stopped short, and "build on this" means something different for each -- extend a
    finished answer, but treat an unfinished one as an attempt rather than a settled conclusion.

    Truncated at ``LAST_RUN_OUTPUT_MAX_CHARS`` with a visible marker when cut, so a reader (human
    or model) never mistakes a truncated block for the complete output and never has to guess
    whether more existed.
    """
    when = _parse_dt(task.get("worked_at") or task.get("updated_at") or task.get("created_at"))
    date_str = when.strftime("%Y-%m-%d") if when else "an unknown date"
    status = str(task.get("status") or "unknown")
    status_note = ""
    if status == "needs_you":
        status_note = (" -- it stopped short, waiting on a person, so treat it as an attempt "
                       "rather than a settled answer")
    elif status == "incomplete":
        status_note = (" -- it ran but did not fully reach its goal, so treat it as an attempt "
                       "rather than a settled answer")
    elif status == "failed":
        status_note = (" -- it ended in failure, so treat it as an attempt rather than a settled "
                       "answer")
    # The RESULT only, never anything it quotes: a context-updates block inside an earlier output
    # is that run's material, and carried forward it would nest inside every later brief.
    result = prompt_budget.strip_blocks(str(task.get("result") or "").strip()).strip()
    if len(result) > LAST_RUN_OUTPUT_MAX_CHARS:
        result = (result[:LAST_RUN_OUTPUT_MAX_CHARS].rstrip()
                  + "\n\n" + LAST_RUN_CUT_MARKER)
    return (f"What the last run on this quest actually produced ({date_str}, ended {status}"
           f"{status_note}). Build on it rather than starting over: if it was wrong or has been "
           f"overtaken, say so plainly in this run's own result instead of silently contradicting "
           f"it.\n\n{result}")


def next_steps_from_pass(current_goals: List[Dict[str, Any]],
                         adopted_tasks: Optional[List[Dict[str, Any]]] = None, *,
                         scope_label: str = "", updated: str = "",
                         previous: Optional[Dict[str, Any]] = None,
                         reflection_note: str = "",
                         insights_note: str = "") -> NextSteps:
    """The pass's own conclusion about what comes next, as the canonical artifact.

    Deterministic and LLM-free, like ``propose_next_goal``: the pass has already read the quest's
    current scope, its goals at that scope and the recurring tasks it took over, so the artifact is
    a restatement of what it acted on, not a second opinion about it. Asking a model to re-derive
    it here would spend a call to produce a DIFFERENT answer from the one the pass just acted on,
    which is the exact drift this artifact exists to remove.

    ``current_goals`` is the quest's own goals at the scope it is working in (the ladder's finest
    rung), which is what "what is next for this quest" means to the person who wrote them. One line
    each, with the deadline where there is one, since "next" and "by when" are the same question.
    Then one line per adopted recurring task, then the previous period's unfinished goals as
    carry-over.

    ``reflection_note`` is one condensed line from the person's own latest reflection, and
    ``insights_note`` one from their newest unacted capture; both are carried into the artifact's
    ``note`` slot. They are context for the list, never steps: they explain WHY these are the next
    steps, and a reader who disagrees with the list can see what it was written against instead of
    guessing. An insight is explicitly NOT promoted to a step here — the person captured it, they
    did not commit to it, and quietly turning a note-to-self into a planned action is how an
    artifact stops being trustworthy.
    """
    steps: List[str] = []
    for goal in current_goals:
        name = (goal.get("name") or "(untitled goal)").strip()
        deadline = (goal.get("deadline") or "").strip()
        steps.append(f"{name}{f' (target {deadline})' if deadline else ''}")
    for task in adopted_tasks or []:
        label = str(task.get("title") or task.get("text") or "").strip().splitlines()
        if label:
            steps.append(f"{label[0][:120]} (recurring)")
    carrying = [(g.get("name") or "?").strip()
                for g in ((previous or {}).get("goals") or []) if not g.get("completed")]
    note = "\n".join(n for n in ((reflection_note or "").strip(),
                                 (insights_note or "").strip()) if n)
    return NextSteps(steps=steps, carrying_over=carrying, source="the autopilot pass",
                     scope=scope_label or "", updated=updated or "", note=note)


# Always told to a batch run, with or without previous-period rows to read it against.
#
# A recurring pass has no way to observe whether a person did the thing it asked for. Left to
# infer, it treats its own assignment as the event -- it asked yesterday, a day passed, so it
# moves on and asks for something else. The person then receives a new instruction every period
# while the first one is still untouched, which reads as the AI not noticing them at all. The
# fix is not more memory; it is being explicit that completion is a claim only the person can
# make, and that "re-sequence" means moving when work happens, never quietly substituting a
# fresh item for an untouched one.
_CONFIRMATION_RULE = (
    "WHAT COUNTS AS DONE. Only the person confirms their own work: a goal they completed, a note "
    "or reply they wrote, or an artifact they produced. None of these are confirmation -- that "
    "you assigned it, that an earlier run's plan listed it, that the period ended, or that you "
    "read the material yourself. You may never record their work as done on their behalf.\n"
    "While something you asked of them is unconfirmed, repeat THAT item rather than replacing it "
    "with a fresh one of the same kind, and say how long it has been outstanding. Re-sequencing "
    "means changing WHEN the remaining work happens; it never means swapping an untouched item "
    "for a different one, because someone who has not done the first thing is not helped by being "
    "handed a second. If the same item goes unconfirmed three times, stop reissuing it and make "
    "what to do about it the question you raise -- shrink it, swap it, or drop it."
)


# Always told to a batch run, like the rule above, and never part of a standing brief. It used to
# sit in the built-in quest-wide brief, which a quest replaces the moment its owner writes one, so
# every quest with its own brief silently lost it. Joshua, 2026-10-19: "make it so every autopilot
# run iterates to improve at least 1 solution (via implementations) according to the ESOI
# structure ... And gaps in specification are filled by AI as needed to fulfill this requirement."
# What every run of standing work holds to, so a run changes something outside itself instead of
# re-measuring and re-reporting. The text is the hub's (Proactivity, ``standing_work_standard``), never a
# copy here. A hub release older than the one that added it (the pin before v0.7.2)
# has no such name, and the brief then goes without the block instead of failing: drop this guard once
# the pin is at the release that carries it.
try:
    from hubofhubs.api import STANDING_WORK_STANDARD
except ImportError:  # pragma: no cover -- only on a hub release that predates the standard
    STANDING_WORK_STANDARD = ""
# How the standing instructions themselves are written (the hub's ``standing_instructions_standard``; its points are not
# restated here, so they cannot drift). Every run reads its instructions in full, and any AI that writes or edits them
# is a run too, so the standard rides in the same brief. Same guard: a hub release before the one that added it has no such name.
try:
    from hubofhubs.api import STANDING_INSTRUCTIONS_STANDARD
except ImportError:  # pragma: no cover -- only on a hub release that predates the standard
    STANDING_INSTRUCTIONS_STANDARD = ""


_SOLUTION_IMPROVEMENT_RULE = (
    "IMPROVE ONE SOLUTION. Unless this run's input was only a question, improve at least one "
    "solution of the quest's ESOI specification (get_spec) in this run: pick one of its "
    "implementations or add an alternative, measure the alternatives with the solution's metric "
    "(through its cascading conditionals: the cheapest stage first, a costlier one only when the previous "
    "gate is met and the spend allowed, a stage not run reported as not measured), "
    "and keep whichever measures best at the latest stage run. Report it in your result and as a goal update or quest "
    "note: \"Solution <name>: metric <name> before <value> (source, date), after <value> (source, "
    "date), change <delta>\". If the specification is too thin to do the job or reach the quest's "
    "priorities, create the missing Solution and Metric (edit_spec_record), never over a field the "
    "person edited, and create the next milestone goals (create_goal) only where your brief says "
    "you may plan, otherwise propose them in a quest note. Paid runs stay inside the approved "
    "budget."
)


INTENT_FRAME_PREAMBLE = (
    "Why this quest exists (the top intent it serves, worked out from the person's own structure). When the "
    "standing instructions leave the choice open, prefer work that closes a listed gap or moves a listed "
    "metric, and say which. Judge plans by whether they plausibly move the ideals. Name a conflict with an "
    "ideal in one clause. Say nothing about this block when it is not relevant."
)


_INSTRUCTIONS_PREAMBLE = (
    "Standing instructions for this quest, written by the person who owns it. They are the "
    "specification for this run: they say what to produce and how. Everything below is the "
    "material to apply them to. Follow them verbatim where they are specific."
)


# The same idea one level down, for the instructions a character carries on this quest. Two things
# are said explicitly rather than left to position. WHO it is addressed to, because this block sits
# directly under a quest-wide block that describes a different job, and "instructions for this
# character" is not actionable unless the text names the character. And WHICH governs, because two
# specifications in one brief with nothing ranking them is how a run quietly follows the more
# general one. ``{who}`` is filled with the persona's name when one is resolved.
_PERSONA_INSTRUCTIONS_PREAMBLE = (
    "Standing instructions {who} on this quest, written by the person who owns it. They describe "
    "the job this character does here, which is not the same job the quest-wide instructions "
    "describe. They are MORE SPECIFIC than those, so where the two disagree, follow these and say "
    "in your result which you followed and why."
)


# The framing for a slot the person has not written, one per level. Both say outright that the
# text is the built-in one rather than theirs, because the written preambles above claim authorship
# ("written by the person who owns it") and that claim is simply false of a default: a run told it
# about words nobody wrote would report back against a standard nobody set. The honest framing is
# also the useful one, since it tells the run this is the floor and that anything the person later
# writes replaces it outright.
#
# Everything else about the two blocks is unchanged, and deliberately so: a defaulted slot occupies
# the same position and carries the same authority as a written one, because it is the brief that
# actually governs the run.
_DEFAULT_INSTRUCTIONS_PREAMBLE = (
    "Standing instructions for this quest. Nobody has written a brief for this quest yet, so this "
    "is the built-in one, and it is the specification for this run: it says what to produce and "
    "how. Everything below is the material to apply it to. The moment the person writes "
    "instructions of their own for this quest, theirs replace this entirely."
)


# The persona-level default. It states the same precedence its written counterpart states, because
# the precedence is a property of the LEVEL and not of who wrote the text: this block still
# describes one character's own job, and still governs where it disagrees with the quest-wide
# block. ``{who}`` is filled with the persona's name when one is resolved.
_DEFAULT_PERSONA_INSTRUCTIONS_PREAMBLE = (
    "Standing instructions {who} on this quest. Nobody has written a brief for this character "
    "here yet, so this is the built-in one. It describes the job this character does here, which "
    "is not the same job the quest-wide instructions describe. It is MORE SPECIFIC than those, so "
    "where the two disagree, follow this and say in your result which you followed and why. The "
    "moment the person writes instructions for this character, theirs replace this entirely."
)


# The framing for the goal ladder (``current_goal_ladder``). Three things have to be said outright
# rather than left to position, because the block LOOKS like a work list and a run that reads it as
# one does exactly the wrong thing with it: that these goals are the person's and not this run's
# assignment, that goals the AI will never touch are on the list on purpose, and that the job is to
# make this run's output add up to them. Without the last sentence the ladder is just more text;
# with it, it is the check the run applies to its own result.
_GOAL_LADDER_PREAMBLE = (
    "THE PERSON'S CURRENT GOALS, at every horizon they plan in. This is the frame around this run, "
    "not a list of work for it. This run does not own these goals: do not try to finish them, do "
    "not report on them, and never record any of them as done. Goals the person is plainly doing "
    "themselves are included deliberately, because work that ignores them is work pulling against "
    "the plan rather than with it.\n"
    "Before you finish, check that what you produced actually serves these goals and adds up to "
    "the horizons above them. If it does not, say so plainly in your result instead of leaving the "
    "person to notice."
)


def _render_goal_ladder(ladder: List[Dict[str, Any]]) -> str:
    """The goal ladder as the text a run reads: the framing, then one short line per goal."""
    lines = [_GOAL_LADDER_PREAMBLE]
    for rung in ladder:
        scope = str(rung.get("scope") or "")
        label = _LADDER_SCOPE_LABELS.get(scope, scope or "This period")
        period = str(rung.get("period") or "").strip()
        lines.append(f"{label}{f' ({period})' if period else ''}:")
        for goal in rung.get("goals") or []:
            name = str(goal.get("name") or "").strip() or "(untitled goal)"
            deadline = str(goal.get("deadline") or "").strip()
            lines.append(f"  - {name}{f' (by {deadline})' if deadline else ''}")
        more = int(rung.get("more") or 0)
        if more > 0:
            # Said, never silently dropped: a person who plans twenty goals in a month must not be
            # shown eight of them as though that were the whole plan.
            lines.append(f"  +{more} more")
    return "\n".join(lines)


#: The ESOI skill's folder name when the lane names no other (QAR_DEEP_WORK_SKILL names it for milestone work too).
DEFAULT_ESOI_SKILL = "evolvable-structure"


ESOI_SKILL_LEAD = ("ESOI SKILL (the {skill} skill, loaded from the ESOI library; its other files are in {where}): apply it throughout this run, "
                   "above all the core principle it asks you to remember if you remember only one thing.")
SKILL_FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
SKILL_GENERATED_NOTICE = re.compile(r"^<!-- Generated by `esoi skill sync`.*?-->\n", re.M | re.S)


def packaged_skill(skill: str) -> Tuple[str, str]:
    """(text, folder) of the skill packaged with the installed esoi, ("", "") when it carries none. ``esoi.skill_text`` / ``esoi.skill_dir`` when
    this esoi has them; an esoi from before them (0.7.0) is read from the same packaged file, ``esoi/data/skill/<skill>/SKILL.md``."""
    import esoi
    try:
        if hasattr(esoi, "skill_text"):
            return esoi.skill_text(skill), str(esoi.skill_dir(skill))
        from importlib import resources
        folder = resources.files("esoi") / "data" / "skill" / skill
        return (folder / "SKILL.md").read_text(encoding="utf-8"), str(folder)
    except (ValueError, OSError, ModuleNotFoundError, FileNotFoundError):
        return "", ""


#: What the skill's selectable parts (its templates and principles) may take of the brief, in tokens. The skill is a catalogue of parts; the run carries the ones its request calls for.
SKILL_BUDGET_TOKENS = 3000
SKILL_PARTS_LIMIT = 12
SKILL_KEPT_HEADINGS = ("Diving Deeper",)      # the pointer to the rest of the skill's files is always kept
SKILL_PART_START = re.compile(r"(?m)^(?:#{2,4} .*|\d+\. .*|[A-Z][^\n]*template:\s*|- .*)$")
SKILL_TEMPLATE_TITLE = re.compile(r"^[A-Z][^\n]*template:\s*$")


def skill_parts(body: str) -> Tuple[str, List[str], List[Tuple[str, str]], str]:
    """``(head, statements, parts, tail)`` of the skill's text. The head (title, purpose, background and definitions, which hold the core principle), the numbered
    principles' own statements and the tail (the pointer to the skill's other files) are always carried: the principles are the ordered rules every run is held to.
    ``parts`` are ``(id, text)`` of what a run takes only when its request calls for it, in the skill's order: each item of each template (with the template's title)
    and the notes under a principle."""
    cut = body.find("\n## Templates")
    head, rest = (body[:cut], body[cut + 1:]) if cut >= 0 else (body, "")
    tail = ""
    pointer = rest.find("\n## " + SKILL_KEPT_HEADINGS[0])
    if pointer >= 0:
        rest, tail = rest[:pointer + 1], rest[pointer + 1:]
    starts = [m.start() for m in SKILL_PART_START.finditer(rest)]
    statements: List[str] = []
    parts: List[Tuple[str, str]] = []
    title = ""
    for n, start in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(rest)
        chunk = rest[start:end].strip("\n")
        first = chunk.split("\n", 1)[0]
        if first.startswith("#"):
            continue      # a heading names the parts under it; it has no text of its own
        if SKILL_TEMPLATE_TITLE.match(first):
            title = first
            continue
        if re.match(r"\d+\. ", first):
            statements.append(first)
            notes = chunk[len(first):].strip("\n")
            if notes:
                parts.append((f"skill:{len(parts):02d}", first[:80] + " (notes)\n" + notes))
            continue
        parts.append((f"skill:{len(parts):02d}", (title + "\n" if title and first.startswith("- ") else "") + chunk))
    return head.strip(), statements, parts, tail.strip()


def run_request_text(*pieces: Any) -> str:
    """The words of what this run is about, from the strings the caller holds (the quest's outcome, its goals, its rules), for ranking the skill's parts."""
    words: List[str] = []

    def take(value: Any) -> None:
        if isinstance(value, str):
            words.append(value)
        elif isinstance(value, dict):
            for key in ("title", "name", "goal", "text"):
                take(value.get(key))
            take(value.get("goals"))
        elif isinstance(value, (list, tuple)):
            for item in value:
                take(item)
    for piece in pieces:
        take(piece)
    return "\n".join(w.strip() for w in words if w and w.strip())


def esoi_skill_section(request: str = "", *, pathing: Any = None, practicing: Any = None, retriever: Any = None, budget_tokens: int = SKILL_BUDGET_TOKENS) -> str:
    """The required brief section that carries the ESOI skill (the skill ``QAR_DEEP_WORK_SKILL`` names, else evolvable-structure), loaded from the ESOI library so
    it works on every install. It is not the whole catalogue: the head with the core principle and the pointer to the skill's other files are always there, and
    of the templates and principles only the parts that bear on ``request`` are ranked in (the hub's ranked selection, with the parts Neural Pathways and Muscle
    Memory offer for the request), within ``budget_tokens``; the rest stays in the skill's folder, named, for the step that needs it. Order: the installed
    esoi's packaged skill; else the lane's ``QAR_SKILLS_ROOT`` path line; else "" with a logged warning. The frontmatter and the generated-file notice are dropped."""
    import os
    from hubofhubs.api import KnowledgeItem, offers_from, select_knowledge_items
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_completion import skill_file
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_facts import work_skill
    skill = work_skill() or DEFAULT_ESOI_SKILL
    text, folder = packaged_skill(skill)
    if text.strip():
        body = SKILL_GENERATED_NOTICE.sub("", SKILL_FRONTMATTER.sub("", text, count=1), count=1).strip()
        head, statements, parts, tail = skill_parts(body)
        items = [KnowledgeItem(pid, " ".join(t.split()), "skill", "", "skill") for pid, t in parts]
        by_text = dict(parts)
        chosen: List[str] = []
        if items and request.strip():
            ranked = select_knowledge_items(items, request, "esoi-skill", 0, SKILL_PARTS_LIMIT, None, offers_from(request, [i.id for i in items], pathing, practicing),
                                            budget_tokens) if retriever is None else select_knowledge_items(
                items, request, "esoi-skill", 0, SKILL_PARTS_LIMIT, retriever, offers_from(request, [i.id for i in items], pathing, practicing), budget_tokens)
            used = 0
            for item in ranked.picked:
                cost = prompt_budget.estimate_tokens(by_text[item.id])
                if used + cost <= budget_tokens:
                    chosen.append(item.id)
                    used += cost
        chosen.sort()      # the skill's own order reads best
        picked = "\n\n".join(by_text[i] for i in chosen)
        rest = (f"\n\n(The skill's other templates and principles are in {folder}/SKILL.md; read the part a step needs.)"
                if len(chosen) < len(parts) else "")
        return "\n\n".join(p for p in (ESOI_SKILL_LEAD.format(skill=skill, where=folder), head, "## Principles (Ideals), in priority order\n" + "\n".join(statements) if statements else "", picked, tail) if p) + rest
    root = os.environ.get("QAR_SKILLS_ROOT", "").strip()
    path = skill_file(skill, root) if root else ""
    if path:
        return (f"ESOI SKILL: before working, read {path} (and the files it points to) and apply it throughout this run, "
                "above all the core principle it asks you to remember if you remember only one thing.")
    log.warning("autopilot brief: the ESOI library carries no skill %r and QAR_SKILLS_ROOT has none; the ESOI skill section is left out", skill)
    return ""


#: The first step of a run for a quest that has no folder in the lane's folder map. Written once, filled by ``folder_first_step``.
FOLDER_FIRST_STEP = (
    "FIRST STEP: give this quest a folder.\n"
    "This quest ({quest}, id {quest_id}) has no folder yet. Before any other work:\n"
    "1. List the folders that already exist: {candidates_cmd}\n"
    "2. If one is dedicated to the same area AND this quest, use it. Never use a folder whose bound_to is another quest.\n"
    "3. Otherwise create a new one at {root}/<area>/<short-slug>, reusing an area name from that list.\n"
    "4. Bind it (this records it, scaffolds it and syncs the quest into it): {bind_cmd}\n"
    "Then do the rest of this run's work from that folder.")


def folder_first_step(quest_id: str, quest_name: str, *, config_path: str, root: str) -> str:
    """The "give this quest a folder" section, with the lane's own commands filled in."""
    base = f"quest-ai-runner quest-folder %s --config {config_path}"
    return FOLDER_FIRST_STEP.format(
        quest=quest_name or quest_id, quest_id=quest_id, root=root, candidates_cmd=base % "candidates",
        bind_cmd=f"{base % 'bind'} --quest-id {quest_id} --folder <folder>")


def compose_batch_text(quest_outcome: str,
                       persona: Optional[str] = None, *,
                       scope_label: Optional[str] = None,
                       adopted_tasks: Optional[List[Dict[str, Any]]] = None,
                       next_steps: Optional[str] = None,
                       previous: Optional[Dict[str, Any]] = None,
                       last_run: Optional[str] = None,
                       reflection: Optional[str] = None,
                       insights: Optional[str] = None,
                       context_updates: Optional[str] = None,
                       instructions: Optional[str] = None,
                       persona_instructions: Optional[str] = None,
                       default_quest_instructions: Optional[str] = None,
                       default_persona_instructions: Optional[str] = None,
                       goal_ladder: Optional[List[Dict[str, Any]]] = None,
                       routed_goals: Optional[List[str]] = None,
                       source_text: Optional[str] = None,
                       experiments: Optional[str] = None,
                       asked: Optional[str] = None,
                       intent_frame: Optional[str] = None,
                       esoi_readiness: Optional[str] = None) -> str:
    """The batch task's text: what this run is asked to produce, the period and goals it serves,
    what the person themselves last said about the work, and what the previous period produced.

    The last two are what keep a recurring pass from starting cold every time. A daily pass that
    cannot see yesterday's goals and task results has no way to notice that the plan slipped, so it
    reissues the same instruction while the human falls further behind. Feeding the previous
    period's goal completion and task outcomes in makes continuity the default.

    ``reflection`` is the person's own latest daily/period reflection (``runner.reflections``), and
    ``insights`` the captures assigned to THIS quest that they have not yet acted on since the last
    pass (``runner.insights``). Those two are the only inputs here written BY them rather than derived
    from rows: everything else describes what the system recorded, while these say what the person
    made of it and what occurred to them in between, so they are what should break ties about what
    actually matters this run.

    The insights block carries only captures assigned to this quest when they were made (the
    backend's quest picker, or the person), each with its own category tags shown as their words.
    No code here matches a tag against a quest or goal name: that would be a fixed string rule,
    which this repository's hard rule #3 forbids.

    ``instructions``, when the quest carries any, is the block right after ``Scope:``: verbatim,
    never summarized/reflowed/rewritten (it is the one input here the person authored as a
    specification, not material to interpret). It comes before the material it governs, not after,
    because a specification that arrived after that material would read as commentary on work
    already planned. Absent, this emits nothing and the composed text is byte-identical to before
    this parameter existed.

    ``persona_instructions`` is the same thing one level down: the standing instructions THIS
    character carries on this quest, emitted immediately after the quest-wide block, equally
    verbatim. It exists because one roster can hold characters doing genuinely different jobs on
    the same quest -- the weekday worker carrying the ordinary work and the Saturday reviewer
    looking at the quest from outside -- and handing both the identical quest-wide brief describes
    neither of them. Its precedence over that brief is stated in its own framing sentence for the
    same reason the quest-wide one states its own. Absent, this likewise emits nothing and composes
    byte-identically to before the parameter existed.

    ``default_quest_instructions`` and ``default_persona_instructions`` are the FLOOR under those
    two, one each, and the layering rule lives here so there is exactly one place that decides it.
    THE TWO SLOTS DEFAULT INDEPENDENTLY: the quest-wide slot carries ``instructions`` when the
    person wrote them and its default otherwise, the persona slot carries ``persona_instructions``
    when the person wrote them and its default otherwise, and both slots are then emitted exactly
    as two written briefs are, quest-wide first and persona second. The two are not alternatives at
    all: one says how to work and how to deliver, the other says what to work on, so a quest that
    lost the second because its owner wrote the first would be a quest whose runs no longer know
    what they are for. A defaulted slot is framed as the built-in brief rather than as the
    person's, so a run is never told they wrote words they did not. Each default absent, that slot
    falls back to the written value alone, which is what keeps every direct caller's composition
    unchanged.

    ``goal_ladder`` (from ``current_goal_ladder``) is emitted after the brief: the run reads what
    it is asked to produce, then the picture that output has to fit into. It is the person's
    current goals at every horizon, and its framing says outright that they are context to serve
    rather than work to do. It is THE ONLY WAY A GOAL REACHES A RUN: no goal is ever composed as
    an assignment here. Absent or empty, this emits nothing and composes byte-identically to before
    the parameter existed.

    ``routed_goals`` are the goal lines the day's routing assigned to this autopilot (``autopilot_routing``); ``source_text`` is a work source's block
    (``autopilot_sources.source_section``). Absent or empty, each emits nothing.

    ``context_updates`` (from ``UpdateEngine.collect(...).as_prompt_block()``, see
    ``runner/context_updates.py``) is what has changed on channels OTHER than the two above since
    an assistant last looked at this quest -- a note the person added, a comment on a document this
    work owns, a file that changed. It carries its own ref-tagged manifest and its own receipt gate
    (``[U1]``, ``[U2]``, ...), so nothing here needs to render or explain it further; it is placed
    after the reflection and insights so the run reads its own instructions and the person's
    first-hand material first. A consumer that never builds an engine passes ``None``, and the
    composed text is byte-identical to before this parameter existed.

    ``last_run`` (from ``AutopilotPass._last_run_output``, already rendered by
    ``render_last_run_output``) is what this quest's own last run actually produced, with no
    period window: the previous-period block below only ever covers a task that finished inside
    the previous CALENDAR period, so a week/month/quarter/year-scoped quest cannot see its own run
    from yesterday there (yesterday sits in the CURRENT period), and an unscoped quest gets no
    previous-period view at all. This parameter is what makes "see the last run" true regardless
    of scope. Emitted immediately BEFORE the previous-period block, and that order is deliberate:
    the last run's actual output is more specific and more recent than the previous period's
    280-character status lines, so it reads first, with the coarser period-level view following as
    background. Absent, this emits nothing and the composed text is byte-identical to before this
    parameter existed.

    This is deliberately a PARAMETER here and not a registered source in
    ``runner/context_updates.py``, even though that module's own docstring names "add a parameter
    to the composer" as the anti-pattern it exists to kill. Two reasons, both specific to what this
    carries: (1) a registered source is watermarked -- delivered once, until ``mark_seen()`` moves
    the mark past it -- because it answers "what has arrived since an assistant last looked", and
    the previous run's output has to be in front of EVERY pass, not delivered once and then dropped
    the next time this quest runs (a quest passed twice in one day would otherwise start its
    second pass cold, which is the exact failure this feature exists to fix). (2) the registry
    models material that ARRIVED FROM A PERSON: ``QuestNotesSource``'s own docstring says outright
    that it filters to the person's own notes "so a quest an assistant writes a summary note to
    every day would [not] report its own output back to itself as news", and the receipt loop
    every registered source carries ("say in one line how you used [U1]") presumes the material
    came from somewhere outside the run reading it. ``last_run`` is the opposite: it is the
    assistant's OWN previous output, carried forward for continuity, not "new since last looked"
    and not something to acknowledge receipt of. The two are different questions -- what arrived,
    versus what continuity means -- so this stays its own parameter. See ``DEFAULT_ALWAYS`` in
    ``context_updates.py`` for the source-registry side of this same line.

    ``experiments`` (from ``quest_experiments.experiments_brief_section``) is the quest's
    experiments and what this run should do about them: carry the running ones forward, or, on a
    quest that has none and may plan, propose one. It is already compact and already carries its own
    instruction, so it rides in whole or not at all, at the standing-instructions tier: experiments
    are a core concern of every quest, so they outrank the goal frame, the plan of record and the
    history when the brief has to be cut. Absent or empty, this emits nothing and the composed text
    is byte-identical to before this parameter existed.

    ``asked`` (from ``quest_asks_brief.asks_brief_section``) is the What You Asked section: the
    quest's open asks with their keys, its standing rules, and what is already waiting on a person.
    The standing instructions tell a run to work these first, so it rides in whole or not at all at
    the same tier as the experiments. Absent or empty, the composed text is unchanged.

    ``persona``, when resolved, is named in the text AS WELL AS stamped structurally in
    ``assignee_rep_id`` at creation. The structured field is authoritative; the prose is kept
    because some consumers resolve the persona from the request text.
    """
    # Every part goes in as a prompt-budget Section with its priority (see
    # ``AUTOPILOT_BRIEF_TOKEN_BUDGET``): ``require`` adds the request tier, which is never dropped,
    # and ``add`` the optional tiers. Under budget the text is byte-identical to a plain join.
    sections: List[prompt_budget.Section] = []

    def require(text: str) -> None:
        sections.append(prompt_budget.Section("request", text, prompt_budget.PRIORITY_REQUEST,
                                              required=True))

    def add(name: str, text: str, priority: int, *, whole: bool = False) -> None:
        # ``whole``: never shortened, only dropped (a context-updates block cut mid-way would lose
        # its end marker and its receipt gate).
        sections.append(prompt_budget.Section(name, text, priority,
                                              floor_chars=len(text) if whole else None))

    if persona:
        require(f"Act as {persona}.")
    if quest_outcome:
        require(f"Quest outcome: {quest_outcome}")
    if scope_label:
        # Naming the period still matters, and for the reason it always did: a week's or a month's
        # worth of plan, read by a single run, reads as "do all of this today", which is both
        # discouraging and wrong. What changed is what the period holds. Its goals are context now
        # and never this run's assignment, so this line says which horizon the run is standing in
        # and stops there. Telling the run to advance the goals below would contradict the ladder
        # a few blocks down, which says in as many words that the run does not own them.
        require(f"Scope: this quest's {scope_label}. That is the period this run sits inside, "
                f"and it is longer than one session: it says which horizon everything here "
                f"belongs to, and it does not make the period's contents this run's workload. "
                f"What to produce is for the standing instructions to say. Where the period "
                f"itself has slipped or moved on, say so plainly.")
    # THE LAYERING RULE, and it is two rules that never look at each other. Each slot takes what
    # the person wrote for THAT slot, or its own built-in brief, and the framing is the only thing
    # that changes with the answer. A written brief at one level says nothing about the other
    # level, so it can never silence it.
    quest_brief = instructions or default_quest_instructions
    if quest_brief:
        preamble = _INSTRUCTIONS_PREAMBLE if instructions else _DEFAULT_INSTRUCTIONS_PREAMBLE
        require(preamble + "\n\n" + quest_brief)
    persona_brief = persona_instructions or default_persona_instructions
    if persona_brief:
        who = f"for {persona} specifically" if persona else "for this character specifically"
        template = (_PERSONA_INSTRUCTIONS_PREAMBLE if persona_instructions
                    else _DEFAULT_PERSONA_INSTRUCTIONS_PREAMBLE)
        require(template.format(who=who) + "\n\n" + persona_brief)
    if intent_frame:
        # Why this quest exists, computed by the server (no model call): the top intent it serves, what it
        # builds, the ideals and metrics, and the gaps. It adds the "why"; the outcome and the goals are
        # carried by the parts around it, so it repeats neither. Stated once here, not in every prompt.
        add("intent", INTENT_FRAME_PREAMBLE + "\n" + intent_frame.strip(), prompt_budget.PRIORITY_GOALS)
    if goal_ladder:
        # After the brief, deliberately: the run reads what it is asked to produce, then the goals
        # that output has to add up to. The reverse order reads as "here is a list of work, and
        # here is some more work", which is the misreading the framing above spends its words
        # preventing.
        add("goal frame", _render_goal_ladder(goal_ladder), prompt_budget.PRIORITY_GOALS)
    if routed_goals:
        # Goals the person's plan hands to THIS autopilot's rep. Unlike the ladder above they ARE this run's work, and only this autopilot is
        # given them (a goal is worked by one autopilot per day, the earliest in list order that shares the rep).
        add("routed goals", "Goals routed to you today (each fits this autopilot's scope, and no other autopilot works them today; work them in this run, and say in your result what moved on each):\n"
            + "\n".join(f"- {line}" for line in routed_goals), prompt_budget.PRIORITY_GOALS)
    if asked:
        add("what you asked", asked, prompt_budget.PRIORITY_STANDING, whole=True)
    if experiments:
        add("experiments", experiments, prompt_budget.PRIORITY_STANDING, whole=True)
    if adopted_tasks:
        block = ["Recurring AI tasks for this period, adopted into this run. Carry out each one "
                 "as part of this run; the original occurrences are closed and will NOT run "
                 "separately, so anything you skip here simply does not happen:"]
        for t in adopted_tasks:
            text = prompt_budget.strip_blocks(str(t.get("text") or "").strip())
            block.append(f"\n--- adopted task {t.get('id') or t.get('task_id')} ---\n{text}")
        require("\n".join(block))
    if next_steps:
        # The quest folder's canonical next-steps artifact, which an attended session may have
        # refreshed more recently than any pass. Naming it as the standing answer is the point: two
        # sources for "what is next" is how a background run and the person working the quest end up
        # pulling in different directions without either noticing.
        add("plan of record",
            "The quest folder's standing next-steps artifact (QUEST_SYNC.md), which an "
            "attended session may have refreshed since the last pass. Treat it as the "
            "current plan of record, and if the work has moved past it, say so:\n"
            + next_steps, prompt_budget.PRIORITY_PLAN)
    if reflection:
        # Placed after the goals and the plan of record, and before the previous-period rows,
        # because it is the lens to read them through rather than another item on the list. It is
        # quoted as-is: paraphrasing a person's own words back at a model turns the one
        # first-hand input in this brief into a second-hand one.
        add("reflection",
            reflection + "\n\nLet that steer which of the above matters most in this run, "
            "and what tone to take. If it contradicts the plan above, say so plainly in "
            "your result rather than quietly following one or the other.",
            prompt_budget.PRIORITY_UPDATES)
    if insights:
        # Alongside the reflection, for the same reason and with the same framing: it is the
        # person's own material, and it is here to be judged rather than obeyed. The block already
        # carries the "decide which of these apply" instruction, since that judgment belongs to the
        # reader and never to a tag match in this code.
        add("insights", insights, prompt_budget.PRIORITY_UPDATES)
    if context_updates:
        add("context updates", context_updates, prompt_budget.PRIORITY_UPDATES, whole=True)
    if last_run:
        # BEFORE the previous-period block, not after: this is one specific run's actual output,
        # already rendered and already more recent than anything the coarser period-level view
        # below can offer, so it is the more useful thing to read first. See the docstring
        # paragraph on ``last_run`` for why this exists as its own channel at all.
        add("last run", last_run, prompt_budget.PRIORITY_HISTORY)
    if previous:
        add("previous period", _summarize_previous(previous), prompt_budget.PRIORITY_HISTORY)
    if source_text:
        # A source run's bounds, rules and what is due: required, and before the general rules, which it narrows.
        require(source_text.strip())
    if esoi_readiness:
        # Required, not optional: it is the choice the rule below asks for, already made by code.
        require(esoi_readiness.strip())
    if esoi_line := esoi_skill_section(run_request_text(quest_outcome, scope_label, goal_ladder, routed_goals, instructions, persona_instructions, experiments, asked, adopted_tasks)):
        require(esoi_line)
    require(_SOLUTION_IMPROVEMENT_RULE)
    if STANDING_WORK_STANDARD:
        require(STANDING_WORK_STANDARD)
    if STANDING_INSTRUCTIONS_STANDARD:
        require(STANDING_INSTRUCTIONS_STANDARD)
    require(READABLE_NAMES_RULE)
    require(_CONFIRMATION_RULE)
    fit = prompt_budget.fit_sections(sections, AUTOPILOT_BRIEF_TOKEN_BUDGET)
    if fit.cuts:
        log.info("autopilot brief fitted to its budget: %s", fit.summary())
    return "\n\n".join(sec.text for sec in fit.sections if sec.text)


# A machine directive line ("SOLUTIONS YOU ITERATE: esr_3d63298c8f4c") is configuration the runner
# reads (see esoi_application.autopilot_esoi), not a description of the work. As a task title it
# showed raw record ids to the person (2026-11-12), so it never titles a batch.
_MACHINE_DIRECTIVE_RE = re.compile(r"^[A-Z][A-Z0-9 _/-]{3,40}:\s*(?:\S.*)?$")
_RECORD_ID_RE = re.compile(r"\b(?:esr|rep|goal|task|atask|quest)_[0-9a-f]{6,}\b", re.IGNORECASE)


def _is_machine_directive_line(line: str) -> bool:
    """True for an ALL-CAPS ``LABEL: value`` line, or any line that is only record ids."""
    if _MACHINE_DIRECTIVE_RE.match(line):
        return True
    return bool(_RECORD_ID_RE.search(line)) and not _RECORD_ID_RE.sub("", line).strip(" ,;:-")


def _strip_record_ids(line: str) -> str:
    """Drop raw record ids (e.g. esr_3d63298c8f4c) from a title: a person cannot read them."""
    return re.sub(r"\s{2,}", " ", _RECORD_ID_RE.sub("", line)).strip(" ,;:-(")


AUTOPILOT_TITLE_PREFIX = "Autopilot: "
TITLE_CAP = 80


def _autopilot_title(text: str) -> str:
    """``Autopilot: <text>`` within the 80 character cap, never doubling the prefix."""
    text = text.strip()
    if text.lower().startswith(AUTOPILOT_TITLE_PREFIX.lower()):
        text = text[len(AUTOPILOT_TITLE_PREFIX):].strip()
    return (AUTOPILOT_TITLE_PREFIX + text)[:TITLE_CAP].rstrip()


def _batch_title(adopted_tasks: Optional[List[Dict[str, Any]]] = None,
                 instructions: Optional[str] = None,
                 persona_instructions: Optional[str] = None,
                 solution_name: Optional[str] = None,
                 persona_label: Optional[str] = None,
                 autopilot_name: Optional[str] = None) -> str:
    """A short label for the task list: what this batch is ABOUT.

    Without one the server derives a title from the first line of the text, which is the "Act as
    ..." persona line, so every autopilot task in the list is titled after its persona instead of
    its work. An adoption batch is titled after the task it took over; everything else is titled
    after the brief it is working to.

    A brief's title is its first non-empty line, stripped of leading Markdown furniture ("#", "-",
    "*", ">") and capped at 80 characters. That title is also the SUBJECT of the mail a finished run
    sends, which is why it matters here and not just cosmetically.

    ONLY WRITTEN BRIEFS MAY TITLE A BATCH, and that is the whole reason the defaults are not in
    this chain. A default is the same text on every quest that has not written one, so titling from
    it would name every task on every such quest "Ground every claim about where things stand...",
    forever, in the list and in the person's inbox. A title has to say what makes THIS run
    different, and a built-in brief says nothing of the kind. So the run composes with the
    effective text and is titled from the written text alone.

    The order is the same precedence the brief itself has. ``persona_instructions`` first, because
    a batch that exists because a character has their own standing job on this quest is about THAT
    job, and titling it after the quest's general brief would name work this run is not doing. Then
    the quest-wide ``instructions``. Then the plain "Autopilot: Run", which is what a fully defaulted
    quest gets: honest, and short enough that a person reading their list sees the quest's name
    doing the work instead.

    THE SOLUTION THIS RUN ITERATES comes right after an adopted task (2026-11-12). Every run improves
    the one Solution the runner picked for it (``autopilot_esoi.readiness_and_pick``), so its name is
    the most specific thing a title can say about the run: "Mary: improve Grant applications". The
    autopilot's own name leads it (``persona_label``, a display name, never a rep id) so a list with
    several autopilots on one quest says whose run each is. Before this, a persona brief that opened
    with its machine line titled every task "SOLUTIONS YOU ITERATE: esr_3d63298c8f4c". Directive
    lines and raw record ids are never used as a title, whichever source the title comes from.
    """
    if adopted_tasks:
        first = str((adopted_tasks[0].get("title") or adopted_tasks[0].get("text") or "")).strip()
        lines = first.splitlines()
        if lines and lines[0].strip():
            return lines[0].strip()[:120]
    name = _strip_record_ids(str(autopilot_name or "").strip())
    if name:
        return _autopilot_title(name)
    return _autopilot_title(_unnamed_title(instructions, persona_instructions, solution_name, persona_label))


def _unnamed_title(instructions: Optional[str], persona_instructions: Optional[str],
                   solution_name: Optional[str], persona_label: Optional[str]) -> str:
    """The title of a run with no named autopilot (a quest-level run), before its ``Autopilot: `` prefix."""
    solution = _strip_record_ids(str(solution_name or "").strip())
    if solution:
        who = _strip_record_ids(str(persona_label or "").strip())
        return f"{who}: improve {solution}" if who else f"Improve {solution}"
    for source in (persona_instructions, instructions):
        if not source:
            continue
        for line in source.splitlines():
            stripped = _MD_TITLE_FURNITURE_RE.sub("", line).strip()
            if not stripped or _is_machine_directive_line(stripped):
                continue
            stripped = _strip_record_ids(stripped)
            if stripped:
                return stripped
    return "Run"


def propose_next_goal(quest: Dict[str, Any]) -> Tuple[str, str]:
    """A deterministic (LLM-free, so this stays fast/offline-testable) proposed next-goal (title,
    description) in service of the quest's stated outcome, used when ``planning=="plan_and_work"``
    and the pass produced no work batch at all."""
    outcome = (quest.get("outcome") or "this quest's outcome").strip()
    title = f"Next step toward: {outcome}"
    description = (
        f'Propose and take the next concrete step toward "{outcome}". This pass produced no work '
        "on the quest, and the quest allows autopilot to plan as well as work. Define a specific, "
        "checkable outcome for this goal before starting on it."
    )
    return title, description

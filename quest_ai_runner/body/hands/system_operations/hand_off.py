"""Handing work to a worker that acts now or to a connected computer, and taking open words into a quest."""
from __future__ import annotations

import inspect
from datetime import date
from dataclasses import replace
from functools import partial
from typing import Any, Mapping, Sequence

from hubofhubs.api import Passage, Receipt, run_goal_accepts

from quest_ai_runner.body.hands.quest_operations.tools_quest_words import take_in_words_spec
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn, offer
from quest_ai_runner.body.hands.system_operations.goal_facts import clock_words, day_words
from quest_ai_runner.body.hands.system_operations.sentences import EVERY, plain, sentence, shown
from quest_ai_runner.body.hands.system_operations.which_quest import name_of
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolSpec

#: The choice on a hand-over card that leaves the computer open.
ANY_COMPUTER = "any"


CONNECT_FIRST = ("no computer is connected. To have work done on their own computer, it has to be connected by running Quest AI Runner on it.")


def accepted(function: Any, offered: Mapping[str, Any]) -> Mapping[str, Any]:
    """The arguments of ``offered`` that ``function`` takes and that hold something."""
    parameters = inspect.signature(function).parameters
    every = any(p.kind is p.VAR_KEYWORD for p in parameters.values())
    # ``start`` and ``recurrence`` only where they are named: a runner that merely tolerates one would start now, once, while the receipt says otherwise
    return {key: value for key, value in offered.items() if value and (key in parameters or every and key not in ("start", "recurrence", "environment"))}


def start_words(start: str) -> str:
    """`` to start on Friday 25 December 2026 at 7:30 am`` for the day, or day and time, work was set to start; empty for now."""
    return f" to start on {day_words(start)}" + (f" at {clock_words(start)}" if "T" in start else "") if start else ""


def recurrence_of(repeat: str, days: Sequence[str] = (), start: str = "") -> Mapping[str, Any]:
    """How work comes back, as a task keeps it: weekly work on the weekday of its first time where no other is named, each time at the hour of the first. Empty for work done once."""
    if not repeat:
        return {}
    day, _, clock = start.partition("T")
    named = [str(d)[:3].capitalize() for d in ([days] if isinstance(days, str) else days or ())] or ([date.fromisoformat(day).strftime("%a")] if day else [])
    return {"frequency": repeat, **({"days": named} if named and repeat == "weekly" else {}), **({"time": clock[:5]} if clock else {})}


FULL_DAY = {name[:3]: name for name in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")}


def repeat_words(again: Mapping[str, Any]) -> str:
    """`` and again every week on Mon`` for work that comes back, empty for work done once."""
    return f", and again {EVERY[again['frequency']]}" + (f" on {', '.join(FULL_DAY.get(d, d) for d in again['days'])}" if again.get("days") else "") + "," if again else ""


def hand_work(name: str, runner: Any, turn: Turn, call: Call) -> Receipt:
    """Give the goal to ``runner`` and say what became of it. Work that was queued has not run, and a run that did not reach the goal is never done."""
    goal = str(call.inputs["goal"])
    named = f"\u201c{shown(goal)}\u201d"
    start = str(call.inputs.get("start") or "")
    again = recurrence_of(str(call.inputs.get("repeat") or ""), call.inputs.get("repeat_on") or (), start)
    computer = str(call.inputs.get("environment") or "")
    computer = "" if computer == ANY_COMPUTER else computer
    if computer and computer not in connected(runner):
        return Receipt(name, "refused", "hands_on", why=f"no computer called \u201c{shown(computer)}\u201d is connected")
    extra = accepted(runner.run_goal, {"recurrence": again, "context_preamble": turn.persona, "requester_user_id": call.person, "quest_id": call.quest_id, "start": start,
                                       "environment": computer})
    if start and "start" not in extra:
        return Receipt(name, "refused", "hands_on", why="work can't be set to start later here")
    if again and "recurrence" not in extra:
        return Receipt(name, "refused", "hands_on", why="work can't be set to repeat here")
    if computer and "environment" not in extra:
        return Receipt(name, "refused", "hands_on", why="the computer can't be chosen here")
    if run_goal_accepts(runner, "cancel_check"):
        extra = {**extra, "cancel_check": turn.cancelled}
    try:
        result = runner.run_goal(goal=goal, brief=str(call.inputs.get("brief") or turn.message or goal), **extra)
    except Exception as error:      # noqa: BLE001  nobody knows how far it got
        return Receipt(name, "unknown", "hands_on", why=f"It is not known whether the work {named} was started ({type(error).__name__}).")
    output = "" if turn.shared else str(result.output or "").strip()
    if result.decision_id:
        return Receipt(name, "waiting", "hands_on", why=f"The work {named} waits for an answer before it goes on. {plain(output)}".strip(),
                       reference=str(result.decision_id))
    if not result.met or result.error:
        lead = f"Nothing was queued for {named}." if result.deferred else f"Not done: the work did not reach {named}."
        return Receipt(name, "failed", "hands_on", why=f"{lead} {sentence(plain(result.error or output))}".strip())
    passages = (Passage(output, where="the worker's report"),) if output else ()
    if result.deferred:
        return Receipt(name, "handed_on", "hands_on", said=f"The work {named} is queued{computer_words(name, runner, turn, computer)}{start_words(start)}{repeat_words(again)} and has not run yet.", passages=passages,
                       reference=str(result.session_id or ""))
    return Receipt(name, "done", "hands_on", said=f"The work {named} is done.", passages=passages, reference=str(result.session_id or ""))


def connected(runner: Any) -> list:
    """The names of the computers ``runner`` can hand work to now; empty where it lists none."""
    listed = getattr(runner, "computers", None)
    try:
        return [str(row["name"]) for row in (listed() if listed else ()) or () if row.get("name")]
    except Exception:      # noqa: BLE001  the hand-over is made or refused without it
        return []


def computer_words(name: str, runner: Any, turn: Turn, chosen: str = "") -> str:
    """`` for your connected computer “X”`` where queued work can only run on that one, so the person can tell whether it holds what the work needs."""
    names = [] if turn.shared or name != "hand_to_environment" else [chosen] if chosen else connected(runner)
    return f" for your connected computer \u201c{names[0]}\u201d" if len(names) == 1 else ""


def invoke_alone(spec: ToolSpec, turn: Turn, call: Call):
    """Call a tool that is built for one turn."""
    context = ToolContext(user_id=call.person or None, quest_id=call.quest_id or None, meta=dict(turn.meta))
    inputs = {key: value for key, value in call.inputs.items() if key != "quest"}
    if call.quest_id:
        inputs["quest_id"] = call.quest_id
    return ToolRegistry([spec]).invoke(spec.name, inputs, context)


def take_words(means: Means, turn: Turn, call: Call) -> Receipt:
    """The person's own message is taken into a quest. The words come from the host, never from the call."""
    spec = means.registry.get("take_in_words") if means.registry else None      # a host's own, which also claims the open check while it is answered
    spec = spec or take_in_words_spec(means.client_factory, call.person, turn.message, means.ask_model, conv_id=turn.conv_id, open_ask=turn.open_ask)
    result = invoke_alone(spec, turn, call)
    done = result.data if isinstance(result.data, Mapping) else {}
    if done.get("status") == "all_options":      # the whole list was asked for and read: nothing was to be written
        return Receipt("take_in_words", "done", "reads", passages=(Passage(str(done.get("message") or ""), where="all the options"),))
    if not result.ok:
        state = "refused" if done else "failed"
        return Receipt("take_in_words", state, "changes", why=sentence(plain(done.get("message") or result.text)))
    where = name_of(str(done.get("quest_id") or call.quest_id), call.quests())
    ask = done.get("ask") or {}
    check = " What was understood is on a card for you to check." if ask else ""
    missed = [one for one in done.get("handed") or () if one.get("error")]
    if missed:
        lost = " ".join(f"Not handed on: {shown(one.get('line') or 'a step')} ({sentence(plain(one['error']))})" for one in missed)
        return Receipt("take_in_words", "failed", "changes", why=f"Your words are saved on {where}.{check} {lost}", reference=str(ask.get("decision_id") or ""))
    return Receipt("take_in_words", "done", "changes", said=f"Your words are saved on {where}.{check}", reference=str(ask.get("decision_id") or ""))


def acting_entries(means: Means, turn: Turn) -> Sequence[Entry]:
    """Work handed on, and open words: the one way a solution is applied from the chat, since ESOI reads them and lays out what it asks."""
    goal = {"goal": "What has to be true when the work is finished.", "brief": "What the worker needs to know."}
    words = "" if means.client_factory and means.ask_model else "nothing here can read their words into a quest"
    words = words or ("" if turn.message else "there are no words of theirs to take in")
    take = offer("take_in_words", "What they say in their own words about something new they want is taken in and shown to them to check.",
                 "Something new they want to do, change or get, said in open words, and a solution, approach or routine they want to apply.",
                 "A question. A goal, habit, task or note they named, which its own operation writes.", partial(take_words, means, turn),
                 effect="changes", quest="may", closed=words, keywords=("want", "new", "would", "like", "plan"))
    schema = take.operation.inputs
    schema = {**schema, "properties": {**schema["properties"], "new": {"type": "boolean", "description": "True when it is a new quest of its own."}}}
    return (
        replace(take, operation=replace(take.operation, inputs=schema)),
        offer("hand_to_deep_worker", "A worker does a piece of work now that no other operation does, and reports what it did.",
              "Work with several steps, on files or code, or research that needs a worker.", "Anything one other operation does.",
              partial(hand_work, "hand_to_deep_worker", means.deep_worker, turn), effect="hands_on", properties=goal, required=("goal",), quest="may",
              closed="" if means.deep_worker else "there is no worker here that can do this, so nothing would run", keywords=("build", "fix", "research")),
        offer("hand_to_environment", "The work is queued for their connected computer, which runs it later and reports back.",
              "Work that needs their own computer, files or signed-in apps.", "Work that can be done here and now.",
              partial(hand_work, "hand_to_environment", means.environment, turn), effect="hands_on",
              properties={**goal, "start": "When it starts, YYYY-MM-DD or YYYY-MM-DDTHH:MM. Empty for now.",
                          "repeat": "daily, weekly or monthly, when it is done again and again. Empty for once.",
                          "environment": "The name of the connected computer they asked for. Empty when they named none."}, required=("goal",), quest="may",
              closed="" if means.environment else CONNECT_FIRST, keywords=("computer", "tonight", "later", "background")),
    )

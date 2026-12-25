"""Handing work to a worker that acts now or to a connected computer, taking open words into a quest, and opening the apply card."""
from __future__ import annotations

import inspect
from dataclasses import replace
from functools import partial
from typing import Any, Mapping, Sequence

from hubofhubs.api import Passage, Receipt

from quest_ai_runner.body.hands.quest_operations.tools_quest_apply import apply_card_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_words import take_in_words_spec
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn, offer
from quest_ai_runner.body.hands.system_operations.sentences import plain, sentence, shown
from quest_ai_runner.body.hands.system_operations.which_quest import name_of
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolSpec

CONNECT_FIRST = ("no computer is connected. To have work done on their own computer, it has to be connected by running Quest AI Runner on it.")


def accepted(function: Any, offered: Mapping[str, Any]) -> Mapping[str, Any]:
    """The arguments of ``offered`` that ``function`` takes and that hold something."""
    parameters = inspect.signature(function).parameters
    every = any(p.kind is p.VAR_KEYWORD for p in parameters.values())
    return {key: value for key, value in offered.items() if value and (every or key in parameters)}


def hand_work(name: str, runner: Any, turn: Turn, call: Call) -> Receipt:
    """Give the goal to ``runner`` and say what became of it. Work that was queued has not run, and a run that did not reach the goal is never done."""
    goal = str(call.inputs["goal"])
    named = f"\u201c{shown(goal)}\u201d"
    extra = accepted(runner.run_goal, {"context_preamble": turn.persona, "requester_user_id": call.person, "quest_id": call.quest_id})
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
        return Receipt(name, "handed_on", "hands_on", said=f"The work {named} is queued and has not run yet.", passages=passages,
                       reference=str(result.session_id or ""))
    return Receipt(name, "done", "hands_on", said=f"The work {named} is done.", passages=passages, reference=str(result.session_id or ""))


def invoke_alone(spec: ToolSpec, turn: Turn, call: Call):
    """Call a tool that is built for one turn."""
    context = ToolContext(user_id=call.person or None, quest_id=call.quest_id or None, meta=dict(turn.meta))
    inputs = {key: value for key, value in call.inputs.items() if key != "quest"}
    if call.quest_id:
        inputs["quest_id"] = call.quest_id
    return ToolRegistry([spec]).invoke(spec.name, inputs, context)


def take_words(means: Means, turn: Turn, call: Call) -> Receipt:
    """The person's own message is taken into a quest. The words come from the host, never from the call."""
    spec = take_in_words_spec(means.client_factory, call.person, turn.message, means.ask_model, conv_id=turn.conv_id, open_ask=turn.open_ask)
    result = invoke_alone(spec, turn, call)
    done = result.data if isinstance(result.data, Mapping) else {}
    if not result.ok:
        state = "refused" if done else "failed"
        return Receipt("take_in_words", state, "changes", why=sentence(plain(done.get("message") or result.text)))
    where = name_of(str(done.get("quest_id") or call.quest_id), call.quests())
    ask = done.get("ask") or {}
    check = " What was understood is on a card for you to check." if ask else ""
    return Receipt("take_in_words", "done", "changes", said=f"Your words are saved on {where}.{check}", reference=str(ask.get("decision_id") or ""))


def open_card(means: Means, turn: Turn, call: Call) -> Receipt:
    result = invoke_alone(apply_card_spec(means.client_factory), turn, call)
    if not result.ok:
        return Receipt("open_apply_card", "failed", why=sentence(plain(result.text)))
    return Receipt("open_apply_card", "done", said=f"A button under the reply opens the card for applying a solution on {name_of(call.quest_id, call.quests())}.")


def acting_entries(means: Means, turn: Turn) -> Sequence[Entry]:
    """Work handed on, open words and the apply card."""
    goal = {"goal": "What has to be true when the work is finished.", "brief": "What the worker needs to know."}
    words = "" if means.client_factory and means.ask_model else "nothing here can read their words into a quest"
    words = words or ("" if turn.message else "there are no words of theirs to take in")
    card = offer("open_apply_card", "A button under the reply opens the app's card for choosing and applying a solution on a quest.",
                 "Applying a solution, approach or routine, or choosing what to take on next.", "A plain goal, note or entry they asked to be written.",
                 partial(open_card, means, turn), properties={"solution": "The one solution they named."}, quest="must",
                 closed="" if means.client_factory else "their quests are not connected here", keywords=("apply", "solution", "choose"))
    take = offer("take_in_words", "What they say in their own words about something new they want is taken in and shown to them to check.",
                 "Something new they want to do, change or get, said in open words.",
                 "A question. A goal, habit, task or note they named, which its own operation writes.", partial(take_words, means, turn),
                 effect="changes", quest="may", closed=words, keywords=("want", "new", "would", "like", "plan"))
    schema = take.operation.inputs
    schema = {**schema, "properties": {**schema["properties"], "new": {"type": "boolean", "description": "True when it is a new quest of its own."}}}
    return (
        replace(take, operation=replace(take.operation, inputs=schema)),
        card,
        offer("hand_to_deep_worker", "A worker does a piece of work now that no other operation does, and reports what it did.",
              "Work with several steps, on files or code, or research that needs a worker.", "Anything one other operation does.",
              partial(hand_work, "hand_to_deep_worker", means.deep_worker, turn), effect="hands_on", properties=goal, required=("goal",), quest="may",
              closed="" if means.deep_worker else "there is no worker here that can do this, so nothing would run", keywords=("build", "fix", "research")),
        offer("hand_to_environment", "The work is queued for their connected computer, which runs it later and reports back.",
              "Work that needs their own computer, files or signed-in apps.", "Work that can be done here and now.",
              partial(hand_work, "hand_to_environment", means.environment, turn), effect="hands_on", properties=goal, required=("goal",), quest="may",
              closed="" if means.environment else CONNECT_FIRST, keywords=("computer", "tonight", "later", "background")),
    )

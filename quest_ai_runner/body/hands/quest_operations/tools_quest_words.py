"""A person's open words about something new they want, as one operation of Quest: they are taken in (``take_in_words``) and what was understood is put to them as an ask.

Role: wiring only. The words are the person's own message, given by the host, never an argument a model writes. The screen is ESOI's, laid out by the hub, and travels as the
ask: it is never handed to a model, so no model rewords it. While such a check is open in a conversation, the same operation takes a message that replies to it, from whoever may edit the quest."""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, Mapping, Optional

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_ID_PARAM, quest_id_of
from quest_ai_runner.consciousness.judgment_calls.ask_policy import record_turn_ask
from quest_ai_runner.intelligence.higher_mind.objectives.take_in_words import take_in_words
from quest_ai_runner.world.tools.tools import ToolContext, ToolResult, ToolSpec

log = logging.getLogger(__name__)
WORDS_TOOL = "take_in_words"

DESCRIPTION = ("Take in what the person says in their own open words about something new they want, a new quest or something new for a quest, and show them what was "
               "understood to check.")
WHEN = "The person says, in open words, something new they want to do, change or get: it needs a new quest, or it is something new for a quest."
WHEN_NOT = ("A question or advice. A goal, habit, task, note, entry or setting they named to be written, which its own operation writes. Choosing or applying a solution. "
            "An explicit order to create a quest with a stated outcome.")


def take_in_words_spec(client_factory: Callable[[], Any], person: str, message: str, ask_model: Callable[[str], str], *, conv_id: str = "",
                       open_ask: Optional[Mapping[str, Any]] = None) -> ToolSpec:
    """``person`` is the authenticated person's key and ``message`` what they wrote this turn. ``open_ask`` is the words ask open in this conversation, when one is:
    ``{"decision_id", "quest_id", "act", "summary"}``. The result's data is ``take_in_words``'s result, with ``answered``: the decision id of the open ask these words
    answered, for the host to resolve with their words ("" for none)."""
    open_ask = dict(open_ask or {})

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        answering = bool(open_ask) and not args.get("new")
        quest_id = str(open_ask.get("quest_id") or "") if answering else quest_id_of(args, ctx)
        new = bool(args.get("new")) or not quest_id
        done = take_in_words(client_factory(), person, message, ask_model, quest_id, new, act=open_ask.get("act") if answering else None, conv_id=conv_id)
        if done["status"] != "written":
            log.warning("take_in_words: %s for a %s quest: %s", done["status"], "new" if new else "kept", done["message"])
            return ToolResult(ok=False, data=done, text=f"{done['message']} Tell the person exactly this and nothing more about it.")
        done["answered"] = str(open_ask.get("decision_id") or "") if answering else ""
        ask = done["ask"]
        if ask:
            record_turn_ask(ctx.value("turn_asks"), decision_id=ask["decision_id"], assignee_user_id=ask["assigned_to"], summary=ask["summary"])
        return ToolResult(ok=True, data=done, text=(
            "Their words are saved. " + ("What was understood is shown to them as its own card, exactly as it is: do not restate, list or summarise it."
                                         if ask else "Nothing is waiting for their reply. Say in one line that their words are taken in.")))

    waiting = (f"A check is open in this conversation (\"{open_ask.get('summary')}\") and this message replies to it: it answers, adds to or changes what that screen shows, whoever "
               "of the people here wrote it. A message about something else, or to someone else in the conversation, is not a reply to it. " if open_ask else "")
    return ToolSpec(
        name=WORDS_TOOL, handler=handler, description=DESCRIPTION, when_to_use=waiting + WHEN, when_not_to_use=WHEN_NOT,
        parameters={"type": "object", "properties": {
            "quest_id": QUEST_ID_PARAM,
            "new": {"type": "boolean", "description": "True when what they want is a new quest of its own."}}},
        mutates=True, workflow_step=False, origin="standard", timeout_seconds=240.0,
        keywords=("want", "new", "quest", "goal", "would", "like", "hope", "wish", "plan"), context_args={"quest_id": "quest_id"})

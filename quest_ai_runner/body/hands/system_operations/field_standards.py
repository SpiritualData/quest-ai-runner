"""The standard of each text the request flow writes into a quest, said only when such a text is written and never in the tool list.

The fields' standards are ``quest_field_guidance.yaml`` and a goal's period is ``GOAL_PERIOD_NUANCES``, both read through ``quest_field_instructions``; this module says
only which input of which operation each one holds."""
from __future__ import annotations

from typing import Any, List, Mapping

from quest_ai_runner.intelligence.higher_mind.objectives.quest_field_instructions import GOAL_PERIOD_NUANCES, QUEST_FIELD_INSTRUCTIONS, period_kind

#: The operations that write one field: which input holds its text, and which field it is.
ONE_FIELD = {"add_outcome": ("text", "measurable_outcomes"), "add_strategy": ("approach", "strategies"), "propose_quest": ("outcome", "outcome")}
#: Fields that hold one sentence or label, so a new text is the whole field.
WHOLE_TEXT = ("outcome", "name")
LONGER_THAN_A_DAY = ("week", "month", "quarter", "year")


def field_standard(field: str) -> str:
    said = QUEST_FIELD_INSTRUCTIONS[field].render(examples=False)
    return said if field in WHOLE_TEXT else said + "\nThe text may be one part added to the field: rules about how much the whole field holds do not apply to it."


def standard(name: str, text: Any, said: str, keeps_their_words: bool = True) -> Mapping[str, Any]:
    return {"input": name, "text": str(text), "standard": said, "keeps_their_words": keeps_their_words}


def goal_standards(inputs: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    """A goal for a week or longer: how it is worded, unless they worded it, and that it fits its period, whoever worded it."""
    kind, title = period_kind(str(inputs.get("when") or inputs.get("period") or "")), inputs.get("title")
    if kind not in LONGER_THAN_A_DAY or not title:
        return []
    fits = (f"{GOAL_PERIOD_NUANCES[kind]}\nIt can be finished within one {kind}. A goal that needs longer breaks this: they are told so, or it is split into "
            f"goals that each fit a {kind}.")
    return [standard("title", title, fits, keeps_their_words=False)]


def standards_for(operation: str, inputs: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    """The standards of the texts a call of a flow operation writes."""
    if operation in ("add_goal", "change_goal"):
        return goal_standards(inputs)
    if operation == "change_quest":
        return [standard(field, inputs[field], field_standard(field)) for field in QUEST_FIELD_INSTRUCTIONS if inputs.get(field) and inputs.get("how") != "merge"]
    name, field = ONE_FIELD.get(operation, ("", ""))
    return [standard(name, inputs[name], field_standard(field))] if inputs.get(name) else []

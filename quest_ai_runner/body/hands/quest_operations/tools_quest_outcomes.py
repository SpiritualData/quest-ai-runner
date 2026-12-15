"""The read of a quest's measurable outcomes and how far along each is: the standard tool ``list_quest_outcomes``.

Role: a quest's card names its outcome in words, and its goals say what is due; the figures of progress against each measurable outcome (a percentage, the
current and target values and the note recorded with them) are held on the quest itself and were read by no tool, so "how is this quest doing against its
outcomes?" was answered from goal counts. This is the one read of them. A read, so every chat turn has it; the host wires it over its own Quest client, whose
``list_quest_outcomes`` answers as the person chatting.
"""
from __future__ import annotations

from typing import Any, Dict, Mapping

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import NO_QUEST, QUEST_ID_PARAM, quest_id_of, trim, with_credentials
from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env


def outcome_line(row: Mapping[str, Any]) -> str:
    """One outcome: its words, how far along it is (the percentage and, when the quest records them, the current and target values) and the note recorded with it."""
    pct = row.get("progress_pct")
    figure = f"{pct:g}% of the way" if isinstance(pct, (int, float)) else "no progress recorded"
    current, target, unit = row.get("current_value"), row.get("target_value"), str(row.get("target_unit") or "").strip()
    values = f", {current:g} of {target:g}{' ' + unit if unit else ''}" if isinstance(current, (int, float)) and isinstance(target, (int, float)) else ""
    state = " [met]" if row.get("completed") else ""
    note = f" | {trim(row.get('progress_note'), 120)}" if str(row.get("progress_note") or "").strip() else ""
    return f"- {trim(row.get('text'), 160)}{state}: {figure}{values}{note}"


def list_quest_outcomes_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = quest_id_of(args, ctx)
        if not quest_id:
            return NO_QUEST
        rows = factory().list_quest_outcomes(quest_id)
        if rows is None:
            return ToolResult(ok=False, text="The quest's outcomes could not be read just now; say so, and do not assume it has none.")
        if not rows:
            return ToolResult(ok=True, data=[], text=f"Quest {quest_id} has no measurable outcomes recorded.")
        return ToolResult(ok=True, data=rows, text="The quest's measurable outcomes and their progress:\n" + "\n".join(outcome_line(r) for r in rows))

    return ToolSpec(
        name="list_quest_outcomes",
        handler=handler,
        description="Read a quest's measurable outcomes with how far along each is: the progress percentage, the current and target values and the note recorded with them.",
        when_to_use=("The person asks how the quest is doing against its outcomes, how far along an outcome is, or what the progress figures are. The quest's card "
                     "names only its outcome in words and its goals say what is due: neither holds these figures, so read them here before you answer."),
        when_not_to_use="Goals and what is due (list_quest_goals), a metric's recorded values (get_metric_card) or changing a progress figure (update_outcome_progress).",
        parameters={"type": "object", "properties": {"quest_id": QUEST_ID_PARAM}},
        mutates=False, workflow_step=False, origin="standard",
        keywords=("outcomes", "outcome", "progress", "measurable", "percent", "target", "figures", "doing", "against", "far", "along"),
        context_args={"quest_id": "quest_id"})


STANDARD_TOOL_BUILDERS["list_quest_outcomes"] = with_credentials(list_quest_outcomes_spec)

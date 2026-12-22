"""Choosing or applying a solution, as one operation of Quest: it opens the app's one apply card on a quest.

Role: it says what the card opens on. The card itself collects every value and saves it; this operation changes nothing."""
from __future__ import annotations

from typing import Any, Dict, Mapping

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_ID_PARAM, quest_id_of
from quest_ai_runner.world.tools.tools import ToolContext, ToolResult, ToolSpec

APPLY_CARD_TOOL = "open_apply_card"
CARD_KEY = "apply_card"      # the key of the result's data, and of the chat's last frame, that the app opens the card from


def card_on(quest_id: str, offered: list, named: str) -> Dict[str, str]:
    """What the card opens on: the offered solution whose origin, id or whole name ``named`` is, else the quest's choice among them."""
    wanted = " ".join((named or "").split()).casefold()
    for row in offered:
        if wanted and wanted in {str(row.get(k) or "").casefold() for k in ("origin", "solution_id", "name")}:
            return {"quest_id": quest_id, "origin": str(row["origin"])}
    return {"quest_id": quest_id, "application_id": f"choice|{quest_id}"}


def apply_card_spec(client_factory) -> ToolSpec:
    """``client_factory`` gives a client with ``apply_choices(quest_id)``: the solutions on offer, best first, as ``[{origin, solution_id, name, purpose}]``."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        quest_id = quest_id_of(args, ctx)
        if not quest_id:
            return ToolResult(ok=False, text="No quest was named, so the card was not opened. Ask which quest they mean.")
        offered = client_factory().apply_choices(quest_id)
        if offered is None:
            return ToolResult(ok=False, text="The quest's solutions could not be read, so the card was not opened.")
        card = card_on(quest_id, offered, str(args.get("solution") or ""))
        listed = "\n".join(f"{n}. {row.get('name')}: {row.get('purpose') or ''}".rstrip(": ") for n, row in enumerate(offered, 1))
        opened = next((row.get("name") for row in offered if row.get("origin") == card.get("origin")), "")
        return ToolResult(ok=True, data={CARD_KEY: card}, text=(
            (f"The apply card opens under this reply on the solution \"{opened}\"." if opened else
             "The apply card opens under this reply on the choice of what to take on next.")
            + " Nothing is saved until the person saves it there, so report nothing as applied or saved."
            + (f"\nSolutions on offer, best first:\n{listed}" if listed else "\nNo solution is on offer yet; the card lets them add one.")))

    return ToolSpec(
        name=APPLY_CARD_TOOL,
        handler=handler,
        description="Open the app's card for choosing and applying a solution on a quest, where every value is filled in, checked and saved.",
        when_to_use=("The person asks to apply a solution, approach, habit or routine, to choose what to take on next among solutions or options for their quest, "
                     "or to fill in or see what an applied solution still needs."),
        when_not_to_use="A plain goal, note or entry they asked to be written, or a general question that needs no solution.",
        parameters={"type": "object", "properties": {
            "quest_id": QUEST_ID_PARAM,
            "solution": {"type": "string", "description": "The one solution they named, by its name or id; left out: the card opens on the choice."}}},
        mutates=False, workflow_step=False, origin="standard",
        keywords=("apply", "solution", "choose", "options", "pick", "approach", "habit", "routine", "take", "next", "fill", "set", "up"),
        context_args={"quest_id": "quest_id"})

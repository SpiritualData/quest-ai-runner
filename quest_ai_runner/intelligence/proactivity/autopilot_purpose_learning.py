"""The ``learning`` work source: keep the hub's registry of the best existing implementations and public evidence current.

What is due is the hub's Learning solution (its ``due_investigations``: stale areas, past-revisit investigations, experiments to reevaluate and the daily sweep
for new tools outside every area; ``quest_ai_runner.run("keep-recommendations-current", <date>)`` runs only its entry, ``stale_areas``): this module only asks it, turns its answer into
items, and states the standing rules of the work. Each review is a small systematic review under the hub's knowledge search standard; where
the repository, the registry and the standard live is the autopilot's own instructions (consumer config), never this file.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Callable, List, Mapping, Optional, Sequence

from quest_ai_runner.intelligence.proactivity.autopilot_sources import WorkSource, register_source

LEARNING_SCOPE = ("keep the hub's registry of the best existing implementations and public evidence current, running each search as a small "
                  "systematic review under the hub's knowledge search standard.")

LEARNING_RULES = """- Ask only the hub's Learning what is due; the items listed below are that answer. Review nothing else.
- Run each review as the knowledge search standard says. Store each review record and every registry change where the hub's Learning stores them.
- Work in the hub repository named in the instructions, in its normal folder on its current main branch: edit and commit by explicit path, never push, never deploy, never create a branch or a copy. Put no private text, real names, emails, ids or absolute machine paths in anything you write there.
- Post ONE short note on the quest with add_quest_note: what was reviewed, what changed in the registry, what was adopted or rejected and why, and what is due next week.
- Raise a decision request (create_decision) ONLY for a choice a person must make, for example a licence question or promoting an arm. Everything else you decide yourself and record.
- Do nothing else on the quest."""


def item_of(entry: Any) -> Mapping[str, Any]:
    """One due entry of the hub's answer as an item: a plain name, or a mapping carrying its own id and words."""
    if isinstance(entry, Mapping):
        ident = str(entry.get("id") or entry.get("area") or entry.get("solution_id") or entry.get("name") or "")
        return {**entry, "id": ident, "what": str(entry.get("what") or entry.get("reason") or entry.get("request") or entry.get("question") or ident)}
    return {"id": str(entry), "what": str(entry)}


def hub_due(today: str) -> Sequence[Mapping[str, Any]]:
    """Everything the hub's Learning says is due on ``today``. Not ``run("keep-recommendations-current")``: that entry is ``stale_areas`` alone, so a pass would never see the
    new-tools sweep or an investigation past its revisit date, and with every area researched in the last ninety days it would see nothing at all."""
    from quest_ai_runner.world.science.investigate import hub_learning
    return hub_learning().due_investigations(today)


def learning_due(today: str, ask: Optional[Callable[[str], Any]] = None) -> List[Mapping[str, Any]]:
    """What the hub's Learning says is due on ``today`` (ISO date). ``ask`` replaces the hub call (tests, or a newer hub entry)."""
    answer = (ask or hub_due)(today)
    return [item_of(entry) for entry in (answer or [])]


def learning_purpose(ask: Optional[Callable[[str], Any]] = None) -> WorkSource:
    def due_items(now: datetime) -> Sequence[Mapping[str, Any]]:
        return learning_due(now.date().isoformat(), ask)
    return WorkSource("learning", LEARNING_SCOPE, LEARNING_RULES, due_items)


register_source(learning_purpose())

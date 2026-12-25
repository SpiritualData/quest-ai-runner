"""The arm of What is next on quests: Quest's records go in as a situation. ESOI finds and orders each quest's open steps, the hub weighs whether one is worth interrupting
for, and across quests the hub's Understand next focus compares each quest's first step. No rule about what comes next is written here."""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from esoi import Lazy, implementation, next_focus
from hubofhubs.api import FocusJudging, QuestionChoosing

from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests import quest_situation as quest

#: A candidate as the hub's Ask the question that matters most reads it.
FACTS = {"id": "candidate_id", "kind": "kind", "certainty": "certainty", "age_days": "age_days", "changed_since": "changed", "unblocks": "unblocks", "rank": "rank", "effort": "effort"}
MOVES = ("look_back", "take_on")


@implementation("know-what-is-next-on-quests", "quest-records-to-the-hub")
class QuestRecordsToTheHub:
    """States Quest's holdings as ESOI's situation, asks ESOI and the hub, and says their answer as applications of solutions on quests."""

    def __init__(self, questions: Lazy[QuestionChoosing], focus: Lazy[FocusJudging]) -> None:
        self.questions = questions
        self.judging = focus

    def next(self, holdings: Mapping[str, Any], history: Mapping[str, Any] = {}, invited: bool = False) -> Mapping[str, Any]:
        found = next_focus.next_focus(next_focus.situation(quest.situation_of(holdings)))
        pool = [c for c in found.candidates if c.kind != "do" and not c.set_aside] if invited else list(found.interrupting)
        first = str(holdings.get("first") or "")      # the quest whose step the last comparison across quests recommended: its steps are weighed first
        pool.sort(key=lambda c: c.intent_id != first)
        now, seen, silent, chosen, why = str(holdings.get("now") or ""), quest.history_of(history or {}), [], None, []
        for one in pool:      # one at a time, so that ESOI's order stands
            facts = {key: getattr(one, name) for key, name in FACTS.items()}
            verdict = self.questions.choose([{**facts, "unblocks": list(one.unblocks), "moves_milestone": one.kind in MOVES}], seen, now, invited)
            if verdict.get("question"):
                chosen, why = one, [*([one.needed] if one.needed in ("holds_up", "serves_next") else []), *verdict.get("why", [])]
                break
            silent.append(verdict)
        quiet, next_at = ("", "") if chosen else quiet_of(silent, bool(found.candidates))
        return {"priority": quest.priority_of(found, holdings), "applications": [quest.application_of(c, holdings) for c in found.candidates],
                "next": quest.application_of(chosen, holdings) if chosen else None, "choice": quest.choice_of(holdings), "why": why, "quiet": quiet, "next_at": next_at}

    def learned(self, history: Mapping[str, Any], application_id: str, waiting: str, outcome: str, now: str) -> Mapping[str, Any]:
        return self.questions.learned(history, application_id, waiting, outcome, now)      # kept under Quest's ids; history_of translates on reading

    def first_steps(self, holdings: Mapping[str, Any], applications: Sequence[Mapping[str, Any]]) -> Sequence[Mapping[str, str]]:
        return quest.first_steps(holdings, applications)

    def recommend(self, steps: Sequence[Mapping[str, str]], ask: Callable[[str], str]) -> Mapping[str, str]:
        """``{"first", "why"}``: the quest whose first step (``quest_id``, ``quest_name``, ``text``; in the person's order of quests) comes first; empty when nothing sound was said."""
        if len(steps) < 2:
            return {}
        order = "; ".join(f"{n}. {s['quest_name']}" for n, s in enumerate(steps, 1))
        act = {"kind": "compare-options", "closed": True, "options": [{"id": s["quest_id"], "value": f"{s['text']} (for: {s['quest_name']})", "kind": "line"} for s in steps]}
        said = self.judging.focus(act, ask, f"They keep these goals in this order, the one that matters most first: {order}").get("compare") or []
        return {"first": str(said[0]["option"]), "why": str(said[0].get("why") or "")} if said else {}


def quiet_of(silent: Sequence[Mapping[str, Any]], anything: bool) -> tuple:
    """Why nothing asks and until when: an answer given today stands for all; it is a rest only when everything rests."""
    if not silent:
        return ("not_worth_it" if anything else "nothing_open"), ""
    reasons = [str(s.get("quiet") or "") for s in silent]
    why = "answered_today" if "answered_today" in reasons else "resting" if set(reasons) == {"resting"} else "not_worth_it"
    return why, min((str(s["next_at"]) for s in silent if s.get("quiet") == why and s.get("next_at")), default="")

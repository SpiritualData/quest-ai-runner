"""Application answers in QAR: where a request meets a specification's Interface and Application Question. It asks the hub's ``elicit`` what each touched
solution still needs from the person (only the missing values, in the question's own words), renders that for a deep worker's brief, and converts the hub's
per-use record into the shape Quest stores with the quest it concerns (``PUT .../strategy-map/solutions/{id}/answer``). Nothing here is written to a
solutions.csv. Standard library plus the hub."""
from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Mapping, Optional

QUEST_CERTAINTY = {1.0: "decided", 0.75: "comparing", 0.5: "comparing", 0.25: "unsure", 0.0: "unsure"}      # the hub's five-level scale onto Quest's three words; an unseen draft is unsure
QUEST_AUTHOR = {"person": "person", "ai draft": "ai"}


def applications_for(request: str, briefs: Mapping[str, Any], considered: Mapping[str, Any], ask: Callable[[str], str],
                     known: Optional[Mapping[str, Mapping[str, Any]]] = None) -> Dict[str, Any]:
    """The hub's Critical Thinking ``apply_to_request`` over the solutions a request touched: per solution the values the request already gives, what is
    missing, the trimmed Application Question, drafts awaiting the person and, when complete and the person said how sure they are, the per-use record.
    ``{}`` when the hub is not importable; a solution whose elicitation fails is asked in full, never raised."""
    from hubofhubs.api import CriticalThinkingComposition
    return dict(CriticalThinkingComposition(None, None, None, None, None, None).apply_to_request(request, considered, briefs, ask, known))


def quest_answer(record: Mapping[str, Any]) -> Dict[str, Any]:
    """A hub use record as the arguments of ``QuestClient.set_solution_answer``: ``text`` (the values as "name: value" lines), Quest's ``certainty`` word
    (decided, comparing, unsure) and ``drafted_by`` ("ai" only for a draft nobody has seen). A level or author the hub does not define raises KeyError."""
    text = "; ".join(f"{name}: {value}" for name, value in (record.get("values") or {}).items() if value)
    return {"solution_id": record["solution_id"], "text": text, "certainty": QUEST_CERTAINTY[record["certainty"]] if record.get("certainty") is not None else "unsure", "drafted_by": QUEST_AUTHOR[record["by"]]}


def needs_block(applied: Mapping[str, Any]) -> str:
    """The brief lines for what the person has still to give: each pending question, each draft to show before it counts, each solution open to experiment, each
    gap in a specification. "" when there is none."""
    lines: List[str] = []
    for entry in applied.get("applications") or []:
        sid = entry["solution_id"]
        if entry.get("question"):
            lines.append(f"- {sid} still needs {', '.join(entry['missing'])} from the person. Ask only this, in these words: {entry['question']}")
        for name in entry.get("drafts") or []:
            lines.append(f"- {sid}: {name} is your inference ({entry['values'][name]['value']}); show it to the person before relying on it.")
        for finding in entry.get("findings") or []:
            lines.append(f"- {sid} specification gap: {finding['what']}")
            if finding.get("change"):
                lines.append(f"  Follow what they said in this work. If it would come up again for this solution, also add it as a parameter, with a better name if you have one: {json.dumps(finding['change'], ensure_ascii=False)}")
    for sid in applied.get("open_to_experiment") or []:
        lines.append(f"- {sid}: the person is not decided, so try the candidates against its metric instead of picking one.")
    return ("\n\n### Values the person still has to give\nNever guess these; ask or leave the step open.\n" + "\n".join(lines) + "\n") if lines else ""

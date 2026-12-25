"""Quest's records as the plain situation ESOI's Understand next focus reads, and its candidates as applications in Quest's words. Only names and shapes change here: no rule about what comes next.

``holdings`` is what the host read, as plain data:

    now, due (whether Today's Actions still hold work, or None), kinds (the ``waiting`` words the asking app can show; none: all), set_aside (application ids the person skipped for good)
    quests, in the person's own order: quest_id, name, created_at, reviewed (its specification was read too, so its gaps can be named), problems and ideals (how many it has)
      solutions   its own: record_id, name, application_question, answer {text, certainty, drafted_by, updated_at}, milestones, looks [{milestone_id, at}], created_at, metric_id, final_milestone,
                  depends_on, carried_out, reviewed (when it differs from the quest's)
      applied     its uses of solutions from elsewhere: applied_id, origin, solution_id, name, application_question, application_answer, certainty, by, updated_at, open_inputs, parameters,
                  source_labels, items [{name, label, required}]
      goals       id, name, start, end, milestone (a week or longer), parent_goal_id, spec_solution_id, closed, period_label
      ideals_without_strategy [{id, name}], unplaced_strategies [ids], found [{lack, about, solution_id, name, finding}] (what a rule or a model of the host matched)
    integrated_self: intent_id, solutions [{record_id, name, application_question, milestones}], under {quest_id: solution record id}"""
from __future__ import annotations

import datetime
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

SEPARATOR = "|"
CERTAINTY = {"decided": 1.0, "comparing": 0.5, "unsure": 0.25}
ANSWER = "application_answer"
NEW_QUEST_DAYS = 3                 # a quest younger than this is still being made: its gaps are listed and never asked about
WAITING = {"look_back": "milestone", "take_on": "apply", "specify": "review"}      # ESOI's kinds in the words Quest shows and has kept each person's counts under; the others are the same word
KINDS = {quest: kind for kind, quest in WAITING.items()}
NEEDED = {"same_intent": "same_quest"}
FINDINGS = {"metric": "add_metric", "last_milestone": "set_final_milestone", "plan": "plan_gap", "purpose": "unmapped_milestone", "implementation": "uncovered_ideals", "placing": "place_existing",
            "problems": "missing_type", "ideals": "missing_type", "solutions": "missing_type", "library": "spec_match", "ending": "link_outcome", "grouping": "set_parent"}
IN_A_FLOW = {"add_metric", "set_final_milestone", "plan_gap", "uncovered_ideals", "place_existing", "missing_type"}      # completed by a step of the app that has its own sheet
IDEALS_NAMED = 6                   # in the words that start a Restrategize request; all of them travel as ids
CHOOSE = {"name": "Choose what comes next", "question": "Which solution do you want to carry out next?"}
#: A gap in a specification as a step somebody could take, for comparing it with other quests' steps.
GAPS = {"add_metric": "Decide how to tell that it works", "set_final_milestone": "Decide what finished looks like", "plan_gap": "Plan the work toward it", "unmapped_milestone": "Say what a planned goal is for",
        "uncovered_ideals": "Find a way toward what is hoped for", "place_existing": "Place the strategies it has", "spec_match": "Look at a solution that already fits",
        "link_outcome": "Say what it leads to", "set_parent": "Group its goals", "missing_type": "Write down what gets in the way, what is wanted or how to get there"}


def joined(*parts: Any) -> str:      # standards-waive: logic-in-its-layer it names the fields of the Quest database and holds no rule
    return SEPARATOR.join(str(p) for p in parts)


def reach(entry: Mapping[str, Any], solution: Mapping[str, Any]) -> Dict[str, Any]:
    """A milestone entry. One with a number is decided by recorded values."""
    looks = [str(look["at"]) for look in solution.get("looks") or () if look.get("milestone_id") == entry["id"]]
    return {"key": str(entry["id"]), "sentence": entry.get("sentence") or "", "met": str(entry.get("met_at") or ""), "measured": entry.get("target_value") is not None,
            "looked_at": max([*looks, str(solution.get("created_at") or "")])}


def own_solution(quest: Mapping[str, Any], row: Mapping[str, Any]) -> Dict[str, Any]:
    own = lambda record_id: joined("own", quest["quest_id"], record_id)      # noqa: E731
    answer, inputs = row.get("answer") or {}, []
    if row.get("application_question"):
        inputs = [{"name": ANSWER, "question": row["application_question"], "leads": True, "held": {"text": answer.get("text") or "", "by_owner": answer.get("drafted_by") == "person",
                   "certainty": CERTAINTY.get(answer.get("certainty"), 0.0), "at": str(answer.get("updated_at") or "")} if answer else None}]
    known = {} if row.get("reviewed", quest.get("reviewed")) else {"has_metric": True, "has_last_milestone": True, "carried_out": True}      # what was not read is not called missing
    return {"solution_id": own(row["record_id"]), "name": row.get("name") or "", "question": row.get("application_question") or "", "inputs": inputs,
            "milestones": [reach(e, row) for e in row.get("milestones") or ()], "builds_on": [own(i) for i in row.get("depends_on") or ()],
            "has_metric": bool(row.get("metric_id")), "has_last_milestone": bool(row.get("final_milestone")), "carried_out": bool(row.get("carried_out")), **known}


def applied_solution(quest: Mapping[str, Any], row: Mapping[str, Any]) -> Dict[str, Any]:
    left, labels, at, inputs = set(row.get("open_inputs") or ()), row.get("source_labels") or {}, str(row.get("updated_at") or ""), []
    if row.get("application_question"):
        inputs.append({"name": ANSWER, "question": row["application_question"], "leads": True, "left_open": ANSWER in left,
                       "held": {"text": row.get("application_answer") or "", "by_owner": row.get("by") == "person", "certainty": row.get("certainty") or 0.0, "at": at}})
    for item in row.get("items") or ():
        value = str((row.get("parameters") or {}).get(item["name"]) or "")
        inputs.append({"name": item["name"], "question": item.get("label") or item["name"], "left_open": item["name"] in left, "required": bool(item.get("required")),
                       "held": {"text": value, "at": at, "label": labels.get(item["name"], "")}})
    return {"solution_id": joined("applied", quest["quest_id"], row["applied_id"]), "name": row.get("name") or "", "question": row.get("application_question") or "", "inputs": inputs,
            "specified_here": False, "carried_out": True}


def placed_solution(quest: Mapping[str, Any], held: Mapping[str, Any], row: Mapping[str, Any]) -> Dict[str, Any]:
    """The solution of My integrated self the quest is placed under, whose question nobody answered: no use of it is recorded on the quest yet. Its milestones are the person's, not the quest's."""
    return {"solution_id": joined("placed", quest["quest_id"], held["intent_id"], row["record_id"]), "name": row.get("name") or "", "question": row.get("application_question") or "",
            "inputs": [{"name": ANSWER, "question": row["application_question"], "leads": True}], "specified_here": False, "carried_out": True}


def origin_of(held: Mapping[str, Any], record_id: str) -> str:
    return f"@intent:{held['intent_id']}/{record_id}"


def intent_of(quest: Mapping[str, Any], held: Mapping[str, Any], now: datetime.datetime) -> Dict[str, Any]:
    reviewed = bool(quest.get("reviewed"))
    rows = {r["record_id"]: r for r in held.get("solutions") or ()}
    under = rows.get((held.get("under") or {}).get(quest["quest_id"], ""))
    solutions = [own_solution(quest, r) for r in quest.get("solutions") or ()] + [applied_solution(quest, r) for r in quest.get("applied") or ()]
    if under and under.get("application_question") and origin_of(held, under["record_id"]) not in {r.get("origin") for r in quest.get("applied") or ()}:
        solutions.append(placed_solution(quest, held, under))
    own = {r["record_id"] for r in quest.get("solutions") or ()}
    named = lambda record_id: joined("own", quest["quest_id"], record_id) if record_id in own else str(record_id or "")      # noqa: E731
    work = [{"work_id": g["id"], "name": g.get("name") or "", "start": str(g.get("start") or ""), "end": str(g.get("end") or ""), "under": g.get("parent_goal_id") or "", "done": bool(g.get("closed")),
             "milestone_size": bool(g.get("milestone")), "solution_id": named(g.get("spec_solution_id"))} for g in quest.get("goals") or ()]
    created = moment(quest.get("created_at"))
    out: Dict[str, Any] = {"intent_id": quest["quest_id"], "name": quest.get("name") or "", "solutions": solutions, "work": work,
                           "settled": created is None or (now - created).days >= NEW_QUEST_DAYS}
    if reviewed:
        out.update(lacking=[t for t in ("problems", "ideals") if not quest.get(t)] + ([] if solutions else ["solutions"]), unserved_ideals=[i["id"] for i in quest.get("ideals_without_strategy") or ()],
                   unplaced=list(quest.get("unplaced_strategies") or ()),
                   matches=[{"lack": m["lack"], "about": list(m.get("about") or ()), "solution_id": named(m.get("solution_id")), "name": m.get("name") or ""} for m in quest.get("found") or ()])
    return out


def moment(value: Any) -> Optional[datetime.datetime]:
    try:
        found = datetime.datetime.fromisoformat(str(value or "").replace("Z", "+00:00"))
    except ValueError:
        return None
    return found if found.tzinfo else found.replace(tzinfo=datetime.timezone.utc)


def situation_of(holdings: Mapping[str, Any]) -> Dict[str, Any]:
    """ESOI's ``Situation`` as plain data."""
    held, quests = holdings.get("integrated_self") or {}, list(holdings.get("quests") or ())
    now = moment(holdings.get("now")) or datetime.datetime.now(datetime.timezone.utc)
    carried = set((held.get("under") or {}).values()) | {str(r.get("origin") or "").rsplit("/", 1)[-1] for q in quests for r in q.get("applied") or ()
                                                         if str(r.get("origin") or "").startswith(f"@intent:{held.get('intent_id')}/")}
    offers = [{"solution_id": joined("apply", quests[0]["quest_id"], held["intent_id"], r["record_id"]), "name": r.get("name") or "", "question": r.get("application_question") or "",
               "milestones": [reach(e, r) for e in r.get("milestones") or ()]} for r in held.get("solutions") or () if r["record_id"] not in carried] if quests else []
    return {"now": now.isoformat(), "work_due": holdings.get("due"), "intents": [intent_of(q, held, now) for q in quests], "offers": offers,
            "kinds": [KINDS.get(k, k) for k in holdings.get("kinds") or ()], "set_aside": [candidate_id_of(i) for i in holdings.get("set_aside") or ()]}


def candidate_id_of(application_id: str) -> str:
    """The id ESOI gives the candidate an application was made from, so what is remembered of one is found again."""
    home, _, rest = str(application_id).partition(SEPARATOR)
    parts = rest.split(SEPARATOR)
    if home == "review":
        return SEPARATOR.join(parts[1:])
    if home == "milestone" and len(parts) == 3:
        return f"look_back:{parts[0]}:{joined('own', parts[0], parts[1])}:{parts[2]}"
    if home == "apply":
        return f"take_on:{parts[0]}:{application_id}"
    if home == "applied":      # an id that names one input is the same application
        application_id = joined(home, *parts[:2])
    return f"use:{parts[0]}:{application_id}"


def history_of(kept: Mapping[str, Any]) -> Dict[str, Any]:
    """What the host kept of this person, by ESOI's ids and kinds."""
    return {**kept, "questions": {candidate_id_of(k): v for k, v in (kept.get("questions") or {}).items()}, "kinds": {KINDS.get(k, k): v for k, v in (kept.get("kinds") or {}).items()}}


def find(rows: Sequence[Mapping[str, Any]], key: str, value: str) -> Mapping[str, Any]:
    return next((r for r in rows or () if str(r.get(key)) == value), {})


def finding_of(one: Any, quest: Mapping[str, Any], record: Mapping[str, Any]) -> Dict[str, Any]:
    """What was found, in the fields the review page draws. A match of the host brings its own; the ids are those the page has always given, so what a person skipped stays skipped."""
    if one.matched is not None:
        same = next((m for m in quest.get("found") or () if m["lack"] == one.lack and tuple(m.get("about") or ()) == one.about), {})
        return dict(same.get("finding") or {})
    kind, solution = FINDINGS[one.lack], {"solution_id": record.get("record_id") or None, "solution_name": record.get("name") or None}
    if one.lack in ("metric", "last_milestone"):
        return {"id": f"{'metric' if one.lack == 'metric' else 'final'}:{record.get('record_id')}", "kind": kind, **solution}
    if one.lack in ("plan", "purpose"):
        goal = find(quest.get("goals") or (), "id", one.about[0]) if one.about else {}
        return {"id": f"{'plan' if one.lack == 'plan' else 'unmapped'}:{goal.get('id') or one.milestone}", "kind": kind, **(solution if one.lack == "plan" else {}), "goal_id": goal.get("id"),
                "goal_name": goal.get("name"), "period_label": goal.get("period_label")}
    if one.lack == "implementation":
        ideals = list(quest.get("ideals_without_strategy") or ())
        return {"id": "ideals:uncovered", "kind": kind, "ideals": ideals, "focus_ideal_ids": [i["id"] for i in ideals],
                "prefill_instructions": f"Propose strategies for the ideals I have none for yet: {'; '.join(i.get('name') or '' for i in ideals[:IDEALS_NAMED])}."}
    if one.lack == "placing":
        return {"id": "strategies:unplaced", "kind": kind, "count": len(one.about)}
    return {"id": f"missing:{one.lack}", "kind": kind, "missing_type": one.lack}


def ask_of(row: Mapping[str, Any], home: str, name: str) -> Dict[str, str]:
    """One input an application waits on, with what is held for it: an app that shows one input at a time shows this."""
    item = find(row.get("items") or (), "name", name)
    held = (row.get("answer") or {}).get("text") if home == "own" else row.get("application_answer") if name == ANSWER else (row.get("parameters") or {}).get(name)
    return {"name": name, "question": item.get("label") or row.get("application_question") or "", "value": str(held or ""), "label": (row.get("source_labels") or {}).get(name, "")}


def application_of(one: Any, holdings: Mapping[str, Any]) -> Dict[str, Any]:
    """A candidate as Quest shows it."""
    held = holdings.get("integrated_self") or {}
    quest = find(holdings.get("quests") or (), "quest_id", one.intent_id)
    home, _, rest = one.solution_id.partition(SEPARATOR)
    last = rest.rsplit(SEPARATOR, 1)[-1]
    row = (find(quest.get("solutions") or (), "record_id", last) if home == "own" else find(quest.get("applied") or (), "applied_id", last) if home == "applied"
           else find(held.get("solutions") or (), "record_id", last) if home in ("placed", "apply") else {})
    lead = one.waits_on[0] if one.waits_on else ""
    item = find(row.get("items") or (), "name", lead)
    out = {"application_id": one.solution_id, "waiting": WAITING.get(one.kind, one.kind), "quest_id": one.intent_id, "quest_name": quest.get("name") or "", "solution_id": row.get("solution_id") or row.get("record_id") or "",
           "solution_name": row.get("name") or "", "origin": row.get("origin") or (origin_of(held, last) if home in ("placed", "apply") else ""), "question": item.get("label") or row.get("application_question") or "",
           "draft": "", "draft_label": "", "answered_at": None, "waits_on": list(one.waits_on), "record_id": row.get("record_id") or row.get("applied_id") or "", "needed": NEEDED.get(one.needed, one.needed),
           "step": one.step, "finding": None, "accept_in": "card", "unblocks": len(one.unblocks), "set_aside": one.set_aside}
    if home in ("placed", "apply"):
        out["record_id"] = ""
    out["asks"] = [ask_of(row, home, name) for name in one.waits_on]
    if home == "own" and one.kind != "specify":
        answer = row.get("answer") or {}
        out.update(draft=answer.get("text") or "", answered_at=answer.get("updated_at") or None)
    elif home == "applied":
        draft = (row.get("application_answer") if lead == ANSWER else (row.get("parameters") or {}).get(lead)) or ""
        out.update(draft=str(draft), draft_label=(row.get("source_labels") or {}).get(lead, ""), answered_at=(row.get("updated_at") or None) if draft else None)
    if one.kind in ("look_back", "take_on"):
        out["question"] = find(row.get("milestones") or (), "id", one.milestone).get("sentence") or ""
        if one.kind == "look_back":
            out.update(application_id=joined("milestone", one.intent_id, last, one.milestone), draft="", answered_at=None)
    if one.kind == "specify":
        finding = finding_of(one, quest, row)
        out.update(application_id=joined("review", one.intent_id, one.candidate_id), question="", finding=finding, accept_in="flow" if finding.get("kind") in IN_A_FLOW else "card")
    if one.kind == "do":
        goal = find(quest.get("goals") or (), "id", one.about[0])
        out.update(application_id=joined("do", one.intent_id, one.about[0]), question=goal.get("name") or "")
    return out


def choice_of(holdings: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """Choosing what to take on, which is there whenever nothing asks. None for a person with no quest."""
    quests = list(holdings.get("quests") or ())
    if not quests:
        return None
    return {"application_id": joined("choice", quests[0]["quest_id"]), "waiting": "choose", "quest_id": quests[0]["quest_id"], "quest_name": quests[0].get("name") or "", "solution_name": CHOOSE["name"],
            "question": CHOOSE["question"], "needed": "same_quest", "step": 0, "accept_in": "card"}


def priority_of(found: Any, holdings: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    if found.priority is None:
        return None
    p = found.priority
    quest = find(holdings.get("quests") or (), "quest_id", p.intent_id)
    record_id = p.solution_id.rsplit(SEPARATOR, 1)[-1]
    return {"quest_id": p.intent_id, "quest_name": quest.get("name") or "", "text": p.text, "by": p.by[:10], "solution_id": record_id, "goal_id": p.work_id, "milestone_id": p.milestone,
            "solution_name": find(quest.get("solutions") or (), "record_id", record_id).get("name") or ""}


def step_text(one: Mapping[str, Any]) -> str:
    """An application in words that can be compared with another."""
    gap = GAPS.get(str((one.get("finding") or {}).get("kind") or ""), "")
    return ": ".join(part for part in (one.get("solution_name") or (one.get("finding") or {}).get("solution_name"), one.get("question") or gap) if part)


def first_steps(holdings: Mapping[str, Any], applications: Sequence[Mapping[str, Any]]) -> List[Dict[str, str]]:
    """Each quest's first open step, in the person's order of quests."""
    firsts: Dict[str, Mapping[str, Any]] = {}
    for one in applications:
        if one["waiting"] != "do" and not one["set_aside"] and step_text(one):
            firsts.setdefault(one["quest_id"], one)
    return [{"quest_id": one["quest_id"], "quest_name": one["quest_name"], "text": step_text(one)} for one in (firsts.get(q["quest_id"]) for q in holdings.get("quests") or ()) if one]


def offers_in_order(held: Mapping[str, Any], taken: Sequence[str]) -> List[Tuple[Mapping[str, Any], str]]:
    """The described solutions a person can take on, in ESOI's order, each with the sentence of its next milestone ("" when it has none)."""
    import esoi
    rows = {r["record_id"]: r for r in held.get("solutions") or () if r["record_id"] not in set(taken)}
    offered = esoi.next_focus.offered(esoi.next_focus.situation({"offers": [{"solution_id": i, "milestones": [reach(e, r) for e in r.get("milestones") or ()]} for i, r in rows.items()]}))
    return [(rows[s.solution_id], m.sentence if m else "") for s, m in offered]

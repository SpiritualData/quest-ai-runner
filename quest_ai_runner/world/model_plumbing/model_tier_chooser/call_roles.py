"""Which tier each Quest AI Runner model call runs on: its call names a ROLE of the hub's tier table, and the table gives the tier.

The policy lives once, in the hub's role table (``hubofhubs.api.role_tiers``: role, tier, the rule, evidence). This module is only QAR's
binding: ``CALL_ROLES`` says which hub role each QAR call is (a prompt spec id, or the id of a direct call that has no spec), and
``tier_for_call`` applies a person's or lane's explicit tier on top, under the three guards the owner set:

  * classification is never above fast (an explicit tier is ignored for a classification role);
  * a response a person reads is never below balanced (an explicit tier may only raise it);
  * best is reached only where a person asked for it or set it (a role the table lets a person set) or by the hub's structure watch (the ``watch-the-structure`` role, one small call per autopilot run).

A call whose tier is the caller's on purpose (a task's tier, a chat setting) names a role the table lets a person set (``main_session``) and
passes that tier as ``requested``. No code names a model; ``ModelRegistry.resolve_role`` turns the tier into the lane's model, and a lane's
``QAR_MODEL_<TIER>`` pins still decide which model a tier is.
"""
from __future__ import annotations

from typing import Dict, Mapping, Optional

from hubofhubs.api import role_tiers
from quest_ai_runner.world.model_plumbing.spend import llm_budget

TIERS = role_tiers.TIERS
ORDER = {tier: rank for rank, tier in enumerate(TIERS)}
# A tier word that is a domain of calls and not a capability level. It stays readable so existing configs keep working, and resolves
# through the table as the role that domain's calls have: science calls are investigations (high volume, fast). A rare foundational
# scientific judgement names the ``foundational_task`` role itself.
LEGACY_TIER_ROLES: Mapping[str, str] = {"science": "learning_investigation"}

# The structure watch: a small best-tier call the hub's Proactivity times and the hub binds here, one per autopilot run. The hub's table row that
# carries it is ``watch-the-structure``, the one row of the table that is best without the person asking.
STRUCTURE_WATCH_CALL = "watch-the-structure"
STRUCTURE_WATCH_ROLE = "watch-the-structure"

# call id -> hub role. A prompt spec id is the call id of its prompt; the others name a direct call.
CALL_ROLES: Dict[str, str] = {
    # the chat turn: understanding, routing, planning, tool choice
    "route-a-message.understand": "request_classification",
    "route-a-message.planner": "request_planning",
    "route-a-message.cascade-review": "critical_review",
    "claim-reach.reach-judge": "critical_review",
    "preflight.plan-sufficiency": "critical_review",
    "replay-known-operations.fill-args": "request_extraction",
    "ground-in-intent.derive-goal-condition": "request_extraction",
    "ground-in-intent.resolve-request": "request_extraction",
    "ground-in-intent.condense-decision": "summary",
    # judgments that label the turn
    "judge-a-decision.intent-directive": "request_classification",
    "judge-a-decision.mode-release": "request_classification",
    "judge-a-decision.found-constraint": "request_classification",
    "judge-a-decision.landed-work-denial": "request_classification",
    "judge-a-decision.quest-ranking": "request_classification",
    "assist-a-terminal-session.goal-judge": "request_classification",
    "assist-a-terminal-session.ask-classify": "request_classification",
    "hand-off-a-goal.assignee": "representative_selection",
    "hand-off-a-goal.doability": "request_classification",
    "select-a-rep.explicit-ask": "representative_selection",
    "select-a-rep.judge": "representative_selection",
    "feed-context-sources.admission": "request_classification",
    "feed-context-sources.relevance": "request_classification",
    "reply-check.view": "request_classification",
    # context selection and retrieval
    "select-context.consolidate": "context_retrieval",
    "select-context.rank-files": "context_retrieval",
    "select-context.card-scores": "context_retrieval",
    "write-keyword-queries-for-a-task": "context_retrieval",
    "select-context.guidance": "context_retrieval",
    "select-context.anticipation": "context_retrieval",
    "write-search-queries-for-a-task": "context_retrieval",
    "choose-relevant-candidates-for-a-task": "context_retrieval",
    "describe-what-a-task-touches": "context_retrieval",
    "search-cards-and-specs.pool-judge": "context_retrieval",
    "spec-selection.batch-judge": "context_retrieval",
    "find-what-records-say-about-a-need": "context_retrieval",
    "describe-an-attachment.image": "context_retrieval",
    "feed-context-sources.card-update": "card_building",
    "label-context-cards.metadata": "card_building",
    "label-context-cards.categorize-files": "card_building",
    "label-context-cards.after-deep": "card_building",
    "label-context-cards.bootstrap": "card_building",
    "investigate.place": "learning_investigation",
    "investigate.reuse": "learning_investigation",
    "search-the-web.research": "web_search",
    # the answer, and everything else a person reads
    "answer.response": "response_writing",
    "answer.task-report": "response_writing",
    "answer.clarify": "response_writing",
    "answer.structure": "response_writing",
    "explain-an-answer.how-i-got-this": "summary",
    "narrate-a-turn.first-beat": "acknowledgement",
    "assist-a-terminal-session.ack": "acknowledgement",
    "reply-in-steps.interim-progress": "status_narration",
    "narrate-a-turn.progress": "status_narration",
    "milestone-progress.deliverable": "response_writing",
    "milestone-progress.judgment": "request_classification",
    # checks on a run and its result
    "verify-goal.verdict": "stop_decision",
    # the one call that makes the found-constraint, reply-check view and answer judgments of a reply together: a check on a result, as verify-goal.verdict is
    "verify-answer.verdicts": "stop_decision",
    # fixing only the form of a finished result (a missing report block, a section to reorder, the wording of a draft): fast, never raised
    "fix-result-form.rewrite": "request_classification",
    # does a finished output need a person: the hub's small structured views and the wording call, each fast and never raised
    "judge-needs-person.view": "request_classification",
    # which area of life a new quest belongs to: one small choice from a list
    "quest-decision-requests.area-of-a-new-quest": "request_classification",
    "watch-a-run.overseer": "stop_decision",
    # deep work and what a person or a task sets
    "deep-run.session": "main_session",
    "deep-run.sub-agent": "sub_agent",
    "draft-a-metric.value": "main_session",
    "autopilot.work": "main_session",
    "quest-autopilot.route-goals": "request_classification",
    "declare-where-requests-and-decisions-go.state-ask-facts": "request_classification",      # the facts of one pending ask: classification, fast
    "answer-requests-with-practiced-operations.confirm": "request_classification",
    # the direct path (hub's carry_out): one injected fast-tier call, used for confirm-and-fill, a step's fill from earlier results, and the
    # "say" reply alike (carry_out decides how many times to call it; the role and tier are the same for all of them).
    "practiced-operation.carry-out": "request_classification",
    # the one role that may resolve to best without the person asking: bound by the hub's structure watch, one small call per autopilot run
    STRUCTURE_WATCH_CALL: STRUCTURE_WATCH_ROLE,
}


# Every AI call's owner, the call audit's baseline for the milestone "Only Quest's own is kept": "quest" when the call only makes sense for Quest
# objects (quests, goals, tasks, the account, representatives of a quest team, autopilot settings, the mailer), else the id of the hub solution
# that should answer it generically (``hubofhubs.assembler().visible()`` lists the hub's known ids; ``tests/test_call_roles.py`` checks every one
# named here exists there). ``served_by_hub`` is True only when the call already runs through that hub solution's entry today (an explicit
# ``hubofhubs.run(...)`` call, or a hub judgment class imported and called directly), never merely because the call goes through the hub's
# model caller (every call does that). Classified 2026-12-14 by reading each call's own registered ``PromptSpec.solution`` where one is
# declared, and its call site otherwise; a classification here is a reading of today's code, to be corrected as the code is.
CALL_OWNERS: Dict[str, "tuple[str, bool]"] = {
    "route-a-message.understand": ("hub:plan-a-request-into-pieces", False),
    "route-a-message.planner": ("hub:plan-a-request-into-pieces", False),
    "route-a-message.cascade-review": ("hub:plan-a-request-into-pieces", False),
    "claim-reach.reach-judge": ("hub:use-the-best-tool-of-each-category", False),
    "preflight.plan-sufficiency": ("quest", False),             # PromptSpec.solution="quest-self"
    "replay-known-operations.fill-args": ("hub:answer-requests-with-practiced-operations", False),
    "ground-in-intent.derive-goal-condition": ("hub:guide-toward-longer-term-outcomes", False),
    "ground-in-intent.resolve-request": ("hub:guide-toward-longer-term-outcomes", False),
    "ground-in-intent.condense-decision": ("hub:guide-toward-longer-term-outcomes", False),
    "judge-a-decision.intent-directive": ("hub:check-goal-completion", False),
    "judge-a-decision.mode-release": ("hub:check-goal-completion", False),
    "judge-a-decision.found-constraint": ("hub:check-goal-completion", False),
    "judge-a-decision.landed-work-denial": ("hub:check-goal-completion", False),
    "judge-a-decision.quest-ranking": ("hub:check-goal-completion", False),    # PromptSpec.solution="check-goal-completion" despite the name: a goal's ranking escalation, not Quest's ordering rules
    "assist-a-terminal-session.goal-judge": ("quest", False),    # judges a Quest goal in the CLI session
    "assist-a-terminal-session.ask-classify": ("quest", False),  # classifies a Quest ask in the CLI session
    "hand-off-a-goal.assignee": ("quest", False),                # a Quest goal to a representative of the quest's own team
    "hand-off-a-goal.doability": ("quest", False),
    "select-a-rep.explicit-ask": ("quest", False),               # a representative of a quest team, explicitly Quest's own per the owner rule
    "select-a-rep.judge": ("quest", False),
    "feed-context-sources.admission": ("hub:declare-and-read-request-sources", False),
    "feed-context-sources.relevance": ("hub:declare-and-read-request-sources", False),
    "feed-context-sources.card-update": ("hub:declare-and-read-request-sources", False),
    "reply-check.view": ("hub:check-a-decision-with-independent-views", True),            # reply_views.py imports and calls the hub's AgreementCheck directly
    "select-context.consolidate": ("hub:retrieve-context-within-a-token-budget", False),
    "select-context.rank-files": ("hub:retrieve-context-within-a-token-budget", False),
    "select-context.card-scores": ("hub:retrieve-context-within-a-token-budget", False),
    "write-keyword-queries-for-a-task": ("hub:retrieve-context-within-a-token-budget", False),
    "select-context.guidance": ("hub:guide-toward-longer-term-outcomes", False),
    "select-context.anticipation": ("hub:retrieve-context-within-a-token-budget", False),
    "write-search-queries-for-a-task": ("hub:retrieve-context-within-a-token-budget", False),
    "choose-relevant-candidates-for-a-task": ("hub:retrieve-context-within-a-token-budget", False),
    "describe-what-a-task-touches": ("hub:retrieve-context-within-a-token-budget", False),
    "search-cards-and-specs.pool-judge": ("hub:find-relevant-solutions", False),
    "spec-selection.batch-judge": ("hub:apply-changes-to-esoi-specifications", False),
    "find-what-records-say-about-a-need": ("hub:retrieve-context-within-a-token-budget", False),
    "describe-an-attachment.image": ("hub:retrieve-context-within-a-token-budget", False),
    "label-context-cards.metadata": ("hub:propose-cards-from-files", False),
    "label-context-cards.categorize-files": ("hub:propose-cards-from-files", False),
    "label-context-cards.after-deep": ("hub:propose-cards-from-files", False),
    "label-context-cards.bootstrap": ("hub:propose-cards-from-files", False),
    "investigate.place": ("hub:search-the-web", False),
    "investigate.reuse": ("hub:search-the-web", False),
    "search-the-web.research": ("hub:search-the-web", False),
    "answer.response": ("hub:write-the-response", False),
    "answer.task-report": ("hub:write-the-response", False),
    "answer.clarify": ("hub:write-the-response", False),
    "answer.structure": ("hub:write-the-response", False),
    "explain-an-answer.how-i-got-this": ("hub:signal-risks-before-risky-steps", False),     # PromptSpec.solution="quest-work-shown", a QAR-local Protocol with no hub seat yet
    "narrate-a-turn.first-beat": ("hub:signal-risks-before-risky-steps", False),            # PromptSpec.solution="quest-work-shown", same as above
    "narrate-a-turn.progress": ("hub:signal-risks-before-risky-steps", False),
    "assist-a-terminal-session.ack": ("quest", False),           # acknowledges a Quest request in the CLI session
    "reply-in-steps.interim-progress": ("hub:signal-risks-before-risky-steps", False),      # PromptSpec.solution="reply-in-steps", a QAR-local Protocol with no hub seat yet
    "milestone-progress.deliverable": ("quest", False),          # writes the deliverable update of a Quest goal/milestone
    "milestone-progress.judgment": ("quest", False),
    "verify-goal.verdict": ("quest", False),                     # PromptSpec.solution="quest-self"
    "verify-answer.verdicts": ("hub:check-goal-completion", False),    # the found-constraint ("judge-a-decision.found-constraint"), "reply-check.view" and critical-data answer judgments in one call
    "fix-result-form.rewrite": ("hub:write-the-response", False),
    "judge-needs-person.view": ("hub:decide-when-to-ask-a-person", True),     # finished_work_judgment.py calls the hub's SeverityPolicy directly
    "quest-decision-requests.area-of-a-new-quest": ("quest", False),      # areas of life are Quest's own records
    "watch-a-run.overseer": ("hub:signal-risks-before-risky-steps", False),
    "deep-run.session": ("hub:delegate-work-to-agent-sessions", False),
    "deep-run.sub-agent": ("hub:delegate-work-to-agent-sessions", False),
    "draft-a-metric.value": ("hub:translate-success-into-metrics", False),
    "autopilot.work": ("quest", False),
    "declare-where-requests-and-decisions-go.state-ask-facts": ("quest", False),      # what is true of one ask: whether it is money, a policy, a default the AI can stand behind
    "quest-autopilot.route-goals": ("quest", False),             # which of a quest's named autopilots takes each goal                          # the autopilot pass's own work on Quest goals and content
    "answer-requests-with-practiced-operations.confirm": ("hub:answer-requests-with-practiced-operations", True),         # confirm_ask_for_muscle_memory calls the hub's confirm_by_model directly
    "practiced-operation.carry-out": ("hub:answer-requests-with-practiced-operations", True),        # the hub's carry_out confirms, fills and words the reply with this call
    STRUCTURE_WATCH_CALL: ("hub:watch-the-structure", True),         # "bound by the hub's structure watch, one small call per autopilot run" (module docstring)
}


def owner_of(call: str) -> "tuple[str, bool]":
    """``(owner, served_by_hub)`` of ``call``. Raises ``KeyError`` for a call with no entry, so a new call without one fails where it is written."""
    try:
        return CALL_OWNERS[call]
    except KeyError:
        raise KeyError(f"model call {call!r} has no owner in CALL_OWNERS; classify it (\"quest\" or \"hub:<solution-id>\", and served_by_hub)") from None


def call_audit() -> "tuple[str, int, int, int]":
    """The owner table as one printable report, and the three counts of the milestone "Only Quest's own is kept": Quest's own calls, general calls
    already served by a hub solution's entry, and general calls still answered here. Raises if ``CALL_ROLES`` and ``CALL_OWNERS`` disagree on which
    calls exist (``tests/test_call_roles.py`` checks this continuously; this function is also the printable table for a report)."""
    missing = sorted(set(CALL_ROLES) - set(CALL_OWNERS))
    extra = sorted(set(CALL_OWNERS) - set(CALL_ROLES))
    if missing or extra:
        raise ValueError(f"CALL_ROLES and CALL_OWNERS disagree: missing owners {missing}, extra owners {extra}")
    quest_calls = sorted(call for call, (owner, _) in CALL_OWNERS.items() if owner == "quest")
    hub_served = sorted(call for call, (owner, served) in CALL_OWNERS.items() if owner != "quest" and served)
    hub_unserved = sorted(call for call, (owner, served) in CALL_OWNERS.items() if owner != "quest" and not served)
    lines = [f"{'call':40} {'owner':28} served_by_hub"]
    for call in sorted(CALL_OWNERS):
        owner, served = CALL_OWNERS[call]
        lines.append(f"{call:40} {owner:28} {served}")
    lines.append("")
    lines.append(f"Quest's own: {len(quest_calls)} | general, served by the hub: {len(hub_served)} | general, still here: {len(hub_unserved)}")
    return "\n".join(lines), len(quest_calls), len(hub_served), len(hub_unserved)


# The reply a person's own tier (a task's tier, a chat setting) is applied to: it is the main work of that turn, so their explicit tier, best included,
# wins there (the hub's ``response_writing`` row does not let a person set a tier, so this binding says where a person's tier is the point).
PERSON_SET_CALLS = frozenset({"answer.response", "answer.task-report"})


def legacy_word_tier(word: str) -> Optional[str]:
    """The tier a legacy domain word (``science``) reads as, through its role in the table; None for any other word."""
    role = LEGACY_TIER_ROLES.get((word or "").strip().lower())
    return role_tiers.tier_for(role) if role else None


def role_of(call: str) -> str:
    """The hub role of ``call``. Raises ``KeyError`` for a call with no role, so a typo or a new call without one fails where it is written."""
    try:
        return CALL_ROLES[call]
    except KeyError:
        raise KeyError(f"model call {call!r} has no role in CALL_ROLES; add it with the hub role whose tier it should have") from None


def tier_for_call(call: str, requested: Optional[str] = None, table: Optional[Mapping[str, Mapping[str, str]]] = None, task_kind: str = "") -> str:
    """The tier ``call`` runs on: its role's tier from the hub's table, with an explicit ``requested`` tier (a person's, a task's or a lane's) applied
    under the guards in the module docstring. ``requested`` that is not a tier is ignored; the legacy word ``science`` reads as its role's tier.
    ``task_kind`` (gather, implementation, structure or review, from a classification already made on the fast tier, never from words) moves a call of the
    ``main_session`` role to the deep-work role of that kind; an empty or unknown kind leaves the role as it is (the implementation role's tier)."""
    rows = table if table is not None else role_tiers.read_table()
    role = role_of(call)
    if task_kind and role == role_tiers.MAIN_ROLE:
        role = role_tiers.deep_work_role(task_kind, rows)
    tier = tier_for_role_call(call, role, requested, rows)
    if tier == "best" and (requested or "").strip().lower() == "best":
        llm_budget.mark_user_requested_best()       # a person's explicit best: the hub's call guard lets the best tier run for it
    return tier


def tier_for_role_call(call: str, role: str, requested: Optional[str], rows: Mapping[str, Mapping[str, str]]) -> str:
    """The tier of ``role`` for ``call`` with the person's ``requested`` tier applied (the guards in the module docstring)."""
    row = rows[role]
    base = role_tiers.tier_for(role, table=rows)
    want = (requested or "").strip().lower()
    if want in LEGACY_TIER_ROLES:
        want = role_tiers.tier_for(LEGACY_TIER_ROLES[want], table=rows)
    want = role_tiers.normalise(want)
    if want not in TIERS or row.get("kind") == "classify":
        return base
    follows = (row.get("tier") or "").strip().lower() not in TIERS    # a role that follows another (a sub-agent follows the main session)
    if follows or (row.get("person_may_set") or "").strip().lower() == "yes":
        return role_tiers.tier_for(role, want, table=rows)
    if want == "best" and call not in PERSON_SET_CALLS:
        want = "quality"                      # best is a person's explicit tier on their own work, or the structure watch's, alone
    if row.get("kind") == "write":
        return want if ORDER[want] >= ORDER[base] else base
    return want


def calls_at(tier: str, table: Optional[Mapping[str, Mapping[str, str]]] = None) -> list:
    """Every call whose table tier is ``tier`` (for the record and the cost report)."""
    rows = table if table is not None else role_tiers.read_table()
    return sorted(call for call in CALL_ROLES if role_tiers.tier_for(CALL_ROLES[call], table=rows) == tier)


def spend_by_role(rows, since: float = 0.0, until: float = 0.0, table: Optional[Mapping[str, Mapping[str, str]]] = None) -> list:
    """Spend by call role and tier from the per-call records the runner already keeps (``read_call_log``: ``ts``, ``spec_id``, ``tokens_in``,
    ``tokens_out``, ``cost_usd``), over ``since`` to ``until`` (epoch seconds; 0 means open). One row per role, biggest cost first:
    ``role``, ``tier``, ``calls``, ``tokens``, ``cost_usd``, ``share`` (of total cost, 0 to 1) and ``evidence`` (the table's mark, shown for every
    role above fast; empty for fast). A call whose spec is not in ``CALL_ROLES`` (a call made with no registered prompt spec) is the role
    ``(untagged)``, so nothing is hidden."""
    rows_table = table if table is not None else role_tiers.read_table()
    totals: Dict[str, Dict[str, float]] = {}
    for row in rows:
        stamp = float(row.get("ts") or 0)
        if (since and stamp < since) or (until and stamp > until):
            continue
        spec = str(row.get("spec_id") or "")
        role = CALL_ROLES.get(spec)
        key = role if role in rows_table else "(untagged)"
        entry = totals.setdefault(key, {"calls": 0, "tokens": 0, "cost_usd": 0.0})
        entry["calls"] += 1
        entry["tokens"] += int(row.get("tokens_in") or 0) + int(row.get("tokens_out") or 0)
        entry["cost_usd"] += float(row.get("cost_usd") or 0.0)
    total_cost = sum(entry["cost_usd"] for entry in totals.values())
    report = []
    for key, entry in totals.items():
        tier = role_tiers.tier_for(key, table=rows_table) if key in rows_table else ""
        evidence = rows_table[key].get("evidence", "") if key in rows_table and tier and ORDER.get(tier, 0) > 0 else ""
        report.append({"role": key, "tier": tier, "calls": entry["calls"], "tokens": entry["tokens"], "cost_usd": round(entry["cost_usd"], 6),
                       "share": (entry["cost_usd"] / total_cost) if total_cost else 0.0, "evidence": evidence})
    return sorted(report, key=lambda r: (-r["cost_usd"], -r["calls"], r["role"]))


def render_spend_report(report: list) -> str:
    """The report as aligned text: role, tier, calls, tokens, cost, share, and the evidence mark of every role above fast."""
    lines = [f"{'role':32} {'tier':9} {'calls':>7} {'tokens':>11} {'cost USD':>10} {'share':>6}  evidence (roles above fast)"]
    for r in report:
        lines.append(f"{r['role']:32} {r['tier'] or '-':9} {r['calls']:>7} {r['tokens']:>11} {r['cost_usd']:>10.4f} {r['share'] * 100:>5.1f}%  {r['evidence']}")
    return "\n".join(lines)

"""The path a turn would take, decided without carrying anything out (decision only: no write, no deep run, no queued task).

When the selected implementation of Route a Request is ``examples_classifier`` (the default), ``decide_path`` decides the path ONCE: the labelled requests nearest in meaning to the message
are recalled and one cheap call names the path from them, the table of paths, where the message came from (``facts``) and the message before it (``before``); nothing else decides it. The chain below is the
selection ``planner_derived`` and the arm the measure compares against.

``decide_path`` runs the same steps the real turn runs before it commits to a path, in the same order, and stops at the decision:

1. the practiced-operation direct path: the model-free candidate lookup, then the hub's ``carry_out`` with a step runner that runs
   a read tool for real and only RECORDS a tool that changes something (the call is never made);
2. the reach judge's structured verdict (an order whose work lives outside what is readable and is covered by an attached
   environment is a hand-off; a status question is answered from a snapshot, with no planner call);
3. the planner's first decision (``Orchestrator._plan``).

The result is one of the nine path names below. The mapping from what the turn would have done is fields only (the plan's
action, its deep target, the keys of its reads, ``ToolSpec.mutates``, the verdict's flags); no word of any message or reply is read.

    quick_operation       the practiced direct path carried one operation out; a plan that calls one tool; a deep action on the person's own records
    account_read          a status snapshot; a plan that reads the account's sources, cards or capability menu; a plan calling several read tools
    product_docs            a plan whose reads are file sections or greps over the product documents
    web_search            a plan with a ``web`` or ``web_page`` read
    external_environment  a deep action, a deferred deep hand-off, or the reach hand-off
    ask_first             a confirm or clarify action, an answer that asks first, a practiced entry that asks first
    decline               an answer that declines an order because the records say it cannot go ahead
    no_action             an answer to a message that only informs
    direct_reply          any other answer, including a draft written in the chat
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Mapping, Optional

PATHS = ("no_action", "direct_reply", "quick_operation", "account_read", "product_docs", "web_search",
         "external_environment", "ask_first", "decline")
DOC_READ_KEYS = ("rel_path", "grep", "read_section")
WEB_READ_KEYS = ("web", "web_page")


def decision(path: str, operation: str, reason: str, started: float, calls: Optional[int]) -> Dict[str, Any]:
    return {"path": path, "operation": operation, "reason": reason, "seconds": round(time.monotonic() - started, 2), "model_calls": calls}


def read_path(reads: List[Mapping[str, Any]]) -> str:
    """The path of a plan whose action is ``read``, from the keys of its reads."""
    if any(r.get(k) is not None for r in reads for k in WEB_READ_KEYS):
        return "web_search"
    doc_only = bool(reads) and all(any(r.get(k) is not None for k in DOC_READ_KEYS) and not r.get("query") for r in reads)
    return "product_docs" if doc_only else "account_read"


def tool_path(calls: List[Mapping[str, Any]], registry: Any) -> str:
    """One tool call is one operation; several calls (or none of them an act) read across the account."""
    names = [str((c or {}).get("name") or "") for c in calls]
    specs = [registry.get(n) if registry is not None else None for n in names]
    acts = [s for s in specs if s is None or getattr(s, "mutates", True)]
    return "quick_operation" if len(names) <= 1 or acts else "account_read"


def plan_path(plan: Any, registry: Any = None) -> Dict[str, str]:
    """``{"path", "reason"}`` for one planner decision (``PlanDecision``)."""
    action = str(getattr(plan, "action", "") or "")
    target = getattr(plan, "deep_target", None)
    if action in ("confirm", "clarify"):
        return {"path": "ask_first", "reason": f"planner {action}"}
    if action == "deep":
        if target == "draft_in_chat":
            return {"path": "direct_reply", "reason": "a draft written in the chat"}
        if target == "records":
            return {"path": "quick_operation", "reason": "a deep action on the person's own records"}
        return {"path": "external_environment", "reason": "planner deep"}
    if action == "tool":
        return {"path": tool_path(list(getattr(plan, "tool_calls", None) or []), registry), "reason": "planner tool"}
    if action == "read":
        return {"path": read_path(list(getattr(plan, "reads", None) or [])), "reason": "planner read"}
    if getattr(plan, "deferred_deep", None):
        return {"path": "external_environment", "reason": "answer with deferred deep work"}
    if getattr(plan, "act_declined", False):
        return {"path": "decline", "reason": "answer declines the order"}
    if getattr(plan, "asks_first", False):
        return {"path": "ask_first", "reason": "answer asks first"}
    if getattr(plan, "user_intent", None) == "inform":
        return {"path": "no_action", "reason": "the message only informs"}
    return {"path": "direct_reply", "reason": "planner answer"}


def calls_of(provider: Any) -> Optional[int]:
    value = getattr(provider, "call_count", None)
    return int(value) if value is not None else None


def practiced_decision(orch: Any, message: str, quest_id: Optional[str], context_meta: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The direct path's own outcome with every changing step recorded and none made; None when the turn has no tools or the path is off."""
    from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request, practiced_candidates
    from quest_ai_runner.world.tools.tools import ToolContext
    cfg = orch.cfg
    if orch.tools is None or not (cfg.muscle_memory_enabled and cfg.practiced_operations_direct):
        return None
    meta = dict(context_meta or {})
    if quest_id:
        meta.setdefault("quest_id", quest_id)
    tool_ctx = ToolContext(quest_id=quest_id, user_id=meta.get("user_id"), task_id=None, meta=meta)
    recorded: List[str] = []

    def run_step(call: str, arguments: Mapping[str, Any]) -> Dict[str, Any]:
        spec = orch.tools.get(call)
        if spec is None or getattr(spec, "mutates", True):
            recorded.append(call)
            return {"ok": True, "text": "Done (decision only, nothing was changed).", "data": {}}
        result = orch.tools.invoke(call, dict(arguments), tool_ctx)
        return {"ok": bool(result.ok), "text": result.text, "data": result.data}

    model = orch.registry.resolve_role("practiced-operation.carry-out")
    provider = orch.get_provider_for_model(model)

    def ask(prompt: str) -> str:
        return str(provider.answer([{"role": "user", "content": prompt}], model=model) or "")

    found = practiced_candidates(message, cfg.practiced_operations, cfg.practiced_operations_recall)
    outcome = carry_out_request(message, cfg.practiced_operations, orch.tools.names(), ask, run_step,
                                context=str(getattr(orch.provider, "live_context", "") or "")[:800],
                                recall=cfg.practiced_operations_recall, quest_id=quest_id, approve="never", found=found)
    outcome["not_made"] = recorded
    return outcome


def examples_decision(orch: Any, message: str, ctx: Mapping[str, Any], started: float, calls: Any) -> Dict[str, Any]:
    """The one-call arm's decision: the path the nearest labelled requests and one cheap call give (``RouteError`` when the reply names no path, which ``decide_path`` reports as an error)."""
    from quest_ai_runner.intelligence.mind.request_router.examples_path import ExamplesPath, ModelPlumbing
    before = str(ctx.get("before") or "").strip() or str(ctx.get("transcript") or "").strip()[-250:]
    got = ExamplesPath(ModelPlumbing(orch), ctx.get("labelled")).route(message, {"facts": str(ctx.get("facts") or ""), "before": before})
    return decision(got["path"], "", f"one call over the nearest labelled requests: {got['reason']}", started, calls())


def decide_path(orch: Any, message: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """The decision for ``message``: ``{"path", "operation", "reason", "seconds", "model_calls"}``. Nothing is written and nothing is started.

    ``context`` may carry ``context_view`` and ``transcript`` (what the planner is shown), ``quest_id`` and ``meta`` (the turn's context meta, with ``user_id``), and for the one-call arm
    ``facts`` (where the message came from), ``before`` (the message before it; the end of the transcript when absent) and ``labelled`` (the labelled requests to recall from, else the deployment's own).
    ``model_calls`` is the provider's own call counter over the decision (None when the provider keeps none). Never raises: a failure is
    ``{"path": "error", ...}`` with the error class in ``reason``."""
    ctx = dict(context or {})
    started = time.monotonic()
    before = calls_of(orch.provider)

    def calls() -> Optional[int]:
        now = calls_of(orch.provider)
        return None if before is None or now is None else now - before
    try:
        from quest_ai_runner.self.assembler.resolve import chosen_name
        if chosen_name("route-a-request") == "examples_classifier":
            return examples_decision(orch, message, ctx, started, calls)
        outcome = practiced_decision(orch, message, ctx.get("quest_id"), ctx.get("meta") or {})
        if outcome and outcome.get("direct"):
            return decision("quick_operation", str(outcome.get("operation") or ""), "practiced direct path", started, calls())
        if outcome and outcome.get("route") == "ask_first":
            return decision("ask_first", str(outcome.get("candidate") or ""), "practiced entry that asks first", started, calls())
        verdict = orch.reach_verdict(message)
        from quest_ai_runner.intelligence.mind.planner.handoff_gate import must_hand_off
        if must_hand_off(verdict):
            return decision("external_environment", "", "reach hand-off: outside, covered, an order", started, calls())
        if verdict and verdict.get("asks_status") is True and verdict.get("asks_change") is not True:
            return decision("account_read", "status_snapshot", "status question answered from a snapshot", started, calls())
        plan = orch._plan(message, str(ctx.get("transcript") or ""), str(ctx.get("context_view") or ""), [], step=0)
        found = plan_path(plan, orch.tools)
        return decision(found["path"], "", found["reason"], started, calls())
    except Exception as error:  # noqa: BLE001 -- a decision that cannot be made is reported, never raised
        return decision("error", "", type(error).__name__, started, calls())

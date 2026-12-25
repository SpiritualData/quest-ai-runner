"""Recipe fast path: recognised requests that skip the open planner.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import time
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

from quest_ai_runner.intelligence.mind.planner.recipes import DEEP_PREFIX, RECIPE_ARGS_TOOL, RecipeRunner
from hubofhubs.api import STEP_JUDGE, plan_with_step
from hubofhubs.api import EVENT_DECISION, EVENT_DONE, EVENT_EXEC, EVENT_RESULT
from hubofhubs.api import ProgressEvent
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from hubofhubs.api import ExecutionFact, ExecutionRecord
from quest_ai_runner.world.tools.tools_status import DONE_STATUSES, RECEIPT_WORDS, ToolStatus
from quest_ai_runner.world.tools.tools import ToolContext
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import quest_scope_key
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import _Emitter
from quest_ai_runner.body.configuration.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import provider_call_accepts_tier
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorResult
from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request, count_outcome, learn_from_direct_turn
from hubofhubs.api import remove_em_dashes


def end_on_card(res: OrchestratorResult, card: str) -> None:
    """End the turn on the approval card an operation raised, as a planned confirm does; no card leaves the answer."""
    if card:
        res.kind, res.decision_id, res.question = "confirm", card, res.text


def ending_event(res: OrchestratorResult, data: Dict[str, Any]) -> ProgressEvent:
    """The one event that ends a turn an operation answered: the card it waits on, or its answer."""
    if res.decision_id:
        return ProgressEvent(type=EVENT_DECISION, text=res.text, decision_id=res.decision_id, result_kind=res.kind, data=data)
    return ProgressEvent(type=EVENT_RESULT, text=res.text, result_kind=res.kind, data=data)


class TurnNotTaken(Exception):
    """The turn's judgments came in and say another step takes it."""


class RecipesMixin:
    """Recipe fast path: recognised requests that skip the open planner."""

    # --- planner call --------------------------------------------------------

    # --- recipes (core/recipes.py) ---------------------------------------------------------

    def _recipe_scope_tags(self, quest_id: Optional[str],
                           context_meta: Optional[Dict[str, Any]]) -> Optional[List[str]]:
        meta = {**(context_meta or {})}
        if quest_id is not None:
            meta.setdefault("quest_id", quest_id)
        if meta.get("scope_tags"):
            return list(meta["scope_tags"])
        ids = self._meta_quest_ids(meta)
        return [quest_scope_key(q) for q in ids] if ids else None

    def _recipe_fill_args(self, prompt: str) -> Dict[str, Any]:
        """The ONE small model call a non-exact recipe replay makes (fast tier, structured)."""
        model = self.registry.resolve_role("replay-known-operations.fill-args")
        provider = self.get_provider_for_model(model)
        kwargs: Dict[str, Any] = {"model": model, "tool_schema": RECIPE_ARGS_TOOL}
        if provider_call_accepts_tier(provider.plan):
            kwargs["tier"] = "fast"
        raw = plan_with_step(provider, prompt, step=STEP_JUDGE, **kwargs)
        return raw if isinstance(raw, dict) else {}

    def _recipe_fast_path(self, user_message: str, *, quest_id: Optional[str],
                          context_meta: Optional[Dict[str, Any]],
                          emit: "_Emitter") -> Optional[OrchestratorResult]:
        """Replay a known operation now, or None to take the normal path. Never raises, and never hands on a request whose operation already ran."""
        outcome = None
        try:
            tags = self._recipe_scope_tags(quest_id, context_meta)
            runner = RecipeRunner(self.recipes, self.tools, fill_args=self._recipe_fill_args)
            candidates = runner.nominate(user_message, tags)
            if not candidates:
                return None
            ctx_meta = {**(context_meta or {})}
            if quest_id is not None:
                ctx_meta.setdefault("quest_id", quest_id)
            emit.status("Running a saved recipe…")
            try:                                    # same per-turn counters the normal path resets
                if hasattr(self.provider, "tokens_in"):
                    self.provider.tokens_in = 0
                    self.provider.tokens_out = 0
            except Exception:  # noqa: BLE001
                pass
            outcome = runner.try_fast_path(
                user_message,
                ToolContext(quest_id=quest_id, user_id=ctx_meta.get("user_id"),
                            task_id=ctx_meta.get("task_id"), meta=ctx_meta),
                scope_tags=tags, candidates=candidates,
                allow_mutating=self.cfg.recipe_allow_mutating)
            if outcome is None:
                return None
            record = ExecutionRecord()
            if outcome.mutates:
                done = outcome.status in DONE_STATUSES
                held = outcome.status is ToolStatus.HELD       # raised for a person: neither succeeded nor failed
                record.facts.append(ExecutionFact(
                    goal=(f"tool {outcome.tool}: {outcome.text[:200]}" if done else
                          f"tool {outcome.tool}: raised for approval, not yet done" if held else f"tool {outcome.tool}"),
                    succeeded=done, failed=not (done or held),
                    error=None if (done or held) else f"{RECEIPT_WORDS[outcome.status]}: {outcome.text[:280]}",
                    phases=["tool_call", "done" if done else outcome.status.value]))
            res = OrchestratorResult(kind="answer", text=outcome.text, steps=0,
                                     rationale=f"recipe {outcome.recipe_id} ({outcome.tool})",
                                     exit_reason="recipe", execution_record=record)
            end_on_card(res, outcome.decision_id)
            try:
                res.tokens_in = int(getattr(self.provider, "tokens_in", 0) or 0)
                res.tokens_out = int(getattr(self.provider, "tokens_out", 0) or 0)
            except Exception:  # noqa: BLE001
                pass
            emit.emit(ProgressEvent(type=EVENT_EXEC, step=0, text=f"tool {outcome.tool}",
                                    data={"phase": "done", "tool": outcome.tool,
                                          "recipe": outcome.recipe_id}))
            emit.emit(ending_event(res,
                                    data={"exit_reason": "recipe", "recipe_id": outcome.recipe_id,
                                          "llm_calls": outcome.llm_calls}))
            emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=0))
            log.info("Recipe fast path: %s via %s in %.2fs (%d model call(s))",
                     outcome.recipe_id, outcome.tool, outcome.seconds, outcome.llm_calls)
            return res
        except Exception as e:  # noqa: BLE001 -- the fast path must never break a turn
            if outcome is None:
                log.warning("Recipe fast path skipped: %s: %s", type(e).__name__, e, exc_info=True)
                return None
            log.error("Recipe ran but could not be reported in full: %s: %s", type(e).__name__, e, exc_info=True)
            return self._answered_by_operation("recipe", outcome.text, outcome.decision_id, emit)

    def _answered_by_operation(self, path: str, text: str, card: str, emit: "_Emitter") -> OrchestratorResult:
        """End the turn on what an operation that already ran returned, so no other step runs it again."""
        res = OrchestratorResult(kind="answer", text=remove_em_dashes(text), steps=0, rationale=path, exit_reason=path)
        end_on_card(res, card)
        emit.emit(ending_event(res, data={"exit_reason": path}))
        emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=0))
        return res

    def _attached_descriptions(self, attachments: Optional[List[Dict[str, Any]]]) -> str:
        """What the attached pictures and files say, as text, so an operation can fill its values from a receipt; "" when there are none or they could not be read."""
        if not attachments:
            return ""
        try:
            from quest_ai_runner.intelligence.mind.context_intake.attachments import prepare_attachments
            shown = str(prepare_attachments(attachments, model="describe-only", provider=self.provider, vision_provider=self.vision_provider or self.provider,
                                            vision_model=self.vision_model or self.registry.resolve_role("describe-an-attachment.image")).text_context or "")[:3000]
            return ("The person sent this with their message. It is part of what they said: fill the values it gives from it, under the field names listed as already known "
                    f"(a receipt or bill is one entry holding the whole amount), and invent none.\n{shown}") if shown else ""
        except Exception:  # noqa: BLE001 -- the normal path reads the attachment itself
            log.warning("attachment not described for the direct path", exc_info=True)
            return ""

    def _practiced_operation_fast_path(self, user_message: str, *, quest_id: Optional[str],
                                       context_meta: Optional[Dict[str, Any]],
                                       emit: "_Emitter", found: Optional[List[Dict[str, Any]]] = None, transcript: str = "",
                                       attachments: Optional[List[Dict[str, Any]]] = None,
                                       may_write: Optional[Callable[[], bool]] = None,
                                       may_take: Optional[Callable[[], bool]] = None) -> Tuple[Optional[OrchestratorResult], Optional[Dict[str, Any]]]:
        """Carry a request out directly (the hub's ``carry_out``) when it names exactly one practiced operation, or ``(None, result)`` to take
        the normal path with ``result`` (``carry_out_request``'s own not-direct result, or ``None`` on an early exit) handed back so the caller
        can offer its ``candidate`` to the planner instead of recalling and confirming a second time. Never raises. A step that needs the
        person's consent (``ToolStatus.HELD``) is reported to ``carry_out`` as a failed step, so it is never run directly: the normal path runs
        and asks. ``transcript`` is the conversation before this message (a host whose transcript also carries other conversations passes this one alone as ``context_meta["current_conversation"]``: a short answer
        answers only what was just said); a picture in ``attachments`` is described for the confirming call, which fills values from it. ``may_write`` is asked right before the first call
        that changes anything (the turn's path judgment may say the request is to be declined or asked about): when it says no, nothing is written and the turn takes the normal path. ``may_take``
        is asked while the first confirming call runs, before its answer, any step, second call or reply is used: the call runs beside the judgments it waits for, and is left when they give the turn to another step. When it says no the result is ``(None, None)``."""
        taking: Dict[str, bool] = {}

        def takes() -> bool:
            if "turn" not in taking:
                taking["turn"] = may_take is None or bool(may_take())
            return taking["turn"]
        outcome: Dict[str, Any] = {}
        try:
            if self.tools is None:
                return None, None
            tags = self._recipe_scope_tags(quest_id, context_meta)
            ctx_meta = {**(context_meta or {})}
            if quest_id is not None:
                ctx_meta.setdefault("quest_id", quest_id)
            if tags:
                ctx_meta.setdefault("scope_tags", tags)
            tool_ctx = ToolContext(quest_id=quest_id, user_id=ctx_meta.get("user_id"), task_id=ctx_meta.get("task_id"), meta=ctx_meta)

            judged: Dict[str, bool] = {}
            asked = {"calls": 0}

            def run_step(call: str, arguments: Mapping[str, Any]) -> Dict[str, Any]:
                if asked["calls"] and not takes():
                    raise TurnNotTaken()
                if may_write is not None and getattr(self.tools.get(call), "mutates", True):
                    if "allowed" not in judged:
                        judged["allowed"] = bool(may_write())
                    if not judged["allowed"]:
                        return {"ok": False, "text": "the request is not to be carried out directly"}
                result = self.tools.invoke(call, dict(arguments), tool_ctx)
                if result.status is ToolStatus.HELD:
                    return {"ok": False, "text": result.text}      # needs a person: the direct path falls back, the normal path asks
                return {"ok": bool(result.ok), "text": result.text, "data": result.data}      # the structured result too: a reply names things by it

            model = self.registry.resolve_role("practiced-operation.carry-out")
            provider = self.get_provider_for_model(model)

            def ask(prompt: str) -> str:
                if asked["calls"] and not takes():
                    raise TurnNotTaken()
                asked["calls"] += 1
                if asked["calls"] > 1 or may_take is None:
                    return str(provider.answer([{"role": "user", "content": prompt}], model=model) or "")
                confirming = self.start_ahead(lambda: provider.answer([{"role": "user", "content": prompt}], model=model))
                if not takes():      # the judgments are in and the turn is another step's: its confirming call is not waited for
                    raise TurnNotTaken()
                return str(self.collect_started(confirming) or "")

            started = time.monotonic()
            outcome = carry_out_request(user_message, self.cfg.practiced_operations, self.tools.names(), ask, run_step,
                                        context="\n".join(part for part in (str(getattr(self.provider, "live_context", "") or "")[:800],
                                                                              self._attached_descriptions(attachments if found != [] else None)) if part),
                                        conversation=str(ctx_meta.get("current_conversation", transcript) or ""),
                                        recall=self.cfg.practiced_operations_recall, quest_id=quest_id,
                                        approve="writes" if str(ctx_meta.get("practiced_approve") or "never") == "writes" else "never",
                                        last_operation=ctx_meta.get("last_practiced") or None, pending=ctx_meta.get("pending_practiced") or None,
                                        found=found)
            if not takes():
                return None, None
            if judged.get("allowed") is False:
                outcome = {"direct": False, "why": "the path judgment says this is to be declined or asked about", "candidate": ""}
            if not outcome.get("direct"):
                log.info("Practiced operation direct path did not take the turn: %s (candidate %s, steps run before it stopped: %s)",
                         outcome.get("why"), outcome.get("candidate") or "none", [step.get("call") if step.get("ok", True) else f"{step.get('call')} ({str(step.get('text'))[:160]})"
                                                                     for step in outcome.get("done") or []])
                return None, outcome
            count_outcome(outcome)          # what the metric reads: operations carried out, corrected, undone
            finished = outcome.get("state", "done") == "done" and not outcome.get("follow_up")
            if finished and self.cfg.practiced_operations_recall == "labeled_examples":       # the vector store is only touched where it is searched
                learn_from_direct_turn(user_message, outcome)                  # off the reply path: a thread keeps the wording of a turn that finished well
            record = ExecutionRecord()
            for step in outcome.get("steps") or []:
                record.facts.append(ExecutionFact(
                    goal=f"tool {step['call']}: {step['text'][:200]}" if step["ok"] else f"tool {step['call']}",
                    succeeded=bool(step["ok"]), failed=not step["ok"],
                    error=None if step["ok"] else step["text"][:280],
                    phases=["tool_call", "done" if step["ok"] else "failed"]))
            res = OrchestratorResult(kind="answer", text=remove_em_dashes(str(outcome.get("reply") or "")), steps=0,
                                     rationale=f"practiced operation {outcome.get('operation')}", exit_reason="practiced",
                                     execution_record=record)
            try:
                res.tokens_in = int(getattr(self.provider, "tokens_in", 0) or 0)
                res.tokens_out = int(getattr(self.provider, "tokens_out", 0) or 0)
                res.llm_calls = int(outcome.get("model_calls") or 0)
            except Exception:  # noqa: BLE001
                pass
            res.gathered = []
            card = next((str((step.get("data") or {}).get("decision_id") or "") for step in outcome.get("steps") or [] if isinstance(step.get("data"), Mapping)), "")
            end_on_card(res, card)
            # NEURAL PATHWAYS, TURN END: the direct path owes the same record a planned turn does. ``carry_out``'s own steps are already
            # in the shape the hub's ``entry_for`` wants ({kind, name, args}), so this calls the hub's ``turn_support`` directly rather
            # than ``turn_pathways.record_turn`` (which rebuilds steps from planner-shaped observations this turn never produced).
            try:
                if finished:
                    self._record_practiced_pathway(user_message, outcome, met=True, ctx_meta=ctx_meta)
            except Exception:  # noqa: BLE001
                pass
            # WHAT THE PERSON CAN DO WITH IT: the screen's object (``practiced``) for the operation this turn made, the record the server keeps to correct or undo it, and
            # for a follow-up (a correction, an undo, an answer) the earlier operation's updated record and view.
            practiced_data: Dict[str, Any] = {}
            if outcome.get("practiced"):
                practiced_data["practiced"] = outcome["practiced"]
                practiced_data["practiced_record"] = outcome.get("record")
            if outcome.get("practiced_target"):
                practiced_data["practiced_target"] = outcome["practiced_target"]
            for step in outcome.get("steps") or []:        # each call it made and what came back, as a planned turn shows its calls
                emit.emit(ProgressEvent(type=EVENT_EXEC, step=0, text=f"tool {step['call']}",
                                        data={"phase": "done" if step["ok"] else "failed", "tool": step["call"], "output": str(step["text"])[:600]}))
            emit.emit(ProgressEvent(type=EVENT_EXEC, step=0, text=f"practiced operation {outcome.get('operation')}",
                                    data={"phase": "done", "operation": outcome.get("operation")}))
            emit.emit(ending_event(res,
                                    data={"exit_reason": "practiced", "operation": outcome.get("operation"),
                                          "llm_calls": outcome.get("model_calls"), **practiced_data}))
            emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=0))
            log.info("Practiced operation fast path: %s in %.2fs (%d model call(s))",
                     outcome.get("operation"), time.monotonic() - started, outcome.get("model_calls") or 0)
            return res, outcome
        except TurnNotTaken:
            return None, None
        except Exception as e:  # noqa: BLE001 -- the direct path must never break a turn
            if not outcome.get("direct"):
                log.warning("Practiced operation fast path skipped: %s: %s", type(e).__name__, e, exc_info=True)
                return None, None
            log.error("Practiced operation ran but could not be reported in full: %s: %s", type(e).__name__, e, exc_info=True)
            return self._answered_by_operation("practiced", str(outcome.get("reply") or ""), "", emit), outcome

    def _record_practiced_pathway(self, user_message: str, outcome: Dict[str, Any], *, met: bool, ctx_meta: Dict[str, Any]) -> None:
        """Neural Pathways, turn end, for a direct-path turn: the same record a planned turn's ``turn_pathways.record_turn`` writes, built
        straight from ``carry_out``'s own steps (never raises; no log wired or no scope means nothing is written)."""
        from quest_ai_runner.intelligence.subconscious.neural_pathways.turn_pathways import active_log, scope_of
        from hubofhubs.api import as_tag_list, entry_for, record_later
        log_port = getattr(self.cfg, "pathway_log", None)
        if log_port is None or not getattr(self.cfg, "neural_pathways_enabled", True):
            return
        scope = scope_of(ctx_meta)
        if not scope:
            return
        steps = [{"kind": "tool", "name": step.get("call", ""), "args": step.get("arguments") or {}} for step in outcome.get("steps") or []]
        if not steps:
            return
        entry = entry_for(user_message, steps, met, as_tag_list(ctx_meta.get("scope_tags")))
        previous = getattr(self, "pathway_thread", None)
        started = record_later(log_port, scope, entry, previous=previous,
                               on_error=lambda error: log.debug("practiced pathway record failed", exc_info=error))
        if started is not None or previous is None or not previous.is_alive():
            self.pathway_thread = started

    def _recipe_deep_plan(self, user_message: str, *, quest_id: Optional[str],
                          context_meta: Optional[Dict[str, Any]],
                          emit: "_Emitter") -> Optional[PlanDecision]:
        """A ready ``deep`` plan for a request that repeats a saved quest-data operation, or None.

        Lexical nomination first (microseconds, no model, no index), then ONE fast-tier verdict that
        also restates the request as a self-contained goal. The caller uses the plan in place of
        the planner call and never starts the turn-start context search. Never raises.
        """
        try:
            runner = RecipeRunner(self.recipes, self.tools, fill_args=self._recipe_fill_args)
            tags = self._recipe_scope_tags(quest_id, context_meta)
            candidates = runner.nominate(user_message, tags, deep=True)
            if not candidates:
                return None
            hit = runner.deep_goal(user_message, candidates)
            if hit is None:
                return None
            recipe, goal = hit
            self.recipes.mark_used(recipe, user_message)
            emit.status("Running a saved operation…")
            log.info("Deep recipe %s matched; skipping the planner and turn-start context search",
                     recipe.id)
            return PlanDecision(action="deep", goal=goal, deep_brief=goal,
                                deep_target="quest_data",
                                rationale=f"recipe {recipe.id} ({recipe.tool})")
        except Exception as e:  # noqa: BLE001 -- the fast path must never break a turn
            log.warning("Deep recipe skipped: %s: %s", type(e).__name__, e, exc_info=True)
            return None

    def _recipe_learn_deep(self, user_message: str, plan: PlanDecision, res: Any,
                           scope_tags: Any, *, learnable: bool) -> None:
        """Save a successful quest-data deep run as a recipe. Never raises, never learns a failure."""
        try:
            if (self.recipes is None or not learnable or not self.cfg.recipe_fast_path
                    or not self.cfg.recipe_deep):
                return
            results = list(getattr(res, "deep_results", None) or [])
            # An overseer-escalated deep plan carries no deep_target, so a completed run that left a
            # write receipt through the governed runner also counts as a quest-data operation.
            if (getattr(plan, "deep_target", None) != "quest_data"
                    and not any(getattr(d, "has_write_receipt", False) for d in results)):
                return
            if not results or any(getattr(d, "deferred", False) or getattr(d, "decision_id", None)
                                  for d in results):
                return                      # only an operation that actually completed
            # Completed = every run met its goal, or the governed runner left a write receipt (the
            # goal verdict can still call a landed write unmet when the run was short on proof).
            if not (all(getattr(d, "met", False) for d in results)
                    or any(getattr(d, "has_write_receipt", False) for d in results)):
                return
            goal = (plan.goal or "").strip()
            if goal:
                self.recipes.learn(user_message, DEEP_PREFIX + "quest_data", {"goal": goal},
                                   scope_tags=scope_tags)
        except Exception:  # noqa: BLE001 -- learning a recipe never breaks a turn
            pass

    def _recipe_learner(self, user_message: str, scope_tags: Any, *,
                        learnable: bool) -> Optional[Callable[[str, Dict[str, Any]], None]]:
        """The callback that saves a successful planner tool call as a recipe (None when off).

        Only a typed user turn teaches: a queued brief or autopilot pass quotes earlier runs, so
        its text is not a request someone will type again.
        """
        if self.recipes is None or not learnable or not self.cfg.recipe_fast_path:
            return None
        store = self.recipes
        return lambda name, args: store.learn(user_message, name, args, scope_tags=scope_tags)

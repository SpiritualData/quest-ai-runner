"""The planner step and the reach judge that gates it.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import copy
import json
import threading
from typing import Any, Dict, List, Optional, Sequence
from concurrent.futures import Future, TimeoutError as FuturesTimeoutError
from collections import OrderedDict

from quest_ai_runner.intelligence.mind.planner.planner_cascade import (
    CONFIDENCE_TOOL_FIELD, PLANNER_CONFIDENCE_INSTRUCTION, REVIEW_TOOL, apply_review, build_review_digest, escalation_spec, should_escalate)
from quest_ai_runner.intelligence.mind.planner.planner_doctrine import SITUATIONAL_PROFILE, planner_situation, situational_template
from quest_ai_runner.intelligence.mind.planner.planner_prompt import (
    DEEP_FAN_OUT_CONCURRENT, DEEP_FAN_OUT_STAGED, DEFERRED_DEEP_INLINE_SEMANTICS, DEFERRED_DEEP_QUEUED_SEMANTICS, MODEL_TIER_BLOCK,
    PLANNER_DECISION_RUBRIC, _BRAINSTORM_EXIT_SIGNAL_NOTE, _BRAINSTORM_PLANNER_NOTE, _HOLD_OFF_PLANNER_NOTE, _MODE_SIGNAL_PLANNER_BLOCK,
    _RATIONALE_INSTRUCTION_NARRATE, _RATIONALE_INSTRUCTION_NARRATE_REPLAN, _RATIONALE_INSTRUCTION_PLAIN)
from quest_ai_runner.intelligence.mind.context_intake.planner_context import (
    PLANNER_TOOLS_HEAD, _render_gathered_for_planner, cap_section, already_said_tail, planner_links_block, planner_web_block)
from hubofhubs.api import STEP_JUDGE, STEP_PLAN, plan_with_step
from quest_ai_runner.body.internal_context.interface import OwnUpdates
from quest_ai_runner.body.internal_context.adapters_values import Observation, PlanDecision
from quest_ai_runner.intelligence.mind.planner.reach_judge import (
    REACH_JUDGE_TOOL, judge_prompt, normalize_verdict, parse_judge_text, verdict_block)
from quest_ai_runner.self.integrity.prompts.prompt_layers import compose_layers
from quest_ai_runner.body.configuration.orchestrator_constants import log
from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_events import _REPLAN_CONTEXT_REF, _REPLAN_TRANSCRIPT_REF
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import (
    planner_note_observation, provider_call_accepts_tier)
from quest_ai_runner.world.model_plumbing.vendor_model_caller.provider_call import provider_call_accepts_layers
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import normalize_decision
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import decide_tool_for, planner_prompt_for_profile


#: The ``tool_status`` values of a tool call that did not take effect and may be retried with better arguments.
_UNLANDED_TOOL_STATUSES = frozenset({ToolStatus.FAILED.value, ToolStatus.REFUSED.value})


class PlanningMixin:
    """The planner step and the reach judge that gates it."""

    def _plan(self, user_message: str, transcript: str, context_view: str,
              gathered: List[Dict[str, Any]], *, step: int = 0,
              narrate: bool = False, persona: str = "",
              already_said: Optional[List[str]] = None,
              brainstorm: bool = False,
              user_vetoed_task: bool = False,
              card_thread_block: str = "",
              understood_request: str = "",
              conversation_text: str = "",
              tool_pins: Sequence[str] = (),
              tool_also: Sequence[str] = (),
              turn_facts: Optional[Dict[str, Any]] = None) -> PlanDecision:
        # Step 1 (step == 0) always sees the FULL transcript + context_view. On later re-plan
        # steps, if the consumer opted in, swap the (unchanged) transcript + context_view for a
        # short reference note — the planner's job there is to react to the NEW gathered
        # observations, not to re-read context it already saw. The ANSWER path is untouched.
        plan_transcript = transcript
        plan_context = context_view
        # A tool call that did not land is the one re-plan that must still see the context: the fix for it (a missing quest id,
        # a wrong target) is a fact the context holds, and a planner told it is "unchanged since step 1" asks the person instead.
        tool_call_failed = any(str(item.get("tool_status") or "") in _UNLANDED_TOOL_STATUSES for item in gathered or [])
        if step > 0 and self.cfg.planner_abbreviate_repeat_context and not tool_call_failed:
            if transcript:
                plan_transcript = _REPLAN_TRANSCRIPT_REF
            if context_view:
                plan_context = _REPLAN_CONTEXT_REF
        # Hard caps (config-driven): the newest turns / reads survive, the oldest are cut with a
        # visible marker. The user message and tool catalog are never touched.
        plan_transcript = cap_section(plan_transcript, self.cfg.planner_transcript_max_chars, keep="tail")
        plan_context = cap_section(plan_context, self.cfg.planner_context_max_chars, keep="head")
        gmax = self.cfg.planner_gathered_max_chars
        # When narration is on, the planner writes its `rationale` as the user-facing spoken beat
        # for this step (Approach B), in the selected rep's voice — so we layer the persona on top
        # and swap in the conversational rationale instruction. No extra LLM call: the beat rides on
        # the planning call the orchestrator already makes.
        # Mode signals are opt-in: with the flag off the planner prompt carries no MODE SIGNAL
        # block, the decide schema has no `mode_signal` field, and the brainstorm note (when a
        # consumer drives the mode from its own state) omits the exit-signal exception.
        mode_signal_block = _MODE_SIGNAL_PLANNER_BLOCK if self.cfg.mode_signals_enabled else ""
        # Same no-action contract, two different reasons, and the planner is told the true one:
        # "the user has asked to think out loud" is wrong (and steers toward a rambling reply) when
        # what actually happened is that they asked a crisp question and said not to open a task.
        if user_vetoed_task:
            brainstorm_note = _HOLD_OFF_PLANNER_NOTE
        else:
            brainstorm_note = _BRAINSTORM_PLANNER_NOTE
            if self.cfg.mode_signals_enabled:
                brainstorm_note += _BRAINSTORM_EXIT_SIGNAL_NOTE
        # The compact profile also sends the compact SCHEMA: the field descriptions repeat what
        # its own actions block already says, and on a provider that renders the schema into the
        # prompt they are paid for on every call.
        compact_plan = bool(getattr(self.cfg, "planner_compact_schema", False))
        decide_tool = decide_tool_for(self.cfg.mode_signals_enabled,
                                      self.cfg.deferred_deep_queued,
                                      self.cfg.card_thread_enabled,
                                      tools=self.tools is not None,
                                      compact=compact_plan,
                                      web=self.web is not None,
                                      staged_plans=bool(getattr(self.cfg, "staged_plans", False)),
                                      done_evidence=bool(getattr(self.cfg, "done_evidence_enabled", False)))
        # THE CASCADE'S ONE EXTRA FIELD, present only when a consumer opted in, so a deployment
        # that does not use the cascade pays nothing for it. Copied before mutating: the schemas
        # above are module-level singletons on the no-variant path.
        if getattr(self.cfg, "planner_cascade", False):
            decide_tool = copy.deepcopy(decide_tool)
            decide_tool["input_schema"]["properties"]["confidence"] = dict(CONFIDENCE_TOOL_FIELD)
            # REQUIRED, not optional, and that was measured. Offered as an optional field with the
            # instruction in the prompt body, a live planner left it null on 381 of 384 decisions
            # (2026-10-05), so nothing could ever escalate. This is the same finding the card
            # thread field already recorded: an optional field is one a model quietly omits, and
            # every omission lands on the fail-safe. The fail-safe here (no confidence means no
            # escalation) is unchanged and still catches a malformed value; it just stops being
            # the norm. The description stays even under the compact schema, since this is the one
            # field whose whole purpose is a judgment rather than a value.
            required = decide_tool["input_schema"].setdefault("required", [])
            if "confidence" not in required:
                required.append("confidence")
        # The TOOLS block: only the tools relevant to THIS request (the registry narrows a large
        # catalog; the rest are searchable with a {"tools": ...} read). Layered in like the
        # brainstorm note so PLANNER_PROMPT keeps its format slots; absent entirely with no tools.
        tools_block = (PLANNER_TOOLS_HEAD + self.tools.render_planner_block(
            # Tools are ranked on the request as understood too: a follow-up ("make it evenings") names nothing a tool can be found by.
            "\n".join(part for part in (user_message, understood_request if understood_request != user_message else "") if part),
            pins=tool_pins, also=tool_also)
                       if self.tools is not None else "")
        # The WEB block: same AFTER-the-body placement as tools_block above, for the same reason
        # (a block placed before the action list is noticed but not chosen). Empty with no web
        # adapter wired, so the prompt is byte-for-byte unchanged for a deployment without one.
        web_block = "\n\n".join(
            b for b in (planner_web_block(self.web), planner_links_block(user_message, self.web, understood_request=understood_request, conversation_text=conversation_text)) if b)
        deferred_semantics = (DEFERRED_DEEP_QUEUED_SEMANTICS if self.cfg.deferred_deep_queued
                              else DEFERRED_DEEP_INLINE_SEMANTICS)
        # Per-idea threading: the TOPIC block (doctrine + this turn's candidate prior) is rendered
        # ONCE per turn by run() and passed in. Empty string when the consumer did not opt in, so
        # the prompt is byte-identical to a build without the feature.
        thread_block = card_thread_block if self.cfg.card_thread_enabled else ""
        # THE REACH VERDICT, judged once per turn on a stronger tier and cached for the re-plan
        # steps, so a multi-step turn pays for it once. It is a fact about THIS request: appended
        # AFTER the body below, and (situational profile) one of the facts the rules are picked by.
        reach = self.reach_verdict(user_message)
        planner_template = planner_prompt_for_profile(self.cfg.planner_prompt_profile)
        if (self.cfg.planner_prompt_profile or "").strip().lower() == SITUATIONAL_PROFILE:
            planner_template = situational_template(planner_situation(
                brainstorm=brainstorm, user_vetoed_task=user_vetoed_task,
                deep_available=True if (self.deep_runner or self.deep_runner_ladder or self.deep_runners) else None,
                tools_offered=self.tools is not None, reach=(reach or {}).get("reach"),
                asks_change=(reach or {}).get("asks_change"),
                has_material=bool((context_view or "").strip() or gathered), turn_facts=turn_facts)).text
        if getattr(self.cfg, "staged_plans", False):
            # The body says each entry is "a concurrent run"; with staged plans on an entry may be a
            # sequence (the schema field explains how), so the body must not contradict it.
            planner_template = planner_template.replace(DEEP_FAN_OUT_CONCURRENT, DEEP_FAN_OUT_STAGED)
        # MODEL TIER DISCIPLINE is only worth its tokens when some wired deep runner actually runs
        # against the ladder it describes (see ``model_tier_doctrine_applies``); otherwise it is
        # dead weight on every planner call (Quest's in-process chat runners never touch it).
        model_tier_block = MODEL_TIER_BLOCK if self.model_tier_doctrine_applies() else ""
        # A follow-up that only adds to the earlier request ("also for all languages") is planned WITH that request, on every step: the re-plan steps
        # abbreviate the transcript and context to a pointer, and a planner that saw only the added line asked "which task does this attach to?" (measured:
        # a clarify on the second step of a research turn, three runs in five).
        message_for_plan = user_message
        if understood_request and understood_request.strip() != (user_message or "").strip():
            message_for_plan = (f"{user_message}\n\n(This message continues the earlier exchange. THE REQUEST AS UNDERSTOOD, which is what to do now, "
                                f"in full, with the earlier request carried forward: {understood_request.strip()[:900]}. It is one piece of work: do it in this turn, "
                                "never ask which task the message attaches to and never hand it off.)")
        slots = dict(
            user_message=message_for_plan,
            transcript=plan_transcript or "(no prior messages)",
            context_view=plan_context or "(no context)",
            gathered=cap_section(_render_gathered_for_planner(
                gathered, self.cfg.planner_recent_full, self.cfg.planner_compress_over,
                current_step=step), gmax, keep="tail"),
            max_reads=self.cfg.max_reads_per_step,
            max_subq=self.cfg.max_subquestions,
            max_deep=self.cfg.max_deep_subtasks,
            mode_signal_block=mode_signal_block,
            card_thread_block=thread_block,
            deferred_deep_semantics=deferred_semantics,
            model_tier_block=model_tier_block,
            rationale_instruction=(
                (_RATIONALE_INSTRUCTION_NARRATE_REPLAN if step > 0 else _RATIONALE_INSTRUCTION_NARRATE)
                if narrate else _RATIONALE_INSTRUCTION_PLAIN),
        )
        prompt = planner_template.format(**slots)
        # Bounded hard (see NARRATION_SAID_PLANNER_MAX): the only job of this block is stopping the
        # NEXT line from echoing the shape of the one or two just said, not an audit trail of the
        # whole turn's narration.
        said_tail = already_said_tail(already_said)
        preamble_parts: List[str] = []
        if brainstorm:
            preamble_parts.append(brainstorm_note)
        if narrate and persona.strip():
            preamble_parts.append(
                "--- SPEAK AS THIS PERSONA (for your `rationale` line only) ---\n"
                + persona.strip()[:1500]
            )
        if narrate and said_tail:
            preamble_parts.append(
                "--- MOST RECENTLY SAID OUT LOUD THIS TURN (do NOT repeat, echo, or paraphrase) ---\n"
                + "\n".join(f"• {s}" for s in said_tail)
            )
        if preamble_parts:
            prompt = "\n\n".join(preamble_parts) + "\n\n" + prompt
        # AFTER the planner body, not above it: the body's own action list (read/answer/deep/...)
        # is otherwise the last word before the decision, and a live run filled tool_calls with
        # the right call but still chose "answer", so nothing ran.
        if tools_block:
            prompt = prompt + "\n\n" + tools_block
        if web_block:
            prompt = prompt + "\n\n" + web_block
        if getattr(self.cfg, "planner_cascade", False):
            prompt = prompt + "\n\n" + PLANNER_CONFIDENCE_INSTRUCTION
        reach_text = verdict_block(reach, web_configured=self.web is not None)
        if reach_text:
            prompt = prompt + "\n\n" + reach_text
        model = ((getattr(self.cfg, "planner_model", "") or "").strip()
                 or self.registry.resolve_role("route-a-message.planner", self.cfg.planner_tier))
        provider = self.get_provider_for_model(model)
        # Cache-friendly layered shape (in addition to the flattened ``prompt`` fallback above): the
        # persona rides in the stable L1 head, the context view is the stable L2 layer, and the
        # planner instructions + message + gathered are the volatile L3 tail (with the context slot
        # relocated to a pointer, since the real context now sits above in L2). Only passed to a
        # provider that accepts ``layers``; the flattened ``prompt`` remains the faithful fallback so
        # a provider without the layered surface is byte-for-byte unchanged.
        plan_kwargs: Dict[str, Any] = {"model": model, "tool_schema": decide_tool}
        if provider_call_accepts_layers(provider.plan):
            plan_body = planner_template.format(
                **dict(slots, context_view="(provided in the CONTEXT section above)"))
            tail_parts: List[str] = []
            if brainstorm:
                tail_parts.append(brainstorm_note)
            if narrate and said_tail:
                tail_parts.append(
                    "--- MOST RECENTLY SAID OUT LOUD THIS TURN (do NOT repeat, echo, or paraphrase) ---\n"
                    + "\n".join(f"• {s}" for s in said_tail)
                )
            tail_parts.append(plan_body)
            if tools_block:
                tail_parts.append(tools_block)
            if web_block:
                tail_parts.append(web_block)
            if reach_text:
                tail_parts.append(reach_text)
            plan_kwargs["layers"] = compose_layers(
                persona=(persona if (narrate and persona.strip()) else ""),
                context=plan_context or "",
                tail="\n\n".join(tail_parts),
            ).blocks()
        raw = plan_with_step(provider, prompt, step=STEP_PLAN, **plan_kwargs)
        if not raw and (getattr(self.cfg, "planner_model", "") or "").strip():
            # A pinned routing model that answered nothing (a mistyped id, an outage) gets ONE
            # retry on the planner tier, instead of every step silently taking the fail-safe.
            log.warning("Pinned planner model %r returned no decision; retrying on tier %r",
                        model, self.cfg.planner_tier)
            model = self.registry.resolve_role("route-a-message.planner", self.cfg.planner_tier)
            provider = self.get_provider_for_model(model)
            plan_kwargs["model"] = model
            if not provider_call_accepts_layers(provider.plan):
                plan_kwargs.pop("layers", None)
            raw = plan_with_step(provider, prompt, step=STEP_PLAN, **plan_kwargs)
        decision = normalize_decision(raw or {}, self.cfg, tools_enabled=self.tools is not None,
                                      web_enabled=self.web is not None, user_message=user_message,
                                      infer_tool_action=not any(str(g.get("locator") or "").startswith("tool:")
                                                                for g in (gathered or [])))
        return self.cascade_review(decision, user_message, plan_context, gathered)

    # --- the reach judge (opt in; see core/reach_judge.py) --------------------

    #: How many distinct requests' verdicts one Orchestrator keeps. A long-lived orchestrator serves
    #: many turns, and an unbounded per-message cache is a slow leak.
    REACH_VERDICT_CACHE_SIZE = 256

    def reach_judge_active(self) -> bool:
        return bool(getattr(self.cfg, "planner_reach_judge", False)
                    and (getattr(self.cfg, "read_reach_summary", "") or "").strip())

    def prefetch_reach_verdict(self, user_message: str) -> Optional[Future]:
        """Start the reach judge in the background and return its future (None when it is off).

        The judge's only inputs are the literal request and the consumer's reach summary, both
        known at the top of a turn, so there is no reason for it to sit serially in front of the
        first plan: run() starts it here, it overlaps request understanding and context assembly,
        and ``reach_verdict`` collects it. Idempotent per message: a second call for the same
        request returns the SAME future, so a turn never pays for the judge twice. The pool is a
        usage-scoped one created on the calling thread, so the judge's tokens are billed to the
        turn that asked for them.
        """
        if not self.reach_judge_active():
            return None
        key = (user_message or "")[:500]
        lock = self.__dict__.setdefault("reach_verdict_lock", threading.Lock())
        with lock:
            cache = self.__dict__.setdefault("reach_verdict_cache", OrderedDict())
            future = cache.get(key)
            if future is not None:
                cache.move_to_end(key)
                return future
            # Started in a usage scope of its own and billed to the turn when the verdict is READ (``reach_verdict``): the judge may now start before a fast path that can
            # take the turn, and a verdict nobody reads must leave that turn's counts as they were. ``start_ahead`` shuts its pool down without waiting, so the judge
            # still runs to completion and its thread exits when it returns.
            future = self.start_ahead(lambda: self.judge_reach(user_message))
            cache[key] = future
            while len(cache) > self.REACH_VERDICT_CACHE_SIZE:
                cache.popitem(last=False)
            return future

    def peek_reach_verdict(self, user_message: str) -> Optional[Dict[str, Any]]:
        """A non-blocking read of an ALREADY-FINISHED reach verdict for ``user_message``, or None.

        Never starts the judge and never waits on it: only a verdict some earlier
        ``prefetch_reach_verdict``/``reach_verdict`` call already resolved is returned. Built for
        callers that run LATER in the same turn than the planner's own (blocking) reach-verdict
        read -- e.g. a deep goal's own context assembly, or a widening retry -- where the judge's
        single small call is essentially guaranteed to have finished already, so this is free. A
        caller at the very top of the turn (the reach judge and the turn-start context prefetch
        both kick off around the same moment) will usually see a miss here, which is correct: this
        must never add latency by waiting, so it only ever reuses a verdict that was free to read.
        """
        try:
            key = (user_message or "")[:500]
            cache = self.__dict__.get("reach_verdict_cache")
            if not cache:
                return None
            future = cache.get(key)
            if future is None or not future.done():
                return None
            verdict = future.result()
            self.bill_ahead(future)
            return verdict
        except Exception:  # noqa: BLE001
            return None

    def gate_docs_fallback(self, ctx_meta: Optional[Dict[str, Any]], user_message: str) -> None:
        """Best-effort: stamp ``ctx_meta["skip_corpus_fallback"] = True`` IN PLACE when a
        non-blocking peek at an ALREADY-RESOLVED reach verdict for ``user_message`` says this
        turn's request does not live inside this corpus at all ("outside" or "world").

        This is the one place that decides whether a context assembly reached through
        ``ctx_meta`` should skip ``FileContextStore``'s keyword-grep corpus fallback (see its
        ``skip_corpus_fallback`` meta key): that fallback has no relevance signal of its own
        beyond "the keyword appears somewhere in the corpus", so it should not run at all for a
        turn the reach judge already settled as not being about this corpus. Never blocks (see
        ``peek_reach_verdict``) and never overrides a value the caller already set. No-op when
        ``ctx_meta`` is None.
        """
        if ctx_meta is None or "skip_corpus_fallback" in ctx_meta:
            return
        verdict = self.peek_reach_verdict(user_message)
        if verdict and verdict.get("reach") != "inside":
            ctx_meta["skip_corpus_fallback"] = True

    def reach_verdict(self, user_message: str) -> Optional[Dict[str, Any]]:
        """The stronger tier's answer to where what this request needs lives, or None.

        Collects the judge run() already started (see ``prefetch_reach_verdict``), or starts it now
        for a caller that plans without run(). Cached on the message itself, so the re-plan steps
        of a multi-step turn reuse the one verdict rather than paying for it again. Every failure
        path returns None, including a judge still running after
        ``planner_reach_judge_timeout_seconds``, which leaves the planner prompt byte-identical to
        a run with no judge: this is an optimisation and must never be able to take a turn down.
        """
        future = self.prefetch_reach_verdict(user_message)
        if future is None:
            return None
        timeout = float(getattr(self.cfg, "planner_reach_judge_timeout_seconds", 20.0) or 20.0)
        try:
            verdict = future.result(timeout=timeout)
            self.bill_ahead(future)
            return verdict
        except FuturesTimeoutError:
            log.warning("Reach judge still running after %.1fs, planning without a verdict",
                        timeout)
            # Settle it as "no verdict" for the rest of the turn, so a stuck judge costs this one
            # wait and not one per re-plan step.
            settled: Future = Future()
            settled.set_result(None)
            key = (user_message or "")[:500]
            with self.__dict__.setdefault("reach_verdict_lock", threading.Lock()):
                cache = self.__dict__.setdefault("reach_verdict_cache", OrderedDict())
                if cache.get(key) is future:
                    cache[key] = settled
        except Exception as e:  # noqa: BLE001
            log.warning("Reach judge failed, planning without a verdict: %s: %s",
                        type(e).__name__, str(e)[:200])
        return None

    def reach_asks_status(self, user_message: str) -> bool:
        """Whether the stronger tier's structured verdict says the request asks where something stands (a status, a priority, a count) and asks for no change.
        A second, independent report beside the request analyser's ``asks_status``: either one starts the status snapshot. False when there is no verdict."""
        verdict = self.reach_verdict(user_message)
        return bool(verdict and verdict.get("asks_status") is True and verdict.get("asks_change") is not True)

    def reach_asks_change(self, user_message: str) -> bool:
        """Whether the stronger tier's structured verdict says the request asks for a change (work done, something moved). Such a request is never answered
        as a status: the analyser's ``asks_status`` alone does not take a turn this verdict reads as asking for change. False when there is no verdict."""
        verdict = self.reach_verdict(user_message)
        return bool(verdict and verdict.get("asks_change") is True)

    def read_own_updates(self, user_message: str) -> Any:
        """Run the optional ``own_updates`` read once when the judge's structured ``asks_own_updates`` is a real
        ``True`` (never decided by words). Returns what the adapter returned (an ``OwnUpdates`` or an
        ``Observation``), or None when not asked, not offered, failed or an error observation."""
        verdict = self.reach_verdict(user_message)
        if not verdict or verdict.get("asks_own_updates") is not True:
            return None
        read = getattr(self.retrieval, "own_updates", None) if self.retrieval is not None else None
        if read is None:
            return None
        try:
            result = read()
        except Exception as e:  # noqa: BLE001 - a pre-read must never take the turn down
            log.warning("Own-updates read failed, planning without it: %s: %s", type(e).__name__, str(e)[:200])
            return None
        if result is None or getattr(result, "kind", None) == "error":
            return None
        if isinstance(result, OwnUpdates) and not (result.text or "").strip():
            return None
        return result

    def own_updates_observations(self, user_message: str, result: Any = None) -> List[Dict[str, Any]]:
        """The gathered entries for a request the reach judge says asks for the person's OWN updates.

        Used when the adapter returned a plain Observation (an ``OwnUpdates`` is answered directly by the
        run loop instead). Runs the read when ``result`` is not given. Returns the observation plus a note
        that it IS the answer; ``[]`` when not asked, not offered, or failed (the planner runs as before)."""
        obs = result if result is not None else self.read_own_updates(user_message)
        if obs is None:
            return []
        if isinstance(obs, OwnUpdates):
            obs = Observation(kind="query", locator="own_updates", text=obs.text)
        entry = obs.to_dict()
        note = planner_note_observation(
            "The request asks what is new for the person in their own work since they last looked, and "
            "the read above IS that answer. Answer from it: say what needs them first, then what "
            "finished, then what failed. Do not recall older conversations or search the web for it, "
            "and if it holds nothing new say so plainly.", "own_updates")
        return [entry, note]

    def judge_reach(self, user_message: str) -> Optional[Dict[str, Any]]:
        """Ask the judging tier the one reach question. Never raises; None on any failure."""
        summary = (getattr(self.cfg, "read_reach_summary", "") or "").strip()
        verdict = None
        try:
            model = self.registry.resolve_role("claim-reach.reach-judge", self.cfg.planner_reach_judge_tier)
            provider = self.get_provider_for_model(model)
            kwargs: Dict[str, Any] = {"model": model, "tool_schema": REACH_JUDGE_TOOL}
            if provider_call_accepts_tier(provider.plan):
                kwargs["tier"] = self.cfg.planner_reach_judge_tier
            # A provider without forced tool use (Gemini ignores ``tool_schema``) answers in whatever keys it likes; live, flash-lite put
            # the verdict "world" under ``covered_by`` and sent no ``reach``, six times in six. State the shape in the prompt too.
            shape = json.dumps(REACH_JUDGE_TOOL["input_schema"]["properties"], separators=(",", ":"))
            raw = plan_with_step(provider, judge_prompt(user_message, summary, web_configured=self.web is not None)
                                 + f"\nReply with one JSON object whose keys are exactly these properties: {shape}\n",
                                 step=STEP_JUDGE, **kwargs)
            verdict = normalize_verdict(raw) or parse_judge_text(raw)
        except Exception as e:  # noqa: BLE001
            log.warning("Reach judge failed, planning without a verdict: %s: %s",
                        type(e).__name__, str(e)[:200])
        if verdict:
            log.info("Reach verdict: %s (covered_by=%s)", verdict["reach"], verdict["covered_by"])
        return verdict

    # --- the overseer cascade (opt in; see core/planner_cascade.py) ------------

    def cascade_review(self, decision: PlanDecision, user_message: str, context_view: str,
                       gathered: List[Dict[str, Any]]) -> PlanDecision:
        """Re-decide a LOW-CONFIDENCE routing decision on a stronger model, from a short digest.

        Off unless ``cfg.planner_cascade``. Returns ``decision`` untouched when the cascade is off,
        when the planner reported no confidence or a confidence the operator did not ask to review,
        or when the review call fails: a failed overseer is never a failed turn.
        """
        self.planner_cascade_reviews = getattr(self, "planner_cascade_reviews", 0)
        self.last_plan_cascaded = False
        if not getattr(self.cfg, "planner_cascade", False):
            return decision
        if not should_escalate(decision, escalation_spec(self.cfg.planner_cascade_escalate_on)):
            return decision
        digest = build_review_digest(
            user_message, decision, PLANNER_DECISION_RUBRIC, context_view, gathered,
            max_chars=self.cfg.planner_cascade_digest_chars, web_configured=self.web is not None)
        model = self.registry.resolve_role("route-a-message.cascade-review", self.cfg.planner_cascade_tier)
        review_provider = self.get_provider_for_model(model)
        review_kwargs: Dict[str, Any] = {"model": model, "tool_schema": REVIEW_TOOL}
        if provider_call_accepts_tier(review_provider.plan):
            review_kwargs["tier"] = self.cfg.planner_cascade_tier
        try:
            raw = plan_with_step(review_provider, digest, step=STEP_JUDGE, **review_kwargs)
        except Exception as e:  # noqa: BLE001
            log.warning("Planner cascade review failed, keeping the cheap decision: %s: %s",
                        type(e).__name__, str(e)[:200])
            return decision
        self.planner_cascade_reviews += 1
        self.last_plan_cascaded = True
        reviewed = apply_review(decision, raw if isinstance(raw, dict) else None)
        if reviewed is not decision:
            log.info("Planner cascade corrected %s -> %s (confidence %s)",
                     decision.action, reviewed.action, decision.confidence)
        return reviewed

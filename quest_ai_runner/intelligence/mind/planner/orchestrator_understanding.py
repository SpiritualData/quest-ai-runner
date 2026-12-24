"""Understanding the input: decision lookups, goal condition, clarify and confirm.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from concurrent.futures import Future
from typing import Any, Callable, Dict, FrozenSet, Optional, Tuple

from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import DERIVE_GOAL_CONDITION_PROMPT, GOAL_CONDITION_SYSTEM
from hubofhubs.api import STEP_SUMMARIZE, STEP_UNDERSTAND, answer_with_reasoning
from hubofhubs.api import EVENT_DECISION, EVENT_DONE, EVENT_MILESTONE
from hubofhubs.api import ProgressEvent, bound_usage_scope
from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from quest_ai_runner.body.internal_context.adapters_values import Escalation, PlanDecision, parse_deadline
from hubofhubs.api import ExecutionRecord
from quest_ai_runner.self.integrity.prompts.prompt_specs import render_prompt
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import (
    _ACK_PHRASES, _ANAPHORA_RE, _CONCISE_DECISION_LIMIT, _clarify_question_text, _format_now_block, is_small_talk, parse_goal_condition_reply)
from quest_ai_runner.intelligence.mind.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import _Emitter
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorResult


class AheadScope:
    """The usage scope a call started ahead bills to until its result is used (a plain object: the provider's counters key their tallies by scope, weakly)."""


class UnderstandingMixin:
    # --- calls started ahead of where their result is read ----------------------

    def start_ahead(self, call: Callable[[], Any]) -> Future:
        """Start ``call`` now on a worker of its own and return its future. Its model calls are billed to a usage scope of their own, not to the turn: ``collect_ahead`` moves
        that tally onto the turn when the result is USED, so a result that is never read (the turn took another path first) leaves the turn's token and call counts exactly as
        they would have been had the call never been started. The call must only read: nothing it does may be needed to undo."""
        scope = AheadScope()

        def run() -> Any:
            with bound_usage_scope(scope):
                return call()

        pool = ThreadPoolExecutor(max_workers=1)
        try:
            future = pool.submit(run)
        finally:
            pool.shutdown(wait=False)       # the submitted call still runs to the end; this only stops the pool taking more
        future.ahead_scope, future.ahead_billed = scope, False
        return future

    def bill_ahead(self, future: Future) -> None:
        """Move the tokens and calls a started-ahead call spent onto the turn, once. Never raises."""
        scope = getattr(future, "ahead_scope", None)
        if scope is None or getattr(future, "ahead_billed", True) or not future.done():
            return
        future.ahead_billed = True
        try:
            def counted(within: AheadScope) -> Dict[str, int]:
                with bound_usage_scope(within):
                    return {name: getattr(self.provider, name, 0) or 0 for name in ("tokens_in", "tokens_out", "call_count")}
            unscoped = counted(AheadScope())      # what a provider that keeps one tally shows in any scope: it already counted the call
            spent = {name: amount - unscoped[name] for name, amount in counted(scope).items()}
            for name, amount in spent.items():
                if amount:
                    setattr(self.provider, name, (getattr(self.provider, name, 0) or 0) + amount)
        except Exception:  # noqa: BLE001 -- accounting never breaks the turn
            log.debug("ahead call usage not moved onto the turn", exc_info=True)

    def collect_ahead(self, rs: Any, name: str, fallback: Callable[[], Any]) -> Any:
        """The result of the call ``name`` started ahead for this turn (waiting for it), or ``fallback()`` when none was started or it failed."""
        future = (getattr(rs, "ahead_calls", None) or {}).get(name)
        if future is None:
            return fallback()
        try:
            result = future.result()
        except Exception:  # noqa: BLE001 -- the call is made again, the way it always was
            log.debug("ahead call %s failed; made again", name, exc_info=True)
            return fallback()
        self.bill_ahead(future)
        return result

    def start_understanding_ahead(self, rs: Any) -> None:
        """Start, before anything slow runs, the judgments of the turn's understanding that read only the person's words: the reach judge, the goal condition of a
        message that stands alone, and (when a conversation is already under way) whether the message leans on it. None needs another's answer, so they run together with
        the direct path's own confirming call instead of after it; ``collect_ahead`` hands each result to the step that used to make the call, which keeps its order and its events.
        The caller says when it applies (a live turn a person typed, with no attachment and no caller-chosen deep run); ``cfg.preplan_parallel`` turns it off."""
        rs.ahead_calls = {}
        if not getattr(self.cfg, "preplan_parallel", True):
            return
        message, now = rs.user_message, rs.now
        try:
            self.prefetch_reach_verdict(message)
            leans_possible = self.conversation_store is not None and bool(rs.conv_id)
            if leans_possible and self._needs_context_to_understand(message):
                return                  # the message cannot stand alone: it is resolved against the conversation, so no goal condition of its own is wanted
            rs.ahead_calls["goal"] = self.start_ahead(lambda: self._derive_goal_condition(message, now=now))
            if leans_possible:
                rs.ahead_calls["leans"] = self.start_ahead(lambda: self._leans_on_conversation(message, rs.conv_id))
        except Exception:  # noqa: BLE001 -- starting ahead is an optimisation
            log.debug("understanding not started ahead", exc_info=True)

    """Understanding the input: decision lookups, goal condition, clarify and confirm."""

    # --- clarify (user selection/clarification) --------------------------------

    def _concise_decision_summary(self, text: str) -> str:
        """Return a concise summary safe to store as a Quest goal CONDITION.

        A decision summary becomes a goal condition (a short done-standard), so raw text (a verbose
        planner question, a brief, dumped analysis) must not go there. A short summary passes through
        unchanged; a long one is condensed by a cheap LLM call into a one or two sentence ask, with a
        hard-truncation fallback if the model call fails. Never raises.
        """
        s = (text or "").strip()
        if len(s) <= _CONCISE_DECISION_LIMIT:
            return s
        try:
            model = self.registry.resolve_role("ground-in-intent.condense-decision", self.cfg.planner_tier)
            out = answer_with_reasoning(
                self.provider,
                [{"role": "user", "content": render_prompt("ground-in-intent.condense-decision", text=s[:6000])}],
                model=model,
                step=STEP_SUMMARIZE,
            )
            if isinstance(out, str) and out.strip():
                return out.strip()[:_CONCISE_DECISION_LIMIT]
        except Exception:  # noqa: BLE001 — condensing must never break an escalation
            pass
        return s[:_CONCISE_DECISION_LIMIT].rstrip() + " [...]"

    def quest_open_decision_ids(self, quest_id: Optional[str]) -> FrozenSet[str]:
        """Best-effort snapshot of ``quest_id``'s currently open decision ids, or empty.

        Used to find the rows a deep worker filed directly against the consumer's API (out of band from this process's own
        escalation sink) so the runner can re-file them through its own ask path (``worker_ask_adoption``): a before/after
        diff of ids, structure only. It does not say a run needs a person. Empty when there is no quest_id, no escalation sink is
        wired, or the wired sink does not support the lookup (an ordinary ``EscalationSink``
        implementing only ``escalate``) -- never raises.
        """
        if not quest_id or self.escalation is None:
            return frozenset()
        probe = getattr(self.escalation, "open_decision_ids_for_quest", None)
        if not callable(probe):
            return frozenset()
        try:
            return frozenset(probe(quest_id) or ())
        except Exception:  # noqa: BLE001 — a failed probe must never break the run
            return frozenset()

    def real_decision_id(self, decision_id: Optional[str]) -> Optional[str]:
        """``decision_id`` when it names an ask that exists, else None: a run is "blocked on an open decision" only with a real one.

        Structure only: an empty id is none, and an id the sink can say Quest has no record of (a 404) is not an open decision. When the sink cannot tell, the id stands."""
        if not decision_id or not str(decision_id).strip():
            return None
        probe = getattr(self.escalation, "decision_exists", None) if self.escalation is not None else None
        if callable(probe):
            try:
                if probe(str(decision_id)) is False:
                    log.warning("decision %r does not exist in Quest; the run is not treated as blocked on it", decision_id)
                    return None
            except Exception:  # noqa: BLE001 -- a failed probe leaves the id standing
                pass
        return str(decision_id).strip()

    def run_filed_ask_id(self, key: Optional[str], start: int, run_id: str = "") -> Optional[str]:
        """The open ask THIS run filed, by the run's own record (``consciousness/judgment_calls/run_asks.py``): the latest one recorded since ``start`` that exists, or None.
        Reads no output text and guesses nothing from a quest-wide snapshot."""
        from quest_ai_runner.consciousness.judgment_calls.run_asks import run_asks_since
        # By the task id (a run window starting at ``start``), and by the run's own id (a fresh id, so its whole record is this run's).
        rows = run_asks_since(key, start, run_id=run_id) + (run_asks_since(run_id, 0, run_id=run_id) if run_id and run_id != key else [])
        for row in reversed(rows):
            real = self.real_decision_id(row.get("decision_id"))
            if real:
                return real
        return None

    def standing_context_for(self, quest_id: Optional[str]) -> Tuple[str, str]:
        """The person's standing answers and guidance, and the asks already put to them (open or answered), as plain text for the needs-a-person judgment.
        The sink reads them from Quest; empty when it cannot (never raises)."""
        probe = getattr(self.escalation, "standing_context_for_quest", None) if self.escalation is not None else None
        if not quest_id or not callable(probe):
            return "", ""
        try:
            standing, asks = probe(quest_id)
            return str(standing or ""), str(asks or "")
        except Exception:  # noqa: BLE001 -- a failed read judges with less context, never breaks the run
            return "", ""

    def judge_needs_person(self, output: str, brief: str, quest_id: Optional[str], person: str = "") -> Dict[str, Any]:
        """Does this finished output need a person, and which question: the hub's Judgment Calls on a finished piece of work (small cross-checked structured
        calls at the fast tier, given the brief, the person's standing answers and the asks already made). Returns the hub's decision (``person_needed``, ``question``);
        no person needed when the call cannot run. The runner only files the ask through ``ask_policy.file_ask`` on the result."""
        from quest_ai_runner.consciousness.judgment_calls.finished_work_judgment import NO_PERSON, judge_finished_output
        if not (output or "").strip():
            return dict(NO_PERSON)
        try:
            model = self.registry.resolve_role("judge-needs-person.view")
            provider = self.get_provider_for_model(model)

            def ask(prompt: str) -> str:
                return str(answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, step=STEP_UNDERSTAND,
                                                 system="Answer only with the JSON asked for. Never use em dashes.") or "")
            standing, asks = self.standing_context_for(quest_id)
            return judge_finished_output(ask, output, brief, standing, asks, person)
        except Exception as error:  # noqa: BLE001 -- a judgment that cannot run asks nobody
            log.warning("judge_needs_person: could not judge (%s: %s); no ask is filed", type(error).__name__, error)
            return dict(NO_PERSON)

    # --- STEP 1: User Input Understanding ------------------------------------

    def _needs_context_to_understand(self, msg: str) -> bool:
        """Cheap, NO-LLM check: does this message lean on conversation context to be understood?

        Returns True for short/anaphoric inputs that can't stand alone — a pure acknowledgement
        ("ok", "go ahead"), a very short message (<= ~5 words), or one that leans on a pronoun /
        anaphor ("it", "that", "the first one", "as we discussed") WITHOUT a concrete noun to anchor
        it. CONSERVATIVE by design: when unsure, return False so a self-contained input skips the
        LLM hop entirely and adds zero latency. Never raises."""
        try:
            s = (msg or "").strip().lower()
            if not s:
                return False
            # Pure acknowledgement / deferral (whole message is one of the ack phrases): needs context.
            if s.rstrip(".!?") in _ACK_PHRASES:
                return True
            words = s.split()
            # Very short messages can't carry a self-contained instruction on their own.
            if len(words) <= 5:
                # A short QUESTION that names its own subject ("What's my launch budget cap?") is
                # self-contained: no pointer word, and a concrete noun anchors it. Asking the
                # resolver about it only invites a "which quest?" clarification the person never
                # needed to answer; the read that follows finds the subject in their records.
                if s.endswith("?") and not _ANAPHORA_RE.search(s):
                    anchors = [w.strip(".,!?:;\"'") for w in words]
                    if sum(1 for w in anchors if len(w) > 3 and w not in _ACK_PHRASES) >= 2:
                        return False
                return True
            # Longer messages: only treat as context-dependent when they lean on an anaphor AND have
            # no concrete noun-like anchor. We approximate "concrete noun" as a token > 3 chars that
            # is not itself a stopword/anaphor/ack word — conservative, so we DON'T fire on a request
            # that names its own subject (e.g. "update the pricing docs to mention the new tier").
            if _ANAPHORA_RE.search(s):
                _generic = _ACK_PHRASES | {
                    "the", "a", "an", "and", "or", "but", "to", "of", "for", "with", "please",
                    "can", "you", "could", "would", "will", "should", "it", "its", "that", "this",
                    "those", "these", "them", "they", "one", "first", "second", "last", "other",
                    "previous", "as", "we", "discussed", "like", "before", "same", "now", "then",
                }
                has_concrete_noun = any(
                    len(w.strip(".,!?:;\"'")) > 3 and w.strip(".,!?:;\"'") not in _generic
                    for w in words
                )
                return not has_concrete_noun
            return False
        except Exception:  # noqa: BLE001 — the gate must never break the run
            return False

    def _leans_on_conversation(self, msg: str, conv_id: str) -> bool:
        """Whether a message the cheap gate called self-contained still adds to, amends or refers back to the last exchange of THIS conversation.

        The gate above counts words and looks for pointer words, so "also this is for all languages not just English" (nine words, two nouns)
        passed as standing alone, its first message was never read with it, and the reply asked what change was meant. A person who already
        spoke in this conversation is asked about with one fast-tier judgment of the structured kind (``DEPENDS`` / ``STANDALONE``) over the last
        exchange, never by words. No earlier exchange, no call. Any failure answers False (today's behaviour). Never raises."""
        try:
            store = self.conversation_store
            if store is None or not conv_id or is_small_talk(msg):
                return False
            last = store.current_slice(conv_id, msg, recent_turns=1, max_chars=1500)
            text = (getattr(last, "text", "") or "").strip()
            if not text:
                return False
            turns = getattr(last, "turns", None)
            if isinstance(turns, (list, tuple)) and len(turns) == 1:
                return False     # the slice always holds the message just stored: with nothing before it there is no exchange to lean on, and no call to make
            prompt = (
                "Below is the last exchange of a conversation, then the person's new message. Decide whether the new message can be understood and acted on "
                "with no knowledge of the exchange, or whether it adds to, amends, narrows or points back at what was asked or answered there (an extra "
                "condition, a correction, a scope change, an answer to a question).\n\n"
                f"LAST EXCHANGE:\n{text[:1500]}\n\nNEW MESSAGE:\n{(msg or '')[:800]}\n\n"
                "Answer with one word: DEPENDS if the new message needs the exchange, STANDALONE if it does not.")
            return "DEPENDS" in (self.cheap_decision(prompt) or "").upper()
        except Exception:  # noqa: BLE001 -- the check must never break the run
            return False

    def _understand_input(self, user_message: str, conv_id: str, conv_scope: Dict[str, Any],
                          emit: "_Emitter"):
        """Resolve a short/anaphoric ``user_message`` into a self-contained GOAL CONDITION using the
        wired ``conversation_store``. Returns ``(goal_condition, conv_ctx_text, clarify_or_None)``:

          * ``goal_condition``  — the rewritten self-contained instruction (defaults to the raw
            message when resolution does not produce a better one).
          * ``conv_ctx_text``   — the conversation-context text actually pulled (current slice plus
            any related slice), so the caller can inject it into ``context_view``.
          * ``clarify_or_None`` — a short question to ask the user, or None.

        Iterative context expansion — stops as soon as the LLM resolves the message:
          1. Last 1 exchange (cheap — covers the vast majority of follow-up messages).
          2. Last 3 exchanges (if MORE_CONTEXT_NEEDED — catches multi-turn threads).
          3. Related past sessions (if still MORE_CONTEXT_NEEDED — cross-session recall).
          4. Escalate to CLARIFY if still unresolved.

        At most THREE LLM calls. Never raises (the caller also guards)."""
        store = self.conversation_store
        model = self.registry.resolve_role("ground-in-intent.resolve-request", self.cfg.planner_tier)

        def _resolve(ctx_text: str) -> str:
            prompt = render_prompt("ground-in-intent.resolve-request", 
                conv_context=ctx_text or "=== CURRENT CONVERSATION ===\n(no prior conversation available)",
                user_message=user_message)
            try:
                # Same contract as _derive_goal_condition: this call resolves a request into a
                # done-standard, it does not talk to anyone. Without it, a model handed a bare
                # message answers it, and that answer gets labelled "Understood as: ...".
                out = answer_with_reasoning(
                    self.provider, [{"role": "user", "content": prompt}], model=model,
                    step=STEP_UNDERSTAND, system=GOAL_CONDITION_SYSTEM)
            except Exception:  # noqa: BLE001 — provider error degrades to "no resolution"
                return ""
            return (out or "").strip()

        def _current_block(recent_turns: int) -> str:
            cur = store.current_slice(conv_id, user_message, recent_turns=recent_turns)
            cur_text = (cur.text or "") if cur is not None else ""
            # Label the CURRENT conversation distinctly from any OTHER conversations pulled on
            # widening, so the resolver only borrows a referent when it clearly continues it
            # (a bare "do it" / "the third one" must CLARIFY, never grab an unrelated list).
            return f"=== CURRENT CONVERSATION ===\n{cur_text}" if cur_text else ""

        # Step 1: last 1 exchange — covers most follow-ups ("ok do it", "yes", "repeat that").
        conv_ctx_text = _current_block(recent_turns=1)
        reply = _resolve(conv_ctx_text)

        if reply == "MORE_CONTEXT_NEEDED":
            # Step 2: expand to last 3 exchanges — covers multi-turn threads.
            conv_ctx_text = _current_block(recent_turns=3)
            reply = _resolve(conv_ctx_text)

        if reply == "MORE_CONTEXT_NEEDED":
            # Step 3: pull related past sessions alongside the expanded current slice.
            try:
                rel = store.related_slices(user_message, conv_scope, exclude_conv_id=conv_id)
            except Exception:  # noqa: BLE001
                rel = None
            if rel is not None and rel.text:
                related_block = f"=== OTHER PAST CONVERSATIONS (may be unrelated) ===\n{rel.text}"
                conv_ctx_text = (conv_ctx_text + "\n\n" + related_block if conv_ctx_text
                                 else related_block)
            reply = _resolve(conv_ctx_text)

        if reply == "MORE_CONTEXT_NEEDED" or reply.startswith("CLARIFY:"):
            if reply.startswith("CLARIFY:"):
                q = reply[len("CLARIFY:"):].strip() or "Could you clarify what you'd like me to do?"
            else:
                q = "Could you clarify what you'd like me to do?"
            return user_message, conv_ctx_text, q

        # A successful resolution is the goal condition; fall back to the raw message if empty.
        goal_condition = reply if reply else user_message
        return goal_condition, conv_ctx_text, None

    def tier_writer(self, tier: str):
        """A one-argument writing call on ``tier`` (resolved through the model registry, never a model name), for prose a flow keeps, such as a milestone's
        deliverable. Raises when the call fails: the caller surfaces that."""
        def write(prompt: str) -> str:
            return answer_with_reasoning(
                self.provider, [{"role": "user", "content": prompt}], model=self.registry.resolve_role("milestone-progress.deliverable", tier), step=STEP_UNDERSTAND,
                system="Answer exactly what is asked and nothing else. Never use em dashes.") or ""
        return write

    def cheap_decision(self, prompt: str) -> str:
        """One cheap-tier model call that answers a narrow question about text the caller supplies (who owns a milestone, which goal is the same work), in the words asked for.
        Raises when the call fails: the caller surfaces that, it does not guess."""
        return answer_with_reasoning(
            self.provider, [{"role": "user", "content": prompt}], model=self.registry.resolve_role("milestone-progress.judgment"), step=STEP_UNDERSTAND,
            system="Answer exactly what is asked and nothing else. Never use em dashes.") or ""

    #: A rewrite shorter than this share of the output it fixes has dropped work, not fixed its form.
    FORM_FIX_MIN_KEEP = 0.6

    def fix_result_form(self, output: str, *, gap: str, brief: str = "") -> Optional[str]:
        """ONE fast-tier call that fixes the FORM of a result whose work is done: a missing report block (the KPI REPORT), a section out of order or to
        rewrite, the wording of a draft. Returns the fixed text, or None when the call failed or its answer cannot be trusted (empty, much shorter than
        the original, or still without the KPI block the brief asked for); the caller then treats the gap as real work. No deep run, no tier
        escalation, no new session: the call sees only the existing result (and the brief's KPI section when the gap is that block)."""
        from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report as kpi
        original = str(output or "").strip()
        if not original or not str(gap or "").strip():
            return None
        kpi_spec = ""
        wants_kpi = kpi.START in str(brief or "") and kpi.parse_report(original) is None
        if wants_kpi and "## KPIs" in brief:
            kpi_spec = "\n\nTHE KPI SECTION OF THE BRIEF (what the block must hold):\n" + brief[brief.index("## KPIs"):][:3000]
        prompt = (
            "Below is the finished output of a piece of work. The work itself is done and stands. The only thing missing is its FORM, named here:\n"
            f"{gap.strip()[:600]}\n\n"
            "Return the whole output again with only that form fixed. Keep every fact, number, file name and sentence of the work as it is; add, move or "
            "reword only what the named gap needs. Where a report block is missing, write it from what the output itself says, and put 0 with a blocker "
            "saying it was not reported for any value the output does not state. Do not add new work, claims or sources. Never use em dashes. "
            "Answer with the output text only." + kpi_spec + "\n\nOUTPUT:\n" + original)
        try:
            model = self.registry.resolve_role("fix-result-form.rewrite")
            fixed = str(answer_with_reasoning(
                self.get_provider_for_model(model), [{"role": "user", "content": prompt}], model=model, step=STEP_UNDERSTAND,
                system="You fix the form of a finished result and change nothing else. Never use em dashes.") or "").strip()
        except Exception as error:  # noqa: BLE001 -- the gap then goes the ordinary way
            log.warning("fix_result_form: the fast-tier rewrite failed (%s: %s)", type(error).__name__, error)
            return None
        if not fixed or len(fixed) < self.FORM_FIX_MIN_KEEP * len(original) or (wants_kpi and kpi.parse_report(fixed) is None):
            log.info("fix_result_form: the rewrite was not usable (%d chars from %d); treating the gap as work", len(fixed), len(original))
            return None
        return fixed

    def careful_decision(self, prompt: str) -> str:
        """One model call at the verify tier for a judgement a goal's outcome rests on (does the reply address the request): a gate that can call a wrong reply met earns the stronger
        tier, where ``cheap_decision`` is for narrow lookups. Same contract: raises when the call fails, and the caller does not guess."""
        model = self.registry.resolve_role("verify-goal.verdict", self.cfg.verify_tier)
        return answer_with_reasoning(
            self.get_provider_for_model(model), [{"role": "user", "content": prompt}], model=model, step=STEP_UNDERSTAND,
            system="Answer exactly what is asked and nothing else. Never use em dashes.") or ""

    def _derive_goal_condition(
        self, user_message: str, *, now: Optional[str] = None
    ) -> Tuple[str, Optional[Dict[str, Any]]]:
        """Derive a concise, CHECKABLE done-standard for a SELF-CONTAINED input (Fix 13).

        Unlike ``_understand_input`` (the context-FETCH path, gated by
        ``_needs_context_to_understand`` and only run for anaphoric/short follow-ups), this runs for
        EVERY turn that did NOT need conversation context -- goal-condition ESTABLISHMENT is a
        separate concern from context-fetching, and now always happens. Uses ONE cheap-tier LLM call
        (no conversation history needed, since the message is already self-contained) to restate the
        message as a concrete done-standard, mirroring the deep planner's own ``goal`` field in
        spirit: "the SHORT, CHECKABLE DONE-STANDARD... the single condition that means the work is
        COMPLETE", not just a restatement.

        Query-aware retrieval routing (spec v3, work package C): the SAME reply may ALSO carry
        optional structured retrieval constraints (time_range/topic_terms/actor/content_kind), parsed
        by ``parse_goal_condition_reply`` -- no new LLM call, just more parsed from the one call this
        already makes. ``now`` (optional ISO date/datetime string) resolves relative date expressions
        in the message ("Wednesday", "last week") against a real "today"; see ``_format_now_block``.
        Returns ``(goal_condition, constraints)``; ``constraints`` is None exactly when nothing in
        the message calls for filtering -- today's behavior, byte for byte, for ``goal_condition``.

        Fails safe: any exception, or an empty/unusable reply, degrades to the raw ``user_message``
        unchanged with no constraints (today's fallback), and never breaks the run. Deliberately uses
        a CHEAP tier ("fast", never "best"): this adds one LLM round trip to every turn that reaches
        here, so it must stay fast and inexpensive.
        """
        # A bare greeting/thanks has no request to resolve. Asking a cheap model to restate it is how
        # "Hello" came back as "Hello. How can I help you with your Quests today?" and ended up
        # echoed above the reply. Skip the call: the message IS its own done-standard.
        if is_small_talk(user_message):
            return user_message, None
        # The gist, never the whole brief: a fast judgment call does not need a 110K-character
        # composed brief, and when it fails the fallback becomes the retrieval query, which must
        # not be the whole brief either (``prompt_budget.decision_excerpt``).
        from hubofhubs.api import prompt_budget
        from hubofhubs.api import decision_excerpt
        gist = decision_excerpt(user_message)
        try:
            model = self.registry.resolve_role("ground-in-intent.derive-goal-condition")
            prompt = render_prompt("ground-in-intent.derive-goal-condition",
                user_message=gist, now_block=_format_now_block(now))
            out = answer_with_reasoning(
                self.provider, [{"role": "user", "content": prompt}], model=model,
                step=STEP_UNDERSTAND, system=GOAL_CONDITION_SYSTEM)
            goal_condition, constraints = parse_goal_condition_reply(out or "")
            return (goal_condition or gist), constraints
        except Exception:  # noqa: BLE001 — must never break the run
            return gist, None

    def _run_clarify(self, plan: PlanDecision, *, quest_id: Optional[str] = None,
                     emit: Optional[_Emitter] = None, ask_inline: bool = False) -> OrchestratorResult:
        """Surface user clarification/selection need as a decision request.

        Creates a decision-request with the question and options (if any) so the user can
        respond on the frontend or terminal. Returns with kind="confirm" to trigger UI.
        ``ask_inline`` (a person is in the conversation waiting for the reply) asks the question in the reply
        and files no decision-request: the person answers by replying.
        """
        clarif = plan.clarification or {}
        question = (clarif.get("question") or "").strip() or "Need your input to proceed"
        options = clarif.get("options") or []
        allow_free = clarif.get("allow_free_input", False)
        # Same rendering the brainstorm (non-escalating) path uses, so the user is asked the same
        # question whichever way it reaches them.
        question_with_opts = _clarify_question_text(plan)

        decision_id = None
        if self.escalation is not None and not ask_inline:
            try:
                decision_id = self.escalation.escalate(Escalation(
                    # Condense to a concise done-standard: a decision summary is stored as a goal
                    # CONDITION, never a place to dump raw text.
                    summary=self._concise_decision_summary(question_with_opts),
                    kind=plan.confirm_kind or ("clarify" if options or allow_free else "approve"),
                    quest_id=quest_id,
                    default_on_silence=plan.confirm_default_on_silence or "hold",
                    deadline=parse_deadline(plan.confirm_deadline),
                    review_url=plan.confirm_review_url))
            except Exception:  # noqa: BLE001
                decision_id = None

        if emit is not None:
            emit.emit(ProgressEvent(type=EVENT_MILESTONE,
                                    text=f"Clarification needed: {question}"))

        return OrchestratorResult(kind="confirm", question=question_with_opts,
                                  decision_id=decision_id, rationale=plan.rationale)

    # --- confirm -------------------------------------------------------------

    def _run_confirm(self, plan: PlanDecision, *, quest_id: Optional[str], ask_inline: bool = False) -> OrchestratorResult:
        question = (plan.confirm_question
                    or "Before I act on this — can you confirm you'd like me to go ahead?").strip()
        decision_id = None
        if self.escalation is not None and not ask_inline:
            try:
                decision_id = self.escalation.escalate(Escalation(
                    # Condense long questions: the summary is stored as a goal CONDITION.
                    summary=self._concise_decision_summary(question),
                    kind=plan.confirm_kind or "approve", quest_id=quest_id,
                    default_on_silence=plan.confirm_default_on_silence or "hold",
                    deadline=parse_deadline(plan.confirm_deadline),
                    review_url=plan.confirm_review_url))
            except Exception:  # noqa: BLE001 — escalation failure still returns the question
                decision_id = None
        return OrchestratorResult(kind="confirm", question=question, decision_id=decision_id,
                                  rationale=plan.rationale)

    def _finish_understanding_clarify(
        self, res: OrchestratorResult, *, emit: "_Emitter", exec_record: "ExecutionRecord",
        user_message: str, ctx_meta: Dict[str, Any]) -> OrchestratorResult:
        """Terminate the turn on a STEP 1 (understanding) CLARIFY, mirroring the confirm branch of
        ``run``'s ``finish``: attach the execution record, emit the decision + done events, and run
        the best-effort ContextAssembler write-back. The planner loop is NOT run. Never raises from
        the write-back (it is wrapped). Kept tiny and parallel to ``finish`` so a clarify produced by
        understanding reports IDENTICALLY to a planner-produced confirm (executor → needs_you)."""
        res.steps = 0
        res.gathered = []
        res.execution_record = exec_record
        if self.context_assembler is not None:
            try:
                self.context_assembler.record(
                    user_message,
                    {"kind": res.kind, "steps": 0, "files": [], "response": res.question,
                     **(ctx_meta or {})},
                )
            except Exception:  # noqa: BLE001 — write-back must never break the run
                pass
        emit.emit(ProgressEvent(type=EVENT_DECISION, text=res.question,
                                decision_id=res.decision_id, result_kind="confirm"))
        emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=0))
        return res

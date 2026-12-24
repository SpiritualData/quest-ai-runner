"""Starting a turn: set-up of run-local state and the context gathered before planning.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance and in the
run-local namespace ``rs`` that ``RunMixin.run`` builds and hands from one phase to the next.
"""
from __future__ import annotations

import time
from concurrent.futures import TimeoutError as FuturesTimeoutError
from datetime import datetime
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple

from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import ASK_FIRST, DECLINE, EVENT_CONTEXT, EVENT_MODE_SIGNAL, EVENT_UNDERSTANDING, Mode
from hubofhubs.api import ProgressEvent, reply_from_reads
from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import affinity_meta
from quest_ai_runner.intelligence.mind.context_intake import shared_thread
from quest_ai_runner.body.internal_context.interface import OwnUpdates
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from hubofhubs.api import CardThreadContext, CardThreadDecision, merge_candidates, render_thread_hint
from quest_ai_runner.intelligence.mind.context_intake.context_doctrine import CACHED_HINT_GATE
from hubofhubs.api import ExecutionRecord
from quest_ai_runner.self.role_understanding.terms import ground as ground_names, person_words, view_block
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import (
    context_assembly_timeout_seconds, guidance_selection_timeout_seconds, record_context_assembly_timeout, pre_read_observation, with_assembly_deadline)
from quest_ai_runner.intelligence.mind.orchestrator_constants import DEEP_GOAL_CONDENSE_CHARS, RECIPE_SKIP_GOAL_CONTEXT, log
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue
from quest_ai_runner.body.muscle_memory.standard_operations import practiced_candidates
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import _truncate_goal, is_small_talk, message_forbids_new_task, restates_meaningfully, take_information_only, take_needs_records, take_status_flags
from quest_ai_runner.intelligence.mind.response_writer import work_trace
from quest_ai_runner.intelligence.mind.response_writer.structure_reply import open_offer_for
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_events import _project_card_metadata_for_event, _project_sources_for_event, holds_documentation
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import Narrator, TurnCardCache, _Emitter
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.context_intake.planner_context import (
    _prior_escalation_lines, _recent_conversation_turns, declined_proposals_block)
from quest_ai_runner.intelligence.mind.planner.planner_prompt import _CARD_THREAD_PLANNER_BLOCK_TEMPLATE
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import (
    build_item_usage_hint, filter_relevant, quest_scope_key, render_recent_cards)
from hubofhubs.api import AbridgedTurnState, collect_abridged_items, render_abridged_notice

from quest_ai_runner.intelligence.mind.delegation.resume_request import LEDGER as RESUME_LEDGER, is_resume_request

class RunBeginMixin:
    """Starting a turn: set-up of run-local state and the context gathered before planning."""

    def _run_begin(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """Set up the turn: run-local state, execution mode, recipe fast path, narrator and the first routing facts."""
        attachments = rs.attachments
        background_sink = rs.background_sink
        card_thread = rs.card_thread
        context_meta = rs.context_meta
        conv_id = rs.conv_id
        conv_scope = rs.conv_scope
        detach_check = rs.detach_check
        message_is_user_turn = rs.message_is_user_turn
        mode = rs.mode
        prior_escalations = rs.prior_escalations
        prior_narration = rs.prior_narration
        quest_id = rs.quest_id
        rep_preamble = rs.rep_preamble
        resume_session_id = rs.resume_session_id
        sink = rs.sink
        transcript = rs.transcript
        rs.user_message = (rs.user_message or "").strip()
        gathered: List[Dict[str, Any]] = []
        rs.gathered = gathered
        # "EXPLAIN HOW I GOT THIS" (cfg.explain_answer): the ALREADY-PROJECTED cards and sources
        # this turn actually assembled, captured at the same place EVENT_CONTEXT is emitted. Kept
        # here rather than re-derived in finish() for two reasons: what the panel shows can never
        # disagree with what the context event showed, and nothing UNPROJECTED can reach the panel
        # by some new route later (the projections deliberately strip item text and keep only
        # labels, counts and path-like items). Stays empty when the feature is off or no context
        # was assembled.
        rs.explain_cards: List[Dict[str, Any]] = []
        rs.explain_sources: List[Dict[str, Any]] = []
        # Per-run record of every minimal-intervention OVERSEER consultation (both hook points), and
        # the count both hooks share against cfg.overseer_max_signals. Stamped onto the result in
        # finish(). Stays empty (and overseer_signals None) whenever the overseer is off.
        overseer_signals: List[Dict[str, Any]] = []
        rs.overseer_signals = overseer_signals
        # NON-BLOCKING overseer plumbing (Fix 1). The overseer's provider call runs in a BACKGROUND
        # thread (same idiom as context assembly) so consulting it NEVER stalls the user-facing loop.
        #  - ``_oversee_executor``: a single per-run worker, created lazily on first consult and torn
        #    down (wait=False) in finish(); a still-running consult finishes on its own (bounded
        #    network call) and is never joined synchronously.
        #  - ``pending_oversee``: the in-flight hook-A consult submitted on a prior step, polled at
        #    the top of the next step; kept until it resolves (re-checked each step, never dropped).
        #  - ``overseer_submitted``: submissions counted against cfg.overseer_max_signals (a
        #    submitted-but-uncollected consult still counts, so the shared cap holds across both hooks).
        rs._oversee_executor: Optional[ThreadPoolExecutor] = None
        rs.pending_oversee: Optional[Dict[str, Any]] = None
        rs.overseer_submitted = 0
        # Previous step's plan (Fix 12's repeat-plan gate signal), captured just before each step's
        # planner call overwrites ``plan``. None until the first plan exists.
        rs._prev_plan_for_gate: Optional[PlanDecision] = None
        # Fix 7: the caller-supplied cross-turn escalation history, pre-formatted once for the
        # digest (see ``_prior_escalation_lines``). Computed once; reused by both hooks this run.
        _prior_escalation_digest_lines = _prior_escalation_lines(prior_escalations)
        rs._prior_escalation_digest_lines = _prior_escalation_digest_lines
        # Any DECLINED proposal in that same history is a fact the PLANNER itself must hold, not
        # only the (off-by-default) overseer, so it goes into ``context_view`` right here, the same
        # way the STAGE 1 "UNDERSTOOD REQUEST" block is prepended further below. Empty when nothing
        # in ``prior_escalations`` was refused, so this is byte-for-byte a no-op for every caller
        # that passes none.
        declined_block = declined_proposals_block(prior_escalations)
        if declined_block:
            rs.context_view = (declined_block + "\n\n" + rs.context_view
                             if rs.context_view else declined_block)
        # NAMES THE REQUEST HOLDS (an acronym such as QAR, AHOHS or ESOI): placed from QAR's and the hub's glossaries and from the files around the folders this
        # deployment works in BEFORE anything is planned, so no later step guesses what a name stands for or asks the person what it means while the files
        # were never searched. A name nothing placed is kept on the run (``rs.terms``) and the goal check below cannot call the goal met while one is open.
        rs.terms = []
        try:
            # Names are looked for in the person's own words only: a caller's wrapped lane instructions (STAY IN YOUR LANE, ONLY, do NOT ...)
            # carry capital words that are not names the person used, and a bare acronym there was asked back to the client as a question.
            rs.terms = ground_names(person_words(rs.user_message), list(getattr(self.cfg, "private_path_roots", None) or []))
            named = view_block(rs.terms)
            if named:
                rs.context_view = (named + "\n\n" + rs.context_view) if rs.context_view else named
        except Exception:  # noqa: BLE001 -- placing names only enriches the turn; it never breaks it
            log.warning("placing the names in the request failed", exc_info=True)
        # Run-local durable EXECUTION FACTS (the broken-promise guard's evidence): each deep
        # subtask that actually executes records its outcome (success/failure) here, threaded like
        # ``gathered``. Attached to the OrchestratorResult in finish().
        exec_record = ExecutionRecord()
        rs.exec_record = exec_record
        started = time.monotonic()
        rs.started = started
        cfg = self.cfg
        rs.cfg = cfg

        # ACROSS-RUN SESSION CONTINUITY, consumed ONCE. ``resume_session_id`` names the session a
        # previous RUN of this thread left behind; a turn can reach deep execution by more than one
        # route (the main deep path, a deferred hand-off, an escalation from the answer turn), and
        # only the first of them may pick that session up. A thread has one session to continue, so
        # handing the same id to a second deep call would put two workers in one transcript.
        pending_resume: Dict[str, Optional[str]] = {
            "id": (resume_session_id or "").strip() or None}

        # A RESUME the person asked for in this chat (a short "continue" after a run that ended at a limit): the session that run left is
        # continued, so the work already done is not started over. Read from the person's own words only; see ``resume_request``.
        if not pending_resume["id"] and message_is_user_turn and is_resume_request(rs.user_message):
            left_over = RESUME_LEDGER.take(conv_id)
            if left_over:
                pending_resume["id"] = left_over["handle"]
            else:       # the ledger is in memory and a restart forgets it: the host may hand back the handle it stored with the reply
                stored = str((context_meta or {}).get("available_resume_handle") or "").strip()
                if stored:
                    pending_resume["id"] = stored

        def take_resume_session() -> Optional[str]:
            sid = pending_resume["id"]
            pending_resume["id"] = None
            return sid
        rs.take_resume_session = take_resume_session

        # --- EXECUTION MODE (brainstorm latch, consumer-owned) --------------------------------
        # ``brainstorm_active`` gates every path that could ACT this turn (deep, confirm, and the
        # nets that can only ADD execution). It starts from the consumer-supplied config. Two
        # things can move it within the turn: the dedicated release judgment below (the ONLY way a
        # held latch opens; fail-safe HOLD), and a planner "enter_brainstorm" signal, which engages
        # the gating from an unlatched turn. Any other execution_mode value behaves as "normal".
        # ``mode_signal_detected`` is the first (and only) signal captured this turn, surfaced via
        # EVENT_MODE_SIGNAL + OrchestratorResult.mode_signal; the orchestrator persists nothing.
        # THE USER'S OWN VETO. When the message itself says no task may be opened ("don't create a
        # task", "just answer me here", "hold off"), this turn runs under the SAME no-action gate
        # as brainstorm mode: the planner may still choose "deep", and it is degraded to "answer"
        # at the two structural gates below, exactly as a latched turn is. Reusing that gate rather
        # than adding a new bypass is deliberate -- the invariant "a no-action turn executes nothing
        # and creates no decision-request" stays in ONE place. It is turn-scoped (re-derived from
        # each message, never latched) and immutable within the turn, so neither the release judge
        # nor a planner mode signal can clear a veto the user just gave.
        # ...but ONLY for a message the human actually typed this turn. A QUEUED TASK being
        # executed is not a conversational turn: the decision to act was already taken when the
        # task was created (a veto in chat prevents the task from existing at all), and the brief
        # the executor passes here is machine-composed -- goal briefs, carried-over notes, a
        # month's review lines. Running the veto heuristic over that text made ordinary
        # instructions inside the work ("stop asking", "do not silently drop them") read as the
        # user forbidding action, and the run degraded to a text-only answer with NO TOOLS. The
        # visible symptom was a report claiming it had looked at files and found nothing, when it
        # never had a filesystem at all -- a silent false-completion, which is the exact failure
        # this file is otherwise full of guards against.
        # A deep run the caller already decided on (``deep_goal``) is not a message to be read for a
        # veto either: the caller's code chose to run it.
        hold_off_active = (message_is_user_turn and not (rs.deep_goal or "").strip()
                           and message_forbids_new_task(rs.user_message))
        rs.hold_off_active = hold_off_active
        # The same reasoning covers the ESCALATION NETS' own hold-off check (the "is this a request
        # for a change?" fallbacks below): on a queued task's brief it would read quoted output of
        # earlier runs as the human holding off. Only a message typed this turn can hold off.
        nets_honor_hold_off = message_is_user_turn
        rs.nets_honor_hold_off = nets_honor_hold_off
        # The planner's structured verdict on what the CURRENT message asks of the assistant
        # (``PlanDecision.user_intent``): the latest one any planner step this turn gave. The
        # escalation nets below honor it in place of the retired regex net over the message.
        # None = no planner step gave a usable verdict (planner error, a path with no planner
        # call): the nets then ask ``judge_execution_directive`` instead.
        rs.turn_user_intent: Optional[str] = None
        rs.turn_delivery: Optional[str] = None
        rs.turn_needs_records: Optional[bool] = None
        rs.status_snapshot = False             # a code-composed snapshot is in the gathered reads and the plan is forced to answer from it
        rs.critical_data = []                  # what the request depends on, declared and read at turn start (critical_data_pass); the check after the answer reads it
        rs.plan_one_day = False                # the analyser's report that a plan request covers a single day (a plan_day directive, no counts line)
        rs.status_lead = ""                    # a status reply's code-written first sentence (status_snapshot.lead_sentence), put on after the repairs
        rs.status_follow = ""                  # the code-written next goal after the lead's, closing a status reply whose writer added nothing
        rs.status_stems = None                 # the word stems of the quest's records, which a status sentence must share to hold a fact
        rs.status_layout = ""                  # a plan's code-written day layout
        rs.status_insight = ""                 # status_snapshot.insight: the first action, the progress read, or a first goal, checked by code
        rs.status_next_step = False            # the analyser's ``asks_next_step``: a next-step reply, not a status (its own lead and directive)
        rs.saves_to_records = False      # the request analyser's report: the message orders something added or saved in the person's records, so the reply text is not the whole work
        rs.writes_text = False      # the request analyser's report: the message asks for a piece of text to use and nothing else (set after understanding)
        rs.turn_information_only = False      # the request analyser's report: the message only asks to be told something (set after understanding)
        rs.records_free = False
        if hold_off_active:
            log.info("User message forbids opening a task this turn; running under the no-action "
                     "gate (planner deep/confirm will degrade to answer).")
        rs.brainstorm_active = (cfg.execution_mode == "brainstorm") or cfg.answer_only or hold_off_active
        rs.mode_signal_detected: Optional[str] = None
        # --- PER-IDEA THREADING (the idea IS the card; opt-in via cfg.card_thread_enabled) -------
        # ``card_thread_ctx`` is the consumer's per-turn thread context (active card + the cards it
        # always wants offered). ``card_thread_decision`` is what the planner resolved this turn,
        # stamped onto the result in finish(). Both stay None when the flag is off, so the run is
        # byte-identical to a build without the feature.
        card_thread_ctx: Optional[CardThreadContext] = (
            CardThreadContext.coerce(card_thread) if cfg.card_thread_enabled else None)
        rs.card_thread_ctx = card_thread_ctx
        rs.card_thread_decision: Optional[CardThreadDecision] = None
        rs.card_thread_block: str = ""
        rs.card_thread_candidate_ids: List[str] = []
        # The action ("deep"/"confirm"/"clarify") the turn chose that the brainstorm latch degraded
        # to "answer", if any. Feeds the no-action acknowledgment steer on the answer path so the
        # reply can say the work was held rather than silently dropping it.
        rs.brainstorm_suppressed_action: Optional[str] = None
        # Direct tool calls (core/tools.py): whether any ran this turn, and the (name, args)
        # signatures that were SETTLED (applied, held, unchanged), mapped to their status, so a re-plan that repeats a
        # settled call cannot run it twice.
        rs.tool_calls_ran = False
        tool_ok_signatures: Dict[Any, Any] = {}
        rs.tool_ok_signatures = tool_ok_signatures
        # The question a suppressed "clarify" (planner) or a suppressed understanding-clarify
        # (stage 1) wanted to park as a decision-request. While the latch is held nothing may
        # escalate, so the question rides into the REPLY instead (see BRAINSTORM_CLARIFY_ACK_PREFIX).
        rs.brainstorm_clarify_question: Optional[str] = None
        # True when the release judge LIFTED the hold on this very turn. The user just told us to
        # stop holding back and act on what was discussed, so the turn is a directive by definition:
        # it must not end as one more proposal (that is what the whole conversation already was).
        rs.brainstorm_released_this_turn = False

        # Reset per-turn token counters on the provider (if it tracks them).
        try:
            if hasattr(self.provider, "tokens_in"):
                self.provider.tokens_in = 0
                self.provider.tokens_out = 0
            rs.llm_calls0 = int(getattr(self.provider, "call_count", 0) or 0)      # the call counter is not reset: the turn's calls are the difference
        except Exception:  # noqa: BLE001
            pass

        # If a handoff is configured, route events through a FanoutSink that flips live->bg on detach.
        # We need to set up the emitter early so instant_ack can use it.
        on_detach = None
        active_sink = sink
        if background_sink is not None and detach_check is not None:
            from quest_ai_runner.consciousness.terminal.adapters_sinks import FanoutSink
            fan = FanoutSink(live=sink, background=background_sink) if sink is not None else \
                FanoutSink(live=background_sink, background=background_sink)
            active_sink = fan
            on_detach = fan.detach
        emit = _Emitter(active_sink, mode, self._status, detach_check=detach_check, on_detach=on_detach)
        rs.emit = emit
        # THE QUICK ACKNOWLEDGEMENT (the hub's contract, ``hubofhubs.api.Acknowledger``): a status marked kind "ack",
        # written by code and sent before anything slow below (the recipe lookup, context search, any model call),
        # on every live turn a person sent. A consumer that already acknowledged the turn (a web endpoint the
        # moment its stream opened) sees the same line again, which changes nothing it shows.
        if mode is Mode.LIVE and message_is_user_turn:
            emit.ack()
        # The live work trace (core/work_trace.py): None unless the consumer opted in through context_meta["work_trace"].
        rs.trace = work_trace.start(emit, context_meta)

        # --- THE UNDERSTANDING'S JUDGMENTS, STARTED NOW: the reach judge, the goal condition and the does-it-lean-on-the-conversation question read only the person's words, so
        # they run beside the fast paths below (and beside each other) instead of after them; each is collected where it used to be called. A turn a fast path takes discards them.
        # A request with a quick operation among its candidates (found with no model call) goes to the direct path first and the judgments start only when it declines:
        # started beside it they would be three model calls thrown away on every quick request. With no candidate they start at once.
        rs.ahead_calls = {}
        # A turn its caller already read for and gave the rules of (``reply_rules``) is written from those reads (``_run_reply_from_reads``): nothing below is started for it.
        written_from_reads = bool((context_meta or {}).get("reply_rules"))
        typed_now = mode is Mode.LIVE and message_is_user_turn and not (rs.deep_goal or "").strip()
        live_typed = typed_now and not attachments and not written_from_reads
        # A request to change something is carried out even when its caller read guide sections for it: a quick operation among the candidates still goes to the direct path.
        direct_possible = bool(typed_now and self.tools is not None and cfg.muscle_memory_enabled and cfg.practiced_operations_direct)
        quick_candidates: Optional[List[Dict[str, Any]]] = None
        if direct_possible:
            quick_candidates = practiced_candidates(rs.user_message, cfg.practiced_operations, cfg.practiced_operations_recall)
        rs.practiced_candidates = list(quick_candidates or [])        # the planner is shown their tools if the direct path declines
        # THE PATH, judged once and now, beside the other opening judgments; the read choice of a turn a short path may take starts with it (``orchestrator_short_paths``).
        rs.path_ahead = rs.reads_ahead = None
        if live_typed:
            self.start_path_judgments(rs)
        if live_typed and not (quick_candidates or (context_meta or {}).get("pending_practiced")):
            self.start_understanding_ahead(rs)

        # --- RECIPE FAST PATH (core/recipes.py): a known operation runs BEFORE any context search ---
        # The lookup is lexical and model-free, so it costs microseconds ahead of everything else in
        # the turn; only a strong nominee pays for one small fast-tier call (same operation? what
        # arguments?). A hit returns the tool's receipt now; a miss, a failure, or a near-miss
        # falls through to the unchanged run below.
        if (self.recipes is not None and self.tools is not None and cfg.recipe_fast_path and not written_from_reads
                and mode is Mode.LIVE and message_is_user_turn and not attachments
                and not (rs.deep_goal or "").strip()):
            _fast = self._recipe_fast_path(rs.user_message, quest_id=quest_id,
                                           context_meta=context_meta, emit=emit)
            if _fast is not None:
                return _fast
        # --- PRACTICED OPERATION, DIRECT PATH (the hub's ``carry_out``; body/muscle_memory/): a request that names exactly one practiced
        # operation is carried out itself, one or two small fast-tier model calls, with no planner call at all. Placed exactly where the
        # recipe fast path sits (before context search, understanding and the planner) and, like it, costs nothing ahead of a normal turn:
        # ``carry_out_request``'s own candidate lookup is model-free. A request beyond one operation, an unsupported request, a missing
        # argument, a tool that needs the person's consent, or a failing step all return "not direct" and the normal path runs unchanged;
        # its confirmed candidate (if any) rides on ``rs.practiced_direct_outcome`` so the planner note below never recalls and confirms twice.
        rs.practiced_direct_outcome: Optional[Dict[str, Any]] = None
        rs.reply_ahead = None
        # A path that already says the reply is a refusal or a question does not wait on the direct path: the short turn writes it (and hands the turn on when the material settles it).
        if (not (quick_candidates and (self.path_says_reply(rs) or self.only_telling_asked(rs))) and self.tools is not None and cfg.muscle_memory_enabled and cfg.practiced_operations_direct and (not written_from_reads or rs.practiced_candidates)
                and mode is Mode.LIVE and message_is_user_turn
                and not (rs.deep_goal or "").strip()):
            if written_from_reads:
                # The reply is written while the operation is confirmed, and held: an operation carried out drops it (``_run_reply_from_reads`` collects it otherwise).
                rs.reply_ahead = self.start_ahead(lambda: self.write_from_reads(rs, context_meta))
            _direct, _outcome = self._practiced_operation_fast_path(rs.user_message, quest_id=quest_id,
                                                                     context_meta=context_meta, emit=emit, found=quick_candidates,
                                                                     transcript=str(getattr(rs, "transcript", "") or ""), attachments=attachments,
                                                                     may_write=lambda: not self.path_says_reply(rs))      # nothing is written on a turn judged a refusal or a question
            if _direct is not None:
                return _direct
            rs.practiced_direct_outcome = _outcome
            if not rs.ahead_calls and live_typed:
                self.start_understanding_ahead(rs)          # the direct path declined: the normal path's judgments start now
        # DEEP RECIPE: a request that repeats a saved quest-data operation gets a ready plan, so the
        # planner call and the turn-start context search below never run for it.
        rs._forced_plan: Optional[PlanDecision] = None
        # A deep run the CALLER decided on (``Orchestrator.run(deep_goal=...)``): the plan is built
        # here from the caller's goal, so no planner call or routing can change what the turn does.
        rs.caller_deep_plan: Optional[PlanDecision] = None
        if (rs.deep_goal or "").strip():
            rs.caller_deep_plan = PlanDecision(
                action="deep", goal=_truncate_goal(self._caller_deep_goal(rs.deep_goal.strip(), getattr(rs, "now", None), emit)),
                deep_brief=rs.user_message, rationale="the caller started this deep run directly",
                deep_difficulty=(context_meta or {}).get("deep_difficulty") or None)      # the caller's kind of work picks the start the cascade measured for it
            rs._forced_plan = rs.caller_deep_plan
        if (self.recipes is not None and cfg.recipe_fast_path and cfg.recipe_deep and not written_from_reads
                and mode is Mode.LIVE and message_is_user_turn and not attachments
                and rs.caller_deep_plan is None and self._has_deep_execution_capability()):
            rs._forced_plan = self._recipe_deep_plan(rs.user_message, quest_id=quest_id,
                                                  context_meta=context_meta, emit=emit)
        # ROUTE BY PATH: when the selected Route a Request arm decides the path in one call (``DECIDES_PATH``), that call says which path serves the turn; a question about how the
        # product works reads the documentation and is answered from it (``route_to_documentation``), before any planner step can detour through the person's records.
        # Whether it runs at all is the selection cascade's answer, not a flag of this library's.
        if (rs._forced_plan is None and live_typed and not (rs.deep_goal or "").strip()):
            self.route_to_documentation(rs, emit)

        # --- INSTANT ACK (Feature 1): best-effort, no latency impact -------------------------
        # When cfg.instant_ack is True:
        #   1. Synchronously emit "Looking into this..." so the consumer gets an immediate tick.
        #   2. Launch a CHEAP one-sentence ack call IN A BACKGROUND THREAD — it runs concurrently
        #      with context assembly + the first planner step, so it adds ZERO wall-clock latency.
        # The ack prompt explicitly forbids em dashes (brand rule). A failure is swallowed.
        # The narrator unifies the old instant-ack into a single conversational train of thought:
        # its first beat (started here, concurrent with context assembly) acknowledges the new
        # message, and later beats are the planner's own conversational rationale, relayed at the
        # slow stages (read/deep) via narrator.relay() with NO extra LLM call. ``narrate`` supersedes
        # the legacy ``instant_ack`` flag. Speaks in the selected rep's persona; HOW the ack narrates
        # is overridable by the consumer via cfg.narration_system_prompt.
        narrator = Narrator(
            provider=self.provider,
            model=self.registry.resolve_role("narrate-a-turn.first-beat"),   # the first line a person reads: at least balanced, from the tier table
            emit=emit,
            persona=rep_preamble or "",
            transcript_tail=transcript,
            system_prompt=cfg.narration_system_prompt,
            enabled=bool(cfg.narrate or cfg.instant_ack),
            # The quick model ack runs on every live turn, cheap information turns included (the placeholder status goes out first, by code).
            # A consumer that already started it at the TURN's start, before its own pre-run work, says so in context_meta and gets one call, not two.
            model_ack=not (context_meta or {}).get("quick_ack_early"),
            prior_narration=prior_narration,
        )
        rs.narrator = narrator
        if narrator.enabled:
            narrator.begin(rs.user_message)

        # --- THE REACH JUDGE, started now so it overlaps everything before the first plan -------
        # Its inputs are only the literal request and the consumer's reach summary, so it does not
        # need to wait for understanding, context or guidance. Run serially in front of the first
        # plan it measured +0.7s p50 per turn on a cheap planner (2026-10-05); started here, the
        # first _plan() only collects a result that is normally already there. No-op when off.
        # Known cost, accepted: a turn that ends before planning (an understanding clarify) has
        # paid for one judge call (~1k input tokens) that nobody reads.
        if not (context_meta or {}).get("reply_rules"):         # a turn written from its reads is never planned
            self.prefetch_reach_verdict(rs.user_message)

        # --- ContextAssembler: pre-flight context injection (optional fifth adapter) -----------
        # When a ContextAssembler is wired, call assemble() once before the loop so task-specific
        # context is GUARANTEED applied, not left to the reactive gather. It COMPOSES with any
        # context_view the caller already supplied (e.g. a Quest AI chat's bound-quest context):
        # the assembled cards go FIRST, then the caller's context, so cards apply even when the
        # caller provided its own grounding. Panel context-docs / chat uploads (``attachments``)
        # append below, so a single run grounds on cards + caller context + Quest-panel docs.
        # Best-effort: any exception leaves the run unchanged.
        # ``_ctx_meta`` carries the caller's identity/scope (quest_id, plus anything in
        # ``context_meta`` such as user_id/team_id) so a multi-tenant assembler (e.g. a Quest-backed
        # one in quest-backend serving all users) can scope its lookup to the right user/team/quest.
        # The default FileContextStore ignores it. Threaded to both assemble() and record().
        # Context assembly (a corpus search) can be slow, so it runs in a BACKGROUND THREAD
        # concurrently with the ack call and guidance selection — the same pattern as the
        # instant-ack above.  We start it here, do the fast synchronous work below, then
        # collect the result with a short timeout so corpus search never blocks the turn.
        # ``_ctx_meta`` carries the caller's identity/scope (quest_id, plus anything in
        # ``context_meta`` such as user_id/team_id) so a multi-tenant assembler (e.g. a Quest-backed
        # one in quest-backend serving all users) can scope its lookup to the right user/team/quest.
        # The default FileContextStore ignores it. Threaded to both assemble() and record().
        _ctx_meta: Dict[str, Any] = {**(context_meta or {})}
        rs._ctx_meta = _ctx_meta
        # A person is typing to us and waiting for this reply: a question for them is asked in the reply, never filed as a decision-request.
        # A consumer that knows better (a person is not reading this thread) says so in ``context_meta``.
        _ctx_meta.setdefault("live_user_turn", bool(mode is Mode.LIVE and message_is_user_turn))
        rs.turn_asks = []          # decision-requests a worker raised with its own create_decision call this turn (core/ask_policy.py)
        _ctx_meta["turn_asks"] = rs.turn_asks   # the deep path's adoption of a worker's own row records into the same ledger
        rs.private_cards = []      # a shared thread: the selected cards the reply must not draw on (core/shared_thread.py)
        if quest_id is not None:
            _ctx_meta.setdefault("quest_id", quest_id)
        # Carry the conversation identity into the context meta so PER-GOAL deep context selection
        # (``_run_deep`` -> ``_assemble_for_goal`` / ``_widen_for_goal``) can pull a conversation
        # slice / related conversations for each goal. Inert when no conv_id/scope is in scope.
        if conv_id is not None:
            _ctx_meta.setdefault("conv_id", conv_id)
        if conv_scope is not None:
            _ctx_meta.setdefault("conv_scope", conv_scope)
        # PER-IDEA THREADING: the card the conversation is currently on, so a CARD-AWARE assembler
        # can prefer this idea's material (priority blending, never hard isolation: everything else
        # stays reachable). An assembler that does not know the key ignores it, so this is inert for
        # every existing assembler.
        if card_thread_ctx is not None and card_thread_ctx.active_card_id:
            _ctx_meta.setdefault("thread_card_id", card_thread_ctx.active_card_id)

        # SCOPE TAGS (see core/scope_tags.py): when this turn is scoped to one or more quests and
        # the caller didn't already supply its own ``scope_tags``, derive them from quest_id/
        # quest_ids so every downstream assembler/store can read ONE field to fence cross-quest
        # leakage (a card/vector-hit/recent-context record tagged for a different quest never
        # surfaces here). A caller that already set scope_tags explicitly is left untouched.
        _scope_tag_quest_ids = self._meta_quest_ids(_ctx_meta)
        if _scope_tag_quest_ids:
            _ctx_meta.setdefault(
                "scope_tags", [quest_scope_key(q) for q in _scope_tag_quest_ids]
            )
        if rs._forced_plan is not None:
            _ctx_meta[RECIPE_SKIP_GOAL_CONTEXT] = True

        # --- Mid-run user messages: auto-drain a wired inbox for THIS conversation ----------------
        # If the caller didn't pass an explicit ``pending_inputs`` but an ``input_inbox`` is wired,
        # build one that drains this conversation's pending messages. This makes mid-run message
        # folding work for ANY interface that pushes to the inbox (chat, Quest frontend, ...) with no
        # per-interface wiring beyond the push. The conversation key is resolved generically.
        if rs.pending_inputs is None and self.input_inbox is not None:
            # The conversation id the caller ran this turn for (``conv_id``) is read FIRST: an
            # interface pushes a mid-run message under the id of the conversation the person is in,
            # while ``quest_id`` names the quest that conversation is bound to. Reading only the
            # quest id left a quest chat's voice message in memory, never drained (2026-10-19).
            # The older key chain stays, so an interface that pushes by quest or session id works.
            _legacy_key = (quest_id or _ctx_meta.get("conversation_id")
                           or _ctx_meta.get("session_id") or _ctx_meta.get("user_id"))
            _conv_keys = [k for k in dict.fromkeys(
                [str(conv_id) if conv_id else None,
                 str(_ctx_meta.get("conversation_id")) if _ctx_meta.get("conversation_id") else None,
                 str(_legacy_key) if _legacy_key else None]) if k]
            if _conv_keys:
                _inbox = self.input_inbox

                def _drain_conversation() -> List[str]:
                    drained: List[str] = []
                    for key in _conv_keys:
                        drained.extend(_inbox.drain(key))
                    return drained

                rs.pending_inputs = _drain_conversation

    def path_says_reply(self, rs: SimpleNamespace) -> bool:
        """The judged path is ``decline`` or ``ask_first`` and short turns are on."""
        if getattr(rs, "path_ahead", None) is None or not rs.cfg.short_reply_paths:
            return False
        try:
            return (self.collect_started(rs.path_ahead) or {}).get("path") in (DECLINE, ASK_FIRST)
        except Exception:  # noqa: BLE001 -- routing only informs
            return False

    def only_telling_asked(self, rs: SimpleNamespace) -> bool:
        """Two judgments made apart agree that the turn only tells: the path is ``direct_reply`` with nothing to read, or ``account_read`` with its reads chosen, and the read
        choice found nothing to change; or the read choice names a text written in the reply ("put that as one shopping line"), which a path judged from the message alone takes for a change. The operations are then not asked about: a listing operation answers a question of judgment ("am I behind?") with its list, and costs
        a call more. An operation that waits for a value is always asked about."""
        if getattr(rs, "path_ahead", None) is None or getattr(rs, "reads_ahead", None) is None or not rs.cfg.short_reply_paths:
            return False
        if (getattr(rs, "context_meta", None) or {}).get("pending_practiced"):
            return False
        try:
            path = (self.collect_started(rs.path_ahead) or {}).get("path")
            chosen = self.collect_started(rs.reads_ahead)
            if path not in ("direct_reply", "account_read"):
                return path == "quick_operation" and chosen.only_reads and chosen.asks == "text"
            return chosen.tells(path) and bool(chosen.reads) == (path == "account_read")
        except Exception:  # noqa: BLE001 -- the judgments only inform; the direct path asks for itself
            return False

    def route_to_documentation(self, rs: SimpleNamespace, emit: Any) -> None:
        """Ask the selected Route a Request arm for the turn's path, when that arm decides the path in one call (it declares ``DECIDES_PATH``); when the path is ``product_docs``, read
        the documentation now (the retrieval's own query, the same read a planner step would make) and set the turn's plan to answer from it. Any other path, an arm that does not decide
        the path in one call (``planner_derived`` and the rest: the planner decides), or a failure leaves the turn to the planner, exactly as before. The path is kept on ``rs.chosen_path``."""
        try:
            if getattr(rs, "path_ahead", None) is None:
                return
            got = self.collect_started(rs.path_ahead)
        except Exception:  # noqa: BLE001 -- routing only informs; the planner decides when it cannot
            log.warning("route by path skipped", exc_info=True)
            return
        if not got:
            return
        rs.chosen_path = got["path"]
        log.info("Route by path: %s (%s)", got["path"], got["reason"])
        if got["path"] != "product_docs":
            return
        emit.status("Reading the documentation…")
        try:
            read = self.retrieval.query({"text": rs.user_message}) if self.retrieval is not None else None
            if read is not None and getattr(read, "kind", "") != "error":
                rs.gathered.append(read.to_dict())
        except Exception:  # noqa: BLE001 -- the documentation may already be in the turn's view; the answer is still written from what the turn holds
            log.warning("documentation read failed", exc_info=True)
        rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False,
                                       rationale="A question about how the product works: answered from the documentation read for this turn.")
        from quest_ai_runner.intelligence.mind.request_router.examples_path import ModelPlumbing
        from quest_ai_runner.intelligence.mind.response_writer.reply_coverage import ask_first_for_wish, ask_parts_and_wish
        rs._forced_plan.request_parts, wish_only = ask_parts_and_wish(ModelPlumbing(self).ask, rs.user_message)      # no planner call on this path: the parts are listed by one cheap call, so the reply is held to every one
        rs.wish_checked = True
        ask_first_for_wish(rs._forced_plan, wish_only)      # the same call reports a wish with no goal named: the reply asks which goal first (the planner path calls the same function)

    def answer_from_snapshot(self, rs: SimpleNamespace, status_flags: Dict[str, bool], *, conv_id: Any, ctx_meta: Dict[str, Any], emit: Any,
                             attachments: Any) -> None:
        """Route a status-shaped or plan-shaped turn (the analyser's structured reports) to an answer written from a snapshot code reads, by setting
        ``rs._forced_plan``. Called from both understanding branches (a self-contained message, and one whose referent was resolved first), so a status
        question is answered the same way however it is worded. Leaves the turn alone when no snapshot applies or none could be read."""
        cfg = rs.cfg
        try:       # what this request depends on is read before the route is chosen, so a status route, the planner and the writer all start from it
            from quest_ai_runner.intelligence.critical_thinking.critical_data_pass import surface as surface_critical_data
            surface_critical_data(self, rs, ctx_meta, emit)
        except Exception:  # noqa: BLE001 -- surfacing only enriches; the check after the answer still holds the turn to it
            log.warning("critical data not surfaced", exc_info=True)
        if (self.tools is not None and rs._forced_plan is None and not attachments and rs.message_is_user_turn and getattr(cfg, "cheap_information_turns", True)
                and status_flags["asks_status"] and status_flags["across_quests"] and not self.reach_asks_change(rs.user_message)):
            # A question about the asker's quests TOGETHER (the analyser's structured ``across_quests`` report, with the status shape): no one quest is the subject, whether or
            # not the chat is pinned to one, so it is neither placed on a quest nor answered by asking which one. The open goals of every quest they can reach are read now
            # by code into one dated snapshot and the reply is written from it. A snapshot that cannot be read leaves the turn to the planner, which reads the goals itself.
            from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
            emit.status("Reading your quests and goals…")
            portfolio = status_snapshot.portfolio(self.tools, status_snapshot.reachable_quests(self.tools), next_step=bool(status_flags.get("asks_next_step")))
            log.info("Status turn across the asker's quests: snapshot %s", "read" if portfolio is not None else "not read")
            if portfolio is not None:
                rs.gathered.append(portfolio)
                rs.status_snapshot = True
                rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False,
                                               rationale="A question across the asker's quests: answered from the snapshot of their goals read for this turn.")
        if (self.tools is not None and rs._forced_plan is None and not attachments and rs.message_is_user_turn and getattr(cfg, "cheap_information_turns", True)
                and not status_flags["across_quests"]
                and (status_flags.get("plans_period")
                     or ((status_flags["asks_status"] or self.reach_asks_status(rs.user_message)) and not self.reach_asks_change(rs.user_message)))):
            # A request to lay out a coming period ("plan my week", the analyser's ``plans_period``: a plan in the reply, nothing saved) is read the same way, with the
            # quest's open goals for that period, and answered with the plan standard (``SHAPE_PLAN``). It is not gated on the reach verdict's ``asks_change``: a plan
            # reads as work to that judge, and before this a week plan went to the planner, re-read the same goals until the time cap and escalated to a deep run
            # (measured 2026-11-11 on four test quests: three ran out the six-minute cap, one was answered as a refused change).
            # Two structured reports decide it: a status shape from either the analyser or the reach verdict, and no change asked for in the reach verdict
            # ("can we get X moving?" reads as status to the analyser and as a change to the reach judge: it is work, not a status answer).
            # A status-shaped turn (the analyser's structured report) is answered from one dated snapshot of the quest read by code: no planner loop. A chat with no quest
            # open first places the question on one of the asker's quests (the quest placement); when none fits, the turn asks one short question.
            from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
            from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_snapshot import quest_state_lines
            from quest_ai_runner.intelligence.critical_thinking.critical_data_pass import offered_text
            kind = ""
            snapshot_quest = rs.quest_id
            quests = status_snapshot.reachable_quests(self.tools)
            plan = bool(status_flags.get("plans_period"))
            one_day = plan and bool(status_flags.get("plans_one_day"))      # the analyser's report that the period is a single day: no week, no counts line
            rs.plan_one_day = one_day
            log.info("Status turn: the analyser reports %s", sorted(k for k, v in status_flags.items() if v))
            snapshot = None
            if not snapshot_quest:
                log.info("Status turn: no quest open; %d reachable quest(s); find_quest offered=%s", len(quests), bool(self.tools.get("find_quest")))
                from quest_ai_runner.intelligence.mind.context_intake import quoted_phrase
                # The conversation's last exchange goes to the placement: a follow-up that names nothing continues the quest of the message before it.
                previous = quoted_phrase.previous_reply(self.conversation_store, conv_id, rs.user_message) if self.conversation_store is not None and conv_id else ""
                snapshot_quest = self.judge_quest_for_turn(rs.user_message, previous, quests, None) if quests else None
                if quests and not snapshot_quest:
                    # A question that names no quest in a chat with none open ("what should I do next?", "plan my week") is about the person's work as a whole:
                    # it is answered from all their quests' open goals (the portfolio snapshot), choosing among them, never by asking which quest
                    # (measured 2026-11-11: the clarify reply said it had no material about their quests, with four quests reachable).
                    emit.status("Reading your quests and goals…")
                    snapshot = status_snapshot.portfolio(self.tools, quests, plan=plan, one_day=one_day, next_step=bool(status_flags.get("asks_next_step")))
                    log.info("Status turn: no quest fits; portfolio snapshot %s", "read" if snapshot is not None else "not read")
                    if snapshot is None:
                        rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False, reply_shape="clarify", asks_first=False,
                                                       rationale="A status question that fits none of the asker's quests, none with an open goal: one short question.")
            log.info("Status turn: quest %s (%s), placement asked=%s", snapshot_quest or "none", "pinned" if rs.quest_id else "placed" if snapshot_quest else "unplaced",
                     not rs.quest_id)
            if snapshot_quest and rs._forced_plan is None:
                emit.status("Reading where the quest stands…")
                own = (rs.retrieval_constraints or {}).get("actor") == "me"
                row = next((q for q in quests if str(q.get("quest_id")) == str(snapshot_quest)), {})
                kind = "plan" if plan else status_snapshot.ask_kind(rs.user_message, self.cheap_decision, bool(status_flags.get("asks_next_step")))
                snapshot = status_snapshot.build(self.tools, snapshot_quest, str(ctx_meta.get("asker_user_id") or ctx_meta.get("user_id") or ""), own=own,
                                                 question=rs.user_message, decide=self.cheap_decision, plan=plan, one_day=one_day, quest_title=str(row.get("title") or ""),
                                                 quest_name=str(row.get("name") or ""), quest_outcome=str(row.get("outcome") or ""),
                                                 next_step=kind == "next", started=str(row.get("started") or ""), list_goals=kind == "list", bare=kind == "about",
                                                 held=quest_state_lines(getattr(rs, "context_view", "") or ""),
                                                 recorded=offered_text(self, rs) if kind == "next" else "")
            if snapshot is not None and rs.trace is not None:
                rs.trace.records_read(snapshot.get("records"))     # what the snapshot read, shown under the reply when the reply draws on it
            if snapshot is not None and status_flags.get("plans_period") and not one_day and status_snapshot.plan_turns_on_person(rs.user_message, snapshot, self.cheap_decision):
                log.info("Status turn: the plan turns on a fact only the person holds; left to the planner, which asks")
                snapshot = None
            if snapshot is not None and status_flags.get("plans_period"):
                from quest_ai_runner.intelligence.mind.response_writer.reply_standards import SHAPE_PLAN
                rs.gathered.append(snapshot)
                rs.status_snapshot = True
                rs.status_lead = "" if status_flags["read_aloud"] else str(snapshot.get("lead") or "")     # the plan's counts, code-written, put on after the repairs
                rs.status_layout = str(snapshot.get("layout") or "")      # the code's day layout, the plan's day lines when the writer gave none
                rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False, reply_shape=SHAPE_PLAN,
                                               delivery="spoken" if status_flags["read_aloud"] else None,
                                               rationale="A plan for the coming period: laid out from the quest's open goals read for this turn; nothing is saved.")
            elif snapshot is not None:
                rs.gathered.append(snapshot)
                rs.status_snapshot = True
                rs.status_lead = "" if status_flags["read_aloud"] else str(snapshot.get("lead") or "")     # the code-written first sentence, put on after the repairs
                rs.status_follow = "" if status_flags["read_aloud"] else str(snapshot.get("follow") or "")
                rs.status_stems = list(snapshot.get("stems") or [])
                rs.status_insight = "" if status_flags["read_aloud"] else str(snapshot.get("insight") or "")      # the checked sentence the reply exists for
                rs.status_next_step = bool(snapshot.get("next_step"))      # "what should I do next?": the writer says how to start, the reply closes on the goal after
                rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False, delivery="spoken" if status_flags["read_aloud"] else None,
                                               structure_move="focus" if rs.status_next_step else "none" if kind == "about" else "review",      # the snapshot is the one home of these turns; the quest's structure feeds it
                                               rationale="A status question: answered from the status snapshot read for this turn.")

    def clarify_asks_which_quest(self, rs: SimpleNamespace) -> bool:
        """Whether the planner's clarifying question asks the person WHICH QUEST they mean (one cheap judgment over the question and its options). Only that question is
        wrong in a chat pinned to one quest; a question about anything else (which campaign, which date) is the person's to answer. A judgment that fails keeps the
        rewrite, which is what every clarify got before."""
        clarification = getattr(rs.plan, "clarification", None) or {}
        question = str(clarification.get("question") or "").strip()
        if not question:
            return True
        key = (id(rs.plan), question)
        if getattr(rs, "_clarify_judged", (None, None))[0] == key:      # one judgment per question, whichever gate asks
            return rs._clarify_judged[1]
        options = ", ".join(str(o) for o in (clarification.get("options") or ())[:8])
        try:
            reply = self.cheap_decision(
                "A chat is already about one particular quest. Before answering, the assistant wants to ask the person this question back"
                + (f" (offered answers: {options})" if options else "") + f":\n\n{question}\n\n"
                "Does the question ask the person which quest they mean? Answer YES or NO and nothing else.")
        except Exception:  # noqa: BLE001
            return True
        verdict = str(reply or "").strip().upper().startswith("YES")
        rs._clarify_judged = (key, verdict)
        return verdict

    def answer_pinned_quest(self, rs: SimpleNamespace, ctx_meta: Dict[str, Any], emit: Any) -> None:
        """A chat pinned to one quest is never answered with "which quest do you mean?". The planner can still choose a clarify reply for such a turn (it
        was measured on the dev stack 2026-11-22: "Which quest do you mean? I do not see one in our current conversation." on the dashboard's "How is this
        quest going?", 5 of 8 tries). That reply is written from the question alone, so it never reads the pinned quest. The clarify is rewritten here:
        the reply is written from that quest's status snapshot (read by code), and when no snapshot can be read it is answered with the quest's own
        context read by the planner. Nothing is asked of the person."""
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_snapshot
        quest_id = str(rs.quest_id)
        quests = status_snapshot.reachable_quests(self.tools)
        row = next((q for q in quests if str(q.get("quest_id")) == quest_id), {})
        own = (rs.retrieval_constraints or {}).get("actor") == "me"
        kind = status_snapshot.ask_kind(rs.user_message, self.cheap_decision, False)
        emit.status("Reading where the quest stands…")
        snapshot = status_snapshot.build(self.tools, quest_id, str(ctx_meta.get("asker_user_id") or ctx_meta.get("user_id") or ""), own=own,
                                         question=rs.user_message, decide=self.cheap_decision, quest_title=str(row.get("title") or ""),
                                         quest_name=str(row.get("name") or ""), quest_outcome=str(row.get("outcome") or ""),
                                         next_step=kind == "next", started=str(row.get("started") or ""), list_goals=kind == "list")
        if snapshot is not None and rs.trace is not None:
            rs.trace.records_read(snapshot.get("records"))
        log.info("Pinned quest %s: planner clarify rewritten to an answer; snapshot %s", quest_id, "read" if snapshot is not None else "not read")
        if snapshot is not None:
            rs.gathered.append(snapshot)
            rs.status_snapshot = True
            rs.status_lead = str(snapshot.get("lead") or "")
            rs.status_follow = str(snapshot.get("follow") or "")
            rs.status_stems = list(snapshot.get("stems") or [])
            rs.status_insight = str(snapshot.get("insight") or "")
            rs.status_next_step = bool(snapshot.get("next_step"))
            rs.plan = PlanDecision(action="answer", user_intent="ask", needs_records=False,
                                   structure_move="focus" if rs.status_next_step else "review",
                                   rationale="A question on the quest this chat is pinned to: answered from the quest's status snapshot read for this turn.")
            return
        # No snapshot could be read: the reply still names the pinned quest. Without its name in what the writer is given, the writer had nothing
        # to say which quest the chat is about and asked which quest (measured on the dev stack 2026-11-22, 1 of 3 runs of check_answer_panel_mobile.py).
        name = " ".join(str(row.get("name") or row.get("title") or "").split())
        outcome = " ".join(str(row.get("outcome") or "").split())
        if name:
            identity = f'This chat is about the quest "{name}"' + (f" (outcome: {outcome})" if outcome else "") + ". Call it by this name. Never ask which quest it is."
        else:
            identity = "This chat is about one quest, named in the chat. Never ask which quest it is; say what could not be read this time."
        rs.gathered.append({"kind": "query", "locator": "pinned_quest", "text": identity, "lead": "", "follow": "", "stems": [], "insight": "",
                            "next_step": False, "records": []})
        rs.plan = PlanDecision(action="answer", user_intent="ask", needs_records=True,
                               rationale="A question on the quest this chat is pinned to: answered from the quest's own records, which the planner reads.")

    def _caller_deep_goal(self, goal: str, now: Optional[str], emit: Any) -> str:
        """The goal a caller-chosen deep run is checked against: ``goal`` itself when it is short, else a done-standard
        condensed from it by the one cheap goal-condition call a chat turn makes (``_derive_goal_condition``).

        A task made in the AI task form names its quest, rep and environment, so its run skips the planner and the
        goal is the person's whole request. The deep loop verifies every attempt against this goal and retries until
        it is met, so a whole long request (or one cut at a fixed length, which used to drop the "done when" at its
        end) made a poor condition to check. Fails safe: the condensing call never raises, and an empty or worse
        reply keeps the goal as given."""
        if len(goal) <= DEEP_GOAL_CONDENSE_CHARS:
            return goal
        if emit is not None:
            emit.status("Working out what done looks like for this task…")
        condensed = (self._derive_goal_condition(goal, now=now)[0] or "").strip()
        return condensed if condensed and len(condensed) < len(goal) else goal

    def _run_own_updates_early(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """A request for the person's OWN updates is answered here, ahead of understanding, context and planning.

        The reach judge's structured ``asks_own_updates`` verdict is AWAITED (``reach_verdict`` waits for the judge the
        turn already started, up to its timeout) because a peek would race the understanding step, which can end a
        short message on a clarifying question first. When the adapter's ``own_updates()`` returns an ``OwnUpdates``
        its ``text`` is the whole reply (no planner, reads, web search, deep run or reply repair; counted as
        verified). A plain Observation is kept in ``rs.own_updates_read`` for the planner to gather. One INFO line
        says why the short circuit fired or was skipped."""
        rs.own_updates_read = None
        if not rs.message_is_user_turn or rs.caller_deep_plan is not None or getattr(rs, "_forced_plan", None) is not None:
            return None
        if self.retrieval is None or getattr(self.retrieval, "own_updates", None) is None:
            return None
        try:
            verdict = self.reach_verdict(rs.user_message)
            if verdict is None:
                log.info("Own-updates short circuit skipped: no reach verdict (judge off, failed or timed out)")
                return None
            if verdict.get("asks_own_updates") is not True:
                log.info("Own-updates short circuit skipped: the judge says the request does not ask for them")
                return None
            if verdict.get("asks_change") is True:
                log.info("Own-updates short circuit skipped: the request also asks for a change, which the read alone does not answer")
                return None
            updates = self.read_own_updates(rs.user_message)
            if updates is None:
                log.info("Own-updates short circuit skipped: the read failed or came back empty")
                return None
            if not isinstance(updates, OwnUpdates):
                rs.own_updates_read = updates
                log.info("Own-updates read gathered for the planner (not a direct reply)")
                return None
            log.info("Own-updates short circuit fired: replying with the read text (nothing_new=%s)", updates.nothing_new)
            rs.card_context = TurnCardCache(self.context_assembler, rs._ctx_meta)
            rs.steps = 0
            rs.retrieval_constraints = None
            self._run_define_finish(rs)
            rs.plan = PlanDecision(action="answer", rationale="the person's own updates, answered directly")
            rs.final = "answer"
            rs.text = updates.text
            if rs.trace is not None:
                rs.trace.answered()
            return rs.finish(OrchestratorResult(
                kind="answer", text=updates.text, rationale=rs.plan.rationale, exit_reason="verified",
                goal_verdict={"met": True, "reason": "answered from the person's own updates read"}))
        except Exception as e:  # noqa: BLE001 - the shortcut must never take the turn down
            log.warning("Own-updates short circuit failed, planning normally: %s: %s", type(e).__name__, str(e)[:200])
            return None

    def write_from_reads(self, rs: SimpleNamespace, meta: Dict[str, Any]) -> Tuple[Any, str]:
        """``(model, text)``: the one writing call over ``meta["pre_reads"]`` under ``meta["reply_rules"]``. Only reads; a provider failure is raised."""
        reads = [pre for pre in (meta or {}).get("pre_reads") or [] if isinstance(pre, dict) and str(pre.get("text") or "").strip()]
        model = self._answer_model(None, hint=rs.model_hint)
        return model, reply_from_reads(self.get_provider_for_model(model), message=rs.user_message, reads=reads, rules=str(meta.get("reply_rules") or "").strip(),
                                       model=model, conversation=rs.transcript)

    def _run_reply_from_reads(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """A turn its caller already read for (``context_meta["pre_reads"]``) and gave the rules of (``context_meta["reply_rules"]``, the reply's whole system prompt): one writing call,
        with no understanding, planning or checks in between. The links and the words still pass through ``finish``. None when no rules came, or the writing failed: the turn is then planned."""
        rules = str((rs._ctx_meta or {}).get("reply_rules") or "").strip()
        if not rules or not rs.message_is_user_turn or rs.caller_deep_plan is not None:
            return None
        reads = [pre for pre in (rs._ctx_meta or {}).get("pre_reads") or [] if isinstance(pre, dict) and str(pre.get("text") or "").strip()]
        rs.emit.status("Answering")
        try:
            ahead = getattr(rs, "reply_ahead", None)
            rs.model, rs.text = self.collect_started(ahead) if ahead is not None else self.write_from_reads(rs, rs._ctx_meta)
        except Exception:  # noqa: BLE001 -- the planner path answers when the short one cannot
            log.warning("reply from reads failed, planning normally", exc_info=True)
            return None
        if not rs.text:
            return None
        rs.gathered.extend(pre_read_observation(str(pre.get("locator") or "pre_read"), str(pre["text"])) for pre in reads)
        rs.card_context = TurnCardCache(self.context_assembler, rs._ctx_meta)
        rs.retrieval_constraints = None
        self._run_define_finish(rs)
        rs.plan = PlanDecision(action="answer", user_intent="ask", needs_records=False, rationale="Answered from what was read for this turn.")
        rs.final = "answer"
        rs.written_from_reads = True
        if rs.trace is not None:
            rs.trace.answered()
        return rs.finish(OrchestratorResult(kind="answer", text=rs.text, rationale=rs.plan.rationale, model=rs.model, exit_reason="from_reads"))

    def _run_gather_context(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """Understand the request and gather the turn's context: conversation slice, recent cards, anticipation, assembled context and guidance."""
        _ctx_meta = rs._ctx_meta
        anticipated_id = rs.anticipated_id
        attachments = rs.attachments
        card_thread_ctx = rs.card_thread_ctx
        cfg = rs.cfg
        conv_id = rs.conv_id
        conv_scope = rs.conv_scope
        emit = rs.emit
        exec_record = rs.exec_record
        hold_off_active = rs.hold_off_active
        narrator = rs.narrator
        now = rs.now
        quest_id = rs.quest_id
        transcript = rs.transcript

        # --- THE PERSON'S OWN UPDATES, before anything can ask or plan --------------------------------
        early = self._run_reply_from_reads(rs) or self._run_short_path(rs) or self._run_own_updates_early(rs)
        if early is not None:
            return early

        # --- BRAINSTORM RELEASE (latched turns only; the exit authority) -----------------------
        # While the latch is held, ONE dedicated structured judgment decides whether this message
        # lifts the hold (see judge_brainstorm_release). It runs BEFORE ANY stage that could act or
        # escalate (input understanding, the planner loop, the terminal paths), so the whole turn --
        # understanding, planner note, action gating, acknowledgment -- runs in the mode the user is
        # actually in. A HOLD verdict (including every failure mode) leaves the latch on; only a
        # release flips it, and that release is what the consumer sees as mode_signal.
        # Cost is bounded to brainstorm turns: nothing here runs in normal mode.
        if rs.brainstorm_active and cfg.mode_signals_enabled and not cfg.answer_only:
            _released, _release_reason = self.judge_brainstorm_release(rs.user_message, transcript)
            log.info("Brainstorm-release judge: %s (%s)",
                     "RELEASE" if _released else "HOLD", _release_reason)
            if _released:
                # A release lifts the CONSUMER'S LATCH, never the veto the user gave in this very
                # message: "go ahead, but don't open a task for it" releases the mode and still
                # forbids the task.
                rs.brainstorm_active = hold_off_active
                rs.brainstorm_released_this_turn = True
                rs.mode_signal_detected = "exit_brainstorm"
                try:
                    emit.emit(ProgressEvent(type=EVENT_MODE_SIGNAL, step=0,
                                            data={"signal": "exit_brainstorm",
                                                  "execution_mode": cfg.execution_mode,
                                                  "reason": _release_reason}))
                except Exception:  # noqa: BLE001 — reporting the signal must never break the turn
                    pass

        # --- STAGE 1: USER INPUT UNDERSTANDING (resolve the request) --------------------------
        # Three distinct stages follow, each relating to the goal condition but kept separate:
        #   1. UNDERSTAND the input -> a self-contained GOAL CONDITION (uses CONVERSATION context).
        #   2. FIND CONTEXT to understand how to ACHIEVE the goal (STAGE 2 below: context selection
        #      driven by the goal condition, not the raw message).
        #   3. PLAN how to achieve the goal (the planner loop, using stage-2 achievement context and
        #      free to search for more / as a planned gather step).
        # A short or anaphoric input ("ok do it", "the first one") can't be understood alone. Only
        # when a ConversationStore is wired, a conv_id is present, AND a cheap keyword check says the
        # input leans on context, do we pull a relevant slice of the conversation and ask the model
        # ONCE to rewrite the message as a goal condition. A self-contained input skips this entirely
        # (no LLM hop, ZERO added latency). Context ACCUMULATES: the conversation slice gathered here
        # flows forward into stages 2 and 3 (each starts from what is already gathered and searches
        # for more as needed). A subgoal the planner spawns is the exception: it is handed only its
        # own focused context (see _run_deep). The planner still sees the user's LITERAL words too, so
        # word-for-word fidelity is preserved.
        rs.goal_condition = rs.user_message
        conv_ctx_text = ""
        # Query-aware retrieval routing (spec v3, work package C): structured constraints parsed
        # alongside the goal condition below (else-branch only -- see ``_derive_goal_condition``).
        # None whenever nothing in the message calls for filtering (today's behavior).
        rs.retrieval_constraints: Optional[Dict[str, Any]] = None
        # An offer the previous reply left open on this quest (parked by key on the host's records port): a short answer to it ("yes", "no thanks") is not a cut-off message
        # to ask about; the planner reads it with the offer in view and reports whether it accepts or declines (``structure_reply.handle_offer``).
        rs.open_offer = open_offer_for(_ctx_meta, getattr(self.cfg, "structure_records", None), bool(rs.message_is_user_turn))
        if rs.caller_deep_plan is not None:
            # The caller chose this deep run, so there is no request to resolve, no clarifying
            # question to ask and no done-standard to derive: the worker's session holds the context.
            pass
        elif rs.open_offer:
            pass
        elif (self.conversation_store is not None and conv_id
                and (self._needs_context_to_understand(rs.user_message)
                     or self.collect_ahead(rs, "leans", lambda: self._leans_on_conversation(rs.user_message, conv_id)))):
            try:
                rs.goal_condition, conv_ctx_text, clarify_q = self._understand_input(
                    rs.user_message, conv_id, conv_scope or {}, emit)
            except Exception:  # noqa: BLE001 — understanding must never break the run
                rs.goal_condition, conv_ctx_text, clarify_q = rs.user_message, "", None
            # With a quest in the chat there are records that may say who or what is meant, and the understanding step has read none of them: the question never ends
            # the turn there. The planner is told what was unclear, reads, and asks itself only if the records do not settle it.
            if clarify_q and (rs.quest_id or self._meta_quest_ids(_ctx_meta)):
                log.info("Understanding asked before any record was read on a quest chat; the turn goes on and the planner is told: %s", str(clarify_q)[:200])
                conv_ctx_text = "\n\n".join(part for part in (conv_ctx_text, (
                    f"A first reading of the message found this unclear: {clarify_q}\nRead the quest's records and this conversation before asking: "
                    "answer it if they settle it.")) if part)
                clarify_q = None
            if clarify_q and rs.brainstorm_active:
                # BRAINSTORM: a latched turn escalates NOTHING, so this may not park a decision-
                # request. Carry the question into the reply instead (the answer asks it inline) and
                # let the loop run normally on the best available reading of the message.
                log.info("Brainstorm mode: understanding-clarify degraded to an in-reply question.")
                rs.brainstorm_suppressed_action = rs.brainstorm_suppressed_action or "clarify"
                rs.brainstorm_clarify_question = clarify_q
            elif clarify_q:
                # Short-circuit the turn: ask the user, do NOT run the planner loop. Reuse the
                # clarify/confirm mechanism so the executor maps it to needs_you and chat posts it.
                rs.plan = PlanDecision(action="confirm", confirm_question=clarify_q,
                                    rationale="clarification needed to understand the request")
                rs.res = self._run_confirm(rs.plan, quest_id=quest_id, ask_inline=bool(_ctx_meta.get("live_user_turn")))
                return self._finish_understanding_clarify(
                    rs.res, emit=emit, exec_record=exec_record, user_message=rs.user_message,
                    ctx_meta=_ctx_meta)
            # The resolved request goes to the same analyser a self-contained message gets, for its writes_text report only: a request for a piece of text that
            # took this branch (a short message) was otherwise answered with questions instead of the piece.
            analysed = take_status_flags(self._derive_goal_condition(rs.goal_condition or rs.user_message, now=now)[1])[0]
            rs.saves_to_records = bool(analysed.get("saves_to_records"))
            # A status or plan question that points at its subject ("how is THIS quest going?") takes this branch too. It is answered from the same snapshot as
            # a self-contained one: before 2026-11-11 only the other branch checked, so the dashboard's own "How is this quest going?" went to the planner
            # and was answered "I could not see its goals" on a quest with none.
            rs.conversation_text = conv_ctx_text        # the exchange the request was resolved against: the links it holds are links of this turn
            if restates_meaningfully(rs.goal_condition, rs.user_message) or conv_ctx_text:        # said before the snapshot read below, as in the other branch
                emit.emit(ProgressEvent(type=EVENT_UNDERSTANDING, text=f"Understood as: {rs.goal_condition}",
                                        data={"goal_condition": rs.goal_condition, "internal": True}))
            self.answer_from_snapshot(rs, analysed, conv_id=conv_id, ctx_meta=_ctx_meta, emit=emit, attachments=attachments)
            if analysed.get("writes_text") and rs.message_is_user_turn and not attachments:
                rs.draft_in_chat = True
                rs.writes_text = True
            # STAGE 1 produced a goal condition. Context ACCUMULATES across the stages: the
            # conversation context selected here flows FORWARD, so stage 2 (achievement-context
            # selection, below) and stage 3 (the planner) each START from what was already gathered
            # and only search for MORE as needed. So we inject the gathered conversation context AND
            # the resolved request. (Narrowing to a minimal, just-what-it-needs slice happens later
            # per SUBGOAL in _run_deep, to keep each subgoal focused, not on this main flow.)
            if restates_meaningfully(rs.goal_condition, rs.user_message) or conv_ctx_text:
                # The resolver used this context to derive goal_condition, so it IS relevant.
                # Strip the defensive hedge label added during retrieval so the answerer does
                # not treat confirmed-useful context as uncertain background noise.
                clean_conv_ctx = conv_ctx_text.replace(
                    "=== OTHER PAST CONVERSATIONS (may be unrelated) ===",
                    "=== RETRIEVED PAST CONVERSATIONS ==="
                ) if conv_ctx_text else conv_ctx_text
                _understood_block = (
                    "--- CONVERSATION CONTEXT ---\n" + clean_conv_ctx + "\n"
                    if clean_conv_ctx else ""
                ) + ("--- UNDERSTOOD REQUEST (INTERNAL: this is how the run resolved their message; "
                     "answer it, never read it back to them) ---\n" + rs.goal_condition + "\n")
                rs.context_view = (_understood_block + "\n" + rs.context_view
                                if rs.context_view else _understood_block)
        else:
            # Fix 13: goal-condition ESTABLISHMENT is a separate concern from context-FETCHING above,
            # and now always happens -- even for a self-contained input that needed no conversation
            # context. One cheap-tier LLM call derives a concrete, checkable done-standard from the
            # message alone (see ``_derive_goal_condition``; fails safe to the raw ``user_message``,
            # never raises). This adds one LLM round trip to every turn that reaches here (a real
            # cost/latency change from before, when this branch did nothing); see CHANGELOG.md.
            # Announced, for the same reason the verification pass below is: it is a real model
            # round trip that runs before any context is even fetched, and it used to be silent.
            emit.status("Working out what you're asking for…")
            rs.goal_condition, rs.retrieval_constraints = self.collect_ahead(rs, "goal", lambda: self._derive_goal_condition(rs.user_message, now=now))
            rs.turn_needs_records, rs.retrieval_constraints = take_needs_records(rs.retrieval_constraints)
            rs.turn_information_only, rs.retrieval_constraints = take_information_only(rs.retrieval_constraints)
            status_flags, rs.retrieval_constraints = take_status_flags(rs.retrieval_constraints)
            rs.saves_to_records = bool(status_flags.get("saves_to_records"))
            if status_flags.get("writes_text") and rs.message_is_user_turn and not attachments:
                # The analyser's structured report: the person asked for a piece of text to use and nothing else. The deliverable is the reply (``draft_in_chat``):
                # no tool write, task or deep run stands in for it (``orchestrator_run_loop``), and the writer is told to write it in full.
                rs.draft_in_chat = True
                rs.writes_text = True
            # Said as soon as it is known: the status snapshot below reads the person's quests and goals (many round trips), and the understanding used to wait for it,
            # which left the screen silent for up to a minute after the quest was matched.
            if restates_meaningfully(rs.goal_condition, rs.user_message) or rs.retrieval_constraints:
                _event_data: Dict[str, Any] = {"goal_condition": rs.goal_condition, "internal": True}
                if rs.retrieval_constraints:
                    _event_data["constraints"] = rs.retrieval_constraints
                emit.emit(ProgressEvent(
                    type=EVENT_UNDERSTANDING,
                    text=f"Understood as: {rs.goal_condition}",
                    data=_event_data))
            self.answer_from_snapshot(rs, status_flags, conv_id=conv_id, ctx_meta=_ctx_meta, emit=emit, attachments=attachments)
            if is_small_talk(rs.user_message):
                rs.turn_needs_records = False      # a greeting needs none of the person's records
            if (rs.turn_needs_records is False and not rs.quest_id and not self._meta_quest_ids(_ctx_meta) and getattr(cfg, "cheap_information_turns", True) and rs._forced_plan is None
                    and not attachments and rs.message_is_user_turn and not _ctx_meta.get("pre_reads") and not holds_documentation(rs.context_view)
                    and not (status_flags.get("needs_live_facts") and self.web is not None)):
                # (A turn whose caller already read material for it, ``pre_reads``, or supplied documentation excerpts is never records-free: the reply rests on that material.
                # Nor is one the analyser reports as needing a live public fact while a web read is wired: the planner reads the web first.)
                # A definition, a how-to or a greeting needs nothing of the person's: no context is assembled, no planner step runs,
                # and the reply is written from the question alone (``records_free``).
                rs.records_free = True
                rs._forced_plan = PlanDecision(action="answer", user_intent="ask", needs_records=False,
                                               rationale="A general question: answered from the question alone.")
            if rs.retrieval_constraints and isinstance(rs.retrieval_constraints.get("time_range"), dict):
                # C2 card stores (item level): thread the turn's time_range into the assembly meta
                # so a time-filter-capable assembler (e.g. ``FileContextStore``) hard-filters card
                # CONTENT ITEMS by their ``ts``, and the recent-context filter/render calls below
                # apply the same rule. ``_ctx_meta`` also flows into every per-goal assembly this
                # turn spawns (``_run_deep`` -> ``_assemble_for_goal_with_cards``), so deep goals
                # inherit the filter. Assemblers that ignore unknown meta keys are unaffected.
                _ctx_meta["time_range"] = rs.retrieval_constraints["time_range"]
            if rs.retrieval_constraints and self.conversation_store is not None:
                # C3 routing: constraints name a time period / topic / actor / content kind, so do
                # a BOUNDED, hard-filtered cross-conversation search now instead of leaving this to
                # undirected relevance-only recall. The store applies filters FIRST (hard filter),
                # relevance ranks WITHIN the filtered set, and degrades to relevance-only with an
                # explicit labeled note when the filtered set is empty (see ``related_slices``).
                # Best-effort: any failure here must never break the turn.
                try:
                    _filtered_ctx = self.conversation_store.related_slices(
                        rs.goal_condition, conv_scope or {}, exclude_conv_id=conv_id,
                        filters=rs.retrieval_constraints)
                except Exception:  # noqa: BLE001
                    _filtered_ctx = None
                if _filtered_ctx is not None and _filtered_ctx.text:
                    _filtered_block = "=== FILTERED CONVERSATION SEARCH ===\n" + _filtered_ctx.text
                    rs.context_view = (_filtered_block + "\n\n" + rs.context_view
                                    if rs.context_view else _filtered_block)

        # A spoken turn may quote a word of the assistant's previous reply as the transcript heard it: it is tied to that word, and the reply says what it is.
        if rs.message_is_user_turn and _ctx_meta.get("channel") == "voice" and self.conversation_store is not None and conv_id:
            try:
                from quest_ai_runner.intelligence.mind.context_intake import quoted_phrase
                _phrase_note = quoted_phrase.note_for(self.conversation_store, conv_id, rs.user_message, self.cheap_decision)
                if _phrase_note:
                    rs.context_view = _phrase_note + ("\n\n" + rs.context_view if rs.context_view else "")
            except Exception:  # noqa: BLE001 -- understanding a phrase is an addition, never a reason to fail the turn
                log.debug("quoted phrase resolution skipped", exc_info=True)

        # Fix 5a: a handful of PRIOR user turns in this SAME conversation, for the overseer digest's
        # RECENT CONVERSATION section. Computed once (from whatever ``conv_ctx_text`` STAGE 1 pulled;
        # empty when no conversation_store/conv_id was in play), excluding the current turn's own
        # request (raw AND resolved) so it is never duplicated against CURRENT USER REQUEST /
        # RESOLVED AS. Reused by both overseer hooks this run. Never raises.
        _recent_conversation_digest_lines = _recent_conversation_turns(
            conv_ctx_text, exclude=[rs.user_message, rs.goal_condition])
        rs._recent_conversation_digest_lines = _recent_conversation_digest_lines

        # --- Recent-turn context: warm NO-LLM fallback (see core/recent_context.py) ------------
        # Independent of the ConversationStore-driven Stage 1 above (that rewrites the message; this
        # carries forward the CARDS recently selected). A fast local file read across THREE scopes
        # -- conv:<conv_id>, quest:<quest_id>, and always "global" (unless the consumer disabled
        # cross-conversation memory) -- gated through a pure lexical filter (no LLM) so an unrelated
        # new question never drags in stale cards. Cards that survive are merged into context_view
        # further below, crucially EVEN WHEN the fresh background assembly started next times out or
        # finds nothing -- that resilience is the point. ``_recent_scope_keys`` is empty only when
        # recent-context is fully off (no conv/quest id AND global disabled is impossible since
        # global defaults on; it is only empty when the consumer wired no recent_context at all,
        # handled by the outer None check below).
        _recent_scope_keys_this_turn = self._recent_scope_keys(_ctx_meta)
        _recent_filtered: List[Dict[str, Any]] = []
        _recent_records: List[Dict[str, Any]] = []
        if (self.recent_context is not None and cfg.recent_context_enabled
                and _recent_scope_keys_this_turn):
            try:
                _recent_records = self.recent_context.load(_recent_scope_keys_this_turn)
            except Exception:  # noqa: BLE001 -- a store failure must never break the run
                _recent_records = []
            try:
                _is_followup = self._needs_context_to_understand(rs.user_message)
            except Exception:  # noqa: BLE001
                _is_followup = False
            try:
                # A message that stands on its own is gated on the person's own words: the resolved restatement of it ("give a
                # concrete set of steps the user can take...") adds words the person never said, and those matched unrelated cards.
                _recent_query = f"{rs.goal_condition} {rs.user_message}" if _is_followup else str(rs.user_message or "")
                _recent_filtered = filter_relevant(
                    _recent_records, _recent_query,
                    is_followup=_is_followup, max_cards=cfg.recent_context_max_cards,
                    time_range=_ctx_meta.get("time_range"))
                _excluded_recent = {str(x).removeprefix("card:") for x in (_ctx_meta.get("exclude_card_ids") or [])}
                if _excluded_recent:    # the same cards the fresh assembly is told not to retrieve
                    _recent_filtered = [r for r in _recent_filtered
                                        if str((r or {}).get("id") or "").removeprefix("card:") not in _excluded_recent]
            except Exception:  # noqa: BLE001
                _recent_filtered = []
            # ITEM-LEVEL RANKING HINT for fresh assembly (see core/recent_context.py): built from
            # ALL loaded records (not just the ones that survived the CARD-level gate above), since
            # this only influences item ORDER within a card fresh assembly re-selects on its own --
            # even a card that did not itself pass filter_relevant this turn may resurface via fresh
            # assembly, and its item-usage history should still apply. Threaded into the
            # consolidating LLM pass via meta; a pure hint, never a hard override.
            try:
                _recent_item_usage_hint = build_item_usage_hint(
                    _recent_records, f"{rs.goal_condition} {rs.user_message}")
                if _recent_item_usage_hint:
                    _ctx_meta["recent_item_usage"] = _recent_item_usage_hint
            except Exception:  # noqa: BLE001
                pass

        # --- Anticipation engine, TURN START (opt-in; see core/anticipation.py) ----------------
        # Score the ACTUAL message against the predictions planned after the previous turn: every
        # live prediction gets an outcome (hit or miss decay, logged -- the objective function's
        # measurable record), and when the best match clears MATCH_SERVE, this turn is seeded with
        # that prediction's PRECOMPUTED context as a cheap, discardable hint under the
        # CACHED_HINT_GATE doctrine (it may only ever save work, never cost work: the fresh
        # assembly below still runs and its context still leads). Guarded so ANY failure degrades
        # to the normal path; with the flag off (the default) this block does nothing at all.
        if self.anticipator is not None and cfg.anticipation_enabled:
            try:
                _ant_keys = self._anticipation_scope_keys(_ctx_meta)
                _ant_view = ""
                if _ant_keys:
                    _ant_match = self.anticipator.observe(
                        rs.user_message, _ant_keys, now=datetime.now(),
                        anticipated_id=anticipated_id)
                    if (_ant_match is not None and _ant_match.matched is not None
                            and _ant_match.precomputed is not None):
                        _ant_view = (getattr(_ant_match.precomputed, "context_view", "")
                                     or "").strip()
                if _ant_view:
                    _ant_block = (
                        "--- ANTICIPATED CONTEXT (precomputed for a predicted ask) ---\n"
                        + CACHED_HINT_GATE + "\n\n" + _ant_view)
                    rs.context_view = (_ant_block + "\n\n" + rs.context_view if rs.context_view
                                    else _ant_block)
            except Exception:  # noqa: BLE001 -- anticipation must never break the turn
                log.debug("anticipation observe failed; continuing on the normal path",
                          exc_info=True)

        # ONE shared, query-keyed in-run context cache (the unified primitive, docs sec. 3): the
        # turn-start pre-fetch below and any mid-loop {"cards": ...} / {"card": ...} read reach the
        # SAME assembler through it, so a turn-start assembly timeout is recoverable mid-loop (a
        # late-landing pre-fetch future is kept referenced and served from cache) instead of dropping
        # all fresh context for the whole turn. It carries ``emit`` so a mid-loop card read can emit
        # EVENT_CONTEXT. Closed in ``finish()``.
        card_context = TurnCardCache(self.context_assembler, _ctx_meta)
        card_context.cheap_followups = bool(getattr(cfg, "cheap_information_turns", True))
        rs.card_context = card_context
        card_context.emit = emit
        card_context.trace = rs.trace
        _ctx_prefetch_query: Optional[str] = None

        # A turn pinned to a quest is handed the milestone its cue concerns, found by code from the quest's own records (``milestone_cue``). When one is found the
        # quest's records are the context: the broad card and file retrieval is skipped. A failure to read them is a lane gap the reply is told, not an empty hint.
        rs.cue_resolved = None
        rs.cue_gap = ""
        rs.cue_step_attempted = False
        rs.draft_in_chat = bool(getattr(rs, "writes_text", False)) and not rs.saves_to_records      # set when a plan (or the analyser) reports a deliverable written in the reply
        if rs.message_is_user_turn and rs.quest_id and self.tools is not None and rs._forced_plan is None and not rs.turn_information_only:      # a question only asks to be told: no cue to find
            try:
                rs.cue_resolved = milestone_cue.resolve(self.tools, rs.quest_id, rs.user_message, decide=self.cheap_decision)
            except milestone_cue.LaneGap as gap:
                rs.cue_gap = str(gap)
                log.warning("milestone cue: lane gap: %s", gap)

        _assembled = None
        _ctx_future = None
        _ctx_executor = None
        if self.context_assembler is not None and rs._forced_plan is None and rs.cue_resolved is None:
            try:
                _ctx_assembler = self.context_assembler
                # STEP 2 (context selection) targets the RESOLVED request: when Step 1 rewrote the
                # message into a goal_condition, select context for THAT, not the raw anaphoric text.
                # The planner still receives the literal ``user_message`` (literal-words fidelity);
                # the goal_condition rides in context_view. When Step 1 did not run, goal_condition
                # == user_message, so this is byte-for-byte the prior behavior.
                _ctx_msg = rs.goal_condition
                _ctx_prefetch_query = _ctx_msg

                def _do_assemble() -> Any:
                    # Soft internal deadline slightly under the hard collect timeout below,
                    # threaded via ``meta["assembly_deadline"]`` (a ``time.monotonic()``
                    # timestamp). A deadline-aware assembler (e.g. HybridContextAssembler)
                    # uses it to return whatever its retrieval arms completed in time as a
                    # PARTIAL result (``AssembledContext.partial``) instead of overrunning the
                    # budget and losing everything. Assemblers that ignore the hint behave
                    # exactly as before. Only THIS turn-start prefetch is deadline-bounded:
                    # ``_ctx_meta`` itself is left untouched, so mid-loop reads through
                    # ``TurnCardCache`` stay unbounded and a late full assembly is still
                    # recoverable there.
                    # In affinity quest-scope mode the turn's quest tags are what it is ABOUT (rank), not a fence, for EVERY arm the assembler
                    # composes (a consumer's own record arms included), so move them here once; in fence mode this returns the meta unchanged.
                    assemble_meta = with_assembly_deadline(affinity_meta(_ctx_meta) if _ctx_meta else _ctx_meta)
                    # DOCS-FALLBACK GATING (see ``gate_docs_fallback``): usually a miss this early
                    # in the turn (the reach judge was only just prefetched above, around the same
                    # moment as this), which is correct -- this must never wait on it -- but a
                    # repeated/already-cached message resolves it for free. The far more common
                    # case is the matching gate at the top of ``_run_deep``, where a deep goal's
                    # own context assembly runs well after the planner already blocked on this
                    # same verdict.
                    self.gate_docs_fallback(assemble_meta, rs.user_message)
                    if rs.turn_information_only and getattr(cfg, "cheap_information_turns", True):
                        # A question that only asks to be told something is searched and scored without the model passes (generated queries, review, card
                        # filter, consolidation); the full assembly runs only when the cheap result is empty or weak.
                        return card_context.assemble_cheap_first(_ctx_assembler, _ctx_msg, assemble_meta)
                    return _ctx_assembler.assemble(_ctx_msg, meta=assemble_meta)

                _ctx_executor = ThreadPoolExecutor(max_workers=1)
                _ctx_future = _ctx_executor.submit(_do_assemble)
                # Register the eager pre-fetch so a later mid-loop {"cards": <same query>} read can
                # serve it from the shared cache -- crucially EVEN IF the turn-start collect below
                # times out: the future is not cancelled, so a late result still lands here.
                card_context.register_prefetch(_ctx_msg, _ctx_future)
                try:
                    # This is the ContextAssembler.assemble() call: a hybrid keyword + vector
                    # search over the wired context (cards + turn history), not a single named
                    # source. "searching context" names the stage honestly (STAGE 2: FIND CONTEXT).
                    emit.status("Searching context…")
                except Exception:  # noqa: BLE001
                    pass
            except Exception:  # noqa: BLE001 -- assembly setup failure must never break the run
                _ctx_future = None
                _ctx_executor = None

        # --- GuidanceProvider: use-case-specific instruction PRE-SELECTION (optional) ----------
        # When a GuidanceProvider is wired, ask it for the cards most relevant to THIS message and
        # render them into an "APPLICABLE GUIDANCE" block, PREPENDED to context_view (so it leads,
        # ahead of any assembled/caller context — the same compose order the ContextAssembler uses
        # for its own output). The planner is told this block may already cover the request, and to
        # list_guidance/read_guidance for anything it doesn't. ``guidance_selected_ids`` records
        # what was pre-selected so a later read_guidance of the same id returns a de-dupe note.
        # Best-effort: any failure leaves the run exactly as if no guidance were wired.
        guidance_selected_ids: set = set()
        rs.guidance_selected_ids = guidance_selected_ids
        # The guidance cards selected for THIS input are the QUALITY STANDARDS the result must meet.
        # We keep them in ``quality_standards`` so the goal loop can verify the done-standard against
        # the same standards the planner was given (see _run_deep / _verify_goal).
        rs.quality_standards: Optional[str] = None
        if self.guidance is not None and not rs.records_free:      # a general question is written from the question alone: no guidance is selected
            # Bounded, like the concurrent context-assembly fetch above: select() is a
            # caller-supplied GuidanceProvider implementation that may block on I/O (a
            # dynamic_guidance_loader hitting a DB/network, or its own LLM filtering call)
            # with no timeout of its own. Called directly with no bound, that hangs the whole
            # turn indefinitely -- in the SAME "Searching context…" status the concurrent
            # context-assembly fetch already shows, making it look identical to that fetch
            # stalling even though it was never protected by that fetch's timeout.
            _guidance_timeout = guidance_selection_timeout_seconds()
            # Not a `with ThreadPoolExecutor(...)` block: its __exit__ calls shutdown(wait=True),
            # which would block on the SAME hung call this is meant to bound. shutdown(wait=False)
            # below lets a genuinely stuck select() keep running in the background (Python threads
            # cannot be force-killed) without the timeout itself becoming just as blocking.
            _guidance_pool = ThreadPoolExecutor(max_workers=1)
            try:
                _cards = _guidance_pool.submit(
                    self.guidance.select,
                    rs.user_message,
                    team_id=_ctx_meta.get("team_id") if _ctx_meta else None,
                    org_id=_ctx_meta.get("org_id") if _ctx_meta else None,
                    limit=cfg.guidance_topk,
                ).result(timeout=_guidance_timeout) or []
            except FuturesTimeoutError:
                log.warning(
                    "Guidance selection timed out after %.1fs; this turn proceeds without "
                    "guidance (QAR_GUIDANCE_SELECTION_TIMEOUT_SECONDS to adjust)",
                    _guidance_timeout)
                _cards = []
            except Exception as e:  # noqa: BLE001 -- a provider must never break the run
                log.warning(f"Guidance selection failed: {type(e).__name__}: {e}", exc_info=True)
                _cards = []
            finally:
                try:
                    _guidance_pool.shutdown(wait=False)
                except Exception:  # noqa: BLE001
                    pass
            if _cards:
                _blocks = ["--- APPLICABLE GUIDANCE ---"]
                for _c in _cards:
                    guidance_selected_ids.add(_c.id)
                    _blocks.append(f"[{_c.id}] {_c.title}\n(applies when: {_c.relevance})\n{_c.body}")
                _guidance_view = "\n\n".join(_blocks)
                rs.quality_standards = _guidance_view  # rolls into goal verification as the quality bar
                rs.context_view = (_guidance_view + "\n\n" + rs.context_view if rs.context_view
                                else _guidance_view)
                # Transparency: a STATUS tick naming the guidance applied this turn.
                try:
                    emit.status("Applied guidance: "
                                + ", ".join(c.title for c in _cards) + ".")
                except Exception:  # noqa: BLE001
                    pass

        # --- Narrator: ordering barrier for the first beat ------------------------------------
        # The first conversational beat EMITS ITSELF from its background thread the instant the model
        # returns (see Narrator.begin / _gen_and_say), so the instant response already went out as
        # early as possible, concurrently with context assembly + guidance and never sequenced behind
        # them. This is only a JOIN barrier: it waits for that emit to finish before the planner loop
        # emits any relay beat, so the ack always precedes the planner's rationale, then cleans up the
        # background thread before run() returns. A timeout just proceeds.
        narrator.flush_first()

        # --- ContextAssembler: collect the background assemble() result -----------------------
        # The assemble() call has been running concurrently with the ack + guidance.  Collect it
        # NOW with a short timeout so corpus search never blocks the interactive turn.  On timeout
        # or error we proceed with no assembled context (the reactive gather still runs in-loop).
        # The assembled cards go FIRST, then the caller's context, so cards apply even when the
        # caller provided its own grounding (panel docs / chat uploads append below).
        context_assembly_timed_out = False
        context_assembly_partial = False
        if _ctx_future is not None:
            ctx_timeout = context_assembly_timeout_seconds()
            try:
                _assembled = _ctx_future.result(timeout=ctx_timeout)
            except TimeoutError:
                # LOUD by design: this drops ALL fresh context for the turn — not even the
                # assembler's soft-deadline PARTIAL path (see _do_assemble) returned in time —
                # the exact mechanism behind "forgets what I just said". It must never be a
                # debug-only breadcrumb.
                context_assembly_timed_out = True
                timeout_count = record_context_assembly_timeout()
                log.warning(
                    "Context assembly timed out after %.1fs with no partial result; "
                    "turn-start context was dropped and this turn proceeds without it "
                    "(QAR_CONTEXT_ASSEMBLY_TIMEOUT_SECONDS to adjust; total timeouts this "
                    "process: %d)",
                    ctx_timeout, timeout_count)
                _assembled = None
            except Exception as e:  # noqa: BLE001 — cancelled or assembler error: skip
                log.warning(f"Context assembly failed: {type(e).__name__}: {e}", exc_info=True)
                _assembled = None
            finally:
                try:
                    _ctx_executor.shutdown(wait=False)
                except Exception:  # noqa: BLE001
                    pass
            if _assembled is not None:
                # PARTIAL result: the assembler hit its soft deadline and returned only the
                # retrieval arm(s) that completed. Using it beats the drop-everything path,
                # but stay LOUD about the degradation (same visibility bar as the timeout).
                # ``assembly_partial`` / the WARNING only fire when the partial actually
                # CARRIES content -- an empty partial means nothing was used, and saying
                # "partial context was used" would be untrue.
                _assembly_partial_flag = bool(getattr(_assembled, "partial", False))
                context_assembly_partial = _assembly_partial_flag and bool(
                    getattr(_assembled, "context_view", "") or "")
                if context_assembly_partial:
                    log.warning(
                        "Context assembly hit its soft deadline; PARTIAL context was used "
                        "for this turn (only the retrieval arm(s) that finished within "
                        "budget; QAR_CONTEXT_ASSEMBLY_TIMEOUT_SECONDS to adjust)")
                elif _assembly_partial_flag:
                    log.warning(
                        "Context assembly hit its soft deadline and returned an EMPTY "
                        "partial result; no fresh turn-start context was used this turn "
                        "(QAR_CONTEXT_ASSEMBLY_TIMEOUT_SECONDS to adjust)")
                # FULL turn-start assembly completed in time: seed the shared cache so a
                # same-query mid-loop {"cards": ...} read is a pure cache hit (no second assembly
                # run). A PARTIAL result is used for THIS turn-start prompt but never cached as
                # the query's completed result -- registering it would displace the full fuse a
                # later mid-loop read can still recover; instead the (already-done) prefetch
                # future is discarded so that read falls through to a fresh, deadline-free
                # assemble. On the timeout branch above we deliberately leave the still-running
                # future registered, so if it lands late a mid-loop read for the same query
                # serves it from the cache.
                if _ctx_prefetch_query:
                    if _assembly_partial_flag:
                        card_context.discard_prefetch(_ctx_prefetch_query)
                    else:
                        card_context.register_result(_ctx_prefetch_query, _assembled)
                # Whatever this collect used (full OR the partial it settled for) is what a
                # single-goal deep run later in this turn reuses, so the same request is never
                # assembled a second time (see ``TurnCardCache.turn_start_context``).
                card_context.note_turn_start_result(_assembled)
                try:
                    _assembled_view = _assembled.context_view
                    if shared_thread.is_shared_thread(_ctx_meta):
                        # A reply every participant reads is not written from the asker's private records.
                        rs.private_cards = shared_thread.private_cards(getattr(_assembled, "card_metadata", None) or [], _ctx_meta)
                        _assembled_view = shared_thread.strip_private_sections(_assembled_view, rs.private_cards)
                    if _assembled_view:
                        rs.context_view = (_assembled_view + "\n\n" + rs.context_view if rs.context_view
                                        else _assembled_view)
                    if rs.model_hint is None and _assembled.model_tier_hint:
                        rs.model_hint = _assembled.model_tier_hint
                except Exception:  # noqa: BLE001
                    pass

        # --- Recent-turn context: merge cards that survived the relevance gate ----------------
        # Folded in REGARDLESS of whether fresh assembly produced anything -- this is the
        # resilience win from core/recent_context.py: if ``_assembled`` is None (no assembler
        # wired, or the background assemble() above timed out/failed), a follow-up turn still gets
        # the cards its own recent turns already selected, gated by filter_relevant so an unrelated
        # new question never drags them in. A recent card already re-found by fresh assembly this
        # turn is dropped here (the fresh one wins). Never raises.
        _card_meta: List[Dict[str, Any]] = (
            list(getattr(_assembled, "card_metadata", None) or []) if _assembled is not None else []
        )
        rs._sources: List[Dict[str, Any]] = (
            list(getattr(_assembled, "sources", None) or []) if _assembled is not None else []
        )
        _recent_entries: List[Dict[str, Any]] = []
        if _recent_filtered:
            try:
                _fresh_ids = {cm.get("id") for cm in _card_meta if isinstance(cm, dict)}
                _recent_survivors = [r for r in _recent_filtered if r.get("id") not in _fresh_ids]
                _recent_text, _recent_entries = render_recent_cards(
                    _recent_survivors, f"{rs.goal_condition} {rs.user_message}",
                    time_range=_ctx_meta.get("time_range"))
                if _recent_text:
                    rs.recent_context_text = _recent_text     # earlier model replies kept as cards: not evidence for a figure (see reply_standards)
                    rs.context_view = (_recent_text + "\n\n" + rs.context_view if rs.context_view
                                    else _recent_text)
                if _recent_survivors:
                    rs._sources.append({
                        "adapter": "recent",
                        "label": "recent turns",
                        "items": [r.get("title") or r.get("id", "") for r in _recent_survivors],
                    })
            except Exception:  # noqa: BLE001 -- recent-context merge must never break the run
                _recent_entries = []
        _merged_card_meta = _card_meta + _recent_entries

        # --- KEY MEASURE, LIVE: a question that only asks to be told something, in a quest's chat, is handed the quest's top metric read through its declared source ---------
        if rs.turn_information_only and rs.quest_id and self.tools is not None and rs._forced_plan is None and rs.message_is_user_turn:
            try:
                from quest_ai_runner.intelligence.critical_thinking.esoi_application import status_reading
                _key_measure = status_reading.observation(self.tools, rs.quest_id)
                if _key_measure is not None:
                    rs.gathered.append(_key_measure)
            except Exception:  # noqa: BLE001 -- an addition to the turn never breaks it
                log.debug("key measure read skipped", exc_info=True)

        # --- STRUCTURAL SUFFICIENCY GATE: which of this turn's context is only a SUMMARY ---------
        # A content item whose locator declares ``full_ref`` is saying, structurally, "the text
        # stored on the card is an abridged stand-in, the real source is fetched with THIS read
        # spec". Two things ride on that (see hubofhubs.critique.sufficiency): the planner is TOLD which items
        # are summaries and how to open them (they render identically to full content otherwise, so
        # it had no way to know), and the loop refuses to let an "answer" terminate while one of
        # those fetches has not run. Empty and inert for every item that declares nothing.
        rs.abridged_state = AbridgedTurnState()
        if cfg.full_read_before_answer:
            try:
                rs.abridged_state.items = collect_abridged_items(_merged_card_meta)
                _abridged_notice = render_abridged_notice(rs.abridged_state.items)
                if _abridged_notice:
                    rs.context_view = (rs.context_view + "\n\n" + _abridged_notice if rs.context_view
                                    else _abridged_notice)
            except Exception:  # noqa: BLE001 -- the gate must never break a turn
                log.debug("abridged-item collection failed; the turn continues without the gate",
                          exc_info=True)
                rs.abridged_state = AbridgedTurnState()

        # --- PER-IDEA THREADING: the cheap PRIOR, then the planner decides --------------------
        # The candidate set is the cards this turn's HYBRID RETRIEVAL already scored (keyword/IDF
        # arm + vector arm, plus the warm recent-turn cards), merged with whatever the consumer
        # always wants offered (its general/small-talk card, the ideas recently live in this
        # conversation). So the prior costs ZERO extra model calls and ZERO extra searches: it is
        # the same assembly the turn ran anyway. It NARROWS and SURFACES; it never decides. The
        # planner picks the topic on the call it already makes, and any parse failure or ambiguity
        # continues the current card (see core.card_thread.parse_card_thread).
        if card_thread_ctx is not None:
            try:
                _thread_candidates = merge_candidates(card_thread_ctx, _merged_card_meta)
                rs.card_thread_candidate_ids = [c.id for c in _thread_candidates]
                _hint = render_thread_hint(card_thread_ctx, _thread_candidates)
                rs.card_thread_block = _CARD_THREAD_PLANNER_BLOCK_TEMPLATE.format(thread_hint=_hint)
            except Exception:  # noqa: BLE001 -- threading must never break a turn
                log.debug("card thread hint build failed; the turn continues its current card",
                          exc_info=True)
                rs.card_thread_block = ""
                rs.card_thread_candidate_ids = []

        # --- CONTEXT EVENT: emit EVENT_CONTEXT showing which cards were selected -----------
        # Dedicated event for context assembly: card selection + sources. Surfaces in all modes.
        # Always emitted when assembly ran OR recent-turn cards survived OR assembly timed out
        # (even with 0 cards + 0 sources otherwise) so consumers can show "assembly ran but
        # found nothing" -- or "assembly timed out and was dropped" -- without needing a
        # separate signal. Never raises.
        if _assembled is not None or _recent_entries or context_assembly_timed_out:
            try:
                log.debug(f"Assembled context: {len(_merged_card_meta)} cards, {len(rs._sources)} sources")
                # LIGHTWEIGHT projection: the card_metadata items carry each item's full resolved
                # ``text`` (heavy), and a conversation-history card's TITLE is the raw user turn, so
                # both the card titles and the source items are sanitized before they leave the
                # process. Nothing on this event quotes the person's own words back at them.
                _card_meta_light = _project_card_metadata_for_event(_merged_card_meta)
                _sources_light = _project_sources_for_event(rs._sources)
                if rs.trace is not None:
                    rs.trace.records_selected(_card_meta_light, _merged_card_meta)
                # Same projected shapes the panel is allowed to show (see explain_cards above).
                rs.explain_cards = list(_card_meta_light or [])
                rs.explain_sources = list(_sources_light or [])
                # The text field used to concatenate the card titles ("Selected cards: Hi, Hello."),
                # which is the same verbatim-turn leak by another route. Counts, not content.
                _text = (f"Selected {len(_merged_card_meta)} context card"
                         f"{'s' if len(_merged_card_meta) != 1 else ''}."
                         if _merged_card_meta else "")
                log.debug(f"Emitting EVENT_CONTEXT: {_text}")
                emit.emit(ProgressEvent(
                    type=EVENT_CONTEXT,
                    text=_text,
                    data={
                        "card_metadata": _card_meta_light,
                        "sources": _sources_light,
                        "card_count": len(_merged_card_meta),
                        "source_count": len(rs._sources),
                        # Structured marker a consumer can observe/aggregate: this turn's
                        # turn-start context was dropped because assembly ran out of time (see
                        # the WARNING logged at the timeout call site and
                        # ``record_context_assembly_timeout``).
                        "assembly_timed_out": context_assembly_timed_out,
                        # Sibling marker: assembly hit its soft deadline and this turn ran on
                        # a PARTIAL result (the arm(s) that completed in time) instead of
                        # dropping fresh context entirely.
                        "assembly_partial": context_assembly_partial,
                        # Retrieval metadata is the run explaining itself. A consumer routes this to
                        # a debug surface, never into the chat bubble.
                        "internal": True,
                    }
                ))
            except Exception as e:  # noqa: BLE001
                log.error(f"Failed to emit EVENT_CONTEXT: {e}", exc_info=True)

        # --- Recent-turn context: write back the merged selection for the NEXT turn ------------
        # Best-effort, never raises. Includes BOTH freshly assembled and surviving recent cards so
        # the warm set follows the conversation forward; a card that has dropped out of relevance is
        # pruned next turn by filter_relevant, not by record() itself.
        if (self.recent_context is not None and cfg.recent_context_enabled
                and _recent_scope_keys_this_turn and _merged_card_meta):
            try:
                self.recent_context.record(_recent_scope_keys_this_turn, _merged_card_meta, rs.user_message)
            except Exception:  # noqa: BLE001
                pass

        # --- CONTEXT TRANSPARENCY (Feature 2): emit a human-readable summary of sources ------
        # Best-effort: emit a STATUS event naming the adapters + file items so the consumer/UI
        # can show "Context from: ...". Only fires when the assembled context carries source
        # attribution (assemblers opt in by populating AssembledContext.sources). Never raises.
        if _assembled is not None:
            try:
                rs._sources = getattr(_assembled, "sources", None) or []
                if rs._sources:
                    _parts: List[str] = []
                    for _src in rs._sources:
                        _label = _src.get("label") or _src.get("adapter") or "unknown"
                        _items = _src.get("items") or []
                        if _items:
                            _item_names = ", ".join(str(x).split("/")[-1] for x in _items[:5])
                            _extra = f" (+{len(_items) - 5} more)" if len(_items) > 5 else ""
                            _parts.append(f"{_label} ({_item_names}{_extra})")
                        else:
                            _parts.append(_label)
                    if _parts:
                        emit.status("Context from: " + ", ".join(_parts) + ".")
            except Exception:  # noqa: BLE001
                pass

        # --- Attachments (multimodal): ONE path for chat uploads + panel context-docs ----------
        # Prepare against the model that WILL answer (model_hint or the default answer tier), so
        # native-vs-describe is decided by the real answering model's vision capability. The text
        # context grounds the PLANNER; native image blocks are appended to the final answer call.
        rs.native_blocks: List[Dict[str, Any]] = []
        if attachments:
            from quest_ai_runner.intelligence.mind.context_intake.attachments import prepare_attachments
            answer_model = self.registry.resolve_role("answer.response", rs.model_hint)
            prepared = prepare_attachments(
                attachments,
                model=answer_model,
                provider=self.provider,
                vision_provider=self.vision_provider,
                vision_model=self.vision_model,
            )
            rs.native_blocks = prepared.native_blocks
            if prepared.text_context:
                # PREPEND, never append. ``_strip_discovery_section`` builds the ANSWER's grounding
                # by keeping only what sits BEFORE the "## Discovery" block and dropping the rest,
                # so anything appended to the end of context_view reaches the PLANNER and is then
                # cut out of the answer. Appending here meant a described image (the only way a
                # text-only answering model can see an upload) grounded the plan and vanished from
                # the reply, and the model answered about the picture from nothing: measured
                # 2026-10-01, a solid magenta upload was answered "Green". The attachment is the
                # user's own most salient context, so it belongs at the front either way.
                rs.context_view = (prepared.text_context + "\n\n" + rs.context_view if rs.context_view
                                else prepared.text_context)

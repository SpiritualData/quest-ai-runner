"""The turn's exit (``finish``) and the bounded plan, gather and re-plan loop.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance and in the
run-local namespace ``rs`` that ``RunMixin.run`` builds and hands from one phase to the next.
"""
from __future__ import annotations

import re
import logging
import json
import time
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Optional, Tuple

from hubofhubs.api import stops_work
from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import (
    EVENT_CARD_THREAD, EVENT_DECISION, EVENT_DONE, EVENT_EXPLANATION, EVENT_MODE_SIGNAL, EVENT_PLAN, EVENT_READ, EVENT_REPLAN, EVENT_RESULT,
    EVENT_TOKENS, Mode)
from hubofhubs.api import ProgressEvent
from quest_ai_runner.world.tools import dry_run_writes
from quest_ai_runner.world.science.turn_research import keep as keep_turn_research
from quest_ai_runner.intelligence.mind.context_intake import shared_thread
from quest_ai_runner.intelligence.critical_thinking.decision_check.reply_views import turn_grounding
from quest_ai_runner.intelligence.mind.response_writer.correction_offer import offer_correction
from quest_ai_runner.intelligence.mind.response_writer.structure_reply import finish_structure, open_offer_for, open_offer_note, settle_offer
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages import close_with_metric, mutating_call_count, send_status_first, settle_already_set, track_alternatives, turn_outcome
from quest_ai_runner.body.internal_context.interface import OwnUpdates
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.mind.response_writer.answer_explanation import is_eligible, trace_from_result
from hubofhubs.api import CardThreadDecision, ExecutionFact, parse_card_thread
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import deep_metric_data
from quest_ai_runner.intelligence.mind.delegation.resume_request import LEDGER as RESUME_LEDGER
from quest_ai_runner.intelligence.mind.delegation.run_facts import end_report_data
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import (
    context_not_reassembled_observation, lane_gap_observation, pre_read_observation, planner_full_view_start, receipt_observation, planner_note_observation, read_spec_key, repeated_read_observation, split_context_reassembly, split_mixed_reads,
    split_repeated_reads)
from quest_ai_runner.body.configuration.orchestrator_constants import PENDING_READ_MAX_RUNS, log
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import _clarify_question_text
from quest_ai_runner.intelligence.mind.planner.planner_prompt import ACT_WITHOUT_TOOL_NOTE, DEEP_FOR_CODE_CHECK_NOTE, DEEP_FOR_TOOL_WORK_NOTE, RECORDS_NOT_READ_NOTE, RESEARCH_WITH_TOOL_NOTE
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_events import _is_orchestrator_command
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_text import _future_context_for_display, is_landed_account, plain_landed_reply, unconfirmed_no_change_text
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.context_intake.planner_context import answer_evidence, gathered_content
from quest_ai_runner.intelligence.higher_mind.objectives.scope_tags import scope_fence_block
from quest_ai_runner.world.tools import tool_guards
from quest_ai_runner.intelligence.mind.planner import handoff_gate
from quest_ai_runner.intelligence.mind.planner.handoff_gate import HANDOFF_NOTE, must_hand_off
from quest_ai_runner.intelligence.critical_thinking.esoi_application import ensure_from_read, milestone_cue
from hubofhubs.api import relativize, remove_em_dashes, right_weekdays, today_of, without_id_asides
from quest_ai_runner.intelligence.critical_thinking.response_quality.link_provenance_pass import without_link_notes
from quest_ai_runner.intelligence.mind.response_writer.unsupported_rewrite import figure_evidence, without_unsupported
from quest_ai_runner.intelligence.mind.response_writer.reply_standards import SHAPE_ADVICE, standard_for, turn_holds_records
from quest_ai_runner.world.tools.tools import ToolContext
from quest_ai_runner.body.muscle_memory.standard_operations import (RECALL_LABELED_EXAMPLES, candidates_of_parts, practiced_operations_offer,
                                                                       tools_of_fits)
from quest_ai_runner.intelligence.subconscious.neural_pathways import turn_pathways



#: Consecutive read steps that found nothing before the planner is told no further read will help.
EMPTY_READ_STEPS_BEFORE_NOTE = 2


def figures_exempt(rs, reach=None) -> bool:
    """True when the figure pass is skipped for this reply: the planner took it for general ADVICE and the turn read none of the person's records (Joshua, 2026-11-11,
    "exempt general answers"). A reply that had records in front of it can state a figure about them, so it stays checked even when the planner called it advice."""
    if rs.plan is None:
        return False
    # The reach judge took the question for general knowledge and the planner read nothing this turn: a conversion or a standard fact
    # ("85 F is 29.4 C") is arithmetic, not a reading of the person's data, so the figure pass keeps it. The quest's records sitting in the
    # assembled context do not count here (the question needed none); a turn that read anything (gathered text) stays checked. The pass
    # cut these figures and left "This is general knowledge." (live 20 to 23 Nov: 350 F, 500 ml, 85 F, 2.5 miles, 375 F).
    if str((reach or {}).get("reach") or "").lower() == "general" and not answer_evidence(getattr(rs, "gathered", None) or []):
        return True
    if turn_holds_records(getattr(rs, "_sources", None), getattr(rs, "gathered", None)):
        return False
    return standard_for(rs.plan, user_intent=rs.turn_user_intent, delivery=rs.turn_delivery).shape == SHAPE_ADVICE


def mark_general_knowledge(text: str, rs, reach=None) -> str:
    """A reply to a general-knowledge question (reach judge) that read nothing says once, in a few words, that it is general knowledge: the writer's own
    sentence for it is kept when present, else one short note is added (live 23 Nov: the 375 F conversion came back right but unmarked)."""
    t = (text or "").rstrip()
    if not t or str((reach or {}).get("reach") or "").lower() != "general" or answer_evidence(getattr(rs, "gathered", None) or []):
        return text
    if "general knowledge" in t.lower():
        return text
    words = re.findall(r"[a-z]+", t.lower())
    if sum(w in {"the", "is", "and", "to", "of", "a", "it", "that", "for", "set"} for w in words) < max(1, len(words) // 12):
        return text    # not written in English: an English note would put the wrong language in the reply
    return t + "\n\n(General knowledge, not from your records.)"


class RunLoopMixin:
    """The turn's exit (``finish``) and the bounded plan, gather and re-plan loop."""

    def _run_define_finish(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """Define the turn's exit: the budget check and ``finish``, which stamps every terminal result."""
        _ctx_meta = rs._ctx_meta
        attachments = rs.attachments
        card_context = rs.card_context
        cfg = rs.cfg
        emit = rs.emit
        exec_record = rs.exec_record
        gathered = rs.gathered
        message_is_user_turn = rs.message_is_user_turn
        mode = rs.mode
        narrator = rs.narrator
        overseer_signals = rs.overseer_signals
        started = rs.started

        def budget_exhausted() -> bool:
            size = sum(len(o.get("text", "")) + len(str(o.get("hits", ""))) for o in gathered)
            # The clock starts at the first plan (context assembly is its own stage); a turn that read the live web is research and has more.
            limit = max(cfg.max_elapsed_seconds, cfg.research_turn_seconds) if getattr(rs, "web_read_ran", False) else cfg.max_elapsed_seconds
            return (time.monotonic() - (getattr(rs, "plan_loop_started", None) or started)) > limit or size > cfg.max_gathered_chars
        rs.budget_exhausted = budget_exhausted

        def finish(res: OrchestratorResult) -> OrchestratorResult:
            if res.kind == "answer" and res.text and getattr(rs, "private_cards", None):
                # A shared thread: a sentence of the reply that draws on a record only the asker may see is dropped (stored-text overlap).
                res.text = shared_thread.scrub_private_sentences(res.text, rs.private_cards)
            res.steps = rs.steps
            res.gathered = gathered_content(gathered)
            res.execution_record = exec_record
            # The metric record of the turn's deep goals, as data on the result itself (and on the terminal event
            # below), taken from the deep results alone: whoever shows a turn reads it here, not from any text.
            metric_data = deep_metric_data(res)
            res.metric_results = list(metric_data["metrics"])
            res.metric_missing = bool(metric_data.get("metric_missing"))
            # Where a run that did not finish can be continued from, for the person's Resume in this conversation (``resume_request``).
            RESUME_LEDGER.note(getattr(rs, "conv_id", None), end_report_data(res))
            res.retrieval_constraints = rs.retrieval_constraints
            res.mode_signal = rs.mode_signal_detected
            # PER-IDEA THREADING: the topic this turn was assigned to. Present on EVERY terminal
            # result (answer, deep, confirm, cancelled) once the flag is on, because the consumer
            # stamps the turn's messages from it and a turn that ended early still happened on an
            # idea. None when threading is off, or when the run ended before the first plan.
            if rs.card_thread_decision is not None:
                res.card_thread = rs.card_thread_decision.as_dict()
            if overseer_signals:
                res.overseer_signals = list(overseer_signals)
            # What the narrator actually said aloud this turn (empty when narration is off or it
            # said nothing) — a consumer that persists a rolling window of this across turns and
            # passes it back in as ``run(prior_narration=...)`` is what lets the ack stop reopening
            # every turn with its own recent generic shape; see ``Narrator``.
            if narrator.enabled:
                narrator.close()      # the reply is ready: a quick ack still being written is dropped (counted), never shown after it
                res.narration_said = list(narrator._said)
                res.narration_ack = narrator.report()
            # Tear down the background overseer worker (Fix 1). ``wait=False`` mirrors the
            # context-assembly teardown: any still-running consult (a bounded provider call) finishes
            # on its own without blocking the return, and is never joined synchronously here.
            if rs._oversee_executor is not None:
                try:
                    rs._oversee_executor.shutdown(wait=False)
                except Exception:  # noqa: BLE001
                    pass
            # Tear down the shared context cache's fresh-assemble executor (``wait=False`` again: a
            # still-running late pre-fetch finishes on its own, exactly like the assembly teardown).
            try:
                card_context.close()
            except Exception:  # noqa: BLE001
                pass
            # A chat turn reaches its deep run through several paths (planner, overseer, own
            # escalation, last resort) that all end here, so this is where a completed governed
            # write is learned as a recipe (the store de-duplicates a repeat of the same request).
            if (res.deep_results and not attachments
                    and any(getattr(d, "has_write_receipt", False) for d in res.deep_results)):
                try:
                    self._recipe_learn_deep(
                        rs.user_message, PlanDecision(action="deep", goal=rs.user_message), res,
                        (_ctx_meta or {}).get("scope_tags"),
                        learnable=message_is_user_turn and mode is Mode.LIVE)
                except Exception:  # noqa: BLE001 -- learning never breaks a turn
                    pass
            # Collect token counts from the provider if it tracks them.
            try:
                if hasattr(self.provider, "tokens_in"):
                    res.tokens_in = self.provider.tokens_in
                    res.tokens_out = self.provider.tokens_out
                    res.llm_calls = max(0, int(getattr(self.provider, "call_count", 0) or 0) - int(getattr(rs, "llm_calls0", 0) or 0))
            except Exception:  # noqa: BLE001
                pass
            if rs.trace is not None:
                rs.trace.answered()    # the draft exists (or the turn ended another way): the answering step never outlives it
            if res.kind == "cancelled":
                # Cooperative mid-run cancellation: there is no real outcome to write back or verify
                # against the goal, and no answer/deep/confirm event to surface. Just close out the
                # stream so any consumer waiting on EVENT_DONE is not left hanging.
                emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=rs.steps))
                return res
            # --- LINK GUARD (hubofhubs.critique.link_guard) ----------------------------------------------
            # THE LAST THING THAT TOUCHES THE WORDS, and deliberately so: it runs before the
            # context write-back and before EVENT_RESULT, so what the reader sees, what a consumer
            # persists, and what the assembler learns from are all the SAME sanitized text. Every
            # link is checked (external URLs fetched for real, in-app paths matched against the
            # host app's route table) over several passes, and anything that does not come back
            # verified is stripped to plain words. A fabricated address that reads perfectly is the
            # failure mode here, so "could not verify" is treated like "does not exist".
            if res.kind == "answer" and is_landed_account(res.text):
                res.text = plain_landed_reply(res.text)   # the writer's internal account is never a reply: a last net for any path that lets it through
            if cfg.link_provenance and res.kind in ("answer", "deep"):
                self.strip_unseen_links_from(rs, res)   # core/link_provenance_pass.py: an address the turn never held goes first
            if cfg.link_guard and res.kind in ("answer", "deep"):
                try:
                    guard = self.resolve_link_guard()
                    if guard is not None:
                        if rs.trace is not None and any(
                                "](" in t or "http" in t for t in [str(res.text or "")] + [str(getattr(d, "output", "") or "") for d in res.deep_results]):
                            rs.trace.links_checking()   # the check fetches addresses (seconds): show it running, not only once done
                        if res.text:
                            # Provenance (policy.require_provenance) judges the reply against what
                            # THIS turn had. A deep worker's output below is exempt: what that
                            # worker read is not visible to the brain, so only reachability applies.
                            _evidence = (self.link_evidence_for(rs, res)
                                         if guard.policy.require_provenance else None)
                            res.text, _lv = guard.sanitize(res.text, evidence=_evidence)
                            res.text = without_link_notes(res.text)   # the check's note is a record, never words for the person
                            res.link_checks.extend(v.to_dict() for v in _lv)
                        for _d in res.deep_results:
                            if getattr(_d, "output", None):
                                # A real Claude Code worker's output is exempt (what it read is
                                # invisible to the brain). An in-process runner's output is model
                                # writing: judged against the turn's evidence plus what that runner
                                # itself read.
                                _d_evidence = None
                                if getattr(_d, "model_written", False) and guard.policy.require_provenance:
                                    _d_evidence = self.link_evidence_for(rs, res)
                                _d.output, _lv = guard.sanitize(_d.output, evidence=_d_evidence)
                                _d.output = without_link_notes(_d.output)
                                res.link_checks.extend(v.to_dict() for v in _lv)
                        _stripped = [v for v in res.link_checks if v.get("verdict") != "ok"]
                        if _stripped:
                            log.info("Link guard stripped %d unverified link(s): %s",
                                     len(_stripped),
                                     ", ".join(f"{v['url']} ({v.get('reason') or v['verdict']})"
                                               for v in _stripped[:5]))
                except Exception as e:  # noqa: BLE001 -- guarding links must never lose the reply
                    log.warning("Link guard skipped: %s: %s", type(e).__name__, e, exc_info=True)
                # The same turn's DOIs: an invented bare DOI is not a link, so the guard above lets it through.
                self.strip_unverified_dois(rs, res)
            if rs.trace is not None:
                rs.trace.links_checked(res.link_checks)
                rs.trace.finish("\n".join([str(res.text or "")] + [str(getattr(d, "output", "") or "") for d in res.deep_results]))
            if res.kind == "answer" and res.text:
                res.text = without_id_asides(res.text)      # before the figure pass and after the links, whose addresses may hold ids
            # --- EM DASH PASS (the hub's Response Quality em_dash_free arm): brand rule, enforced once on the words the reader gets -------------
            # Runs after the link guard so a URL is never touched, and before the write-back and EVENT_RESULT so the text shown,
            # persisted and learned from is the same. Tool arguments are cleaned where the tool runs (ToolRegistry.invoke).
            if (res.kind == "answer" and not getattr(rs, "draft_in_chat", False) and (res.text or "").strip()
                    and (res.text or "").strip() != (getattr(rs, "_parked_ask_text", "") or "").strip()):    # a parked approval card's own wording goes out verbatim
                # Every figure in a status or answer reply must be one this turn read (the hub's grounded_figures arm): a sentence that states one it did not is taken out.
                # Held to everything the writer was shown (the reads and the context, uncut: the check reads digits only, so its size costs nothing). A cut of it
                # (the first 5,000 characters of the context, 2,500 of each read) made true figures read as unsupported and took whole sentences out.
                # Not held to an ADVICE reply (a general how-to answer): its amounts and times ("ten minutes a day") are suggestions, not readings
                # of the person's records, and cutting them took the sentence (and the list item) out of the very answer the person asked for.
                _reach = None if getattr(rs, "written_from_reads", False) else self.reach_verdict(rs.user_message)
                advice_reply = figures_exempt(rs, _reach)
                res.text = mark_general_knowledge(res.text, rs, _reach)
                dropped = []
                if not advice_reply:
                    # A parked approval card's wording is code-written and goes out verbatim: only the findings in front of it are held to the figures the turn read.
                    _ask = (getattr(rs, "_parked_ask_text", "") or "").strip()
                    _tail = f"\n\n{_ask}" if _ask and (res.text or "").rstrip().endswith(_ask) else ""
                    if _tail:
                        _front, dropped = without_unsupported(rs, res.text.rstrip()[:-len(_tail)], figure_evidence(rs))
                        res.text = f"{_front}{_tail}" if _front.strip() else _ask
                    else:
                        res.text, dropped = without_unsupported(rs, res.text, figure_evidence(rs))
                if not advice_reply:
                    said = figure_evidence(rs)
                    res.text = right_weekdays(res.text, today_of(f"Today: {getattr(rs, 'now', None) or ''}")[0], said)      # a weekday beside a date is looked up, not trusted
                if dropped:
                    log.info("figure pass: took out sentences stating figures no read of this turn holds: %s", dropped)
            rs.alternatives_kept = track_alternatives(self, rs, res)    # alternatives written for the quest are kept by it, keyed, and the reply says which were already there
            settle_offer(rs, res)                # an accepted or declined offer is answered by the one sentence code composed from what it did
            finish_structure(self, rs, res)      # a reply that framed or compared options ends with what it serves, the metric, the next milestone and at most one offer, parked by key
            offer_correction(self, rs, res)      # a message that corrected the previous reply may end with one offered change to the record that allowed it
            settle_already_set(self, rs, res)    # an ensure-style turn that found everything already there ends with one code-composed sentence
            close_with_metric(self, rs, res)     # message 2 of an act request ends with the metric before and after, read by code
            if res.kind == "answer" and getattr(rs, "status_snapshot", False) and res.text:
                # A status or plan answer reads goals by ISO due day; written here, on the words the reader gets, because the figure pass above may
                # rewrite a sentence after the answer's own repairs ("3 days overdue (due 2026-11-08)" reached a reply that way, measured live 2026-11-11).
                from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_wording import human_dates
                res.text = human_dates(res.text)
            if res.kind in ("answer", "deep", "confirm"):
                res.text = remove_em_dashes(res.text)
                res.question = remove_em_dashes(res.question)
                for _d in res.deep_results:
                    if isinstance(getattr(_d, "output", None), str):
                        _d.output = remove_em_dashes(_d.output)
                # MACHINE PATHS (the hub's Response Quality machine path helper): a folder this deployment works in is shown relative to it.
                _roots = list(getattr(cfg, "private_path_roots", None) or [])
                if _roots:
                    res.text = relativize(res.text, _roots)
                    for _d in res.deep_results:
                        if isinstance(getattr(_d, "output", None), str):
                            _d.output = relativize(_d.output, _roots)
            # Best-effort ContextAssembler write-back (learn from the outcome for next run). Pass the
            # files the brain ACTUALLY read this run (their rel_paths, from the gathered reads/greps)
            # so the card PINS them: that is what makes the loop compound and what staleness later
            # invalidates. Without this the card would pin nothing and never go stale.
            if self.context_assembler is not None and not dry_run_writes.active():   # a dry run stores nothing, so it does not spend model calls learning
                try:
                    used_files: List[str] = []
                    _seen = set()
                    for o in gathered:
                        for rp in [o.get("rel_path")] + [h.get("rel_path") for h in (o.get("hits") or [])]:
                            if rp and rp not in _seen:
                                _seen.add(rp)
                                used_files.append(rp)
                    self.context_assembler.record(
                        rs.user_message,
                        {"kind": res.kind, "steps": res.steps, "files": used_files,
                         "response": res.text,
                         **_ctx_meta},
                    )
                except Exception:  # noqa: BLE001 -- write-back must never break the run
                    pass
            # --- Anticipation engine, TURN END (opt-in; see core/anticipation.py) --------------
            # Learn this turn's ask pattern and plan + precompute the NEXT predictions in a
            # background daemon thread (registered like the index threads so tests/consumers can
            # join it). With the flag off (the default) this is dead code: zero calls, zero
            # threads, zero events.
            if self.anticipator is not None and cfg.anticipation_enabled:
                self._kickoff_anticipation(user_message=rs.user_message, ctx_meta=_ctx_meta)
            # NEURAL PATHWAYS, TURN END: record the steps this turn executed (off the reply path, single-flight; see neural_pathways/turn_pathways.py).
            turn_pathways.record_turn(self, rs, res, gathered)
            # RESEARCH KEPT (world/science/turn_research.py): a turn that did web reads for a decision the planner named records one investigation on its quest after the
            # reply, from the reads it already holds (no new search). The reply does not say it was kept (that is only true once the recording ends): the outcome is reported to
            # the host, which sets it on the stored reply.
            if not dry_run_writes.active() and res.kind == "answer":
                keep_turn_research(self, rs, res, gathered)
            # Final token event so consumers get the definitive total alongside the result.
            _fti = res.tokens_in
            _fto = res.tokens_out
            if _fti or _fto:
                emit.emit(ProgressEvent(type=EVENT_TOKENS,
                                        data={"tokens_in": _fti, "tokens_out": _fto,
                                              "total": _fti + _fto, "final": True}))
            # The terminal result + an explicit done event. RESULT/DONE always surface (both lanes).
            # Emit a goal-verdict status line so the user sees WHY the answer was accepted
            # or not — not just a yes/no, but the verifier's reasoning and what was missing.
            if res.goal_verdict is not None:
                _v = res.goal_verdict
                _reason = (_v.get("reason") or "").strip()
                _next = (_v.get("next_action") or "").strip()
                if _v.get("met"):
                    _verdict_line = f"Goal reached. {_reason}" if _reason else "Goal reached."
                elif res.exit_reason == "escalated_deep":
                    _verdict_line = (f"Searching further. {_reason}" if _reason
                                     else "Searching further for a definitive answer.")
                else:
                    # Not met, max turns or unverified — tell the user what was missing
                    _verdict_line = _reason or "Could not fully verify the goal was met."
                    if _next:
                        _verdict_line += f" To complete: {_next}"
                emit.status(_verdict_line)
            if res.kind == "answer":
                # Sanity check: answer text should NEVER be an orchestrator command.
                # If it is, something went wrong in the planner/answer path.
                if res.text and _is_orchestrator_command(res.text):
                    log.error(f"Orchestrator: answer result is an internal command {res.text}; "
                             "replacing with error message")
                    result_text = "I had trouble formulating a proper response to that. Please try again."
                else:
                    result_text = res.text
                emit.emit(ProgressEvent(type=EVENT_RESULT, text=result_text, result_kind="answer",
                                        data={**({"exit_reason": res.exit_reason,
                                                  "goal_verdict": res.goal_verdict} if res.exit_reason else {}),
                                              **(metric_data if res.deep_results else {}),
                                              **end_report_data(res), **turn_outcome(res),
                                              **({"structure": rs.structure.block} if getattr(rs, "structure", None) else {})}))
            elif res.kind == "confirm":
                emit.emit(ProgressEvent(type=EVENT_DECISION, text=res.question,
                                        decision_id=res.decision_id, result_kind="confirm"))
            elif res.kind == "deep":
                out = "\n\n".join(
                    s for s in (unconfirmed_no_change_text(d) for d in res.deep_results) if s
                ) or None
                # Surface the internal FUTURE-CONTEXT bullets as structured data (NOT in the message
                # body) so a consumer can show them as an expandable "what I'll remember" panel.
                _future = _future_context_for_display(res.deep_results)
                emit.emit(ProgressEvent(
                    type=EVENT_RESULT, text=out, result_kind="deep",
                    data={**({"future_context": _future,
                              "exit_reason": res.exit_reason,
                              "goal_verdict": res.goal_verdict} if (_future or res.exit_reason) else {}),
                          **metric_data, **end_report_data(res), **turn_outcome(res)}))
            # --- "EXPLAIN HOW I GOT THIS" (opt-in; see core/answer_explanation.py) -------------
            # ORDER IS THE POINT: this runs AFTER the terminal EVENT_RESULT above, so the answer
            # has already left for the consumer's screen. The reader is reading while this is
            # written, which is why a second call costs zero PERCEIVED latency. Folding it into the
            # answer call instead would delay the answer itself by its whole generation time (the
            # answer is one blocking call, not a token stream) and would fight REPLY_VOICE_SYSTEM,
            # which forbids the reply from carrying exactly this material.
            # The eligibility gate is model-free and runs first, so an ineligible turn (plain small
            # talk: nothing read, nothing executed, answered at the first step) costs NOTHING and
            # emits NOTHING, and the consumer's toggle simply does not appear.
            if cfg.explain_answer and res.kind in ("answer", "deep"):
                try:
                    _trace = trace_from_result(
                        res, user_message=rs.user_message, goal_condition=rs.goal_condition,
                        cards=rs.explain_cards, sources=rs.explain_sources)
                    if is_eligible(_trace):
                        _explanation = self.write_answer_explanation(
                            _trace, prose=not (getattr(cfg, "cheap_information_turns", True) and rs.turn_user_intent in ("ask", "inform")))
                        if _explanation:
                            res.explanation = _explanation
                            emit.emit(ProgressEvent(type=EVENT_EXPLANATION, data=_explanation))
                except Exception as e:  # noqa: BLE001 -- explaining must never break a turn
                    log.debug("Answer explanation skipped: %s: %s", type(e).__name__, e,
                              exc_info=True)
            emit.emit(ProgressEvent(type=EVENT_DONE, result_kind=res.kind, step=rs.steps))
            return res
        rs.finish = finish

        rs.plan: Optional[PlanDecision] = None
        rs.steps = 0
        rs.consecutive_reads = 0  # Track how many steps in a row chose "read"
        rs.failed_reads: Dict[str, int] = {}  # read_spec_key -> times it came back as an error
        rs.pending_read_runs = 0  # Times the pending-read gate ran a planner-declared read
        # REPEATED READS: canonical spec -> (the step it ran at, its index among real observations),
        # and how many CONSECUTIVE steps asked for nothing new. Cleared after a tool step, since a
        # write can change what a read returns. Only a read that returned something is recorded.
        executed_reads: Dict[str, Tuple[int, int]] = {}
        rs.executed_reads = executed_reads
        rs.repeat_only_steps = 0
        # Set by an OVERSEER signal that decided the terminal path this run, so finish() can stamp
        # the exit_reason ("overseer_answer_now" | "overseer_escalated_deep" |
        # "overseer_escalated_human"). "" when the overseer did not decide the path.
        rs.overseer_decided = ""

    def confirm_ask_for_muscle_memory(self) -> Optional[Callable[[str], str]]:
        """The fast-tier model call Muscle Memory's ``labeled_examples`` mode confirms its nearness candidate with (``hubofhubs.api.confirm_by_model``
        puts one prompt to it and reads back which candidate, if any, the request asks for), named by the call role ``answer-requests-with-practiced-operations.confirm``. None
        when it cannot be built (no registry), so the labeled-examples arm is then not consulted at all (never an unconfirmed offer)."""
        try:
            model = self.registry.resolve_role("answer-requests-with-practiced-operations.confirm")
            provider = self.get_provider_for_model(model)

            def ask(prompt: str) -> str:
                return str(provider.answer([{"role": "user", "content": prompt}], model=model) or "")
            return ask
        except Exception:  # noqa: BLE001 -- a confirmation that cannot be built leaves the labeled-examples arm unconsulted, never unconfirmed
            log.debug("muscle memory: could not build the confirmation call", exc_info=True)
            return None

    def _run_plan_loop(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """The bounded plan, gather and re-plan loop."""
        _ctx_meta = rs._ctx_meta
        _prior_escalation_digest_lines = rs._prior_escalation_digest_lines
        _recent_conversation_digest_lines = rs._recent_conversation_digest_lines
        budget_exhausted = rs.budget_exhausted
        cancel_check = rs.cancel_check
        card_context = rs.card_context
        card_thread_ctx = rs.card_thread_ctx
        cfg = rs.cfg
        emit = rs.emit
        exec_record = rs.exec_record
        executed_reads = rs.executed_reads
        finish = rs.finish
        gathered = rs.gathered
        guidance_selected_ids = rs.guidance_selected_ids
        hold_off_active = rs.hold_off_active
        message_is_user_turn = rs.message_is_user_turn
        narrator = rs.narrator
        overseer_signals = rs.overseer_signals
        quest_id = rs.quest_id
        rep_preamble = rs.rep_preamble
        started = rs.started
        tool_ok_signatures = rs.tool_ok_signatures
        transcript = rs.transcript
        # A person's turn bound to quest(s) is told its scope once, in the context every planner step and the
        # answer read (see ``scope_tags.SCOPE_FENCE_NOTE``); an unbound turn adds nothing.
        _scope_note = (scope_fence_block(self._meta_quest_ids(_ctx_meta), str(_ctx_meta.get("quest_identity") or ""))
                       if message_is_user_turn else "")
        if _scope_note:
            rs.context_view = _scope_note + ("\n\n" + rs.context_view if rs.context_view else "")
        # An offer the previous reply left open on this quest (parked by key on the host's records port) is shown to the planner, which reports in structured fields whether this
        # message accepts or declines it; code carries out the answer (``handle_offer``).
        rs.open_offer = getattr(rs, "open_offer", None) or open_offer_for(_ctx_meta, getattr(cfg, "structure_records", None), bool(message_is_user_turn))
        if rs.open_offer:
            rs.context_view = (rs.context_view + "\n\n" if rs.context_view else "") + open_offer_note(rs.open_offer)
        # The milestone the pinned turn's cue concerns was found by code before context assembly (``milestone_cue.resolve``, in run begin): the planner is shown its facts
        # so it neither asks which milestone nor reads another quest's records, and a lane gap is shown to the reply as well as the planner.
        if rs.cue_gap:
            gathered.append(lane_gap_observation(rs.cue_gap))
        if rs.cue_resolved is not None:
            gathered.append(planner_note_observation(rs.cue_resolved.facts, "cue_facts"))
        # What the caller already read for this turn (``pre_reads``: [{"locator", "text"}]) is gathered before the first plan, so the planner sees it
        # and the reply rests on it; the caller's code did the reading, not the planner's choice.
        for pre in (_ctx_meta or {}).get("pre_reads") or []:
            if isinstance(pre, dict) and str(pre.get("text") or "").strip():
                gathered.append(pre_read_observation(str(pre.get("locator") or "pre_read"), str(pre["text"])))
        # MUSCLE MEMORY: the practiced operations that fit this request, offered to the planner (never forced) before its first step. The
        # labeled-examples recall mode needs a fast-tier model call to confirm its nearness candidate; built only for that mode, never for the
        # default wording mode (which calls no model).
        if message_is_user_turn and cfg.muscle_memory_enabled and self.tools is not None:
            # The direct path already confirmed (or ruled out) a candidate before this turn's first plan; reuse it so the confirming
            # model call is never paid twice. Its own ``why`` explains the miss, never shown to the planner, but the candidate (when
            # the direct path named one) is still worth offering: it is close, just not the whole of this request.
            _direct_outcome = getattr(rs, "practiced_direct_outcome", None)
            _direct_candidate = str((_direct_outcome or {}).get("candidate") or "")
            _direct_why = str((_direct_outcome or {}).get("why") or "")
            # What the direct path read before it declined (the person's quests, the goals that may be the thing named) is kept: the planner starts from it, never reads it twice.
            for pre in (_direct_outcome or {}).get("reads") or []:
                if isinstance(pre, dict) and str(pre.get("text") or "").strip():
                    gathered.append(pre_read_observation(str(pre.get("locator") or "pre_read"), str(pre["text"])))
            if _direct_outcome is not None and not _direct_candidate and _direct_why.startswith("no practiced operation"):
                # Nothing close enough, or the direct path's own confirming call named no one operation for the whole request (a request of several parts, or
                # an unsupported one): a full recall would ask the same call again. The candidates the direct path found with no model call are offered as
                # operations that MAY carry out a part of the request, never as the one that fits.
                from quest_ai_runner.body.muscle_memory.standard_operations import OFFER_LIMIT, PARTS_OFFER_HEAD, QuestPracticedOperations
                from hubofhubs.api import offer_note
                have = {str(op.get("name", "")) for op in QuestPracticedOperations(cfg.practiced_operations, self.tools.names()).operations()}
                # The candidates were found with no registry in hand: never offer an operation whose tool this surface does not have.
                nearest = [op for op in (getattr(rs, "practiced_candidates", None) or []) if str(op.get("name", "")) in have][:OFFER_LIMIT]
                practiced, practiced_tools = offer_note(nearest, call_label="Call"), []
                if practiced:
                    practiced = PARTS_OFFER_HEAD + "\n" + practiced.split("\n", 1)[1] if "\n" in practiced else practiced
            elif _direct_outcome is not None and _direct_candidate:
                from quest_ai_runner.body.muscle_memory.standard_operations import QuestPracticedOperations, OFFER_LIMIT
                from hubofhubs.api import offer_note
                declared = QuestPracticedOperations(cfg.practiced_operations, self.tools.names()).operations()
                fits = [op for op in declared if str(op.get("name", "")) == _direct_candidate][:OFFER_LIMIT]
                practiced, practiced_tools = offer_note(fits, call_label="Call"), tools_of_fits(fits, self.tools.names())
            else:
                confirm_ask = self.confirm_ask_for_muscle_memory() if cfg.practiced_operations_recall == RECALL_LABELED_EXAMPLES else None
                practiced, practiced_tools = practiced_operations_offer(cfg.practiced_operations, self.tools.names(), rs.user_message,
                                                                        cfg.practiced_operations_recall, confirm_ask)
            if practiced:
                gathered.append(planner_note_observation(practiced, "practiced_operations"))
            # The tools of the offered operations and of the candidates the direct path found (no model call) are shown to the planner: a request that names
            # several things reaches no confirmed operation, yet its parts are still near the operations that carry them out, and a tool offered only on request
            # (moving a goal) is in no planner list otherwise.
            # A confirmed operation is the whole of the request (the confirming call is asked exactly that), so its tools are the short list; the near candidates
            # add theirs only when none was confirmed.
            near = [] if _direct_candidate else [*(getattr(rs, "practiced_candidates", None) or ()), *candidates_of_parts(rs.user_message, cfg.practiced_operations)]
            rs.practiced_tools = list(dict.fromkeys([*practiced_tools, *tools_of_fits(near, self.tools.names())]))
        # NEURAL PATHWAYS: the reads similar earlier requests needed run before the first plan (a supporting step; a failure is skipped).
        turn_pathways.prefetch(self, rs, gathered, emit)
        rs.plan_loop_started = time.monotonic()
        for step in range(cfg.max_steps):
            # An information turn re-plans once (a turn that searched the web, twice and more: ``research_turn_steps``): then the wrap-up answers from what was read (the same exit
            # as a spent read budget). ``cheap_information_turns`` False is the other arm and keeps the full step budget.
            info_steps = max(2, min(cfg.research_turn_steps, cfg.max_steps)) if getattr(rs, "web_read_ran", False) else 2     # a turn that searched the web is research
            if (step >= info_steps and getattr(cfg, "cheap_information_turns", True) and rs.turn_user_intent == "ask"
                    and (answer_evidence(gathered) or step >= info_steps + 2) and not (exec_record is not None and exec_record.any_mutation_attempted)):
                break
            rs.steps = step + 1
            # Cooperative cancellation, checked before starting each new plan/gather/replan step.
            if cancel_check is not None and cancel_check():
                return finish(OrchestratorResult(kind="cancelled", rationale="cancelled mid-run",
                                                  exit_reason="cancelled"))

            # --- Mid-run user messages, OUTER planner-loop drain: fold in anything a human sent
            # while this loop's own gather/plan/re-plan steps were running. The deep retry loop
            # (:5403) and the answer-improve loop (:8531) already drain ``pending_inputs`` at their
            # own iteration boundaries, but THIS loop never did -- so a message arriving during
            # gather/plan iterations sat invisible until the run happened to reach one of those
            # inner loops, which can be many steps away, or never on a plain answer turn. Folded
            # into ``gathered`` as an observation the very next planner call reads, mirroring the
            # OVERSEER's "COURSE CORRECTION" injection immediately below (same gathered-observation
            # shape, same never-raise safety). Reuses ``_drain_pending`` as-is; does not touch it or
            # the :5403 / :8531 drain points.
            try:
                _pending_block = self._drain_pending(rs.pending_inputs)
                if _pending_block:
                    gathered.append({
                        "kind": "query", "locator": "user_message",
                        "text": _pending_block,
                    })
            except Exception:  # noqa: BLE001 -- draining must never break the loop
                pass

            emit.status("Planning…" if step == 0 else "Re-planning…")

            # --- OVERSEER poll (hook A, applied ONE STEP LATE): pick up a consult SUBMITTED on a
            # prior step whose background call has since resolved (Fix 1). This runs BEFORE this
            # step's planner so a redirect can steer the plan we are about to make. A resolved
            # redirect is injected as a COURSE CORRECTION observation (the planner re-reads it,
            # exactly as the old inline hook did); answer_now / escalate_deep / escalate_human end
            # the loop here. If the consult has NOT resolved yet, we simply proceed and re-check next
            # step (never block: ``overseer_poll_timeout_seconds`` is 0.0 in production). Wrapped so
            # it can NEVER break the loop. The one-step-late application is the intended cost of not
            # stalling the walk.
            if rs.pending_oversee is not None:
                try:
                    _psig = self._collect_oversee(
                        rs.pending_oversee, signals=overseer_signals, emit=emit,
                        timeout=cfg.overseer_poll_timeout_seconds)
                    if _psig is not None:
                        rs.pending_oversee = None  # resolved -> free the slot for a fresh consult
                        if _psig.signal == "redirect" and _psig.hint:
                            gathered.append({
                                "kind": "query", "locator": "overseer",
                                "text": f"COURSE CORRECTION: {_psig.hint}",
                            })
                        elif _psig.signal == "answer_now":
                            rs.plan = rs.plan or PlanDecision(action="answer")
                            rs.plan.action = "answer"
                            rs.overseer_decided = "overseer_answer_now"
                            break
                        elif _psig.signal in ("escalate_deep", "escalate_human") and rs.brainstorm_active:
                            # Brainstorm mode: escalations may not ADD actions; treat as proceed.
                            pass
                        elif _psig.signal == "escalate_deep" and (_route := tool_guards.escalation_route(
                                rs.plan, rs.turn_user_intent, self.tools, bool(getattr(rs, "deep_to_tool_runs", 0)),
                                tool_guards.mutating_tool_ran(gathered, self.tools))) != tool_guards.ROUTE_DEEP:
                            # The overseer's escalation is accepted only for files, code, long research or many steps. A tool-sized order goes
                            # back to the planner once; a reply-sized one is answered inline.
                            log.info("Overseer escalation to deep not accepted: routed %s.", _route)
                            if _route == tool_guards.ROUTE_TOOL and step + 1 < cfg.max_steps:
                                rs.deep_to_tool_runs = getattr(rs, "deep_to_tool_runs", 0) + 1
                                gathered.append(planner_note_observation(ACT_WITHOUT_TOOL_NOTE, "act_without_tool"))
                                emit.status("Planning this as a direct change…")
                                continue
                        elif _psig.signal == "escalate_deep":
                            rs.plan = rs.plan or PlanDecision(action="answer")
                            rs.plan.action = "deep"
                            rs.plan.goal = rs.plan.goal or f"Complete the request: {rs.user_message}"
                            rs.plan.deep_brief = rs.plan.deep_brief or rs.user_message
                            rs.overseer_decided = "overseer_escalated_deep"
                            break
                        elif _psig.signal == "escalate_human":
                            # Genuine human-only fork (Fix 2): route through the SAME confirm /
                            # decision-request mechanism a planner-originated confirm uses, rather
                            # than guessing or executing. Never auto-run deep work for this signal.
                            rs.plan = rs.plan or PlanDecision(action="answer")
                            rs.plan.action = "confirm"
                            rs.plan.confirm_question = (
                                _psig.reason
                                or f"This needs your input before I continue: {rs.user_message}")
                            rs.overseer_decided = "overseer_escalated_human"
                            break
                    # else: not resolved -> keep ``pending_oversee`` and re-check next step.
                except Exception:  # noqa: BLE001 — the overseer must never break the loop
                    pass

            # THE PERSON'S OWN UPDATES, first: when the reach judge's structured verdict says this request
            # asks what is new in their own work, the retrieval adapter's update read runs before any
            # planning, so the planner answers from it instead of recalling older chats or searching.
            if step == 0 and message_is_user_turn and rs._forced_plan is None:
                try:
                    # Read once, before understanding (``_run_own_updates_early``). An ``OwnUpdates`` already ended the
                    # turn there; only the plain Observation form is left, gathered for the planner.
                    updates = getattr(rs, "own_updates_read", None)
                    if updates is not None and not isinstance(updates, OwnUpdates):
                        gathered.extend(self.own_updates_observations(rs.user_message, updates))
                except Exception as e:  # noqa: BLE001
                    log.debug(f"Own-updates pre-read failed: {type(e).__name__}: {e}")

            # AUTO-INJECT FUNCTION DISCOVERY on step 0: pre-load all available operations
            # so the planner sees them from the start, ordered by relevance. This eliminates
            # the need for the planner to first ASK for operations; they're already in hand.
            if step == 0 and self.retrieval is not None and rs._forced_plan is None:
                if getattr(self.retrieval, "list_operations", None) is not None:
                    try:
                        ops_obs = self._exec_one_read({"list_operations": True})
                        if ops_obs is not None:
                            _ops = ops_obs.to_dict()
                            _ops["discovery"] = True  # a capability menu, not answer content
                            # The planner call for THIS step (step 0) is the one that reads it in
                            # full; every later re-plan step this turn sees only a reminder (see
                            # ``collapse_shown_discovery``).
                            _ops["discovery_step"] = step
                            gathered.append(_ops)
                    except Exception as e:  # noqa: BLE001
                        log.debug(f"Auto-injection of list_operations failed: {type(e).__name__}: {e}")

            # Fix 12: remember THIS step's plan (before the planner call below overwrites it) so the
            # hook-A gate can tell whether the NEXT plan repeats it (a cheap looping signal).
            rs._prev_plan_for_gate = rs.plan

            try:
                if rs._forced_plan is not None and step == 0:
                    rs.plan = rs._forced_plan         # deep recipe: no planner call for a known operation
                else:
                    rs.plan = self._plan(rs.user_message, transcript, rs.context_view, gathered, step=step,
                                      narrate=narrator.enabled, persona=rep_preamble or "",
                                      already_said=narrator._said if narrator.enabled else None,
                                      brainstorm=rs.brainstorm_active and not cfg.answer_only,
                                      user_vetoed_task=(hold_off_active
                                                        and cfg.execution_mode != "brainstorm"),
                                      card_thread_block=rs.card_thread_block,
                                      understood_request=rs.goal_condition if rs.goal_condition != rs.user_message else "",
                                      conversation_text=getattr(rs, "conversation_text", "") or "",
                                      tool_pins=(rs._ctx_meta or {}).get("tool_pins") or (),
                                      tool_also=getattr(rs, "practiced_tools", None) or (),
                                      turn_facts={"user_intent": rs.turn_user_intent,
                                                  "runs_in_flight": (rs._ctx_meta or {}).get("runs_in_flight")})
            except Exception as e:  # noqa: BLE001 — planner failure -> grounded fallback answer
                if stops_work(e):
                    raise       # an invalid login or a usage limit: the answer call would fail the same way, so the turn ends here, once, with the typed error
                log.exception(
                    f"Planner failed on step {rs.steps}: {e}. Falling back to grounded answer."
                )
                rs.plan = PlanDecision(action="answer", rationale="planner error → grounded answer")
            if getattr(rs.plan, "user_intent", None):
                rs.turn_user_intent = rs.plan.user_intent
            if rs.turn_user_intent == "ask" and getattr(rs, "saves_to_records", False) and message_is_user_turn:
                # The request analyser's own structured report says the message orders something saved in the person's records (look into X, then add a note): that is an order
                # whatever the planner called it, so the note is written, not left as an answer about the research.
                log.info("The analyser reports the message orders a save in the records; the planner's ask is read as an order.")
                rs.turn_user_intent = "act"
                rs.plan.user_intent = "act"
            if rs.plan and message_is_user_turn and must_hand_off(self.reach_verdict(rs.user_message)):
                # The reach check settled: an order, outside what is readable, covered by an attached environment. It is an order whatever the planner called it, and a plan that only
                # answers is sent back once to hand the work over.
                rs.turn_user_intent = "act"
                if (rs.plan.action == "answer" and not rs.plan.deferred_deep and not getattr(rs, "handoff_asked", False) and step + 1 < cfg.max_steps
                        and not tool_guards.mutating_tool_ran(gathered, self.tools) and not budget_exhausted()):
                    rs.handoff_asked = True
                    gathered.append(planner_note_observation(HANDOFF_NOTE, "handoff_required"))
                    emit.status("Planning the hand-off…")
                    continue
            # HAND-OFF STEPS: a plan that hands the work over is accepted only after the turn read the quest's records and made one owned next-step write (tool receipts, never words).
            # The planner is told what is missing; when the records are still unread on the second try, the code reads them (the planner's own tool step) and the planner plans again.
            if (rs.plan and message_is_user_turn and handoff_gate.hands_off(rs.plan) and must_hand_off(self.reach_verdict(rs.user_message))
                    and getattr(rs, "handoff_steps_asked", 0) < 2 and step + 1 < cfg.max_steps and not budget_exhausted()):
                missing = handoff_gate.steps_missing(gathered, self.tools)
                if missing:
                    rs.handoff_steps_asked = getattr(rs, "handoff_steps_asked", 0) + 1
                    target = str(rs.quest_id or next(iter(self._meta_quest_ids(_ctx_meta) or []), "") or "")
                    owed = handoff_gate.owed_read_calls(target, gathered) if "read" in missing and rs.handoff_steps_asked == 2 else []
                    if owed:
                        log.info("Hand-off steps: the records are still unread; the code reads them (%s).", ", ".join(c["name"] for c in owed))
                        rs.plan.action, rs.plan.tool_calls, rs.plan.deferred_deep, rs.plan.reads = "tool", owed, None, []
                        emit.status("Reading the quest's records before handing the work over…")
                    else:
                        gathered.append(planner_note_observation(handoff_gate.steps_note(missing), "handoff_steps_missing"))
                        emit.status("Completing the hand-off…")
                        continue
            if getattr(rs.plan, "deep_target", None) == "draft_in_chat" and not getattr(rs, "saves_to_records", False):      # a text that is also ordered saved is not the whole work
                rs.draft_in_chat = True
            if (getattr(rs, "writes_text", False) and not getattr(rs, "saves_to_records", False) and message_is_user_turn and rs.cue_resolved is None
                    and (rs.plan.action in ("deep", "confirm") or (rs.plan.action == "tool" and mutating_call_count(self, rs.plan.tool_calls or []) > 0))):
                # The analyser reported a request for a piece of text and nothing else: a write, task or deep run does not stand in for the text. Reads stay.
                log.info("Draft request: the planner chose %s for a request to write text; answering with the text", rs.plan.action)
                rs.plan.action, rs.plan.tool_calls, rs.plan.deferred_deep, rs.plan.deep_brief = "answer", [], None, ""
                rs.plan.deep_target = "draft_in_chat"
            elif getattr(rs, "writes_text", False) and not getattr(rs, "saves_to_records", False) and rs.plan.action == "answer" and rs.cue_resolved is None:
                rs.plan.deep_target = "draft_in_chat"      # the answer is the piece: the reply standard for a deliverable, not a two-sentence report
            if (getattr(rs, "draft_in_chat", False) and step >= 2 and rs.plan.action in ("read", "tool")
                    and not any(getattr(self.tools.get(str((c or {}).get("name") or "")), "mutates", False) for c in (rs.plan.tool_calls or []) if self.tools is not None)):
                # Copy for the person is written from what two rounds of reading found; a third round of searching is the waste, not the work.
                rs.plan.action, rs.plan.reads, rs.plan.tool_calls = "answer", [], []
            # The milestone flow owns the goal writes of a milestone cue: the planner's own goal writes (a second goal for a deliverable, an outreach message) are taken out of its plan; the
            # deliverable lives inside the one keyed next-step goal the code step records. A plan left with no call becomes the answer.
            if rs.cue_resolved is not None and getattr(rs.plan, "action", None) == "tool":
                owned = milestone_cue.OWNED_WRITES + ((milestone_cue.READ_TOOL,) if rs.cue_resolved.source and rs.turn_user_intent == milestone_cue.ACT else ())
                kept_calls = [c for c in (rs.plan.tool_calls or []) if str((c or {}).get("name") or "") not in owned]
                if len(kept_calls) != len(rs.plan.tool_calls or []):
                    log.info("milestone cue: the planner's goal write or source read was taken out of the plan; the code step owns it")
                    rs.plan.tool_calls = kept_calls
                    if not kept_calls:
                        rs.plan.action = "answer"
            # ESOI Application's flow step, in code and not a planner choice: once the milestone is resolved and the person asked for something to be done, the keyed next
            # step is written and its receipt returned, unless a higher rung of the increment order is taken (a deliverable written in the reply, a metric value
            # recorded). No deep run and no permission asking: the plan becomes the answer, which tells the person what was recorded.
            if (rs.cue_resolved is not None and not rs.cue_step_attempted and rs._forced_plan is None
                    and rs.cue_resolved.routes_to_code(rs.plan, rs.turn_user_intent, gathered, self.tools, researched=getattr(rs, "web_read_ran", False))):
                rs.cue_step_attempted = True
                # Order: the first message (where it stands, what happens now) is composed from the records, then the write, then the receipt; the plan is settled to agree
                # with it. No message is composed from a deep run's outcome.
                send_status_first(self, emit, rs, gathered, user_turn=message_is_user_turn, doing=rs.cue_resolved.doing(), forced=True)
                receipt = ""
                try:
                    # A progress turn makes one AI increment and measures it (milestone_progress): the deliverable, kept on the milestone's keyed goal, measured before and
                    # after by a check that is not the writer, and the milestone metric read again. Bookkeeping (an owner, a due date) is never the output.
                    from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_progress
                    tier = milestone_progress.writer_tier(self.cfg)

                    def research(query: str) -> str:
                        # The research piece of the deliverable: the product's own documents through the same card assembly the turn uses, and the web when it is
                        # wired, each passage under its source. What it returns becomes part of the turn's reads.
                        found = []
                        cards = self.read_cards_context(query, rs.card_context)
                        if str(getattr(cards, "text", "") or "").strip() and getattr(cards, "kind", "") != "error" and not str(cards.text).startswith("No topic/card context"):
                            found.append(f"Product documents and topic cards ({cards.locator}):\n{str(cards.text)[:6000]}")
                        if getattr(self, "web", None) is not None:
                            try:
                                web = self.web.search([query])
                            except Exception as error:      # noqa: BLE001  the web is one source among several
                                web = None
                                log.info("milestone progress: web research failed: %s", error)
                            if web is not None and str(getattr(web, "text", "") or "").strip() and getattr(web, "kind", "") != "error":
                                found.append("Web search results (each under its link):\n" + str(web.text)[:4000])
                        return "\n\n".join(found)
                    deep_work = None
                    queue_runner = (self.deep_runners or {}).get(DEFERRED_RUNNER_KEY) if cfg.deferred_deep_queued else None
                    if getattr(cfg, "milestone_work_on_deep_harness", True) and (queue_runner is not None or self._has_deep_execution_capability()):
                        def deep_work(goal: str, brief: str) -> Dict[str, Any]:
                            # The deliverable's work on the harness the ESOI cascade selected for work: the deferred queue in a queued deployment (a
                            # background task the turn acknowledges), else the deep runner the classifier picks, inline.
                            plan = PlanDecision(action="deep", goal=goal, deep_brief=brief, deep_target="other", deep_difficulty="complex",
                                                rationale="the milestone's deliverable, made from its own solution's records")
                            res = self._run_deep(plan, rs.user_message, self._deep_model(plan, hint=rs.model_hint), emit=emit,
                                                 exec_record=exec_record, gathered=gathered, ctx_meta=rs._ctx_meta, runner_override=queue_runner,
                                                 user_ordered=True, run_control=rs.run_control, card_context=rs.card_context)
                            first = next(iter(getattr(res, "deep_results", None) or []), None)
                            return {"output": str(getattr(first, "output", "") or getattr(res, "text", "") or ""),
                                    "deferred": bool(getattr(first, "deferred", False)), "error": str(getattr(first, "error", "") or "")}
                    made = milestone_progress.make_progress(rs.cue_resolved, self.tools, self.cheap_decision, grounding=turn_grounding(rs, gathered),
                                                            write=self.tier_writer(tier), research=research, tier=tier, deep=deep_work,
                                                            skill=milestone_progress.work_skill(cfg), specify=self.tier_writer(milestone_progress.SPEC_TIER))
                    if made.sources:
                        # What the writer was given beyond the tool reads is a read of this turn: the reply check, the figure pass and an evaluation see it as a source.
                        gathered.append({"kind": "query", "locator": "research:milestone deliverable", "text": made.sources, "tool_status": "applied", "by_code": True})
                        logging.getLogger("quest-ai-runner.grounding").debug("Turn read: research for the deliverable: %s", made.sources[:20000])
                    rs.cue_resolved.progress = made
                    if made.status not in ("measured", "handed_off"):
                        raise milestone_cue.LaneGap(f"no AI increment could be made for {rs.cue_resolved.name!r}: {made.why}")
                    receipt = made.reply_text()
                    try:
                        # The per-solution pass for the milestone's solution is this progress (milestone_progress.milestone_pass); its parent and dependent passes add
                        # lines when that module is installed. It never raises and is bounded by its own timeout; absent, nothing changes.
                        from quest_ai_runner.intelligence.critical_thinking.esoi_application import solution_consideration
                    except ImportError:
                        solution_consideration = None
                    if solution_consideration is not None and hasattr(solution_consideration, "after_milestone"):
                        extra = solution_consideration.after_milestone(made, rs.cue_resolved, rs.user_message, self.provider)
                        made.notes = str(extra or "").strip()
                        receipt = made.reply_text()
                    rs.cue_resolved.lead = receipt.split("\n\n", 1)[0]
                    if isinstance(rs._ctx_meta, dict):
                        rs._ctx_meta["milestone_step_recorded"] = True       # the person-only step is in the reply: no later ask turns the reply into a question to the chat user
                    receipt_entry = receipt_observation(milestone_progress.KEEP_TOOL, "RECEIPT written by code. " + receipt, "applied" if made.kept_state != "unchanged" else "noop")
                    gathered.append(receipt_entry)
                    if exec_record is not None:       # the turn's execution record holds the write, so no net re-runs it as a deep run
                        # The fact is a reader's account of the write (it can become the reply), so it is the code-composed whole sentence, never a text cut at a length.
                        exec_record.facts.append(ExecutionFact(goal=f"tool {milestone_progress.KEEP_TOOL}: {rs.cue_resolved.lead}", succeeded=True, phases=["tool_call", "done"]))
                except Exception as gap:      # noqa: BLE001  a lane gap, or a step that failed: said plainly in the turn's reads, never hidden and never a guess
                    log.warning("milestone progress: %s: %s", type(gap).__name__, gap, exc_info=not isinstance(gap, milestone_cue.LaneGap))
                    gathered.append(lane_gap_observation(str(gap) if isinstance(gap, milestone_cue.LaneGap) else f"the progress step failed ({type(gap).__name__}: {gap})"))
                    if exec_record is not None:
                        exec_record.facts.append(ExecutionFact(goal="tool keep_milestone_deliverable", failed=True, error=str(gap)[:280], phases=["tool_call", "failed"]))
                gathered.extend(rs.cue_resolved.read_entries())      # what the code step read is part of the turn's reads: the writer, the figure pass and the judge see it
                rs.cue_resolved.settle_plan(rs.plan, receipt)
            if getattr(rs.plan, "delivery", None):
                rs.turn_delivery = rs.plan.delivery      # how the reply is delivered (spoken or written): the latest report of any step
            if rs.trace is not None and getattr(rs.plan, "facts_read", None):
                rs.trace.facts_noted(rs.plan.facts_read)     # which selected records the plan took a fact from

            # --- PER-IDEA THREADING: resolve the turn's TOPIC ----------------------------------
            # The topic is a property of the MESSAGE, so the FIRST plan that actually EXPRESSES one
            # owns it, and no later step may re-litigate it (a mid-loop read must not be able to move
            # the turn to a different idea).
            #
            # "Expresses one" is doing real work here. The field is required, but a model can still
            # return nothing for it, and it does so exactly when the turn is busy: a real run had the
            # planner omit the topic on a "back to the launch plan" turn while it was planning reads,
            # which landed the fail-safe (continue) and filed that turn under the idea the user was
            # explicitly leaving. So a FELL-BACK decision is not treated as an answer: it is held as
            # the current best, and a later plan step in the SAME turn may still supply the real one.
            # If no step ever does, the fail-safe stands, which is the standing rule (any parse
            # failure or ambiguity continues the current card).
            #
            # A "new" decision leaves ``card_id`` None: the CONSUMER owns the card store, so it is the
            # one that creates (or dedupes onto) the card and stamps the turn.
            #
            # A TOPIC SWITCH IS NOT A MODE SIGNAL. This block sets no mode, touches no latch, and
            # runs regardless of ``brainstorm_active``: moving to another idea inside a held
            # conversation leaves it held, and coming back to an old idea does not release it.
            if card_thread_ctx is not None and (rs.card_thread_decision is None
                                                or rs.card_thread_decision.fell_back):
                try:
                    _decision = parse_card_thread(
                        rs.plan.card_thread if rs.plan else None,
                        active_card_id=card_thread_ctx.active_card_id,
                        known_ids=rs.card_thread_candidate_ids or None,
                    )
                    # Keep a real judgment over a fail-safe; keep the FIRST real judgment forever.
                    if rs.card_thread_decision is None or not _decision.fell_back:
                        _changed = (rs.card_thread_decision is None
                                    or _decision.as_dict() != rs.card_thread_decision.as_dict())
                        rs.card_thread_decision = _decision
                        if _changed:
                            emit.emit(ProgressEvent(
                                type=EVENT_CARD_THREAD, step=rs.steps,
                                data={**rs.card_thread_decision.as_dict(),
                                      "previous_card_id": card_thread_ctx.active_card_id,
                                      "internal": True}))
                except Exception:  # noqa: BLE001 -- reporting must never break the turn
                    log.debug("card thread resolution failed; continuing the current card",
                              exc_info=True)
                    if rs.card_thread_decision is None:
                        rs.card_thread_decision = CardThreadDecision(
                            action="continue", card_id=card_thread_ctx.active_card_id,
                            fell_back=True)

            # --- EXECUTION-MODE SIGNAL (opt-in via cfg.mode_signals_enabled): capture the first
            # explicit mode change the planner detected this turn (LLM judgment riding the
            # planning call that already ran; zero extra calls). Surfaced to the consumer as an
            # event here and on the result in finish(); the consumer owns persisting the latch.
            # An "enter_brainstorm" engages the gating for the rest of this same turn. Fail-safe by
            # construction: normalize_decision already reduced anything unrecognized -- and, with
            # the flag off, ANY value -- to None, and None changes nothing; the flag check here
            # is belt and braces so a disabled consumer can never see a latch flip or the event.
            #
            # EXIT WHILE LATCHED IS NOT THE PLANNER'S TO GIVE. The planner runs at the cheap
            # planner tier and judges any imperative -- including one purely about the subject
            # matter ("create a goal called X and add it to my plan") -- as the user asking to
            # proceed, which released the latch mid-turn and executed work in a conversation the
            # user had put on hold. The release was already decided ONCE, before the loop, by
            # judge_brainstorm_release (fail-safe HOLD). So while cfg.execution_mode is
            # "brainstorm", a planner exit_brainstorm is dropped here.
            if (cfg.mode_signals_enabled and not cfg.answer_only and rs.plan and rs.plan.mode_signal
                    and rs.mode_signal_detected is None):
                if (cfg.execution_mode == "brainstorm"
                        and rs.plan.mode_signal == "exit_brainstorm"):
                    log.info("Brainstorm mode: ignoring the planner's exit_brainstorm; the release "
                             "judge owns the exit while the latch is held.")
                else:
                    rs.mode_signal_detected = rs.plan.mode_signal
                    # A planner mode signal may ENGAGE the gate, never clear the user's own veto.
                    rs.brainstorm_active = (hold_off_active
                                         or rs.plan.mode_signal == "enter_brainstorm")
                    try:
                        emit.emit(ProgressEvent(type=EVENT_MODE_SIGNAL, step=rs.steps,
                                                data={"signal": rs.mode_signal_detected,
                                                      "execution_mode": cfg.execution_mode}))
                    except Exception:  # noqa: BLE001 — reporting must never break the turn
                        pass

            # BRAINSTORM GATE: acting AND escalating are both unavailable while the latch is held.
            # If the planner still chose "deep", "confirm" or "clarify" despite the prompt note,
            # degrade to "answer" with everything gathered so far (same fail-safe style as a planner
            # failure above): the turn keeps its full context and produces a grounded reply, it just
            # does not act. "clarify" is included because it surfaces its question through the
            # ESCALATION SINK (a real decision-request in a consumer), which would park a pending ask
            # on a conversation the user explicitly put on hold. Its question is not lost: it rides
            # into the reply text instead (see brainstorm_clarify_question below).
            if rs.plan and rs.brainstorm_active and rs.plan.action in ("deep", "confirm", "clarify"):
                log.info("Brainstorm mode: degrading planner action %r to 'answer'.", rs.plan.action)
                rs.brainstorm_suppressed_action = rs.plan.action
                if rs.plan.action == "clarify":
                    rs.brainstorm_clarify_question = (
                        _clarify_question_text(rs.plan) or rs.brainstorm_clarify_question)
                rs.plan.action = "answer"
            # A tool that ACTS is an action like any other: held while the latch is. A read-only
            # tool is just more gathered context and still runs.
            if (rs.plan and rs.brainstorm_active and rs.plan.action == "tool" and self.tools is not None
                    and any((self.tools.get(c["name"]) is None
                             or self.tools.get(c["name"]).mutates) for c in rs.plan.tool_calls)):
                log.info("Brainstorm mode: holding the planner's tool call(s) %s.",
                         [c["name"] for c in rs.plan.tool_calls])
                rs.brainstorm_suppressed_action = rs.brainstorm_suppressed_action or "tool"
                rs.plan.action = "answer"

            # --- DRAFT-IN-CHAT GATE: a deliverable that is text for the reply is never a deep run -------------------------------------
            # The planner's structured ``deep_target`` says the deliverable is text written in the reply (a caption, a post, an outline). A deep
            # run would try to write it somewhere and the person would be sent a status instead of the text; it is answered inline.
            if rs.plan and rs.plan.action == "deep" and rs.plan.deep_target == "draft_in_chat" and message_is_user_turn and not rs.plan.deep_subtasks:
                log.info("Draft-in-chat gate: the planner chose a deep run for text the reply carries; answering inline.")
                rs.plan.action = "answer"
                rs.plan.deferred_deep = None

            # --- INFORMATION GATE: a question is answered, never started as a background run ----------------------------------------
            # The planner's structured ``user_intent`` says the message only asks to be told something. A deep run for it is turned into
            # an answer from what the turn read (or from what it could not find, said plainly).
            if (rs.plan and rs.plan.action == "deep" and message_is_user_turn and rs.turn_user_intent == "ask" and getattr(cfg, "cheap_information_turns", True)
                    and not (exec_record is not None and exec_record.any_mutation_attempted)):
                log.info("Information gate: the planner chose a deep run for a question; answering from what the turn read.")
                rs.plan.action = "answer"
                rs.plan.deferred_deep = None
                rs.plan.deep_brief = ""

            # --- RESEARCH-TOOL GATE: research for a quest is the investigation tool's work, not a web read of the planner's own ---------
            # The planner's structured plan is an order (``user_intent`` act) about a quest whose first step is a web read, while a research tool is listed. The tool
            # searches, opens the pages and records the investigation on the quest; a snippet search folded into a note records nothing. Handed back ONCE.
            # A planner that still chooses its own web read after the hand-back has the call made for it, in code: the question is the turn's own resolved goal.
            if (rs.plan and message_is_user_turn and not getattr(rs, "research_tool_forced", False) and step + 1 < cfg.max_steps and not budget_exhausted()
                    and tool_guards.research_by_tool_owed(rs.plan, rs.turn_user_intent, self.tools, gathered, quest_id)):
                if not getattr(rs, "research_tool_handback", False):
                    rs.research_tool_handback = True
                    log.info("Research-tool gate: the planner chose a web read of its own for research on a quest; planning again with the investigation tool.")
                    gathered.append(planner_note_observation(RESEARCH_WITH_TOOL_NOTE, "research_with_tool"))
                    emit.status("Planning this as an investigation\u2026")
                    continue
                rs.research_tool_forced = True
                log.info("Research-tool gate: the planner chose a web read again; the investigation tool is called for it.")
                rs.plan.action, rs.plan.reads = "tool", []
                rs.plan.tool_calls = [{"name": tool_guards.RESEARCH_TOOLS[0], "args": {
                    "quest_id": quest_id, "question": str(getattr(rs, "goal_condition", "") or rs.user_message)[:400], "informs": "person_asked_for_research"}}]

            # --- TOOL-SIZED WORK GATE: a deep run is for files, code, long research or many steps ------------------------------------
            # A change to the person's own Quest records that a registered tool performs is a tool plan: read what exists, then the
            # keyed write. When the planner chose "deep" for such work (its own structured deep_target and the tool set say so,
            # see ``tool_guards.deep_is_tool_sized``), the code hands the decision back ONCE with the instruction to plan tool steps.
            # A planner that still chooses deep afterwards is not asked again: the second choice stands.
            if (rs.plan and rs.plan.action == "deep" and message_is_user_turn and not getattr(rs, "deep_to_tool_runs", 0)
                    and tool_guards.deep_is_tool_sized(rs.plan, self.tools)
                    and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.deep_to_tool_runs = 1
                log.info("Tool-sized work gate: the planner chose a deep run for Quest-record work a tool performs; planning again as tool steps.")
                gathered.append(planner_note_observation(
                    DEEP_FOR_CODE_CHECK_NOTE if rs.plan.deep_target == "code_or_files" else DEEP_FOR_TOOL_WORK_NOTE, "deep_for_tool_work"))
                emit.status("Planning this as a direct change…")
                continue

            # ENSURE FLOW STEP, in code: an order whose read already shows the thing is confirmed by the idempotent write tool, which reports "already there" with
            # structured data (``ensure_from_read``). A planner that saw the thing in the read and answered is not asked again; the call is built from the read's receipt.
            if (rs.plan and message_is_user_turn and rs.turn_user_intent == "act" and rs.plan.action == "answer" and not getattr(rs, "ensure_step_done", False)
                    and not tool_guards.mutating_tool_ran(gathered, self.tools)):
                ensure_call = ensure_from_read.call_from_reads(gathered, self.tools, quest_id)
                if ensure_call is not None:
                    rs.ensure_step_done = True
                    self.run_tool_calls([ensure_call], gathered=gathered, exec_record=exec_record, tool_ok_signatures=tool_ok_signatures, emit=emit, steps=rs.steps,
                                        ctx=ToolContext(quest_id=quest_id, user_id=_ctx_meta.get("user_id"), task_id=_ctx_meta.get("task_id"),
                                                        meta={**_ctx_meta, "turn_asks": rs.turn_asks}),
                                        evidence=lambda: self.turn_evidence(rs), order_gate=lambda: self.change_was_ordered(rs), trace=rs.trace)
                    rs.tool_calls_ran = True

            # A RESEARCH NOTE THE PLANNER DID NOT WRITE: the order (the analyser's structured ``saves_to_records``) is research and a record, the investigation ran and holds findings, no
            # change has been made, and the planner answers anyway. The note is composed from the record, so code saves it through the note tool; the receipt is what the reply says.
            if (rs.plan and message_is_user_turn and rs.plan.action == "answer" and rs.turn_user_intent == "act" and getattr(rs, "saves_to_records", False)
                    and not getattr(rs, "research_note_by_code", False) and self.tools is not None and self.tools.get("add_quest_note") is not None
                    and not any(str(g.get("locator")) == "tool:add_quest_note" for g in gathered) and not tool_guards.mutating_tool_ran(gathered, self.tools)
                    and tool_guards.research_note_text(gathered)):
                rs.research_note_by_code = True
                log.info("The investigation holds findings and the order saves them: the note is saved by code from the record.")
                emit.status("Saving the note\u2026")
                self.run_tool_calls([{"name": "add_quest_note", "args": {"quest_id": quest_id, "text": tool_guards.research_note_text(gathered)}}], gathered=gathered,
                                    exec_record=exec_record, tool_ok_signatures=tool_ok_signatures, emit=emit, steps=rs.steps,
                                    ctx=ToolContext(quest_id=quest_id, user_id=_ctx_meta.get("user_id"), task_id=_ctx_meta.get("task_id"), meta={**_ctx_meta, "turn_asks": rs.turn_asks}),
                                    evidence=lambda: self.turn_evidence(rs), order_gate=lambda: self.change_was_ordered(rs), trace=rs.trace)
                rs.tool_calls_ran = True

            # The same hand-back for an order answered with a description: the planner's own user_intent says "act", it chose "answer", nothing
            # was changed and a tool could change something (``tool_guards.act_answered_without_a_write``). At most twice, and only while no tool
            # that changes something has run (a read between the two is progress, not the work). Without it the answer's overseer escalated this to a deep run.
            if (rs.plan and message_is_user_turn and getattr(rs, "deep_to_tool_runs", 0) < 2 and not getattr(rs, "draft_in_chat", False)       # copy written for the person is the work, not a description of it
                    and not (getattr(rs, "open_offer", None) and (rs.plan.accepts_offer or rs.plan.declines_offer))      # an accepted or declined offer is carried out by code (handle_offer), not by a tool
                    and tool_guards.act_answered_without_a_write(rs.plan, rs.turn_user_intent, self.tools, tool_guards.mutating_tool_ran(gathered, self.tools))
                    and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.deep_to_tool_runs = getattr(rs, "deep_to_tool_runs", 0) + 1
                log.info("Tool-sized work gate: the planner answered an order with no change made and a tool could make it; planning again as tool steps.")
                gathered.append(planner_note_observation(ACT_WITHOUT_TOOL_NOTE, "act_without_tool"))
                emit.status("Planning this as a direct change…")
                continue

            # --- NO-ATTACHMENT GATE: the message refers to a file or photo that did not arrive ------------------------------
            # The planner reports in a structured field (``refers_to_attachment``) that the message speaks of a photo or file as sent
            # with it. When the turn holds no attachment object, nothing can be read from it and nothing may be done on its values:
            # whatever else the planner chose becomes an answer that says so and asks for the values (a structured fact, never the
            # wording of the planner's or the user's text).
            if (rs.plan and getattr(rs.plan, "refers_to_attachment", False) and not getattr(rs, "attachments", None) and message_is_user_turn):
                rs.no_attachment = True
                rs.plan.act_declined = True
                rs.plan.deferred_deep = None
                rs.plan.answer_contains_work_to_execute = False
                if rs.plan.action in ("deep", "confirm", "tool", "read", "clarify"):
                    log.info("No-attachment gate: the message refers to an attachment that did not arrive; planner action %r becomes an answer.", rs.plan.action)
                    rs.plan.action = "answer"
                    rs.plan.reads = []
                    rs.plan.tool_calls = []

            # --- RECORDS GATE: an answer the planner says rests on the person's records is not written before any record was read ------
            # ``needs_records`` (or the ``support`` reply shape, which is always about the person's own progress) is the planner's structured
            # self-report that the reply depends on what the person's notes, logs or collections hold beyond what CONTEXT shows. When it
            # answers anyway with nothing read this turn (no read, no tool result), the code hands it back once with a note. A planner that
            # answers a second time still having read nothing is not asked again: the code reads the entries of the collections the context
            # names (their ids come from the assembled context, not from any model text), up to the per-step read cap. Inside the step budget.
            if (rs.plan and rs.plan.action == "answer" and (getattr(rs.plan, "needs_records", False) or rs.plan.reply_shape == "support")
                    and getattr(rs, "records_gate_runs", 0) < 2
                    and message_is_user_turn and not getattr(rs, "no_attachment", False) and not executed_reads
                    and not tool_guards.tool_result_by_planner(gathered)      # a read the code made at intake is no record read by the planner
                    and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.records_gate_runs = getattr(rs, "records_gate_runs", 0) + 1
                if rs.records_gate_runs == 1:
                    log.info("Records gate: the planner says the reply rests on the person's records and none was read; planning again.")
                    gathered.append(planner_note_observation(RECORDS_NOT_READ_NOTE, "records_not_read"))
                    emit.status("Reading your records before answering…")
                    continue
                owed = list(cfg.owed_record_reads(rs.context_view or ""))[: cfg.max_reads_per_step] if cfg.owed_record_reads else []
                if owed:
                    log.info("Records gate: still nothing read; the code reads %d record source(s) the context names.", len(owed))
                    rs.plan.action = "read"
                    rs.plan.reads = owed
                    emit.status("Reading your records before answering…")

            # --- STRUCTURAL SUFFICIENCY GATE: never answer ABOUT a summary you never opened ------
            # The prose SUFFICIENCY gate in the planner prompt asks the model to check, before
            # answering, that it has READ (not merely located) what it is about to answer from.
            # Nothing enforced it, and a real turn answered from a card item holding a short
            # synthesized SUMMARY of a note, spending its reply saying it had "only the header" and
            # asking whether it should go and fetch the rest. This is that check, made structural:
            # the item itself declared (at capture time) that its stored text is abridged and named
            # the read spec that fetches the full source, so "was the full text actually pulled?" is
            # a fact about which read specs RAN this turn, not a reading of anything the model said
            # (hard rule #3). Fires at most ONCE per turn: it closes that hole, it does not give the
            # loop a new way to spin. Inert when no item declares a fetch spec.
            if rs.plan and rs.plan.action == "answer" and cfg.full_read_before_answer:
                try:
                    _to_fetch = rs.abridged_state.should_force_read()
                except Exception:  # noqa: BLE001 -- the gate must never break the loop
                    _to_fetch = []
                if _to_fetch:
                    rs.abridged_state.forced = True
                    _forced_reads = [dict(it.fetch) for it in _to_fetch[: cfg.max_reads_per_step]]
                    log.info(
                        "Sufficiency gate: the plan would answer from %d abridged context item(s) "
                        "whose full text was never fetched; forcing a read step first (%s).",
                        len(_forced_reads), ", ".join(it.label for it in _to_fetch)[:200])
                    rs.plan.action = "read"
                    rs.plan.reads = _forced_reads
                    emit.status("Pulling the full text before answering…")

            # --- PENDING-READ GATE: honor the planner's own "I still owe a read" ------------------
            # The planner declares, in a structured field on the call it already makes, which
            # reads its decision still depends on (``pending_read``: sources it located but did
            # not open). An ``answer`` that carries any is the planner contradicting itself, and
            # live it ended turns on "the README is the file to open, I will check it" with the
            # file never opened. This runs the declared reads instead of answering. It reads the
            # planner's STRUCTURED field, never its prose (hard rule #3), so there is no word list
            # to leak. Bounded: at most PENDING_READ_MAX_RUNS times a turn, never past the step or
            # gather budget, and a spec that already ran this turn is not run again, so a planner
            # that keeps declaring the same read gets its answer instead of a loop.
            if (rs.plan and rs.plan.action == "answer" and rs.plan.pending_read
                    and rs.pending_read_runs < PENDING_READ_MAX_RUNS
                    and step + 1 < cfg.max_steps and not budget_exhausted()):
                _owed, _already = split_repeated_reads(
                    rs.plan.pending_read, {k: ran[0] for k, ran in executed_reads.items()})
                # A spec that already failed was attempted, so it is not "owed" any more.
                _owed = [sp for sp in _owed if read_spec_key(sp) not in rs.failed_reads]
                _owed = _owed[: cfg.max_reads_per_step]
                if _owed:
                    rs.pending_read_runs += 1
                    log.info("Pending-read gate: the planner chose to answer while declaring %d "
                             "read(s) it still owes; running them first.", len(_owed))
                    rs.plan.action = "read"
                    rs.plan.reads = _owed
                    emit.status("Reading before answering…")

            # --- DETAIL-READ GATE: a quest the person NAMED is read in full before it is answered about ------
            # The context lists a quest as its outcome only; a figure, a budget or a constraint the person asks about lives in
            # its notes. A cheap planner often answers from the listing. When the answer or first read step is reached and the message names
            # a listed quest (shares content words with its listing) whose notes were not read this turn, the code reads them
            # (``core/tool_guards.py``): once a turn, at most three quests, the pinned quest excepted (its context carries them).
            if (rs.plan and rs.plan.action in ("answer", "read") and self.tools is not None and message_is_user_turn
                    and not getattr(rs, "detail_reads_done", False) and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.detail_reads_done = True
                _detail_tools = tool_guards.detail_reads(self.tools)
                _seen_text = self.turn_evidence(rs)
                # A listing line "name: description" is a quest only when no tool carries that name (the practiced operations are listed the same way):
                # measured 2026-12-15, a tool's name was read as a quest and its notes were read for it, two extra planner steps a turn.
                from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
                _operation_names = {str(o.get("name")) for o in standard_operations()}      # the practiced operations are listed in the context like quests too
                _named = [q for q in tool_guards.named_quests(rs.user_message, _seen_text) if q != quest_id and self.tools.get(q) is None and q not in _operation_names]
                _calls = [{"name": t, "args": {"quest_id": q}} for q in _named for t in _detail_tools
                          if not any(str(g.get("locator")) == f"tool:{t}" and f'"quest_id": "{q}"' in str(g.get("text"))[:400]
                                     for g in gathered)]
                if _calls:
                    log.info("Detail-read gate: the message names %s; reading their notes before answering.", _named)
                    rs.plan.action = "tool"
                    rs.plan.tool_calls = _calls
                    emit.status("Reading the quest before answering…")

            # --- DATED-FILE GATE: a time the person named is searched by file-name date before the answer or the question back ------
            # "the meeting transcript from yesterday": files named by date are found by the date in the name. The person's own words name
            # the time (hard rule #3 reads only the model's output), so the code runs one find per file source, once a turn, and the
            # planner then reads what it found instead of asking the person to paste it.
            if (rs.plan and rs.plan.action in ("answer", "clarify") and message_is_user_turn and self.retrieval is not None
                    and not getattr(rs, "dated_files_gate_done", False) and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.dated_files_gate_done = True
                dated_reads = tool_guards.dated_file_reads_owed(rs.user_message, self.retrieval)
                if dated_reads:
                    log.info("Dated-file gate: the message names a time; finding date-named files before answering.")
                    rs.plan.action = "read"
                    rs.plan.reads = dated_reads
                    emit.status("Looking for files from that day…")

            # --- PAST-ACTIVITY GATE: a message naming someone is searched for what they asked the AI before the question back ------
            # "Mary's chat went badly, what did she ask?": the planner would ask the person for a title or a date. The consumer's operation
            # finds the chats and AI tasks the asker may read by person and time, and says what it could not reach. The person's own words
            # name the person (hard rule #3 reads only the model's output); the code runs the read once a turn and the planner then answers
            # from it or says what was and was not searched.
            if (rs.plan and rs.plan.action in ("answer", "clarify") and message_is_user_turn and self.retrieval is not None
                    and cfg.past_activity_operation and not getattr(rs, "past_activity_gate_done", False)
                    and step + 1 < cfg.max_steps and not budget_exhausted()):
                rs.past_activity_gate_done = True
                past_reads = tool_guards.past_activity_reads_owed(rs.user_message, rs.plan.action, cfg.past_activity_operation)
                if past_reads:
                    log.info("Past-activity gate: the message names someone; searching what they asked the AI before replying.")
                    rs.plan.action = "read"
                    rs.plan.reads = past_reads
                    emit.status("Looking for that conversation…")

            # --- WEB-READ GATE: a question about the world right now is answered after a web read ------------------------
            # The reach judge (opt in) settles where what the person asks lives. When it says "the world right now", web research is
            # wired and the planner chose to answer without one web read, the code runs the read (``core/tool_guards.py``). Once a turn.
            if (rs.plan and rs.plan.action == "answer" and message_is_user_turn and self.web is not None
                    and not getattr(rs, "web_gate_done", False) and step + 1 < cfg.max_steps and not budget_exhausted()):
                _web_read = tool_guards.web_read_owed(self.reach_verdict(rs.user_message), True, gathered, rs.user_message)
                if _web_read:
                    rs.web_gate_done = True
                    log.info("Web-read gate: the reach judge says this lives in the world right now; searching before answering.")
                    rs.plan.action = "read"
                    rs.plan.reads = [_web_read]
                    emit.status("Searching the web…")

            # Safety gate: if planner chose "read" for many consecutive steps, force a terminal action
            if rs.plan and rs.plan.action == "read":
                rs.consecutive_reads += 1
                # Escalate to deep if: max_consecutive_reads+ consecutive reads
                if rs.consecutive_reads >= cfg.max_consecutive_reads:
                    log.warning(
                        f"Planner stuck in read loop after {rs.steps} steps / {rs.consecutive_reads} reads. "
                        f"Force-escalating to {'answer' if rs.brainstorm_active else 'deep'} with gathered context."
                    )
                    if rs.brainstorm_active or rs.turn_user_intent == "ask":
                        # Brainstorm may not act, and a question is never started as a background run: wrap up with a grounded answer instead.
                        rs.plan.action = "answer"
                    else:
                        rs.plan.action = "deep"
                        rs.plan.goal = rs.plan.goal or f"Complete the request: {rs.user_message}"
                        rs.plan.deep_brief = rs.plan.deep_brief or rs.user_message
            else:
                rs.consecutive_reads = 0  # Reset when planner chooses something else
            # When narrating, the planner's `rationale` is ALREADY the user-facing spoken beat for
            # this step (written conversationally, in the rep's voice). We relay it through the same
            # narration channel as the instant ack (a partial), so the plan/replan event itself
            # carries no duplicate text. When not narrating, the plan event keeps the terse rationale
            # as its expandable detail (legacy behavior).
            log.info("planner decision step %d: action=%s user_intent=%s deep_target=%s reply_shape=%s asks_first=%s tools=%s rationale=%r", step, rs.plan.action,
                     rs.plan.user_intent, getattr(rs.plan, "deep_target", None), getattr(rs.plan, "reply_shape", None), getattr(rs.plan, "asks_first", None),
                     [str((c or {}).get("name")) for c in (rs.plan.tool_calls or [])], str(rs.plan.rationale or "")[:200])
            # --- PINNED-QUEST GATE: a chat pinned to one quest never gets a which-quest question ------------------------------------------
            # The quest is already known, so a clarify (a question asked back, "which quest do you mean?") is wrong here. The clarify is rewritten
            # to an answer on that quest (``answer_pinned_quest``). Once per turn.
            if (rs.plan and message_is_user_turn and rs.quest_id and self.tools is not None and not getattr(rs, "pinned_quest_gate_done", False)
                    and ((rs.plan.action == "clarify" and self.clarify_asks_which_quest(rs))
                         or (rs.plan.action == "answer" and getattr(rs.plan, "reply_shape", None) == "clarify"))):
                rs.pinned_quest_gate_done = True
                self.answer_pinned_quest(rs, rs._ctx_meta, emit)
            emit.emit(ProgressEvent(type=(EVENT_PLAN if step == 0 else EVENT_REPLAN),
                                    action=rs.plan.action, step=rs.steps,
                                    text=(None if narrator.enabled else (rs.plan.rationale or None))))
            # Relay this planner decision as the next beat of the train of thought, but only for
            # actions that involve a real wait (gathering context, deep work) so quick answers add
            # no latency. Zero extra LLM call: the beat is the planner's own conversational rationale.
            if narrator.enabled and rs.plan.action in ("read", "deep"):
                narrator.relay(rs.plan.rationale)
            # Emit cumulative token counts so live consumers see usage grow in real time.
            rs._ti = getattr(self.provider, 'tokens_in', 0)
            rs._to = getattr(self.provider, 'tokens_out', 0)
            if rs._ti or rs._to:
                emit.emit(ProgressEvent(type=EVENT_TOKENS,
                                        data={"tokens_in": rs._ti, "tokens_out": rs._to,
                                              "total": rs._ti + rs._to}))

            # --- OVERSEER hook A submit (in-loop, NON-BLOCKING): fire a fresh minimal-intervention
            # consult for THIS plan into a background thread, then keep walking (Fix 1). Its result
            # is polled at the top of the NEXT step (above), one step late. We only submit when the
            # plan is a "read" (the loop will continue, so there IS a next step to apply a signal to)
            # and when no consult is already in flight (one at a time). Gated so it stays cheap:
            # cadence, min-step, a hard cap on total submissions shared with hook B, AND (Fix 12) a
            # free non-LLM pre-filter inside ``_submit_oversee`` (``gate=True``, the default) that
            # skips the consult entirely unless something actually looks worth a look. Wrapped so it
            # can NEVER break the loop. Off by default.
            # An information turn (the planner's ``ask`` intent, nothing changed so far) is read-only, so a long read loop cannot do harm
            # and its read budget bounds it: the in-loop consult is skipped, while the checkpoint on the draft answer below stays.
            read_only_information = bool(getattr(cfg, "cheap_information_turns", True) and rs.turn_user_intent == "ask"
                                         and not (exec_record is not None and exec_record.any_mutation_attempted))
            if (cfg.overseer and rs.plan.action == "read" and rs.pending_oversee is None and not read_only_information and rs.cue_resolved is None and not getattr(rs, "draft_in_chat", False)
                    and rs.steps >= cfg.overseer_min_step
                    and rs.steps % max(1, cfg.overseer_every_steps) == 0
                    and rs.overseer_submitted < cfg.overseer_max_signals):
                try:
                    if rs._oversee_executor is None:
                        rs._oversee_executor = ThreadPoolExecutor(max_workers=1)
                    # Fix 3/4: judge the run against the RAW request (user_message) AND the RESOLVED
                    # request (goal_condition, when it differs) plus the completion bar
                    # (quality_standards). Fix 5a/7: also carry this-conversation history.
                    _prev_sig = ((rs._prev_plan_for_gate.action, rs._prev_plan_for_gate.goal)
                                if rs._prev_plan_for_gate is not None else None)
                    rs.pending_oversee = self._submit_oversee(
                        rs._oversee_executor, user_message=rs.user_message, goal_condition=rs.goal_condition,
                        step=rs.steps, plan=rs.plan, gathered=gathered, started=started,
                        quality_standards=rs.quality_standards,
                        recent_conversation=_recent_conversation_digest_lines,
                        prior_escalations=_prior_escalation_digest_lines,
                        prev_plan_signature=_prev_sig)
                    if rs.pending_oversee is not None:
                        rs.overseer_submitted += 1
                except Exception:  # noqa: BLE001 — the overseer must never break the loop
                    pass

            # STATUS FIRST: an order that will take work beyond one reply says where things stand and what happens now before the work
            # runs (``act_status``; the decision is the planner's ``user_intent`` plus a plan that changes something).
            send_status_first(self, emit, rs, gathered, user_turn=message_is_user_turn)
            if rs.plan.action == "tool":
                self.run_tool_calls(rs.plan.tool_calls, gathered=gathered, exec_record=exec_record,
                                     tool_ok_signatures=tool_ok_signatures, emit=emit,
                                     steps=rs.steps, ctx=ToolContext(
                                         quest_id=quest_id,
                                         user_id=_ctx_meta.get("user_id"),
                                         task_id=_ctx_meta.get("task_id"),
                                         meta={**_ctx_meta, "turn_asks": rs.turn_asks}),
                                     on_success=self._recipe_learner(
                                         rs.user_message, _ctx_meta.get("scope_tags"),
                                         learnable=message_is_user_turn),
                                     evidence=lambda: self.turn_evidence(rs),
                                     order_gate=lambda: self.change_was_ordered(rs),
                                     trace=rs.trace)
                rs.tool_calls_ran = True
                executed_reads.clear()
                rs.repeat_only_steps = 0
                if budget_exhausted():
                    break
                continue
            if rs.plan.action == "read" and message_is_user_turn and self.web is not None and rs.plan.reads:
                # The reach judge settled that this lives in the person's own records: a web read for it is dropped, and the
                # planner is told why in what it gathered (``tool_guards.drop_web_reads_for_own_records``).
                _kept_reads, _dropped_web = tool_guards.drop_web_reads_for_own_records(self.reach_verdict(rs.user_message), rs.plan.reads)
                if _dropped_web:
                    log.info("Web-read veto: the reach judge says this lives in the person's own records; %d web read(s) dropped.", len(_dropped_web))
                    gathered.append(planner_note_observation(
                        "WEB SEARCH NOT RUN: this request was judged to live in the person's own records, which are already in "
                        "your context (outcomes, dates, notes, figures). Take dates and amounts from there and work them out "
                        "yourself; do not search the web for them. Read their records with a tool if something is missing, "
                        "otherwise answer.", "web_vetoed"))
                    rs.plan.reads = _kept_reads
            if rs.plan.action == "read":
                visible_from = planner_full_view_start(
                    len(gathered_content(gathered)), cfg.planner_recent_full,
                    cfg.planner_compress_over)
                fresh_reads, repeated_reads = split_repeated_reads(
                    split_mixed_reads(rs.plan.reads), {k: ran[0] for k, ran in executed_reads.items()
                                 if ran[1] >= visible_from})
                # The per-step cap _do_reads applies, applied here so a spec it would drop is
                # never recorded as having run.
                fresh_reads = fresh_reads[: cfg.max_reads_per_step]
                reassembly_reads: list = []
                if step >= 1 or rs.cue_resolved is not None:       # a re-plan never assembles the turn's context again, and a resolved milestone's records are the context
                    fresh_reads, reassembly_reads = split_context_reassembly(
                        fresh_reads, rs.cue_resolved is not None or (card_context is not None and card_context.has_completed_context()))
                    if reassembly_reads:
                        gathered.append(context_not_reassembled_observation())
                for spec, ran_at in repeated_reads:
                    gathered.append(repeated_read_observation(spec, ran_at))
                if (repeated_reads or reassembly_reads) and not fresh_reads:
                    rs.repeat_only_steps += 1
                elif fresh_reads:
                    rs.repeat_only_steps = 0
                if not rs.plan.reads:
                    rs.plan.action = "answer"
                elif not fresh_reads and rs.repeat_only_steps >= 2:
                    # Nothing new can arrive: end the loop exactly as a spent read budget does, so
                    # the wrap-up below still honors a prepared hand-off and answers best-effort.
                    break
                elif not fresh_reads:
                    if budget_exhausted():
                        break
                    continue
                else:
                    if any(r.get("list_sources") or r.get("describe_source")
                           or r.get("list_operations") or r.get("describe_operation")
                           or r.get("list_guidance") or r.get("read_guidance")
                           for r in rs.plan.reads):
                        emit.status("Exploring…")
                    elif any(r.get("web") is not None for r in rs.plan.reads):
                        emit.status("Searching the web…")
                    elif any(r.get("web_page") for r in rs.plan.reads):
                        emit.status("Reading a web page…")
                    else:
                        emit.status("Searching…" if any(r.get("grep") for r in rs.plan.reads) else "Reading…")
                    content_before = len(gathered_content(gathered))
                    if any(r.get("web") is not None or r.get("web_page") for r in fresh_reads):
                        rs.web_read_ran = True
                    new_obs = self._do_reads(fresh_reads, guidance_selected_ids, card_context)
                    turn_pathways.note_reads(rs, fresh_reads, new_obs)
                    for obs in new_obs:
                        if isinstance(obs, dict) and obs.get("discovery"):
                            # The NEXT planner call (the re-plan for this step's own gather) is the
                            # one that reads it in full; every later step sees only a reminder.
                            obs["discovery_step"] = step + 1
                    gathered.extend(new_obs)
                    for _spec, _obs in zip(fresh_reads, new_obs):
                        log.info("read step %s: spec=%s -> kind=%s locator=%s chars=%s head=%r",
                                  rs.steps, json.dumps(_spec, default=str)[:300],
                                  (_obs or {}).get("kind") if isinstance(_obs, dict) else type(_obs).__name__,
                                  str((_obs or {}).get("locator"))[:100] if isinstance(_obs, dict) else "",
                                  len(str((_obs or {}).get("text") or (_obs or {}).get("hits") or ""))
                                  if isinstance(_obs, dict) else 0,
                                  str((_obs or {}).get("text") or (_obs or {}).get("error") or "")[:160]
                                  if isinstance(_obs, dict) else "")
                    # Recorded only when each spec's own observation is known and is not an error:
                    # a failed or timed-out read stays retryable.
                    if len(new_obs) == len(fresh_reads):
                        for j, (spec, obs) in enumerate(zip(fresh_reads, new_obs)):
                            if isinstance(obs, dict) and obs.get("kind") != "error":
                                executed_reads[read_spec_key(spec)] = (rs.steps, content_before + j)
                            elif isinstance(obs, dict):
                                # One failure stays retryable (a timeout may be transient); the
                                # same spec failing AGAIN is an answer, not a flake, so it is
                                # recorded as run and a third try is shown the repeat note
                                # instead of burning another step (a live turn re-issued one
                                # missing path four times).
                                _fkey = read_spec_key(spec)
                                rs.failed_reads[_fkey] = rs.failed_reads.get(_fkey, 0) + 1
                                if rs.failed_reads[_fkey] >= 2:
                                    executed_reads[_fkey] = (rs.steps, content_before + j)
                    for obs in new_obs:
                        if isinstance(obs, dict) and obs.get("planner_note"):
                            gathered.append(planner_note_observation(
                                str(obs["planner_note"]), "not_answered_by"))
                    # Two read steps in a row that returned nothing: tell the planner no further read
                    # will bring anything, so it answers or acts instead of spending the turn's steps
                    # (a live "check the Run Log, then add a goal" turn issued fifteen empty reads,
                    # then was handed to a queued task).
                    found_nothing = all(
                        not (isinstance(o, dict) and o.get("kind") != "error" and (o.get("hits") or str(o.get("text") or "").strip()))
                        for o in new_obs)
                    rs.empty_read_steps = (getattr(rs, "empty_read_steps", 0) + 1) if found_nothing else 0
                    if rs.empty_read_steps >= EMPTY_READ_STEPS_BEFORE_NOTE:
                        gathered.append(planner_note_observation(
                            "Your last reads returned nothing and no further read will return anything "
                            "new. Answer now with what you have (say what you could not find), or take "
                            "the action the person asked for. Do not read again.", "no_new_data"))
                    # The turn's REAL record of what was fetched, for the sufficiency gate above:
                    # these specs actually executed, whoever chose them (the planner on its own, or
                    # the gate). Recorded here, at the one place reads run, so the gate can never be
                    # satisfied by a plan that merely mentioned a fetch.
                    rs.abridged_state.record_reads(fresh_reads)
                    rs._sources: List[str] = []
                    for _o in new_obs:
                        if not isinstance(_o, dict):
                            continue
                        _kind = _o.get("kind", "")
                        _o_hits = _o.get("hits") or []
                        if _kind == "grep":
                            # Show matched file paths; on empty show a "(no matches)" marker
                            _seen_rp: set = set()
                            for _h in _o_hits:
                                _rp = _h.get("rel_path")
                                if _rp and _rp not in _seen_rp:
                                    _seen_rp.add(_rp)
                                    rs._sources.append(_rp)
                            if not _o_hits:
                                _pat = _o.get("pattern") or ""
                                if _pat:
                                    rs._sources.append(f"(searched {_pat!r} — nothing found)")
                        elif _o_hits and any(isinstance(_h, dict) and _h.get("url") for _h in _o_hits):
                            # A web search observation: show the RESULT URLs, not the synthetic
                            # "web_search:<query>" rel_path the adapter stamps on it.
                            _seen_u: set = set()
                            for _h in _o_hits:
                                _u = _h.get("url") if isinstance(_h, dict) else None
                                if _u and _u not in _seen_u:
                                    _seen_u.add(_u)
                                    rs._sources.append(_u)
                        else:
                            # A web PAGE fetch has no hits and ``rel_path`` is the fetched URL
                            # itself, so it falls through here unchanged.
                            _rp = _o.get("rel_path") or _o.get("pattern")
                            if _rp:
                                rs._sources.append(_rp)
                    # What each read asked for (an operation call, a collection filter, a search), so an
                    # observer can verify WHICH helper answered without the read's payload.
                    locators = []
                    for _spec in fresh_reads:
                        _q = _spec.get("query") if isinstance(_spec.get("query"), dict) else {}
                        _op = _spec.get("operation") or _q.get("operation")
                        if _op:
                            locators.append(f"operation({_op})")
                    emit.emit(ProgressEvent(type=EVENT_READ, step=rs.steps,
                                            data={"reads": len(fresh_reads),
                                                  "sources": rs._sources[:8],
                                                  "locators": locators[:12]}))
                    if budget_exhausted():
                        break
                    continue
            if rs.plan.action in ("answer", "deep", "confirm", "clarify"):
                break
        else:
            rs.plan = rs.plan or PlanDecision(action="answer")

        rs.final = (rs.plan or PlanDecision(action="answer")).action

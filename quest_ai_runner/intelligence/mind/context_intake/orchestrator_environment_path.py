"""The turn whose work lives on a computer or environment the chat cannot reach (path ``external_environment``), answered without the planner.

A mixin of ``Orchestrator``, taken where the short turns are. Both facts are already judged by then: the path, and the reach verdict (where it lives, which connected
environment covers it, whether it asks for something to be done). Covered and an order: the work is handed over by the deferred route a plan with ``deferred_deep``
takes, and the reply is written after the queue confirmed. Not covered: one writing call (the hub's ``say_out_of_reach``). Structured verdicts only, never words.
Anything this cannot serve returns None and the full flow runs.
"""
from __future__ import annotations

import time
from types import SimpleNamespace
from typing import Any, Optional

from hubofhubs.api import EVENT_INTENT, ExecutionRecord, ProgressEvent, say_out_of_reach
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue
from quest_ai_runner.intelligence.mind.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.orchestrator_types import OrchestratorResult
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import _truncate_goal, take_status_flags
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import TurnCardCache

ENVIRONMENT_PATH = "external_environment"
#: Characters of the conversation that go with handed-over work.
WORK_CONVERSATION_CHARS = 1500
#: Why it is out of reach and what works now, for work nothing connected covers.
OUT_OF_REACH_FACTS = """WHY IT IS OUT OF REACH: this chat cannot open or change anything on a computer or service that is not connected to their account, and no connected computer covers this.
WHAT THEY CAN DO NOW: attach the file to a message in this chat, or paste its text or numbers here. To have such work done on the computer itself, that computer has to be connected (by running Quest AI Runner on it)."""


class EnvironmentPathMixin:
    """Listed before ``ShortPathsMixin``: this turn is tried first, then the short ones."""

    def _run_short_path(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        return self._run_environment_path(rs) or super()._run_short_path(rs)

    def environment_verdict(self, rs: SimpleNamespace) -> Optional[dict]:
        """The reach verdict when this turn may be answered here: the path says another environment, the judge says outside and resting on no stored record, and
        nothing waits on the message. None otherwise."""
        if getattr(rs, "chosen_path", "") != ENVIRONMENT_PATH or not self.cfg.short_reply_paths or rs.brainstorm_active:
            return None
        if self.reading_serves(rs):      # a pasted link is opened, or shown not to open, before anything is called out of reach
            return None
        verdict = self.reach_verdict(rs.user_message)
        if not verdict or verdict.get("reach") != "outside" or verdict.get("needs_records") is True or verdict.get("asks_own_updates") is True:
            return None
        meta = {key: value for key, value in (rs._ctx_meta or {}).items() if key != "pre_reads"}      # guide sections the caller read neither open a computer nor do its work
        blocked = self.short_path_blocked(SimpleNamespace(**{**vars(rs), "_ctx_meta": meta}), ENVIRONMENT_PATH)
        if blocked:
            log.info("environment path not taken: %s", blocked)
            return None
        return verdict

    def reading_serves(self, rs: SimpleNamespace) -> bool:
        """Whether the read choice found that reads this chat can make answer the message (it named them); False when no choice was made."""
        ahead = getattr(rs, "reads_ahead", None)
        if ahead is None:
            return False
        try:
            chosen = self.collect_started(ahead)
        except Exception:  # noqa: BLE001 -- no choice of reads: the reach verdict decides
            log.debug("reads not chosen", exc_info=True)
            return False
        return bool(chosen is not None and chosen.only_reads and chosen.reads)

    def _run_environment_path(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        verdict = self.environment_verdict(rs)
        if verdict is None:
            return None
        if not verdict.get("covered_by"):
            return self.answer_out_of_reach(rs)
        return self.hand_over(rs) if verdict.get("asks_change") is True else None

    def answer_out_of_reach(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        message, before = self.own_words(rs)
        try:
            model = self._answer_model(None, hint=rs.model_hint)
            rs.emit.status("Answering")
            text = say_out_of_reach(self.get_provider_for_model(model), message=message, facts=OUT_OF_REACH_FACTS, rules=self.short_path_voice(rs), model=model,
                                    conversation=before)
        except Exception:  # noqa: BLE001 -- the full flow answers when this cannot
            log.warning("out-of-reach reply failed, planning normally", exc_info=True)
            return None
        if not text:
            return None
        rs.model = model
        return self.end_environment_turn(rs, text, "out_of_reach", "Nothing connected can reach it.", "ask")

    def work_to_hand_over(self, rs: SimpleNamespace) -> Optional[dict]:
        """``{"goal", "brief"}`` for the hand-over, or None when the request needs the full flow: it leans on the conversation to be understood, it orders something saved
        in the person's records, or it moves a milestone of the open quest (which keeps its record-keeping steps)."""
        message, before = self.own_words(rs)
        if before and self._needs_context_to_understand(message):
            return None
        started = (getattr(rs, "ahead_calls", None) or {}).get("goal")
        try:
            goal, constraints = started.result() if started is not None else self._derive_goal_condition(message, now=rs.now)
        except Exception:  # noqa: BLE001 -- no understanding, no hand-over from here
            log.warning("environment path: the goal was not understood", exc_info=True)
            return None
        if take_status_flags(constraints)[0].get("saves_to_records"):
            return None
        if rs.quest_id and self.tools is not None:
            try:
                if milestone_cue.resolve(self.tools, rs.quest_id, message, decide=self.cheap_decision) is not None:
                    return None
            except milestone_cue.LaneGap as gap:
                log.warning("environment path: milestone not resolved: %s", gap)
                return None
        if started is not None:
            self.bill_ahead(started)
        goal = _truncate_goal(goal or message)
        # The brief is what the queued task reads as, and the person's own words are put under it by the queue: a brief that only repeated them would be replaced by a pointer to them.
        brief = goal + (f"\n\nThe conversation before this:\n{before[-WORK_CONVERSATION_CHARS:]}" if before else "")
        return {"goal": goal, "brief": brief}

    def hand_over(self, rs: SimpleNamespace) -> Optional[OrchestratorResult]:
        """Queue the work on the deferred route and say so, once the queue confirmed. A refusal returns None; an approval card the queue parked is the reply."""
        runner = (self.deep_runners or {}).get(DEFERRED_RUNNER_KEY) if self.cfg.deferred_deep_queued else None
        work = self.work_to_hand_over(rs) if runner is not None else None
        if work is None:
            return None
        started = time.monotonic()
        plan = PlanDecision(action="deep", goal=work["goal"], deep_brief=work["brief"], rationale="work for a connected environment")
        record = ExecutionRecord()       # kept apart: a refused hand-over leaves no trace on the turn the full flow takes
        try:
            rs.emit.status("Handing this work to the background queue…")
            rs.emit.emit(ProgressEvent(type=EVENT_INTENT, text=f"Queueing: {plan.goal}"))
            res = self._run_deep(plan, rs.user_message, self._deep_model(plan, hint=rs.model_hint), emit=rs.emit, rep_preamble=rs.rep_preamble, exec_record=record,
                                 gathered=list(rs.gathered), pending_inputs=rs.pending_inputs, model_hint=rs.model_hint, ctx_meta=rs._ctx_meta, cancel_check=rs.cancel_check,
                                 runner_override=runner, working_dir_override=rs.working_dir_override, user_ordered=True, run_control=rs.run_control,
                                 card_context=TurnCardCache(self.context_assembler, rs._ctx_meta))
        except Exception:  # noqa: BLE001 -- a hand-over that broke is left to the full flow
            log.warning("environment path: hand-over failed, planning normally", exc_info=True)
            return None
        results = res.deep_results or []
        parked = next((d for d in results if getattr(d, "decision_id", None)), None)
        if parked is not None and (parked.output or "").strip():
            rs.model = None
            return self.end_environment_turn(rs, parked.output.strip(), "handed_over", "The queue asked for approval.", "act", decision_id=parked.decision_id)
        receipt = "\n\n".join(d.output.strip() for d in results if getattr(d, "deferred", False) and d.met and not (d.error or "").strip() and (d.output or "").strip())
        if not receipt:
            log.info("environment path: the queue did not confirm; the full flow takes the turn")
            return None
        log.info("environment path: queued in %.1fs", time.monotonic() - started)
        rs.emit.status("Queued. It will report back here when it finishes.")
        rs.exec_record.facts.extend(record.facts)
        rs.model = self._answer_model(None, hint=rs.model_hint)
        text = self._synthesize_after_queued(rs.user_message, prior_answer="", handoff_output=receipt, transcript=self.own_words(rs)[1], model=rs.model,
                                             rep_preamble=rs.rep_preamble)
        return self.end_environment_turn(rs, text, "handed_over", "Queued for a connected environment.", "act")

    def end_environment_turn(self, rs: SimpleNamespace, text: str, exit_reason: str, rationale: str, intent: str,
                             decision_id: Optional[str] = None) -> OrchestratorResult:
        log.info("environment path: %s reply written", exit_reason)
        rs.text = text
        rs.card_context = TurnCardCache(self.context_assembler, rs._ctx_meta)
        rs.retrieval_constraints = None
        self._run_define_finish(rs)
        rs.plan = PlanDecision(action="answer", user_intent=intent, needs_records=False, rationale=rationale)
        rs.final = "answer"
        if rs.trace is not None:
            rs.trace.answered()
        return rs.finish(OrchestratorResult(kind="answer", text=text, rationale=rationale, model=rs.model, exit_reason=exit_reason, decision_id=decision_id))

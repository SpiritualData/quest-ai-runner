"""Quest's hand-over operation for work that lives on a computer or environment the chat cannot reach.

A mixin of ``Orchestrator``. When such a turn is handed over, and every other step of it, is the hub's (``ShortTurn``): this file only says whether the request can be
carried by a queued task, queues it on the deferred route a plan with ``deferred_deep`` takes, and writes the reply after the queue confirmed.
"""
from __future__ import annotations

import time
from types import SimpleNamespace
from typing import Any, Optional, Tuple

from hubofhubs.api import EVENT_INTENT, ExecutionRecord, HandOver, ProgressEvent
from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue
from quest_ai_runner.body.configuration.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import _truncate_goal, take_status_flags
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import TurnCardCache


class EnvironmentPathMixin:
    """The deferred route as the hand-over of the hub's short turns."""

    def deferred_runner(self) -> Any:
        return (self.deep_runners or {}).get(DEFERRED_RUNNER_KEY) if self.cfg.deferred_deep_queued else None

    def goal_to_hand_over(self, rs: SimpleNamespace) -> Optional[str]:
        """The goal of the work to queue, or None when the request needs the full flow: it leans on the conversation to be understood, it orders something saved in the
        person's records, or it moves a milestone of the open quest (which keeps its record-keeping steps)."""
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
        return _truncate_goal(goal or message)

    def hand_over(self, rs: SimpleNamespace, goal: str, brief: str) -> Optional[HandOver]:
        """Queue the work on the deferred route. None when that broke; an empty ``HandOver`` when the queue did not confirm."""
        plan = PlanDecision(action="deep", goal=goal, deep_brief=brief, rationale="work for a connected environment")
        record = ExecutionRecord()       # kept apart: a refused hand-over leaves no trace on the turn the full flow takes
        started = time.monotonic()
        try:
            rs.emit.status("Handing this work to the background queue…")
            rs.emit.emit(ProgressEvent(type=EVENT_INTENT, text=f"Queueing: {plan.goal}"))
            res = self._run_deep(plan, rs.user_message, self._deep_model(plan, hint=rs.model_hint), emit=rs.emit, rep_preamble=rs.rep_preamble, exec_record=record,
                                 gathered=list(rs.gathered), pending_inputs=rs.pending_inputs, model_hint=rs.model_hint, ctx_meta=rs._ctx_meta, cancel_check=rs.cancel_check,
                                 runner_override=self.deferred_runner(), working_dir_override=rs.working_dir_override, user_ordered=True, run_control=rs.run_control,
                                 card_context=TurnCardCache(self.context_assembler, rs._ctx_meta))
        except Exception:  # noqa: BLE001 -- a hand-over that broke is left to the full flow
            log.warning("environment path: hand-over failed, planning normally", exc_info=True)
            return None
        results = res.deep_results or []
        parked = next((d for d in results if getattr(d, "decision_id", None)), None)
        if parked is not None and (parked.output or "").strip():
            return HandOver(parked=parked.output.strip(), decision_id=parked.decision_id)
        receipt = "\n\n".join(d.output.strip() for d in results if getattr(d, "deferred", False) and d.met and not (d.error or "").strip() and (d.output or "").strip())
        if receipt:
            log.info("environment path: queued in %.1fs", time.monotonic() - started)
            rs.exec_record.facts.extend(record.facts)
        return HandOver(receipt=receipt)

    def say_queued(self, rs: SimpleNamespace, receipt: str) -> Tuple[str, Optional[str]]:
        rs.emit.status("Queued. It will report back here when it finishes.")
        rs.model = self._answer_model(None, hint=rs.model_hint)
        text = self._synthesize_after_queued(rs.user_message, prior_answer="", handoff_output=receipt, transcript=self.own_words(rs)[1], model=rs.model,
                                             rep_preamble=rs.rep_preamble)
        return text, rs.model

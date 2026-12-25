"""Assembling and shaping the context a deep run is handed, and what execution the orchestrator has to hand it to.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from typing import Any, List

from hubofhubs.api import runner_uses_deep_model

from quest_ai_runner.intelligence.critical_thinking.goal_completion.attempt_briefs import augment_brief, continuation_brief, drained_block
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DEFERRED_RUNNER_KEY
from quest_ai_runner.intelligence.subconscious.context_retriever.goal_context import GoalContext


class DeepContextMixin(GoalContext):
    """The goal context of the request loop, and what it can execute."""

    _drain_pending = staticmethod(drained_block)
    _augment_brief = staticmethod(augment_brief)
    _continuation_brief = staticmethod(continuation_brief)

    # --- deep fan-out --------------------------------------------------------

    def _has_deep_execution_capability(self) -> bool:
        """Whether ANY execution path is wired: a single default ``deep_runner``, OR the named
        registry (``deep_runners`` + a ``deep_runner_classifier`` to pick among them).

        Several call sites used to test ``self.deep_runner is not None`` as "can we actually
        execute deep work". That was correct back when a single runner was the only wiring style,
        but it went STALE once the named-runner registry was added: a consumer that wires
        ``deep_runner=None`` plus ``deep_runners``/``deep_runner_classifier`` (the multi-runner
        dispatch style, e.g. one runner for in-app data ops, one for open-ended tasks) has real
        execution capability, but every ``self.deep_runner is not None`` gate treated it as "no
        runner configured" and silently skipped execution/remediation. This is the one place that
        answers "can we run deep work at all", used by every such gate.
        """
        return self.deep_runner is not None or bool(self.deep_runner_ladder) or bool(
            self.deep_runners and self.deep_runner_classifier is not None)

    def _has_deferred_queue_capability(self) -> bool:
        """Whether DEFERRED work can be handed off, even with no inline execution capability.

        A queued deployment (``deferred_deep_queued``) that registered its queue runner under
        ``deep_runners[DEFERRED_RUNNER_KEY]`` can hand deferred work off with nothing else wired:
        the hand-off PINS that runner via ``_run_deep(runner_override=...)``, so it needs neither a
        default ``deep_runner`` nor a ``deep_runner_classifier``. Without this, such a consumer hit
        the ``_has_deep_execution_capability`` gate on the deferred nets and the queue was simply
        unreachable. Deliberately NOT merged into ``_has_deep_execution_capability``: the other
        gates it guards (planner "deep", overseer escalate_deep, claim remediation) run work INLINE
        through the normal wiring, which a queue-only consumer genuinely does not have.
        """
        return bool(self.cfg.deferred_deep_queued and self.deep_runners
                    and self.deep_runners.get(DEFERRED_RUNNER_KEY) is not None)

    def model_tier_doctrine_applies(self) -> bool:
        """Whether ``MODEL_TIER_GATE`` is worth a planner call's tokens THIS deployment.

        The gate is about picking a model tier for a DEEP run. When every deep runner this
        orchestrator could hand work to declares ``uses_deep_model = False`` (Quest's in-process
        chat runners: they execute on Quest's own tiers, never on ``QAR_MODEL_*``), the whole block
        is dead weight on every single planner call -- there is no ladder for the planner's choice
        to affect. Checks the single default ``deep_runner``, the escalation ``deep_runner_ladder``,
        and every named runner in the ``deep_runners`` registry (whichever one a later classifier
        picks, the doctrine must already be right or already be absent).

        Fails OPEN (returns True, keeps the doctrine) when NO runner is known at all -- a bare
        orchestrator with nothing wired yet, or a consumer this check has not been taught about --
        rather than silently dropping guidance for an unfamiliar wiring. Only turns it off when we
        positively know every wired runner ignores the ladder.
        """
        runners: List[Any] = []
        if self.deep_runner is not None:
            runners.append(self.deep_runner)
        runners.extend(r for r in (self.deep_runner_ladder or []) if r is not None)
        runners.extend(r for r in (self.deep_runners or {}).values() if r is not None)
        if not runners:
            return True
        return any(runner_uses_deep_model(r) for r in runners)

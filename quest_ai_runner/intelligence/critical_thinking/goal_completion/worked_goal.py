"""A goal is worked until a verifier says it is met, or until a stated rule says stop.

Role: it runs a deep worker, reads what came back as facts on the result, and picks one of two things: stop, or try again with a brief that says what is
missing. The worker, the verifier and the asks are handed in. It reads no text a model wrote to decide anything: every rule is on a field of the result or of
the verdict. A verifier that cannot run leaves the goal not done."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import (
    DeepResult, STUCK_OUTPUT_ALIKE, STUCK_REASON_ALIKE, alike, coverage_gap, login_failure, run_goal_accepts, runner_uses_deep_model)

from quest_ai_runner.intelligence.critical_thinking.goal_completion.attempt_briefs import (
    DEEP_ATTEMPT_BACKSTOP, augment_brief, continuation_brief, drained_block)
from quest_ai_runner.intelligence.critical_thinking.goal_completion.coverage_rule import partly_covered
from quest_ai_runner.intelligence.critical_thinking.goal_completion.port_defaults import (
    never, no_form_fix, no_limit, no_other_model, no_widening, nothing_added, plain_raise, quiet)
from quest_ai_runner.world.tools.worker_result import mark_ceiling_stop, normalize_future_context

log = logging.getLogger("quest_ai_runner.goal_completion")
STOP, AGAIN = "stop", "again"
CONTINUATION_TURN_CAP = 4


@dataclass(frozen=True)
class WorkRules:
    """How far one goal may be worked."""
    models: Tuple[str, ...]                  # the tier ladder, the start first
    max_turns: int = 40
    max_iterations: int = 8                  # the limit where spend is not measured
    token_budget: int = 300_000
    tool_failure_attempts: int = 2


class Asks:
    """The questions a run puts to a person. This one files nothing."""

    def mark(self) -> None:
        """Note where an attempt starts, so an ask it files can be told apart."""

    def filed(self, result: DeepResult) -> str:
        """The ask the attempt itself raised, empty when none exists."""
        return str(result.decision_id or "")

    def needed(self, output: str, brief: str) -> str:
        """The question a finished piece of work needs a person for, empty when it needs none."""
        return ""

    def file(self, question: str, result: DeepResult, blocker: str) -> str:
        """File one question and give its id, empty when it could not be filed."""
        return ""


class Measure:
    """The metric record of a goal. This one keeps none."""

    def begin(self) -> str:
        return ""

    def after(self, result: DeepResult) -> DeepResult:
        return result

    def nudge(self, result: DeepResult, attempt: int, most: int, resumable: bool) -> str:
        return ""

    def finish(self, result: DeepResult) -> None:
        """Close the record onto the result."""


@dataclass(frozen=True)
class WorkPorts:
    """Everything the work of one goal reaches outside itself."""
    runners: Sequence[Any]                                                  # cheapest first; the last one repeats
    verify: Callable[[str, str, DeepResult], Optional[Mapping[str, Any]]]     # goal, brief, result -> verdict
    say: Callable[[str], None] = quiet
    asks: Asks = field(default_factory=Asks)
    measure: Measure = field(default_factory=Measure)
    options: Mapping[str, Any] = field(default_factory=dict)                # passed to a runner that names them
    cancelled: Callable[[], bool] = never
    added: Callable[[], Sequence[str]] = nothing_added
    limited: Callable[[str], bool] = no_limit
    fallback: Callable[[Sequence[str]], Sequence[str]] = no_other_model
    widen: Callable[[str, int], str] = no_widening
    fix_form: Callable[[str, str, str], str] = no_form_fix
    raise_tier: Callable[[str, str], Optional[Mapping[str, Any]]] = plain_raise   # model, finding -> the record, or None to keep the model


def one_outcome(result: DeepResult) -> DeepResult:
    """A result verified as met carries no failure, or it is read as not done and the same work is handed out again. What the worker's own run said is
    kept in the report."""
    if result.met and result.error:
        result.output = f"{(result.output or '').rstrip()}\n\nThe worker's own check also said: {result.error}".strip()
        result.error = None
    return result


class GoalRun:
    """The attempts at one goal. It is a class because the next attempt is made of what the ones before it left."""

    def __init__(self, goal: str, brief: str, ports: WorkPorts, rules: WorkRules, session: str = ""):
        self.goal, self.ports, self.rules = goal, ports, rules
        head = ports.measure.begin()
        self.base = f"{brief}\n\n{head}" if head else brief
        self.brief, self.resume, self.turns, self.continued = self.base, session, rules.max_turns, 0
        self.models, self.tier, self.tokens, self.tool_failures = tuple(rules.models), 0, 0, 0
        self.extra: list = []
        self.unseen: list = []      # added words a worker took and never read: the next attempt is given them
        self.raised: list = []      # why the model tier was raised, each time
        self.prior_gap: Optional[Tuple[str, str]] = None
        self.prior_coverage: Optional[Mapping[str, Any]] = None
        self.runner: Any = None
        self.more_runners = False
        self.most = max(rules.max_iterations, DEEP_ATTEMPT_BACKSTOP) if rules.token_budget else rules.max_iterations

    def run(self) -> DeepResult:
        result = DeepResult(met=False, error="Nothing was attempted.")
        for attempt in range(1, self.most + 1):
            if self.ports.cancelled():
                result.cancelled, result.met = True, False
                break
            if attempt > self.rules.max_iterations and self.tokens <= 0:
                break      # nothing measures this run's spend, so the configured attempt count is its budget
            result = self.attempt(attempt)
            if self.decide(result, attempt) == STOP:
                break
        self.ports.measure.finish(result)
        result.unseen_inputs = list(dict.fromkeys([*self.unseen, *(result.unseen_inputs or [])]))
        result.tier_raises = self.raised
        return one_outcome(result)

    # -- one attempt ----------------------------------------------------------

    def model(self) -> str:
        model = self.models[min(self.tier, len(self.models) - 1)] if self.models else ""
        if model and self.ports.limited(model):
            others = tuple(self.ports.fallback(self.models))
            if others:
                self.ports.say(f"{model} is at its usage limit, so the work continues on {others[0]}.")
                self.models, self.tier, model = others, 0, others[0]
        return model

    def attempt(self, attempt: int) -> DeepResult:
        at = min(attempt - 1, len(self.ports.runners) - 1)
        self.runner, self.more_runners = self.ports.runners[at], at < len(self.ports.runners) - 1
        model = self.model()
        block, self.unseen = drained_block(lambda: [*self.unseen, *self.ports.added()]), []
        brief = "\n\n".join(part for part in (self.brief, *self.extra, block) if part)
        kwargs = self.call_options(model)
        self.resume = ""      # a continuation is offered for one attempt
        self.ports.asks.mark()
        try:
            result = normalize_future_context(mark_ceiling_stop(self.runner.run_goal(goal=self.goal, brief=brief, **kwargs)))
        except Exception as error:      # noqa: BLE001  how far it got is not known, so it is not done
            if login_failure(error) is not None:
                raise      # only a person can sign in again: the task is held, not reported
            log.warning("the worker failed", exc_info=True)
            result = DeepResult(met=False, error=f"The work failed ({type(error).__name__}).")
        result = self.ports.measure.after(result)
        if runner_uses_deep_model(self.runner):
            result.model = result.model or model
        self.tokens += max(0, result.tokens or 0)
        self.unseen = list(result.unseen_inputs or [])
        return result

    def call_options(self, model: str) -> Dict[str, Any]:
        wanted = dict(self.ports.options)
        wanted.update(max_turns=self.turns, resume_session_id=self.resume or None,
                      model=model if runner_uses_deep_model(self.runner) else None)
        return {name: value for name, value in wanted.items() if value is not None and run_goal_accepts(self.runner, name)}

    # -- what a result means --------------------------------------------------

    def decide(self, result: DeepResult, attempt: int) -> str:
        """The first rule that settles this attempt says what happens next."""
        for rule in (self.interrupted, self.handed_or_capped, self.asked_itself, self.limit_reached, self.never_started,
                     self.cut_off_silent, self.nothing_back, self.out_of_moves, self.needs_someone, self.unmeasured):
            step = rule(result, attempt)
            if step:
                return step
        return self.judge(result, attempt)

    def interrupted(self, result: DeepResult, attempt: int) -> str:
        if result.paused:
            result.met = False
            return STOP
        if result.cancelled or self.ports.cancelled():
            result.cancelled, result.met = True, False
            return STOP
        return ""

    def handed_or_capped(self, result: DeepResult, attempt: int) -> str:
        if result.deferred:
            return STOP
        if getattr(result, "ceiling_stop", ""):
            self.ports.say("The run reached its spend or time limit; stopping here with what is done so far.")
            return STOP
        return ""

    def asked_itself(self, result: DeepResult, attempt: int) -> str:
        filed = self.ports.asks.filed(result)
        result.decision_id = filed or None
        if not filed:
            return ""
        result.met = False
        return STOP

    def limit_reached(self, result: DeepResult, attempt: int) -> str:
        if not result.usage_limited:
            return ""
        result.met = False
        model = self.models[min(self.tier, len(self.models) - 1)] if self.models else ""
        if model and self.ports.limited(model) and self.ports.fallback(self.models):
            return AGAIN
        return STOP

    def never_started(self, result: DeepResult, attempt: int) -> str:
        if not result.launch_failed:
            return ""
        result.met = False
        self.ports.say("The worker could not be started, so nothing ran.")
        return AGAIN if self.more_runners else STOP

    def cut_off_silent(self, result: DeepResult, attempt: int) -> str:
        if (result.output or "").strip() or not self.can_continue(result):
            return ""
        return AGAIN if self.keep_going(result, None) else STOP

    def nothing_back(self, result: DeepResult, attempt: int) -> str:
        if not result.error or (result.output or "").strip():
            return ""
        result.met = False
        return AGAIN if self.more_runners else STOP

    def out_of_moves(self, result: DeepResult, attempt: int) -> str:
        if not result.exhausted or result.met:
            return ""
        return AGAIN if self.more_runners else STOP

    def needs_someone(self, result: DeepResult, attempt: int) -> str:
        # A run the answer check gave up on fell short by its own work: judging that text for a person files the thing it was reporting as a new ask.
        end = str(getattr(result, "end_reason", "") or "")
        if end.startswith("unmet_stopped:") and end != "unmet_stopped:needs_human":
            return ""
        output = (result.output or "").strip()
        question = self.ports.asks.needed(output, self.base) if output else ""
        return STOP if question and self.put_to_person(question, result, "needs_person") else ""

    def unmeasured(self, result: DeepResult, attempt: int) -> str:
        resumable = bool(result.session_id) and run_goal_accepts(self.runner, "resume_session_id")
        again = self.ports.measure.nudge(result, attempt, self.rules.max_iterations, resumable)
        if not again:
            return ""
        self.brief, self.resume = again, result.session_id
        return AGAIN

    def put_to_person(self, question: str, result: DeepResult, blocker: str) -> bool:
        """One question for a person ends the work: another attempt cannot answer it."""
        decision = self.ports.asks.file(question, result, blocker)
        result.needs_person = question
        if not decision:
            result.met = False
            result.output = f"{(result.output or '').rstrip()}\n\nA person has to answer this, and the question could not be filed: {question}".strip()
            return True
        result.decision_id, result.met = decision, False
        self.ports.say("Stopping here: this needs a person. " + question)
        return True

    # -- continuing a session ---------------------------------------------------

    def can_continue(self, result: DeepResult) -> bool:
        return bool(result.limit_hit and result.session_id and run_goal_accepts(self.runner, "resume_session_id"))

    def keep_going(self, result: DeepResult, verdict: Optional[Mapping[str, Any]]) -> bool:
        budget = self.rules.token_budget
        if budget and self.tokens >= budget:
            self.ports.say(f"The budget for this work is used up ({self.tokens}/{budget} tokens); stopping without continuing it.")
            return False
        self.continued += 1
        self.resume = result.session_id
        self.turns = self.rules.max_turns * min(self.continued + 1, CONTINUATION_TURN_CAP)
        self.brief = continuation_brief(self.base, dict(verdict or {}))
        self.ports.say(f"That run used all its turns before finishing; continuing the same session with a larger budget ({self.turns} turns).")
        return True

    # -- the verdict ------------------------------------------------------------

    def judge(self, result: DeepResult, attempt: int) -> str:
        try:
            verdict = self.ports.verify(self.goal, self.base, result)
            reason = "verification did not run for an unknown reason"
        except Exception as error:      # noqa: BLE001  an outage is never a pass
            verdict, reason = None, f"the verifier failed ({type(error).__name__})"
        if verdict is None:
            result.met = False
            result.error = f"Unverified: goal verification did not run ({reason}). Not confirmed complete."
            self.ports.say(f"Could not verify the result ({reason}); marking unverified.")
            return STOP
        advancing = False
        if coverage_gap(result.coverage) is not None:
            verdict, advancing = self.covered(result, verdict, attempt)
            if verdict is None:
                return STOP
        question = str(verdict.get("question") or "").strip()
        if verdict.get("asks_person") and question and self.put_to_person(question, result, "needs_person") and not verdict.get("met"):
            return STOP
        if verdict.get("met"):
            result.met = not result.decision_id
            return STOP
        return self.fell_short(result, verdict, attempt, advancing)

    def covered(self, result: DeepResult, verdict: Mapping[str, Any], attempt: int) -> Tuple[Optional[Mapping[str, Any]], bool]:
        """The coverage rule's verdict to carry on with and True, or no verdict when the work stops here."""
        left = self.rules.token_budget - self.tokens if self.rules.token_budget else None
        carried, why = partly_covered(result, verdict, self.prior_coverage, self.most - attempt, left)
        self.prior_coverage = result.coverage
        if carried is None:
            self.ports.say(f"Stopping with partial coverage ({why}).")
        return carried, carried is not None

    def fell_short(self, result: DeepResult, verdict: Mapping[str, Any], attempt: int, advancing: bool) -> str:
        reason = str(verdict.get("reason") or "the done-standard was not satisfied")
        result.met, result.verdict_reason = False, reason
        result.verdict_next_action = str(verdict.get("next_action") or "").strip()
        blocker = str(verdict.get("blocker") or "more_work")
        if self.settled_short(result, verdict, blocker, reason, advancing):
            return STOP
        result.error = result.error or ("Goal not yet met: " + reason[:1].upper() + reason[1:])
        self.ports.say("Goal not met: " + reason)
        if result.exhausted and not self.more_runners:
            return STOP
        if self.can_continue(result):
            return AGAIN if self.keep_going(result, verdict) else STOP
        return self.retry(result, verdict, blocker, attempt)

    def settled_short(self, result: DeepResult, verdict: Mapping[str, Any], blocker: str, reason: str, advancing: bool) -> bool:
        """Whether a result the verifier did not pass still ends the work."""
        question = str(verdict.get("question") or "").strip()
        unexecuted = verdict.get("claims_unexecuted")
        if blocker == "evidence_only" and question and not unexecuted:
            result.met, result.error, result.unconfirmed_note = True, None, question
            return True
        if blocker == "format_only" and not unexecuted:
            fixed = self.ports.fix_form(result.output or "", question or result.verdict_next_action or reason, self.base)
            if fixed:
                result.output, result.met, result.error = fixed, True, None
                return True
        if blocker == "needs_person" and question:
            return self.put_to_person(question, result, blocker)
        if blocker == "tool_failure":
            self.tool_failures += 1
            result.tool_failure = question or reason
            return self.tool_failures >= max(1, self.rules.tool_failure_attempts)
        return self.stuck(result, reason, blocker, advancing)

    def stuck(self, result: DeepResult, reason: str, blocker: str, advancing: bool) -> bool:
        """Two attempts that end at the same point with nothing written would only repeat."""
        prior, self.prior_gap = self.prior_gap, (reason, result.output or "")
        same = bool(prior and blocker == "more_work" and not advancing and not result.has_write_receipt
                    and alike(reason, prior[0], STUCK_REASON_ALIKE) and alike(result.output or "", prior[1], STUCK_OUTPUT_ALIKE))
        if same:
            result.stalled = reason
            self.ports.say("Stopping here: two attempts in a row ended at the same point with nothing new done. " + reason)
        return same

    def retry(self, result: DeepResult, verdict: Mapping[str, Any], blocker: str, attempt: int) -> str:
        if verdict.get("need_more_context") and blocker != "tool_failure":
            widened = self.ports.widen(str(verdict.get("context_query") or result.verdict_reason), attempt)
            if widened:
                self.extra.append(widened)
        if blocker != "tool_failure" and self.tier < len(self.models) - 1:      # a broken tool is not a capability gap
            self.climb(str(verdict.get("next_action") or result.verdict_reason), attempt)
        budget = self.rules.token_budget
        if budget and self.tokens >= budget:
            self.ports.say(f"The budget for this work is used up ({self.tokens}/{budget} tokens); stopping.")
            return STOP
        self.brief = augment_brief(self.base, result.output or "", dict(verdict))
        return AGAIN

    def climb(self, finding: str, attempt: int) -> None:
        moved = self.ports.raise_tier(self.models[self.tier], finding)
        if moved is None:
            return
        self.tier += 1
        self.raised.append({**moved, "attempt": attempt, "model": self.models[self.tier]})


def work_until_met(goal: str, brief: str, ports: WorkPorts, rules: WorkRules, session: str = "") -> DeepResult:
    """Work ``goal`` until it is verified met or a rule stops it. ``session`` is a stored worker session the first attempt resumes."""
    return GoalRun(goal, brief, ports, rules, session).run()

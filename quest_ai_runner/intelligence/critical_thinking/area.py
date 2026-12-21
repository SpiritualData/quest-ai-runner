"""``think-critically-about-a-request``: every request is held to the metric that serves it, and what is said is held to what is known.

The area arm ``critical_thinking`` takes the area's members as typed seats and offers the hub's two lines, ``translate(request)`` (the target a
request is held to: the metric the spec slice names for it) and ``evaluate(request, ...)`` (what the code kept after the flow ran), beside
QAR's own line ``hold(case)``: the metric rows the code kept for one request, by the code that holds a deep goal to its metric
(``GoalMetrics`` over an in-memory ledger and the case's true readings). The members are the way a goal iterates by its specification
(``iterate-by-spec``, with the records ``spec-selection`` picks), the judges of narrow questions (``judge-a-decision``), the guard of a reply
(``guard-a-reply``), the grounding of work in the person's intent (``ground-in-intent``), the check that a run is stalled
(``detect-a-stalled-run``), the draft of a missing metric (``draft-a-metric``) and the gates of a background pass (``gate-an-autopilot-pass``).
Members the line does not need are built on first use.
"""
from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from esoi import implementation, solution
from esoi import Lazy
from esoi import AFTER, BEFORE
from esoi import SpecSlice
from hubofhubs.api import arm_needs as needs
from hubofhubs.api import BoundedReplan
from hubofhubs.api import sufficiency
from hubofhubs.api import links_in_message
from hubofhubs.api import LinkGuard, LinkPolicy
from hubofhubs.api import DEEP_REVIEW_PROMPT, SubprocessConfig, parse_deep_review
from hubofhubs.api import SubprocessGoalRunner
from hubofhubs.api import ModelCalling

from quest_ai_runner.body.internal_context.quest.interface import QuestOperations
from quest_ai_runner.intelligence.higher_mind.objectives import quest_judge
from quest_ai_runner.intelligence.mind.planner import reach_judge
from quest_ai_runner.intelligence.critical_thinking.goal_iteration_interface import GoalIteration
from quest_ai_runner.intelligence.critical_thinking.metric_translation.goal_metrics import GoalMetrics
from quest_ai_runner.intelligence.critical_thinking.metric_translation.turn_metrics import TurnMetrics
from quest_ai_runner.intelligence.critical_thinking.esoi_application.spec_selection import select_specs
from quest_ai_runner.intelligence.proactivity.autopilot import AutopilotPass
from quest_ai_runner.intelligence.critical_thinking.metric_translation.metric_draft import MetricDraft
from quest_ai_runner.intelligence.higher_mind.objectives.interface import IntentGrounding
from quest_ai_runner.intelligence.critical_thinking.metric_translation.interface import MetricDrafting
from quest_ai_runner.intelligence.critical_thinking.goal_completion.interface import DecisionJudging
from quest_ai_runner.intelligence.critical_thinking.response_quality.interface import ReplyGuarding
from quest_ai_runner.intelligence.mind.delegation.interface import StallDetecting
from quest_ai_runner.intelligence.proactivity.interface import PassGating


class MemoryLedger:
    """The metric ledger of one run, held in memory."""

    def __init__(self) -> None:
        self.rows: List[Any] = []

    def record(self, result: Any) -> bool:
        self.rows.append(result)
        return True

    def for_run(self, run_id: str) -> List[Any]:
        return [row for row in self.rows if row.run_id == run_id]


class CaseMeter:
    """A meter that returns one moment's true reading for the case."""
    name = "fixed"
    cheap = True

    def __init__(self, serves: Any, value: Any) -> None:
        self.serves, self.value = (serves,), value

    def measure(self, spec_slice: Any, working_dir: Optional[str] = None) -> Any:
        return self.value


class CaseIteration:
    """The iteration arm under the goal loop, with meters that read the case's true values."""
    name = "slice-and-writeback"
    measures = True

    def __init__(self, case: Mapping[str, Any]) -> None:
        self.source = self if case["has_metric"] else None
        self.meters = [CaseMeter(BEFORE, case.get("before")), CaseMeter(AFTER, case.get("after"))]

    def slice_for(self, request: str, working_dir: Optional[str] = None) -> SpecSlice:
        return SpecSlice(root="", solution_id="s", metric_id="m", metric_name="metric")


def hold_case(case: Mapping[str, Any], every_request: bool = False) -> Dict[str, Any]:
    """What is on record for one request after the flow ran: the rows kept, whether a change ended with none, and what answered a regression.
    A chat turn and in-process work pass through nothing under ``critical_thinking``, so they come back with no rows; under ``every_request_measured``
    (``every_request``) they pass the same begin and finish through ``TurnMetrics``."""
    if case["kind"] != "deep" and every_request:
        turn = TurnMetrics(None, CaseIteration(case), "run1", request="r")
        turn.begin()
        result = SimpleNamespace(metric_results=None)
        rows = turn.finish(result, changed=bool(case["changed"]))
        return {"rows": [{"before": row.get("before"), "after": row.get("after"), "source": row.get("source")} for row in rows],
                "missing": False, "proposed": False, "response": ""}
    if case["kind"] != "deep":
        return {"rows": [], "missing": False, "proposed": False, "response": ""}
    metrics = GoalMetrics(CaseIteration(case), MemoryLedger(), "run1", request="r", gate_applies=True)
    metrics.begin()
    result = SimpleNamespace(has_write_receipt=bool(case["changed"]), changes_landed=0, output="done", decision_id=None)
    metrics.note_attempt(result, [])
    metrics.finish(result)
    rows = [{"before": row.get("before"), "after": row.get("after"), "source": row.get("source")} for row in result.metric_results]
    return {"rows": rows, "missing": bool(result.metric_missing), "proposed": False, "response": ""}



@implementation("check-goal-completion", "qar_judges")
class QarJudges:
    """The deterministic halves of QAR's judges: the reach judge's parse, the quest judge's ranking and the sufficiency gate's abridged check."""
    REQUIRES = ()     # no seat: the model's answer is handed in

    def reach_verdict(self, raw: str) -> Optional[Dict[str, Any]]:
        return reach_judge.parse_judge_text(raw)

    def rank(self, items: Sequence[Any], quests: Sequence[Any], call: Callable[[str, Any], str], home_quest_id: Optional[str] = None,
             fallback_order: Optional[Sequence[str]] = None) -> Any:
        return quest_judge.rank_quests(list(items), list(quests), call, home_quest_id=home_quest_id, fallback_order=fallback_order)

    def unfetched(self, cards: Sequence[Any], executed: Sequence[Any]) -> List[str]:
        return [item.label for item in sufficiency.unfetched_abridged(sufficiency.collect_abridged_items(list(cards)), list(executed))]



@implementation("judge-response-quality", "qar_guards")
class QarGuards:
    """The link engine of the hub (``links_in_message``, ``LinkGuard``) that QAR's replies pass through."""
    REQUIRES = ()     # no seat: the fetcher is handed in

    def links(self, text: str) -> List[Any]:
        return list(links_in_message(text))

    def sanitize(self, text: str, policy: Mapping[str, Any], fetcher: Callable[[str, float], Any]) -> Any:
        return LinkGuard(LinkPolicy.from_dict(dict(policy)), fetcher=fetcher).sanitize(text)



@implementation("guide-toward-longer-term-outcomes", "frame-line")
class FrameLine:
    """The server computes a short frame from the stored ids; the quest card and the autopilot brief carry it. No model call."""
    REQUIRES = ()     # the seat it is handed

    def __init__(self, quest: QuestOperations) -> None:
        self.quest = quest

    def frame(self, quest_id: str) -> Optional[Mapping[str, Any]]:
        return self.quest.get_intent_frame(quest_id)



@implementation("detect-a-stalled-run", "live_reviewer")
class LiveReviewer:
    """The production reviewer: the watchdog prompt sent through one-shot ``claude -p`` and read by ``parse_deep_review``."""
    REQUIRES = (needs.CLAUDE_BINARY,)

    def review(self, elapsed: str, idle: str, tail: str) -> Mapping[str, Any]:
        runner = SubprocessGoalRunner(SubprocessConfig(working_dir=".", claude_path="claude"))
        verdict = parse_deep_review(runner.call_reviewer_cli(DEEP_REVIEW_PROMPT.format(elapsed=elapsed, idle=idle, tail=tail)))
        return {"stop": None, "reason": "unreadable verdict"} if verdict is None else {"stop": verdict[0], "reason": verdict[1]}



@implementation("translate-success-into-metrics", "capped_model_draft")
class CappedModelDraft:
    """One capped model call over the metric card and the quest's record; the model's structured answer comes back whole."""
    REQUIRES = ()     # the seats it is handed

    def __init__(self, model: ModelCalling, quest: QuestOperations) -> None:
        self.model, self.quest = model, quest

    def draft(self, task_text: str, card: Mapping[str, Any], context_view: str = "") -> Any:
        return MetricDraft(self.quest, self.model, "fast").decide(task_text, card, context_view)



@implementation("quest-autopilot", "live_pass")
class LivePass:
    """The production autopilot run planned for one run task against the Quest account: the extra-run allowance, backpressure, the plan's cap and the
    pauses decide, and the outcome is either a skip with its reason or a run to the work stage."""
    REQUIRES = ()     # the seat it is handed

    def __init__(self, quest: QuestOperations) -> None:
        self.quest = quest

    def gate(self, quest_id: str, now: str = "", autopilot_id: str = "") -> Mapping[str, Any]:
        clock = (lambda: datetime.fromisoformat(now.replace("Z", "+00:00"))) if now else datetime.now
        plan = AutopilotPass(self.quest, team_id=getattr(self.quest, "team_id", "") or None, now=clock).run(
            {"text": "run", "goal_id": quest_id, "task_kind": "autopilot_run", "autopilot_id": autopilot_id})
        if plan.status == "skipped":
            return {"outcome": "skipped", "text": plan.reason}
        return {"outcome": "ran", "text": ""}



@implementation("think-critically-about-a-request", "critical_thinking")
class DeepRunsOnly:
    """Around every deep goal the slice is found, the metric is read before and after by the runner's meters and the rows go to the ledger;
    a changed run with nothing on record is marked missing. ``hold`` returns that record for one request; the other methods hand a question
    to the member that owns it."""
    REQUIRES = ()     # the seats it is handed

    def __init__(self, iteration: Lazy[GoalIteration], judges: Lazy[DecisionJudging], guards: Lazy[ReplyGuarding],
                 intents: Lazy[IntentGrounding], stalls: Lazy[StallDetecting], drafts: Lazy[MetricDrafting], gates: Lazy[PassGating]) -> None:
        self.iteration, self.judges, self.guards = iteration, judges, guards
        self.intents, self.stalls, self.drafts, self.gates = intents, stalls, drafts, gates

    def hold(self, case: Mapping[str, Any]) -> Mapping[str, Any]:
        return hold_case(case)

    def translate(self, request: str, parent: Optional[Mapping[str, Any]] = None) -> Mapping[str, Any]:
        """The target a request is held to: the metric of the spec slice found for it, or none when no specification serves it."""
        found = self.iteration.slice_for(request, None)
        target = {"solution_id": found.solution_id, "metric_id": found.metric_id, "metric_name": found.metric_name} if found else None
        return {"target": target, "steps": []}

    def evaluate(self, request: str, response: str = "", target: Optional[Mapping[str, Any]] = None, evidence: str = "",
                 representative: Optional[Mapping[str, Any]] = None, guidance: Optional[Mapping[str, Any]] = None,
                 priorities: Optional[Mapping[str, Any]] = None, outcome: Optional[Any] = None) -> Mapping[str, Any]:
        """What the code kept after the flow ran, when ``outcome`` is the case of the run (see ``hold``): the metric rows, and a finding when a
        change ended with none. A reply is guarded in the reply path (``guard-a-reply``), so no finding about it is made here."""
        if not isinstance(outcome, Mapping):
            return {"profile": "quest-ai-runner", "goal": None, "findings": [], "steps": []}
        held = hold_case(outcome)
        findings = ["a change landed with no metric reading on record"] if held["missing"] else []
        return {"profile": "quest-ai-runner", "goal": {"met": not held["missing"], "rows": held["rows"]}, "findings": findings, "steps": []}

    def pursue(self, goal: str, done_standard: str, draft: Any, attempt: Optional[Callable[[Mapping[str, Any]], Mapping[str, Any]]] = None,
               means: Sequence[Mapping[str, Any]] = (), budget: Optional[Mapping[str, Any]] = None,
               announce: Optional[Callable[[str], Any]] = None, check: Optional[Callable[[Any], Mapping[str, Any]]] = None) -> Mapping[str, Any]:
        """Keeps working on an unmet goal with the hub's bounded replan; the orchestrator's last net calls it (``unmet_goal.pursue_before_giving_up``)."""
        return BoundedReplan().pursue(goal, done_standard, draft, attempt, means, budget, announce, check)

    def slice_for(self, request: str, working_dir: Optional[str] = None) -> Optional[SpecSlice]:
        return self.iteration.slice_for(request, working_dir)

    def select(self, task: str, index: Dict[str, Any]) -> Any:
        return select_specs(task, index)

    def reach_verdict(self, raw: str) -> Optional[Dict[str, Any]]:
        return self.judges.reach_verdict(raw)

    def links(self, text: str) -> List[Any]:
        return self.guards.links(text)

    def frame(self, quest_id: str) -> Optional[Mapping[str, Any]]:
        return self.intents.frame(quest_id)

    def review(self, elapsed: str, idle: str, tail: str) -> Mapping[str, Any]:
        return self.stalls.review(elapsed, idle, tail)

    def draft(self, task_text: str, card: Mapping[str, Any], context_view: str = "") -> Any:
        return self.drafts.draft(task_text, card, context_view)

    def gate(self, quest_id: str, now: str = "", autopilot_id: str = "") -> Mapping[str, Any]:
        return self.gates.gate(quest_id, now, autopilot_id)


@implementation("think-critically-about-a-request", "every_request_measured")
class EveryRequestMeasured(DeepRunsOnly):
    """Chat turns and in-process work that plan a change pass the same begin and finish as a deep goal (``TurnMetrics``): the metric is read
    before the work and again when the reply is built, and both readings are rows of the run's ledger. Not selected: ``critical_thinking`` stays
    the default until this arm wins on the metric's cases. Switched on in a lane by naming it in ``selections``."""

    def hold(self, case: Mapping[str, Any]) -> Mapping[str, Any]:
        return hold_case(case, every_request=True)

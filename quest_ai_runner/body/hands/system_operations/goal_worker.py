"""The worker a queued task's request hands work to: each piece is worked until it is verified, and its result is kept for the report.

Role: it stands where a deep runner stands behind the hand-off operation, so verifying a goal and going on with it belong to the operation and not to the
request's flow. How a goal is worked is handed in."""
from __future__ import annotations

from typing import Any, Callable, List, Optional

from hubofhubs.api import DeepResult, login_failure

WAITS = "an earlier piece of work waits for an answer, so this was not started"


class GoalWorker:
    """A class because it keeps the results of one task's run.

    ``work(goal, brief, preamble, requester, quest_id)`` works one goal to its end. ``task_brief`` is the whole task, which every piece is given; ``goal``, when
    set, is the done-standard the task already states, used in place of the one written for the first piece. ``able`` is False where this deployment has no
    worker: the operation is then offered as closed, so the reply says nothing ran."""

    def __init__(self, work: Callable[[str, str, str, str, str], DeepResult], task_brief: str, goal: str = "", able: bool = True):
        self.work, self.task_brief, self.goal, self.able = work, task_brief, goal, able
        self.results: List[DeepResult] = []
        self.refused_login: Optional[BaseException] = None      # the model login was refused: the run is held for the person, whatever the reply says
        self.goals: List[str] = []

    @property
    def parked(self) -> bool:
        """Whether the newest piece stopped for a person, a pause or a stop: nothing more is started."""
        if self.refused_login is not None:
            return True
        newest = self.results[-1] if self.results else None
        return bool(newest and (newest.decision_id or newest.paused or newest.cancelled))

    def run_goal(self, *, goal: str, brief: str, context_preamble: str = "", requester_user_id: str = "", quest_id: str = "",
                 cancel_check: Optional[Callable[[], bool]] = None) -> DeepResult:
        if self.parked:
            return DeepResult(met=False, error=WAITS)
        if not self.goals and self.goal:
            goal = self.goal
        whole = self.task_brief if brief.strip() in ("", self.task_brief.strip()) else f"{self.task_brief}\n\nWhat this piece needs: {brief}"
        self.goals.append(goal)
        try:
            result = self.work(goal, whole, context_preamble, requester_user_id, quest_id)
        except Exception as error:
            self.refused_login = login_failure(error)
            raise
        self.results.append(result)
        return result

"""The worker of a terminal's or a channel's turn, shown as it works: each piece is a run on the screen, worked to its end by what it is handed.

Role: it stands where a deep runner stands behind the hand-off operation. It names each run, passes on what the runner says, and keeps what came of it, which the
screens tell the outcome from. How a goal is worked and judged is ``host_working``'s."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List

Emit = Callable[[Dict[str, Any]], None]


class WatchedWorker:
    """A class because it keeps the runs of one turn. ``work`` is ``host_working.working``'s function."""

    def __init__(self, work: Callable[..., Any], emit: Emit):
        self.work, self.emit = work, emit
        self.results: List[Any] = []
        self.goals: List[str] = []

    @property
    def paused(self) -> bool:
        """Whether the person paused the newest run: nothing more is started, and it is gone on with later."""
        return bool(self.results and getattr(self.results[-1], "paused", False))

    def relay(self, run_id: str, goal: str) -> Callable[[Any], None]:
        """The runner's events as the screen takes them, each marked with the run it is of."""
        def send(event: Any) -> None:
            shown = event.to_dict() if hasattr(event, "to_dict") else dict(event)
            self.emit({**shown, "data": {"run_id": run_id, "goal": goal, **(shown.get("data") or {})}})
        return send

    def run_goal(self, *, goal: str, brief: str, context_preamble: str = "", requester_user_id: str = "", quest_id: str = "",
                 cancel_check: Callable[[], bool] | None = None) -> Any:
        run_id = uuid.uuid4().hex
        self.goals.append(goal)
        self.emit({"type": "exec", "text": "", "data": {"run_id": run_id, "goal": goal, "phase": "start"}})
        result = self.work(goal, brief, context_preamble, requester_user_id, quest_id, run_id, self.relay(run_id, goal))
        self.results.append(result)
        self.emit({"type": "milestone", "text": "", "data": {"run_id": run_id, "deep_output": str(result.output or ""),
                                                             "metrics": list(getattr(result, "metric_results", None) or []),
                                                             "metric_missing": getattr(result, "metric_missing", False) is True}})
        return result

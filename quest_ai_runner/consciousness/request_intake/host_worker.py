"""The worker of a terminal's or a channel's turn: the config's runner, with the screen's control over it and what it does shown as it works.

Role: it passes on what the person can do to a running worker (stop, steer, pause, go on in an earlier session) and keeps what the worker reported, which the
screens tell the outcome from. The work and the verdict on it are the runner's."""
from __future__ import annotations

import inspect
import uuid
from typing import Any, Callable, Dict, List, Mapping

Emit = Callable[[Dict[str, Any]], None]
#: Keywords handed to a runner only when it names them: a runner that merely tolerates one would drop it, and a message claimed by nobody would be lost.
ONLY_WHERE_NAMED = frozenset(("control", "quest_id", "resume_session_id", "model", "run_id"))


def takes(function: Any, offered: Mapping[str, Any]) -> Dict[str, Any]:      # standards-waive: logic-in-its-layer it holds which keywords of this library's runners must be named
    """The arguments of ``offered`` that hold something and that ``function`` takes."""
    parameters = inspect.signature(function).parameters
    every = any(p.kind is p.VAR_KEYWORD for p in parameters.values())
    return {key: value for key, value in offered.items() if value and (key in parameters or every and key not in ONLY_WHERE_NAMED)}


class WatchedWorker:
    """A class because it keeps the runs of one turn. ``control`` is the screen's channel to a live worker and ``session`` one to go on in."""

    def __init__(self, runner: Any, emit: Emit, *, control: Any = None, session: str = "", model: str = ""):
        self.runner, self.emit, self.control, self.session, self.model = runner, emit, control, session, model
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
        run_id, session = uuid.uuid4().hex, self.session
        self.session = ""      # an earlier session is gone on with once
        self.goals.append(goal)
        self.emit({"type": "exec", "text": "", "data": {"run_id": run_id, "goal": goal, "phase": "start"}})
        offered = {"context_preamble": context_preamble, "requester_user_id": requester_user_id, "quest_id": quest_id, "cancel_check": cancel_check,
                   "control": self.control, "resume_session_id": session, "model": self.model, "run_id": run_id, "emit": self.relay(run_id, goal)}
        result = self.runner.run_goal(goal=goal, brief=brief, **takes(self.runner.run_goal, offered))
        self.results.append(result)
        self.emit({"type": "milestone", "text": "", "data": {"run_id": run_id, "deep_output": str(result.output or ""),
                                                             "metrics": list(getattr(result, "metric_results", None) or []),
                                                             "metric_missing": getattr(result, "metric_missing", False) is True}})
        return result

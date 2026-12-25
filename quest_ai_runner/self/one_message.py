"""One message answered on the hub's request flow, for the parts that hold a model and a Quest account and no screen.

``respond`` (the whole runner) and Body's area arm (``quest-change-executor``) both call it, so neither writes its own wiring of a turn."""
from __future__ import annotations

from typing import Any, Optional

from hubofhubs.api import AssembledContext

from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake.host_turn import FlowBrain, HostTurn, TurnEnd
from quest_ai_runner.self.interface import GoalAnswer


class NoContext:
    """A context assembler that holds nothing: a turn over it reads no cards and writes none."""

    def assemble(self, task_text: str, *, meta: Optional[dict] = None, on_event: Optional[Any] = None) -> AssembledContext:
        return AssembledContext()

    def record(self, task_text: str, outcome: dict) -> None:
        return None


def answer_message(config: RunnerConfig, message: str, quest_id: str = "") -> GoalAnswer:
    """The answer to one message over ``config``. A failed model call is raised."""
    brain = FlowBrain.from_config(config)
    end: Optional[TurnEnd] = None
    for item in brain.stream(HostTurn(message, quest_ids=(quest_id,) if quest_id else ())):
        if isinstance(item, TurnEnd):
            end = item
    brain.finish_learning()
    kind = "confirm" if end.question else end.kind
    return GoalAnswer(text=end.text or end.question, kind=kind, ran=end.goals, question=end.question)

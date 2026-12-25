"""The surface a queued task's request runs on: progress on the task, the person's stop, and what they add while it runs.

Role: the host edge of a task. It draws the flow's events the way a chat does and posts them to the task's progress stream."""
from __future__ import annotations

from typing import Any, Callable, Mapping, Sequence

from hubofhubs.api import Mode, ProgressEvent

from quest_ai_runner.consciousness.request_intake.chat_events import ChatHost


class TaskHost(ChatHost):
    """A class because what the person added is read once and given to two readers, the flow and the worker, each from where it last was."""

    def __init__(self, sink: Any, person: str, cancelled: Callable[[], bool], drain: Callable[[], Sequence[str]]):
        self.sink, self.paused = sink, lambda: False
        self.heard: list = []
        self.given = {"flow": 0, "worker": 0}
        super().__init__(lambda event: None, person, cancelled, drain)

    def send(self, type: str, **fields: Any) -> None:
        self.sink.update(ProgressEvent(type=type, **fields), Mode.BACKGROUND)

    def say(self, line: str) -> None:
        self.send("status", text=line)

    def stopped(self) -> bool:
        return self.cancelled() or self.paused()

    def added(self, reader: str) -> Sequence[str]:
        self.heard.extend(str(text).strip() for text in (self.drain() or ()) if str(text).strip())
        new, self.given[reader] = self.heard[self.given[reader]:], len(self.heard)
        return new

    def said_since(self) -> Sequence[Mapping[str, Any]]:
        return [{"by": self.person, "text": text} for text in self.added("flow")]

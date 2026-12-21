"""The interfaces of Context Retriever's Quest arms: ``select-context`` (which stored cards a request reads) and ``choose-the-context`` (the context a request needs, from the person's own cards, files and conversations). Importing this module runs nothing."""
from __future__ import annotations

import typing
from typing import Any, Dict, Optional
from esoi import solution
from hubofhubs.api import AssembledContext, ContextAssembler, VectorStore


@solution("choose-the-context", kind="event", entry="choose", example="What should I work on first this week?")
@typing.runtime_checkable
class ContextChoosing(typing.Protocol):
    """The context a request needs, chosen from the person's own cards, files and conversations."""

    def choose(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None, assembler: Optional[ContextAssembler] = None) -> AssembledContext: ...


@solution("retrieve-context-within-a-token-budget", kind="event", entry="assemble", example="What should I work on first this week?")
@typing.runtime_checkable
class ContextSelecting(typing.Protocol):
    """Which stored cards, files and conversations a request reads before it is planned: ``assemble`` returns the rendered context and the card ids
    in relevance order (empty when nothing is confident enough) and ``record`` writes the outcome back. The hub's Context Retriever arms are
    candidates for the same seat and compete on its metric. An arm may accept the hub's ``on_event`` progress callback or ignore it."""

    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext: ...

    def record(self, task_text: str, outcome: Dict[str, Any]) -> None: ...


@solution("index-by-meaning", kind="event", entry="search", example="rust release")
@typing.runtime_checkable
class MeaningIndexing(VectorStore, typing.Protocol):
    """The hub's vector-store interface (search by meaning, upsert, sync) over the index a lane keeps beside its cards."""

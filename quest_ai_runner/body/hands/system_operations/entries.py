"""What one turn gives Quest to work with, and one operation with the function that carries it out."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import Operation, Receipt

from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest
from quest_ai_runner.world.tools.tools import ToolRegistry

#: Characters of one read that reach the request's record: a read is not cut on the way.
READ_CHARS = 200_000


@dataclass(frozen=True)
class Held:
    """A call that waits for the person's yes, as the host keeps it: the operation, its inputs, its quest and the words the person is shown."""
    operation: str
    inputs: Mapping[str, Any]
    quest_id: str
    words: str


@dataclass(frozen=True)
class Means:
    """What this deployment can use. One that is None closes the operations that need it, with the reason."""
    registry: Optional[ToolRegistry] = None
    client_factory: Optional[Callable[[], Any]] = None
    retrieval: Any = None                                        # RetrievalAdapter: files and record search
    assembler: Any = None                                        # ContextAssembler: the person's cards
    web: Any = None                                              # WebResearch
    guidance: Any = None                                         # GuidanceProvider
    guide: Optional[Callable[[str], Any]] = None                 # the public documentation, question -> Observation
    record_reader: Optional[Callable[[str], Optional[str]]] = None      # quest id -> what its logs and trackers hold
    deep_worker: Any = None                                      # DeepRunner that works now
    environment: Any = None                                      # DeepRunner that queues for a connected computer
    ask_model: Optional[Callable[[str], str]] = None
    place: Optional[Callable[[str], Sequence[str]]] = None       # words -> their quest ids, best first: the host's ``place-on-a-quest``
    hold: Optional[Callable[["Held"], str]] = None             # files a call for the person's yes and gives the ask's id, empty when it could not
    held_where: str = "in your asks"                             # where the person gives that yes, as they are told


@dataclass(frozen=True)
class Turn:
    """What is true of this turn. ``message`` is what the person wrote, never an argument a model writes."""
    message: str = ""
    conv_id: str = ""
    open_ask: Optional[Mapping[str, Any]] = None
    meta: Mapping[str, Any] = field(default_factory=dict)        # task_id, run_id, turn_asks, visible_card_ids, team_ids
    answers_only: bool = False                                   # their plan answers and runs nothing
    docs_only: bool = False                                      # their plan uses the public documentation only
    shared: bool = False                                         # others read the conversation
    from_files: bool = False                                     # the request carries files, so no change counts as said by the person
    persona: str = ""                                            # the representative's instructions, carried to handed-on work
    cards: bool = False                                          # this surface shows a waiting change on a card with Run, Edit and Cancel
    cancelled: Callable[[], bool] = lambda: False                # true once the person pressed Stop
    take_backs: frozenset = frozenset()                          # (operation, record id) that takes back a change made earlier in this conversation
    waits: Tuple[str, ...] = ()                                  # what earlier replies proposed and still waits for a yes on its card
    noted: set = field(default_factory=set)                      # the quests whose newest notes were given beside another read
    made: list = field(default_factory=list)                     # (operation, inputs, result data, quest id, before) of each change made
    stood: dict = field(default_factory=dict)                    # goal id -> what it held before its change, by input name, for the card


@dataclass(frozen=True)
class Call:
    """One call, with the quest already settled."""
    inputs: Mapping[str, Any]
    person: str
    subject: str
    quest_id: str
    quests: Callable[[], Optional[Sequence[ReachableQuest]]]


@dataclass(frozen=True)
class Entry:
    """One operation and what carries it out. ``takes_quest``: the call may name a quest. ``needs_quest``: it cannot run without one."""
    operation: Operation
    run: Callable[[Call], Receipt]
    takes_quest: bool = False
    needs_quest: bool = False
    keywords: Tuple[str, ...] = ()


QUEST_INPUT = {"type": "string", "description": "The quest by its name in words, when it is not the one the chat is on."}


def with_quest_input(schema: Mapping[str, Any]) -> Mapping[str, Any]:
    """``schema`` with a quest that may be named in words, and no id required."""
    required = [name for name in schema.get("required") or () if name != "quest_id"]
    return {**schema, "type": "object", "properties": {**(schema.get("properties") or {}), "quest": QUEST_INPUT}, "required": required}


def offer(name: str, does: str, serves: str, not_for: str, run: Callable[[Call], Receipt], *, effect: str = "reads",
          properties: Optional[Mapping[str, str]] = None, required: Sequence[str] = (), quest: str = "", closed: str = "",
          keywords: Sequence[str] = ()) -> Entry:
    """An operation of this module's own. ``properties`` maps each input to what it is; ``quest`` is ``""``, ``"may"`` or ``"must"``."""
    schema: Mapping[str, Any] = {"type": "object", "required": list(required),
                                 "properties": {key: {"type": "string", "description": about} for key, about in (properties or {}).items()}}
    if quest:
        schema = with_quest_input(schema)
    operation = Operation(name, does, serves=serves, not_for=not_for, inputs=schema, effect=effect, open=not closed, closed_because=closed)
    return Entry(operation, run, takes_quest=bool(quest), needs_quest=quest == "must", keywords=tuple(keywords))

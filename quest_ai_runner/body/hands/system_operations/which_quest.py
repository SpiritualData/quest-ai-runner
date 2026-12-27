"""Which quest a call means, settled in one place: the one named, else the one the chat is on. Never a guess."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any, Callable, Optional, Sequence, Tuple

from hubofhubs.api import Passage

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import reachable_quest_rows
from quest_ai_runner.intelligence.critical_thinking.esoi_application.status_snapshot import stands_text

log = logging.getLogger("quest-ai-runner.operations")
QUESTS_NAMED = 8
ID_SHAPE = re.compile(r"quest_\S+|[0-9a-f]{24}")


@dataclass(frozen=True)
class ReachableQuest:
    """One quest the person can reach, by its id, its name and its outcome."""
    quest_id: str
    name: str
    outcome: str = ""
    stands: str = ""                 # its current state as last written on it, which holds its caps and conditions


def reachable(client_factory: Optional[Callable[[], Any]]) -> Optional[Tuple[ReachableQuest, ...]]:
    """The quests the account can reach, or None when they cannot be listed."""
    if client_factory is None:
        return None
    try:
        rows = reachable_quest_rows(client_factory())
    except Exception as error:      # noqa: BLE001  not being able to look is not the same as having none
        log.warning("quests not listed: %s: %s", type(error).__name__, error)
        return None
    return tuple(ReachableQuest(str(r.get("quest_id") or r.get("id")), str(r.get("name") or "").strip(), str(r.get("outcome") or r.get("scope") or "").strip(), stands_text(r))
                 for r in rows if r.get("quest_id") or r.get("id"))


def name_of(quest_id: str, quests: Optional[Sequence[ReachableQuest]]) -> str:
    """How a sentence names a quest: by its name or outcome in quotes, never by its id."""
    for quest in quests or ():
        if quest.quest_id == quest_id and (quest.name or quest.outcome):
            return f"\u201c{quest.name or quest.outcome}\u201d"
    return "your quest"


def states_of(quest_ids: Sequence[str], quests: Optional[Sequence[ReachableQuest]], subject: str) -> Tuple[Passage, ...]:
    """What is written as the current state of the quests a log belongs to, since a cap or a condition on what is logged is kept there. The quest the chat is on is told already."""
    return tuple(Passage(q.stands, where=f"the current state written on {name_of(q.quest_id, quests)}") for q in quests or () if q.stands and q.quest_id in quest_ids and q.quest_id != subject)


def words_of(text: str) -> frozenset:
    return frozenset(re.findall(r"\w+", text.lower()))


def matching(named: str, quests: Sequence[ReachableQuest]) -> Sequence[ReachableQuest]:
    """The quests ``named`` fits: the one whose whole name it is, else every one whose name or outcome holds all its words."""
    wanted = words_of(named)
    if not wanted:
        return ()
    exact = [q for q in quests if words_of(q.name) == wanted]
    return exact or [q for q in quests if wanted <= words_of(f"{q.name} {q.outcome}")]


def some_of(quests: Sequence[ReachableQuest]) -> str:
    more = f" and {len(quests) - QUESTS_NAMED} more" if len(quests) > QUESTS_NAMED else ""
    return ", ".join(name_of(q.quest_id, quests) for q in quests[:QUESTS_NAMED]) + more


def which_to_ask(quests: Optional[Sequence[ReachableQuest]], shared: bool = False) -> str:
    """What to ask when no quest was named and none is open, with some of their quests to choose from; others who read along are not told the names."""
    if not quests:
        return ""
    names = "" if shared else ": " + some_of(quests)
    return f". No quest is open and they named none, so ask them which quest it is for{names}. Name the ones it could belong to."


def which_quest(named: str, quests: Callable[[], Optional[Sequence[ReachableQuest]]], subject: str, shared: bool = False) -> Tuple[str, str]:
    """``(quest_id, why_not)``. ``named`` is what the call gave: empty, an id or words. ``subject`` is the quest the chat is on, taken only when nothing was named.
    ``shared``: others read the conversation, so the person's other quests are not named to them."""
    if named in ("", subject):
        return subject, ""
    known = quests()
    if known is None:
        return "", f"their quests could not be listed, so \u201c{named}\u201d was not looked up"
    if any(q.quest_id == named for q in known):
        return named, ""
    if ID_SHAPE.fullmatch(named):
        return "", "there is no quest they can reach with the id that was given; name the quest in words"
    found = matching(named, known)
    if len(found) == 1:
        return found[0].quest_id, ""
    if found and shared:
        return "", f"several quests fit \u201c{named}\u201d. Say which one by its whole name."
    if found:
        return "", f"several quests fit \u201c{named}\u201d: " + ", ".join(name_of(q.quest_id, known) for q in found) + ". Say which one."
    listed = "" if shared or not known else ". Their quests: " + some_of(known) + ". Give the whole name of the one they describe, or ask them when none plainly is it"
    return "", f"no quest they can reach fits \u201c{named}\u201d{listed}"

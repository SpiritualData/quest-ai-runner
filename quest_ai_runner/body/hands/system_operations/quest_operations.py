"""Quest's arm of the hub's SystemOperating: everything the chat can read, change or hand on in one list, and a receipt for every call.

Role: it lists the operations, settles which quest a call means, and calls the handler that already does the work. Quest's API and the readers decide who may
do what; the plan and the deployment decide what is closed, and ``consent`` what waits for a yes."""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import Operation, Receipt, SystemOperating, clean_value

from quest_ai_runner.body.hands.system_operations.cards import Waiting, taken_back
from quest_ai_runner.body.hands.system_operations.consent import FINAL_EFFECTS, HELD_BY_THE_SYSTEM, OPENING_ACCESS, PEOPLE_INPUTS, others_named, with_consent
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn
from quest_ai_runner.body.hands.system_operations.hand_off import acting_entries
from quest_ai_runner.body.hands.system_operations.held import ASKED_FLAGS, NOT_NAMED, held_for_yes, words_for
from quest_ai_runner.body.hands.system_operations.reads import own_entries, reading_entries
from quest_ai_runner.body.hands.system_operations.tool_operations import tool_entries
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest, name_of, reachable, which_quest, which_to_ask
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolSpec

DOCS_ONLY = "their plan uses the public documentation only; a subscription opens their records and changes"
ANSWERS_ONLY = "their plan answers questions and does not make changes or run work; a subscription turns that on"
#: Tools that are a second way to choose a solution and ask what applying it needs. ESOI's own way, reached by taking in their words, is the one offered.
SECOND_ROUTES = frozenset(("open_apply_card",))
#: The inputs of a write that are not text of ours: what names the quest, and the person's own statement. Keys ending in ``id`` are left alone too.
AS_GIVEN = frozenset(("quest", "quest_logs", "human_statement"))


def closed_by_plan(operation: Operation, turn: Turn) -> str:
    """Why the person's plan does not include an operation, empty when it does."""
    if turn.docs_only and operation.name != "quest_guide":
        return DOCS_ONLY
    return ANSWERS_ONLY if turn.answers_only and operation.effect != "reads" else ""


def within_plan(entry: Entry, turn: Turn) -> Entry:
    why = closed_by_plan(entry.operation, turn)
    return replace(entry, operation=replace(entry.operation, open=False, closed_because=why)) if why else entry


def likeliest_first(entries: Sequence[Entry], request: str) -> Sequence[Operation]:
    """Every operation, those whose words the request shares first. None is left out."""
    specs = [ToolSpec(e.operation.name, e.operation.does, handler=lambda args, ctx: None, when_to_use=e.operation.serves, keywords=e.keywords)
             for e in entries]
    ranked = [spec.name for spec in ToolRegistry(specs).search(request, k=len(specs))]
    place = {name: at for at, name in enumerate(ranked)}
    return tuple(sorted((e.operation for e in entries), key=lambda o: place.get(o.name, len(place))))


@implementation("carry-out-a-systems-operations", "quest_operations")
class QuestOperations(SystemOperating):
    """Quest's operations for one turn. It is a class because the list and the reachable quests are read once and kept for the turn."""

    def __init__(self, means: Means, turn: Turn = Turn(), approved: bool = False):
        self.means, self.turn, self.approved = means, turn, approved     # approved: the person has said yes, so nothing waits again
        self.known: Optional[Mapping[str, Entry]] = None
        self.listed: Dict[str, Optional[Tuple[ReachableQuest, ...]]] = {}
        self.waiting: list = []                              # the changes that wait on this turn's card

    def entries(self) -> Mapping[str, Entry]:
        if self.known is None:
            means, turn = self.means, self.turn
            every = (*tool_entries(means, turn), *own_entries(means, turn), *reading_entries(means), *acting_entries(means, turn))
            offered = {entry.operation.name: within_plan(entry, turn) for entry in every if entry.operation.name not in SECOND_ROUTES}
            ruled = offered if self.approved else with_consent(offered, means)
            back = {operation for operation, _ in turn.take_backs}
            self.known = {name: taken_back(offered[name], entry, turn.take_backs) if name in back else entry for name, entry in ruled.items()}
        return self.known

    def quests(self) -> Optional[Tuple[ReachableQuest, ...]]:
        """The quests the person can reach; a listing that failed is tried again next time."""
        found = self.listed.get("quests")
        if found is None:
            found = self.listed["quests"] = reachable(self.means.client_factory)
        return found

    def named(self, quest_id: str) -> str:
        """The quest as a person names it, with its current state as last written on it, empty when the chat is on none or it cannot be told."""
        quests = self.quests() if quest_id else None
        quest = next((q for q in quests or () if q.quest_id == quest_id), None)
        if quest is None:
            return ""
        return f"the quest {name_of(quest_id, quests)}" + (f". Its current state, as last written on it (a newer record wins, a limit in it still holds; an amount or a count so far in it may be out of date, so read what the quest logs before you give one, and where the two differ give both): {quest.stands}" if quest.stands else "")

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        return likeliest_first(tuple(self.entries().values()), request)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        entry = self.entries().get(name)
        if entry is None:
            return Receipt(name, "refused", why=f"there is no operation called {name}")
        operation, effect = entry.operation, entry.operation.effect
        if not operation.open:
            return Receipt(name, "refused", effect, why=operation.closed_because)
        try:
            return self.run_entry(entry, dict(inputs or {}), person, subject)
        except Exception as error:      # noqa: BLE001  a receipt is promised, and a change that broke midway may have happened
            state, why = ("failed", "it could not be read") if effect == "reads" else ("unknown", "it was started, and nobody knows whether it happened")
            return Receipt(name, state, effect, why=f"{why} ({type(error).__name__})")

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        """A change while the person's changes wait for their yes: onto this turn's card where the surface shows one, else into their asks."""
        entry = self.entries().get(name)
        given = dict(inputs or {})
        if (entry is None or not entry.operation.open or name in HELD_BY_THE_SYSTEM or name in OPENING_ACCESS or entry.operation.effect in FINAL_EFFECTS
                or others_named(given, person)):      # refused, or waiting for a yes already
            return self.carry_out(name, given, person, subject)
        effect = entry.operation.effect
        call = self.settle(entry, given, person, subject)
        if isinstance(call, Receipt):
            return call
        if not self.turn.cards:
            if self.means.hold is None:
                return Receipt(name, "refused", effect, why="their changes wait for a yes and nothing here can keep one, so it was not made")
            return held_for_yes(entry, self.means, call, PEOPLE_INPUTS)
        words = words_for(self.means, name, call, PEOPLE_INPUTS)
        if not words:
            return Receipt(name, "refused", effect, why=NOT_NAMED)
        kept = {key: value for key, value in call.inputs.items() if key not in (*ASKED_FLAGS, "quest", "quest_id")}
        sentence = words.split("\n")[0]
        self.waiting.append(Waiting(name, kept, call.quest_id, sentence))
        return Receipt(name, "waiting", effect, why=f"{sentence} It is on a card under this reply, and nothing changes until they press Run.")

    def settle(self, entry: Entry, inputs: Dict[str, Any], person: str, subject: str):
        """The call with its quest settled, or the receipt that says what it lacks."""
        name, effect, quest_id = entry.operation.name, entry.operation.effect, subject
        if effect != "reads":      # no em dash is written into their records, whichever operation writes
            inputs = clean_value(inputs, AS_GIVEN)
        if entry.takes_quest:
            named = str(inputs.get("quest") or inputs.get("quest_id") or inputs.get("quest_logs") or "").strip()
            quest_id, why_not = which_quest(named, self.quests, subject, self.turn.shared)
            if why_not:
                return Receipt(name, "refused", effect, why=why_not)
        lacks_quest = entry.needs_quest and not quest_id
        missing = entry.operation.missing(inputs) + (("quest",) if lacks_quest else ())
        if missing:
            why = f"required inputs were not given{which_to_ask(self.quests(), self.turn.shared) if lacks_quest else ''}"
            return Receipt(name, "refused", effect, missing=missing, why=why)
        return Call(inputs, person, subject, quest_id, self.quests)

    def run_entry(self, entry: Entry, inputs: Dict[str, Any], person: str, subject: str) -> Receipt:
        """Settle the quest and the missing inputs, then run."""
        call = self.settle(entry, inputs, person, subject)
        return call if isinstance(call, Receipt) else entry.run(call)


def carry_out_approved(means: Means, name: str, inputs: Mapping[str, Any], person: str, quest_id: str = "", turn: Turn = Turn()) -> Receipt:
    """Carry out a call the person said yes to (``entries.Held``), once. The host keeps the call and sees to it that this runs once."""
    spec = means.registry.get(name) if means.registry else None
    said = {flag: True for flag in ASKED_FLAGS if spec is not None and flag in spec.properties()}
    return QuestOperations(means, turn, approved=True).carry_out(name, {**inputs, **said}, person, quest_id)

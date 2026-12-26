"""Quest's arm of the hub's SystemOperating: everything the chat can read, change or hand on in one list, and a receipt for every call.

Role: it lists the operations, settles which quest a call means, and calls the handler that already does the work. Quest's API and the readers decide who may
do what; the plan and the deployment decide what is closed, and ``consent`` what waits for a yes."""
from __future__ import annotations

import logging
from dataclasses import replace
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import Operation, Receipt, ScopedThreadPoolExecutor, SystemOperating, clean_value

from quest_ai_runner.body.hands.system_operations.cards import Waiting, taken_back
from quest_ai_runner.body.hands.system_operations.consent import FINAL_EFFECTS, HELD_BY_THE_SYSTEM, OPENING_ACCESS, PEOPLE_INPUTS, others_named, own_name_settled, with_consent
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn
from quest_ai_runner.body.hands.system_operations.hand_off import acting_entries
from quest_ai_runner.body.hands.system_operations.held import ASKED_FLAGS, NOT_NAMED, held_for_yes, words_for
from quest_ai_runner.body.hands.system_operations.reads import own_entries, reading_entries
from quest_ai_runner.body.hands.system_operations.task_operations import WORKER
from quest_ai_runner.body.hands.system_operations.tool_operations import tool_entries
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest, name_of, reachable, which_quest, which_to_ask
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolSpec

log = logging.getLogger("quest-ai-runner.operations")

DOCS_ONLY = "their plan uses the public documentation only; a subscription opens their records and changes"
ANSWERS_ONLY = "their plan answers questions and does not make changes or run work; a subscription turns that on"
#: Tools that are a second way to choose a solution and ask what applying it needs. ESOI's own way, reached by taking in their words, is the one offered.
SECOND_ROUTES = frozenset(("open_apply_card",))
#: The inputs of a write that are not text of ours: what names the quest, and the person's own statement. Keys ending in ``id`` are left alone too.
AS_GIVEN = frozenset(("quest", "quest_logs", "human_statement"))
#: What a turn knows of the answers the person's solutions rest on before anything is decided, so that a remark that answers or changes one is kept as that and nobody is asked again.
KEPT_ANSWERS = "read_open_questions"
ANSWERS_GUIDE = ("What their solutions ask, with the answer kept for each, in the order they come next. The answer kept here is what holds now. Where the talk, or a save made in it, says otherwise, they changed it themselves on its card since: "
                 "that is no conflict, so give only the answer kept here, and mention neither the earlier one nor that the two differ. Don't ask for it again. When this message states an answer to one, "
                 "or changes one, also in passing or beside a question of theirs, first keep it with save_answer, and do nothing else with it (no goal, habit or note) unless they ask. Look at every question here: "
                 "a message can answer several, each kept by a call of its own that holds only the words answering that one. "
                 "Part of an answer is kept too, a time without a place for example, and added to when they say the rest. When they change one part of an answer kept, the new answer is the kept one with that part changed: every "
                 "other part of it stays (kept \u201cSundays after lunch\u201d, said \u201cActually Saturdays\u201d: \u201cSaturdays after lunch\u201d). Thinking aloud, a question or a maybe is no answer. Nor is what they ask you to make: a goal, habit or note they ask for, with its day and time, is that request only (\u201cAdd a goal: ring mum on Wednesday\u201d changes no answer about how often they call). "
                 "Asked what is next here, begin with the first that is not answered.")
#: Said last, under the questions. A message too long to repeat is still at the top of what the model reads.
ANSWERS_LAST = ("Their message once more, to read against these questions before you reply to anything in it: \u201c{}\u201d. Take it sentence by sentence: does one answer one of them, even in part (only the place, or only the time), or beside a question of theirs? Then save_answer comes first, "
                "and your reply after it, also when the same words are kept already: that is how they see it was kept.")
ANSWERS_SHOWN, OTHERS_SHOWN, REPEATED_UP_TO = 14, 6, 1500
#: Changes that hold only what the person said about their own solutions, and that one press takes back or whose check is shown to them at once. They don't wait for a yes: asking to
#: confirm words just said would make a form of the talk, and asking before the check is shown would ask twice.
IN_THEIR_WORDS = frozenset(("save_answer", "take_back_answer", "take_in_words"))
#: Changes that change nothing the person holds until they press something, or that only take back or pass on what they just said about their own queued or running work: a card that is
#: itself the ask, a task not started taken off the queue, and a message to a task that runs and can't wait. A yes before these would ask twice.
ASKED_ENOUGH = frozenset(("propose_quest_improvement", "cancel_queued_task", "message_running_task"))

#: Changes whose receipt a surface with cards draws under the reply, with Undo and Edit.
RECEIPT_DRAWN = frozenset(("save_answer",))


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

    def __init__(self, means: Means, turn: Optional[Turn] = None, approved: bool = False):
        self.means, self.turn, self.approved = means, turn or Turn(), approved     # approved: the person has said yes, so nothing waits again
        self.known: Optional[Mapping[str, Entry]] = None
        self.listed: Dict[str, Optional[Tuple[ReachableQuest, ...]]] = {}
        self.waiting: list = []                              # the changes that wait on this turn's card
        self.worked_on: list = []                            # the quests this turn's calls were about, the last one last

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

    def answers_kept(self, quest_id: str, person: str) -> str:
        """What the solutions of the quest the chat is on ask, or of all their quests when it is on none, with the answers kept, then what their other quests ask, since people change topic without
        saying so. Their message is repeated under the questions: read far above them, after a longer talk, an answer in it was passed over two times in three. Empty where others read along, since
        they may not see those quests, and where the deployment has no such read."""
        with ScopedThreadPoolExecutor(max_workers=2) as pool:
            here, all_theirs = pool.submit(self.questions_of, quest_id, person), pool.submit(self.questions_of, "", person) if quest_id else None
            rows, others = here.result(), all_theirs.result() if all_theirs else []
        others = [line for line in others if line not in rows]
        if not rows and not others:
            return ""
        more = [f"({len(rows) - ANSWERS_SHOWN} more: {KEPT_ANSWERS})"] if len(rows) > ANSWERS_SHOWN else []
        elsewhere = ["On their other quests, for when they speak of one of those:", *others[:OTHERS_SHOWN]] if others else []
        words = self.turn.message.strip()
        again = [ANSWERS_LAST.format(words)] if 0 < len(words) <= REPEATED_UP_TO else []
        return "\n".join([ANSWERS_GUIDE, *rows[:ANSWERS_SHOWN], *more, *elsewhere, *again])

    def questions_of(self, quest_id: str, person: str) -> Sequence[str]:
        """The lines of the read of open questions, for one quest or for all of theirs."""
        entry = None if self.turn.shared or self.means.registry is None else self.entries().get(KEPT_ANSWERS)
        if entry is None or not entry.operation.open:
            return []
        try:
            result = self.means.registry.invoke(KEPT_ANSWERS, {"quest_id": quest_id} if quest_id else {}, ToolContext(user_id=person or None, quest_id=quest_id or None, meta=dict(self.turn.meta)))
        except Exception as error:      # noqa: BLE001  the turn goes on, and the read stays offered
            log.warning("the answers kept could not be read: %s: %s", type(error).__name__, error)
            return []
        return [line for line in result.text.splitlines() if line.strip()] if result.ok and (result.data or {}).get("questions") else []

    def about(self, quest_id: str, person: str) -> str:
        """Where the person is: the quest the chat is on, and what their solutions ask with the answers kept."""
        with ScopedThreadPoolExecutor(max_workers=2) as pool:
            quest, kept = pool.submit(self.named, quest_id), pool.submit(self.answers_kept, quest_id, person)
            return "\n\n".join(part for part in (quest.result(), kept.result()) if part)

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
            receipt = self.run_entry(entry, dict(inputs or {}), person, subject)
        except Exception as error:      # noqa: BLE001  a receipt is promised, and a change that broke midway may have happened
            state, why = ("failed", "it could not be read") if effect == "reads" else ("unknown", "it was started, and nobody knows whether it happened")
            return Receipt(name, state, effect, why=f"{why} ({type(error).__name__})")
        return replace(receipt, shown=self.turn.cards, raises=self.still_planned(receipt)) if name in RECEIPT_DRAWN else receipt

    def still_planned(self, receipt: Receipt) -> str:
        """What was planned from the answer a change replaced, which the change itself does not move."""
        data = self.turn.made[-1][2] if receipt.state == "done" and self.turn.made else {}
        if not isinstance(data, Mapping) or not (data.get("kept") or {}).get("before"):
            return ""
        plans = [*self.turn.waits, *(data.get("plans") or ())]
        return "this was planned while the earlier answer stood: " + "; ".join(plans) + "." if plans else ""

    def asks_for_each_change(self, name: str) -> bool:
        """Whether this is work by a worker that itself keeps every change for the person's yes (``holds_its_changes``, declared by the host). Its ask shows the change; one for the
        work before it would ask twice."""
        return name == WORKER and getattr(self.means.deep_worker, "holds_its_changes", False) is True

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        """A change while the person's changes wait for their yes: onto this turn's card where the surface shows one, else into their asks."""
        entry = self.entries().get(name)
        given = dict(inputs or {})
        if entry is None or not entry.operation.open:
            return self.carry_out(name, given, person, subject)
        effect = entry.operation.effect
        call = self.settle(entry, given, person, subject)      # first, so that who it names is known: their own name is not somebody else's
        if isinstance(call, Receipt):
            return call
        if (name in IN_THEIR_WORDS or name in ASKED_ENOUGH or name in HELD_BY_THE_SYSTEM or name in OPENING_ACCESS or effect in FINAL_EFFECTS
                or others_named(call.inputs, person) or self.asks_for_each_change(name)):      # refused, or waiting for a yes already
            return self.carry_out(name, given, person, subject)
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
        return Receipt(name, "waiting", effect, why=f"{sentence} Nothing changes until you press Run.")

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
        if quest_id:
            self.worked_on.append(quest_id)
        lacks_quest = entry.needs_quest and not quest_id
        missing = entry.operation.missing(inputs) + (("quest",) if lacks_quest else ())
        if missing:
            why = f"required inputs were not given{which_to_ask(self.quests(), self.turn.shared) if lacks_quest else ''}"
            return Receipt(name, "refused", effect, missing=missing, why=why)
        if effect != "reads":
            inputs = own_name_settled(inputs, person, lambda: self.members_of(quest_id))
        return Call(inputs, person, subject, quest_id, self.quests)

    def members_of(self, quest_id: str) -> Sequence[Mapping[str, Any]]:
        """Who is on the quest, none when it cannot be told."""
        if not quest_id or self.means.client_factory is None:
            return ()
        return self.means.client_factory().list_assignable_members(quest_id) or ()

    def run_entry(self, entry: Entry, inputs: Dict[str, Any], person: str, subject: str) -> Receipt:
        """Settle the quest and the missing inputs, then run."""
        call = self.settle(entry, inputs, person, subject)
        return call if isinstance(call, Receipt) else entry.run(call)


def carry_out_approved(means: Means, name: str, inputs: Mapping[str, Any], person: str, quest_id: str = "", turn: Optional[Turn] = None) -> Receipt:
    """Carry out a call the person said yes to (``entries.Held``), once. The host keeps the call and sees to it that this runs once."""
    spec = means.registry.get(name) if means.registry else None
    said = {flag: True for flag in ASKED_FLAGS if spec is not None and flag in spec.properties()}
    return QuestOperations(means, turn or Turn(), approved=True).carry_out(name, {**inputs, **said}, person, quest_id)

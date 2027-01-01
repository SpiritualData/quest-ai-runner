"""Quest's arm of the hub's SystemOperating: everything the chat can read, change or hand on in one list, and a receipt for every call.

Role: it lists the operations, settles which quest a call means, and calls the handler that already does the work. Quest's API and the readers decide who may
do what; the plan and the deployment decide what is closed, and ``consent`` what waits for a yes."""
from __future__ import annotations

import json
import logging
import re
from contextvars import copy_context
from dataclasses import replace
from datetime import date, datetime
from typing import Any, Callable, Dict, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import Operation, Receipt, ScopedThreadPoolExecutor, SystemOperating, clean_value

from quest_ai_runner.intelligence.higher_mind.objectives.quest_judge import select_and_rank_quests
from quest_ai_runner.body.hands.system_operations.cards import Waiting, goal_row, taken_back
from quest_ai_runner.body.hands.system_operations.consent import FINAL_EFFECTS, HELD_BY_THE_SYSTEM, PEOPLE_INPUTS, others_named, own_name_settled, with_consent
from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Means, Turn
from quest_ai_runner.body.hands.system_operations.hand_off import acting_entries
from quest_ai_runner.body.hands.system_operations.held import ASKED_FLAGS, NOT_NAMED, held_for_yes, words_for
from quest_ai_runner.body.hands.system_operations.reads import SUBSCRIPTION, own_entries, plan_entries, reading_entries
from quest_ai_runner.body.hands.system_operations.task_operations import WORKER
from quest_ai_runner.body.hands.system_operations.tool_operations import tool_entries
from quest_ai_runner.body.hands.system_operations.which_quest import ReachableQuest, name_of, reachable, which_quest, which_to_ask
from quest_ai_runner.body.internal_context.quest.quest_specification_draft import KEEP_OPERATION, keep_after_yes
from quest_ai_runner.consciousness.request_intake.local_time import PERSON_ZONE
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
#: Said above what stands around the person's days, which one read gives before anything is decided.
DAYS_GUIDE = ("What stands around them, across everything of theirs, read just now, so it needs no other read. It is theirs alone. Use what bears on their message, also when it is about another quest than the one they speak of, "
              "and leave the rest unsaid. Look at the hour in NOW against each time here.")
#: Said above the solution the quest carries out, what connects to it and the person's top intent, one line each.
SOLUTION_GUIDE = ("Why this matters to them and what stands around it, from their own structure. It is theirs alone. Keep the top intent in mind, prefer what serves it, and say in a clause where a request pulls against it or an "
                  "ideal. What was learned in the other quests of the same solution counts here: open one by its id when it bears on the message. A goal or habit of an archived one is over. Leave the rest unsaid.")
ANSWERS_SHOWN, OTHERS_SHOWN, REPEATED_UP_TO = 14, 6, 1500
#: Changes that hold only what the person said (about their own solutions, or how things are to be done for them), and that one press takes back or whose check is shown to them at once. They don't wait for a yes: asking to
#: confirm words just said would make a form of the talk, and asking before the check is shown would ask twice.
IN_THEIR_WORDS = frozenset(("save_answer", "take_back_answer", "take_in_words", "remember_preference"))
#: Changes that change nothing the person holds until they press something, or that only take back or pass on what they just said about their own queued or running work: a card that is
#: itself the ask, a big change of a specification that is prepared and then put up with every part named, a task not started taken off the queue, and a message to a task that runs and can't wait.
#: A yes before these would ask twice.
ASKED_ENOUGH = frozenset(("propose_quest_improvement", "change_whole_spec", "cancel_queued_task", "message_running_task"))

#: Of those, the ones that are themselves the ask: the only ones not held where the request carries files.
PUT_UP_ITSELF = frozenset(("propose_quest_improvement", "change_whole_spec"))

#: What keeping how they like replies leaves for this very reply.
ANSWER_THAT_WAY = "it holds from this reply on: where they found your last answer wrong in form, give what it held once more in the way they like, and say in a few words that you will keep to it, also where what they like is as short as one number."
#: Changes whose receipt a surface with cards draws under the reply, with Undo and Edit.
RECEIPT_DRAWN = frozenset(("save_answer",))


def closed_by_plan(operation: Operation, turn: Turn) -> str:
    """Why the person's plan does not include an operation, empty when it does."""
    if turn.docs_only and operation.name not in ("quest_guide", SUBSCRIPTION):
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


#: Said wherever work can be handed over: a reply beside a task that waited for a yes opened with "my attempt to read the doc from this chat failed" and said what the task would do last (2026-12-30).
WAITING_TASK_GUIDE = ("When a task you put up waits for their yes, open the reply with what it will do once they choose Run. What the task will read for them is its work, not a failure of yours: "
                      "do not open with what you could not read here, and say a read failed only when you made one in this turn and it came back as not read.")
#: Above the connected computers: the worker told somebody that their folder was out of reach while the computer that holds it was connected.
COMPUTERS_GUIDE = ("Computers connected here through Quest AI Runner, with what each holds. A file, folder, program or signed-in app on one of them is within reach of a task for an AI agent, "
                   "which runs there: hand such work over, and never say that it is out of reach or read for it here.")
#: The same where others read along: without it the worker looked for the person's files in the chat and told the team that the work could not be done (2026-12-29).
SHARED_COMPUTER_GUIDE = ("A COMPUTER IS CONNECTED. Work that needs files, scripts, outside accounts or signed-in apps that this chat cannot open is queued on it with hand_to_environment "
                         "(with repeat for work done again and again). Queue it rather than searching the chat for those files or saying it cannot be done here. Do not name the computer.")


@implementation("carry-out-a-systems-operations", "quest_operations")
class QuestOperations(SystemOperating):
    """Quest's operations for one turn. It is a class because the list and the reachable quests are read once and kept for the turn."""

    def __init__(self, means: Means, turn: Optional[Turn] = None, approved: bool = False):
        self.means, self.turn, self.approved = means, turn or Turn(), approved     # approved: the person has said yes, so nothing waits again
        self.known: Optional[Mapping[str, Entry]] = None
        self.listed: Dict[str, Optional[Tuple[ReachableQuest, ...]]] = {}
        self.waiting: list = []                              # the changes that wait on this turn's card
        self.busy: Sequence[Mapping[str, Any]] = ()          # what stands on an hour of their days (day, start, end, name, goal_id)
        self.regular: Sequence[Mapping[str, Any]] = ()       # the regular weekdays of a quest of theirs (quest_id, days, said, goals)
        self.told_of_a_clash: set = set()
        self.told_left_behind: set = set()          # goals of today a plan was already told it leaves behind
        self.worked_on: list = []                            # the quests this turn's calls were about, the last one last

    def entries(self) -> Mapping[str, Entry]:
        if self.known is None:
            means, turn = self.means, self.turn
            every = (*tool_entries(means, turn), *own_entries(means, turn), *reading_entries(means), *acting_entries(means, turn), *plan_entries(turn))
            offered = {entry.operation.name: within_plan(entry, turn) for entry in every if entry.operation.name not in SECOND_ROUTES}
            ruled = offered if self.approved else with_consent(offered, means)
            back = {operation for operation, _ in turn.take_backs}
            self.known = {name: taken_back(offered[name], entry, turn.take_backs, asked_flags(means, name)) if name in back else entry for name, entry in ruled.items()}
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

    def solution_around(self, quest_id: str) -> str:
        """The solution the quest carries out with what connects to it, its other quests and the intents above, up to the person's top intent; with no quest, that top intent alone. Quest leaves out what
        this person may not open. Empty where others read along, on a plan that opens no records, and where the deployment has no such read."""
        read = None if self.turn.shared or self.turn.docs_only or self.means.client_factory is None else getattr(self.means.client_factory(), "get_intent_frame", None)
        try:
            text = str((read(quest_id) or {}).get("text") or "").strip() if callable(read) else ""
        except Exception as error:      # noqa: BLE001  the turn goes on without it
            log.warning("the solution around the quest could not be read: %s", type(error).__name__)
            text = ""
        return f"{SOLUTION_GUIDE}\n{text}" if text else ""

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

    def days_around(self) -> str:
        """What stands around their days across every quest of theirs. Empty where others read along, on a plan that opens no records, and where the deployment has no such read."""
        read = None if self.turn.shared or self.turn.docs_only or self.means.client_factory is None else getattr(self.means.client_factory(), "get_days", None)
        try:
            found = read(str(getattr(PERSON_ZONE.get(), "key", "") or "")) if read else None
        except Exception as error:      # noqa: BLE001  the turn goes on without it
            log.warning("the days around could not be read: %s", type(error).__name__)
            found = None
        self.busy, self.regular = (list(found.get(key) or ()) if isinstance(found, Mapping) else [] for key in ("busy", "regular"))
        return f"{DAYS_GUIDE}\n{found['text']}" if isinstance(found, Mapping) and found.get("text") else ""

    def computers_connected(self) -> str:
        """The computers that a task for an AI agent can run on, each with what it holds. Where others read along, only that one is connected: its name and contents are the person's own.
        Empty where the deployment can't tell."""
        listed = None if self.turn.docs_only else getattr(self.means.environment, "computers", None)
        try:
            rows = listed() if listed else ()
        except Exception as error:      # noqa: BLE001  the turn goes on without it
            log.warning("the connected computers could not be read: %s", type(error).__name__)
            rows = ()
        if self.turn.shared:
            return f"{SHARED_COMPUTER_GUIDE} {WAITING_TASK_GUIDE}" if rows else ""
        lines = [f"- {row['name']}" + (f": {row['holds']}" if row.get("holds") else "") for row in rows or () if row.get("name")]
        return "\n".join([f"{COMPUTERS_GUIDE} {WAITING_TASK_GUIDE}", *lines]) if lines else ""

    def written_before(self, bearing: Callable[[Sequence[Mapping[str, Any]]], str]) -> str:
        """What they wrote at any time that ``bearing`` finds to matter now. Empty where others read along, on a plan that opens no records, and where the deployment has no such read."""
        read = None if self.turn.shared or self.turn.docs_only or self.means.client_factory is None else getattr(self.means.client_factory(), "get_told", None)
        try:
            return bearing((read(str(getattr(PERSON_ZONE.get(), "key", "") or "")) or {}).get("told") or ()) if read else ""
        except Exception as error:      # noqa: BLE001  the turn goes on without it
            log.warning("what they wrote before could not be read: %s", type(error).__name__)
            return ""

    def about(self, quest_id: str, person: str) -> str:
        """Where the person is: the quest the chat is on, the solution it carries out up to their top intent, what stands around their days, the computers connected, and what their solutions ask with the answers kept, which stay last."""
        reads = ((self.named, (quest_id,)), (self.solution_around, (quest_id,)), (self.days_around, ()), (self.computers_connected, ()), (self.answers_kept, (quest_id, person)))
        with ScopedThreadPoolExecutor(max_workers=len(reads)) as pool:
            parts = [pool.submit(copy_context().run, read, *given) for read, given in reads]
            return "\n\n".join(part.result() for part in parts if part.result())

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
        if name == "remember_preference" and inputs.get("about") == "replies" and receipt.state == "done":
            return replace(receipt, raises=ANSWER_THAT_WAY)
        if name in RECEIPT_DRAWN:
            return replace(receipt, shown=self.turn.cards, raises=self.still_planned(receipt))
        changed = receipt.state == "done" and effect != "reads"
        raised = " ".join(part for part in ((self.now_meets(inputs), self.left_behind()) if changed else ()) if part)
        return replace(receipt, raises=raised) if raised else receipt

    def take_back(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        """One call of an undo. The quest of the change is an input only of a tool that takes one; for any other it is where the call is made."""
        given, spec = dict(inputs), self.means.registry.get(name) if self.means.registry else None
        if spec is not None and "quest_id" not in spec.properties():
            subject = str(given.pop("quest_id", "") or subject)
        return self.carry_out(name, given, person, subject)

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
        exempt = PUT_UP_ITSELF if self.turn.from_files else IN_THEIR_WORDS | ASKED_ENOUGH      # a file's words are not the person's
        if (name in exempt or name in HELD_BY_THE_SYSTEM or effect in FINAL_EFFECTS
                or (name == "hand_to_environment" and self.turn.shared and not self.turn.cards)      # no card here: the yes would only be asked again of the person who just ordered it
                or others_named(call.inputs, person) or self.asks_for_each_change(name)):      # carried out, refused, or waiting for a yes already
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
        quest_id = call.quest_id or str((goal_row(self.means.client_factory, kept, "") or {}).get("quest_id") or "")      # so the card says whose goal it is
        meets, hour = self.meets(kept), (kept.get("due_date"), kept.get("start_time"))
        if meets and hour not in self.told_of_a_clash:      # once: the same hour again is meant
            self.told_of_a_clash.add(hour)
            return Receipt(name, "refused", effect, why=f"at that hour it would meet {meets}. Choose an hour of that day that is free, or another day. If they named this very hour themselves, call it again as it is")
        leaves, moved = self.leaves(kept), (str(kept.get("goal_id")), kept.get("due_date"))
        if leaves and moved not in self.told_of_a_clash:
            self.told_of_a_clash.add(moved)
            return Receipt(name, "refused", effect, why=f"it belongs to a quest with regular days ({leaves}), and that day is none of them. Choose the next of them that has room. If it is no such regular thing, comes on top of them, or they named the day, call it again as it is")
        if name == "suggest_answer":      # a second thought about a question takes the place of the first: a card never holds two answers to one
            self.waiting[:] = [w for w in self.waiting if w.operation != name or w.inputs.get("question_id") != kept.get("question_id")]
        self.waiting.append(Waiting(name, kept, quest_id, sentence))
        holds = "It has not started: it runs only if you choose Run." if name == "hand_to_environment" else "Nothing changes until you say yes."
        return Receipt(name, "waiting", effect, why=f"{sentence} {holds}", raises=self.left_behind())

    def unshown(self, receipts: Sequence[Receipt]) -> Sequence[Receipt]:
        """Those of these waiting changes that stand on this turn's card. The card is drawn with the reply, so until then they can be taken off."""
        return tuple(receipt for receipt in receipts if any(w.sentence in receipt.why for w in self.waiting))

    def set_aside(self, receipts: Sequence[Receipt]) -> Callable[[], None]:
        """Take these changes off the card. Calling what is returned puts the card back as it was."""
        before = list(self.waiting)
        self.waiting[:] = [w for w in before if not any(w.sentence in receipt.why for receipt in receipts)]

        def put_back() -> None:
            self.waiting[:] = before
        return put_back

    def leaves(self, kept: Mapping[str, Any]) -> str:
        """What they answered about the regular days of a quest when a goal of it goes to another day of the week. Empty otherwise, and for something new: that is most often a thing of its own (a
        breakfast together, a question to somebody), and each of six such refusals was answered with the same call again, 5 to 6 seconds later (2026-12-26)."""
        day, goal = str(kept.get("due_date") or ""), str(kept.get("goal_id") or "")
        if not goal or not ISO_DAY.fullmatch(day) or any(row.get("day") == day and str(row.get("goal_id") or "") == goal for row in self.busy):      # it stands on that day already, so nothing moves
            return ""
        row = next((r for r in self.regular if goal in r["goals"]), None)
        return str(row["said"]) if row and date.fromisoformat(day).weekday() not in row["days"] else ""

    def now_meets(self, inputs: Mapping[str, Any]) -> str:
        """What a change made at the hour they named shares that hour with, and where it could go: they may not have noticed."""
        span, meets = span_of(inputs, self.busy), self.meets(inputs)
        if not span or not meets.startswith("\u201c"):
            return ""
        free = self.free_after(*span, moved=str(inputs.get("goal_id") or ""))
        return f"at that hour it overlaps {meets}. Say so, and " + (f"offer to move it to {free // 60:02d}:{free % 60:02d}, the next free time that day." if free is not None else "ask which of the two to move.")

    def left_behind(self) -> str:
        """Their goals of today, still open, that a plan of this turn strands: the hour has passed, or what was just put on today runs over them, and no change of this turn
        moves them. Each is told once, so a plan that is answered is not argued with again."""
        now = datetime.now(PERSON_ZONE.get())
        today, minute = now.date().isoformat(), now.hour * 60 + now.minute
        changes = [w.inputs for w in self.waiting] + [made[1] for made in self.turn.made]
        planned = [span for inputs in changes if (span := span_of(inputs, self.busy)) and span[0] == today]
        if not PERSON_ZONE.get() or not planned:
            return ""
        moved = {str(inputs.get("goal_id")) for inputs in changes if inputs.get("goal_id")} | self.told_left_behind
        left = [row for row in self.busy if row["day"] == today and row.get("goal_id") and str(row["goal_id"]) not in moved
                and (row["end"] <= minute or any(row["start"] < end and start < row["end"] for _, start, end in planned))]
        if not left:
            return ""
        self.told_left_behind |= {str(row["goal_id"]) for row in left}
        named = "; ".join(f"\u201c{row['name']}\u201d ({row['start'] // 60:02d}:{row['start'] % 60:02d} to {row['end'] // 60:02d}:{row['end'] % 60:02d}, goal_id {row['goal_id']})" for row in left)
        return (f"today would still not work as a whole: these open goals are at an hour that has passed or that the new plan takes: {named}. In this same reply move each to a free time after now or to another day "
                "with change_goal, one that the new time is for into that time, so that no open goal of today is left behind.")

    def free_after(self, day: str, start: int, end: int, moved: str = "") -> Optional[int]:
        """The first minute from ``start`` on where something of that length meets nothing on ``day``; None when the day has none."""
        for row in sorted((row for row in self.busy if row["day"] == day and not (moved and str(row.get("goal_id") or "") == moved)), key=lambda row: row["start"]):
            if row["start"] < end and start < row["end"]:
                start, end = row["end"], row["end"] + end - start
        return start if end <= 24 * 60 else None

    def meets(self, kept: Mapping[str, Any]) -> str:
        """What already stands at the day and hour of a change to the plan, on their days or on this turn's card, or that the hour has passed. Empty when it is free or none was given."""
        span, now = span_of(kept, self.busy), datetime.now(PERSON_ZONE.get())
        if span and PERSON_ZONE.get() and (span[0], span[1]) < (now.date().isoformat(), now.hour * 60 + now.minute):
            return "the past: it is later than that already"
        moved = {str(w.inputs.get("goal_id")) for w in self.waiting if w.inputs.get("goal_id")} | {str(kept.get("goal_id") or "no goal moves")}      # a row without a goal, as an appointment, is never the one that moves
        standing = [(row["day"], row["start"], row["end"], row["name"]) for row in self.busy if str(row.get("goal_id") or "") not in moved]
        standing += [(*held, str(w.inputs.get("title") or "what you just proposed there")) for w in self.waiting if (held := span_of(w.inputs, self.busy))]
        return next((f"\u201c{name}\u201d ({start // 60:02d}:{start % 60:02d} to {end // 60:02d}:{end % 60:02d})" for day, start, end, name in standing if span and day == span[0] and start < span[2] and span[1] < end), "")

    def settle(self, entry: Entry, inputs: Dict[str, Any], person: str, subject: str):
        """The call with its quest settled, or the receipt that says what it lacks."""
        name, effect, quest_id = entry.operation.name, entry.operation.effect, subject
        if effect != "reads":      # no em dash is written into their records, whichever operation writes
            inputs = clean_value(inputs, AS_GIVEN)
        if entry.takes_quest:
            named = str(inputs.get("quest") or inputs.get("quest_id") or inputs.get("quest_logs") or "").strip()
            quest_id, why_not = ("", "") if inputs.get("of_no_quest") is True else which_quest(named, self.quests, subject, self.ranked_quests)
            if why_not:
                return Receipt(name, "refused", effect, why=why_not)
        if quest_id:
            self.worked_on.append(quest_id)
        lacks_quest = entry.needs_quest and not (quest_id or inputs.get("of_no_quest") is True or (name in ("update_goal", "complete_goal") and inputs.get("goal_id")))      # a goal is known by its id
        missing = entry.operation.missing(inputs) + (("quest",) if lacks_quest else ())
        if missing:
            why = f"required inputs were not given{which_to_ask(self.quests(), self.turn.shared) if lacks_quest else ''}"
            return Receipt(name, "refused", effect, missing=missing, why=why)
        if effect != "reads":
            inputs = own_name_settled(inputs, person, lambda: self.members_of(quest_id))
        return Call(inputs, person, subject, quest_id, self.quests)

    def ranked_quests(self, named: str, quests: Sequence[ReachableQuest]) -> Sequence[str]:
        """Their quests for ``named`` and the message it came in, best first: the host's ``place-on-a-quest``, else the library's quest judge."""
        words = "\n".join(part for part in (named.replace("_", " "), self.turn.message) if part)
        try:
            if self.means.place is not None:
                return tuple(self.means.place(words))
            if self.means.ask_model is None:
                return ()
            rows = [{"quest_id": q.quest_id, "title": q.name or q.outcome, "state": q.stands} for q in quests]
            judge = lambda prompt, tool: self.means.ask_model(f"{prompt}\n\nAnswer with JSON only, fitting this schema:\n{json.dumps(tool.get('input_schema') or tool)}")
            return tuple(select_and_rank_quests(rows, words, judge)[1])
        except Exception as error:      # noqa: BLE001  the quests whose words fit are still there to take
            log.warning("the quests could not be ranked: %s: %s", type(error).__name__, error)
            return ()

    def members_of(self, quest_id: str) -> Sequence[Mapping[str, Any]]:
        """Who is on the quest, none when it cannot be told."""
        if not quest_id or self.means.client_factory is None:
            return ()
        return self.means.client_factory().list_assignable_members(quest_id) or ()

    def run_entry(self, entry: Entry, inputs: Dict[str, Any], person: str, subject: str) -> Receipt:
        """Settle the quest and the missing inputs, then run."""
        call = self.settle(entry, inputs, person, subject)
        return call if isinstance(call, Receipt) else entry.run(call)


ISO_DAY, CLOCK_TIME = re.compile(r"\d{4}-\d{2}-\d{2}"), re.compile(r"(\d{1,2}):(\d{2})(?::\d{2})?")
UNKNOWN_LENGTH = 30      # minutes a thing is taken to need when nothing says it


def span_of(kept: Mapping[str, Any], busy: Sequence[Mapping[str, Any]]) -> Optional[Tuple[str, int, int]]:
    """(day, first minute, last minute) of a change that gives a day and an hour."""
    day, clock = str(kept.get("due_date") or ""), CLOCK_TIME.fullmatch(str(kept.get("start_time") or ""))
    if not (ISO_DAY.fullmatch(day) and clock):
        return None
    start, known = int(clock[1]) * 60 + int(clock[2]), next((row["end"] - row["start"] for row in busy if kept.get("goal_id") and str(row.get("goal_id")) == str(kept["goal_id"])), UNKNOWN_LENGTH)
    try:
        length = int(float(kept.get("duration_minutes") or known))
    except (TypeError, ValueError):
        length = known
    return day, start, start + max(1, length)


def asked_flags(means: Means, name: str) -> Dict[str, bool]:
    """The inputs by which a tool is told that the person asked for its change, those it has."""
    spec = means.registry.get(name) if means.registry else None
    return {flag: True for flag in ASKED_FLAGS if spec is not None and flag in spec.properties()}


def carry_out_approved(means: Means, name: str, inputs: Mapping[str, Any], person: str, quest_id: str = "", turn: Optional[Turn] = None) -> Receipt:
    """Carry out a call the person said yes to (``entries.Held``), once. The host keeps the call and sees to it that this runs once."""
    if name == KEEP_OPERATION:
        return keep_after_yes(means.client_factory(), quest_id, inputs)
    return QuestOperations(means, turn or Turn(), approved=True).carry_out(name, {**inputs, **asked_flags(means, name)}, person, quest_id)


def words_of_change(means: Means, name: str, inputs: Mapping[str, Any], person: str, quest_id: str = "") -> str:
    """What ``person`` is shown before they say yes to one held change, "" when ``name`` is no change here or it cannot all be named."""
    operations = QuestOperations(means, Turn(), approved=True)
    entry = operations.entries().get(name)
    if entry is None or entry.operation.effect == "reads":
        return ""
    kept = dict(inputs)
    return words_for(means, name, Call(kept, person, quest_id, quest_id, operations.quests), PEOPLE_INPUTS)

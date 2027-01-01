"""The operations the request flow offers: one for each thing a person can do, over the declared operations that carry it out.

Role: a routing layer and nothing else. Each call becomes a call of one or more declared operations (``QuestOperations``), so the quest, the plan, consent, holding
for a yes, receipts and undo stay where they are. What a rule of an earlier description asked of the model is a check of the operation behind it or a line of
the worker's rules. The orchestrator's own tool descriptions are not touched."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import Operation, Receipt, SystemOperating

from quest_ai_runner.body.hands.system_operations.entries import QUEST_INPUT, Turn
from quest_ai_runner.body.hands.system_operations.field_standards import standards_for
from quest_ai_runner.body.hands.system_operations.hand_off import recurrence_of
from quest_ai_runner.body.hands.system_operations.quest_operations import RECEIPT_DRAWN, QuestOperations

#: The most characters the whole list of offered tools may be (``tests/test_lean_operations.py`` holds it).
BUDGET_CHARS = 45_000

UNDO = "undo_last_change"
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
QUEST_TEXT_FIELDS = ("outcome", "name", "purpose", "current_state", "preferences", "acceptance_criteria", "scope")
SETTING_FIELDS = ("timeline_days", "end_date", "start_date", "area_of_life")
SUCCEEDED = ("done", "already_so", "waiting", "handed_on")

Routed = List[Tuple[str, Dict[str, Any]]]
Route = Callable[[Dict[str, Any], Callable[[str], bool], Turn], Routed]


def text(about: str = "") -> Dict[str, Any]:
    return {"type": "string", "description": about} if about else {"type": "string"}


def number(about: str = "") -> Dict[str, Any]:
    return {"type": "number", "description": about} if about else {"type": "number"}


def flag(about: str = "") -> Dict[str, Any]:
    return {"type": "boolean", "description": about} if about else {"type": "boolean"}


def many(about: str = "", of: str = "string") -> Dict[str, Any]:
    schema: Dict[str, Any] = {"type": "array", "items": {"type": of}}
    return {**schema, "description": about} if about else schema


def record(about: str = "") -> Dict[str, Any]:
    return {"type": "object", "description": about} if about else {"type": "object"}


def one_of(*values: str) -> Dict[str, Any]:
    return {"type": "string", "enum": list(values)}


ID = "Its id, as a read or the conversation shows it."
WHEN = "A day as YYYY-MM-DD, or words such as \"this week\", \"next month\", \"this quarter\" or \"week of YYYY-MM-DD\". YYYY_MM, YYYY_Q# or YYYY for a later one."
CLOCK = "HH:MM, 24-hour."


def given(inputs: Mapping[str, Any], **renamed: str) -> Dict[str, Any]:
    """``inputs`` with what holds nothing left out and each of ``renamed`` under the name the operation behind takes."""
    return {renamed.get(key, key): value for key, value in inputs.items() if value not in (None, "")}


def to(target: str, **fixed: Any) -> Route:
    """The call goes to ``target`` with its inputs, under the same names, and ``fixed``."""
    return lambda inputs, has, turn: [(target, {**given(inputs), **fixed})]


def asked(target: str, **renamed: str) -> Route:
    """As ``to``, telling the operation that the person asked for this: the flow has judged that before any change."""
    return lambda inputs, has, turn: [(target, {**given(inputs, **renamed), "user_asked_for_this_field": True})]


#: The reads that only find which record is meant.
FINDING = frozenset(("find_quest", "list_goals", "list_experiments", "list_intents"))


@dataclass(frozen=True)
class Lean:
    """One thing a person can do: its meaning in a line, its effect, its inputs and the declared operations that carry it out."""
    name: str
    does: str
    effect: str
    targets: Tuple[str, ...]
    route: Route
    inputs: Mapping[str, Mapping[str, Any]]
    required: Tuple[str, ...] = ()
    always: str = ""


def lean(name: str, does: str, effect: str, targets: str, /, route: Optional[Route] = None, required: str = "", always: str = "",
         **inputs: Mapping[str, Any]) -> Lean:
    names = tuple(targets.split())
    return Lean(name, does, effect, names, route or to(names[0]), inputs, tuple(required.split()), always)


def save_answer(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    """``question`` is only read by the check that they gave it: the id names where the answer belongs."""
    return [("save_answer", {**{key: value for key, value in given(inputs).items() if key != "question"}, "human_statement": turn.message})]


# ---- routes that choose --------------------------------------------------------------------------------------------------------------------------------------------------------

def add_goal(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    """Quest keeps a length only for a goal at a clock time. A length without one is kept in the goal's words, unless they already say it."""
    values = given(inputs, when="period", time="start_time", minutes="duration_minutes", done_when="criteria")
    if DAY.fullmatch(str(values.get("period") or "")):
        values["due_date"] = values["period"]
    minutes = None if values.get("start_time") else values.pop("duration_minutes", None)
    if minutes and not re.search(rf"\b{minutes}\b", " ".join(str(values.get(key) or "") for key in ("title", "description", "criteria"))):
        values["description"] = f"{values.get('description') or ''} Takes about {minutes} minutes.".strip()
    return [("create_quest_goal", {**values, "user_asked_for_this_field": True})]


def change_goal(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs, day="due_date", time="start_time", minutes="duration_minutes", done_when="criteria")
    done = values.pop("done", None)
    calls: Routed = [("update_goal", values)] if set(values) - {"goal_id", "quest"} else []
    if done is not None or not calls:
        calls.append(("complete_goal", {**{k: v for k, v in values.items() if k in ("goal_id", "quest")}, "completed": done is None or done}))
    return calls


def change_quest(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values, how = given(inputs), str(inputs.get("how") or "")
    named = {key: values[key] for key in ("quest",) if key in values}
    said = {"user_asked_for_this_field": True, "human_statement": turn.message}
    calls: Routed = []
    for field in (f for f in QUEST_TEXT_FIELDS if f in values):
        quick, plain = f"quick_write_{field}", f"update_quest_{field}"
        if has(quick) and not (how == "merge" and has("update_quest_fields")):
            calls.append((quick, {**named, **said, "value": values[field], **({"change": how} if how else {})}))
        elif has(plain):
            calls.append((plain, {**named, **said, "value": values[field]}))
        else:
            calls.append(("update_quest_fields", {**named, **said, "fields": {field: values[field]}}))
    settings = {key: values[key] for key in SETTING_FIELDS if key in values}
    return calls + ([("update_quest_settings", {**named, **settings})] if settings else [])


def change_spec(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.pop("big", False):
        return [("change_whole_spec", given(values, change="request"))]
    if values.get("record_id") and values.get("fields"):
        return [("edit_spec_record", {**values, "human_statement": turn.message})]
    return [("apply_spec_edit", {**values, "human_statement": turn.message})]


def read_spec(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    """A search over many specifications where one is connected; else the records of the quest itself, which hold the answer when the question is about that quest."""
    values = given(inputs)
    related, words, one = values.pop("related", None), values.get("request"), values.get("id")
    if one and has("related_specs" if related else "show_spec"):
        return [("related_specs" if related else "show_spec", values)]
    if words and not one:
        search = next((name for name in ("find_specs", "search_cards_and_specs") if has(name)), "")
        if search:
            return [(search, values)]
    if values.get("intent_id") and has("intent_specs"):
        return [("intent_specs", values)]
    whole = list(values.pop("record_ids", ())) or ([one] if one else [])
    values = {key: value for key, value in values.items() if key not in ("request", "id")}
    if values.get("subject_id") and has("get_spec"):
        return [("get_spec", values)]
    return [("read_spec_records", {**values, **({"whole_record_ids": whole} if whole else {})})]


def hand_to_ai_agent(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    """Queued work, through the task list where it is for a teammate's AI, serves a goal or no queue of its own is connected."""
    values = given(inputs)
    to_the_list = values.get("assignee_user_id") or values.get("related_goal_id") and has("create_task")      # the goal it serves is only noted there, so work goes on without that list
    if has("hand_to_environment") and not to_the_list:
        return [("hand_to_environment", {key: value for key, value in values.items() if key != "related_goal_id"})]
    again = recurrence_of(values.pop("repeat", ""), values.pop("repeat_on", ()), values.get("start", ""))
    goal, brief, (day, _, clock) = values.pop("goal", ""), values.pop("brief", ""), values.pop("start", "").partition("T")
    return [("create_task", {**values, "text": f"{brief}\n\nDone when: {goal}" if brief else goal, **given({"scheduled_date": day, "scheduled_time": clock, "recurrence": again})})] if goal else []


def by(key: str, then: str, otherwise: str, **renamed: str) -> Route:
    """``then`` when the call gives ``key``, else ``otherwise``."""
    return lambda inputs, has, turn: [(then if inputs.get(key) else otherwise, given(inputs, **renamed))]


def read_asks(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    waiting_on = values.pop("waiting_on", "")
    calls = [("list_asks", values)] if waiting_on != "a person" or values.get("include_closed") else []
    return calls + ([("list_open_decisions_for_quest", {k: v for k, v in values.items() if k == "quest"})] if waiting_on != "the AI" else [])


def read_team(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.pop("ai", False):
        return [("get_team_ai_activity", {key: value for key, value in values.items() if key != "period"})]
    return [("get_team_rundown", {key: value for key, value in values.items() if key in ("person", "period", "team_id")})]


def quest_status(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    mine, period = values.pop("mine", False), values.pop("period", "")
    return [("get_my_rundown", given({"period": period}))] if mine else [("quest_status", values)]


def read_settings(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    return [("read_scheduling_links" if inputs.get("booking_links") else "read_account_settings", {})]


def set_booking_link(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.get("link"):
        return [("update_scheduling_link", values)]
    values.pop("active", None)      # a new link is on: only an existing one is turned on or off
    return [("create_scheduling_link", values)]


def read_files(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    for key, target in (("operation", "read_account_record"), ("path", "read_file"), ("pattern", "search_files")):
        if values.get(key):
            return [(target, values)]
    return [("list_sources", values)]


def send_email(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.pop("about_quest", False):
        return [("send_quest_email", values)]
    addresses = values.pop("to", None) or []
    values.pop("quest", None)
    if not addresses:      # the draft then says that ``to`` is what is missing
        return [("file_email_draft", values)]
    return [("file_email_draft", {**values, "to": address}) for address in addresses]


def mark_finding(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.get("insight"):
        return [("mark_insight_acted_on", values)]
    return [("mark_quest_investigation_item", values)]


def track_request(inputs: Dict[str, Any], has: Callable[[str], bool], turn: Turn) -> Routed:
    values = given(inputs)
    if values.get("ask"):
        return [("update_ask", values)]
    return [("record_ask", given(values, note="text") if not values.get("text") else values)]


EXPERIMENT = {"question": text("In their words."), "context": text(), "purpose": text(), "hypotheses": many("What they expect.", "object"),
              "sub_questions": many("", "object"), "assumptions": many(), "conditions": many("What makes a good day or week of it.", "object"),
              "start_date": text("YYYY-MM-DD."), "end_date": text("YYYY-MM-DD."), "linked_goal_ids": many(), "linked_collection_ids": many("Habits or logs that collect its data."),
              "research_question": text(), "owner_user_ids": many(), "reevaluate_time": text("When the trial is reevaluated."), "reevaluate_condition": text(),
              "held_fixed": many(), "in_scope": many(), "outside_scope": many(), "phase": one_of("planned", "running", "reevaluating", "ended")}

GOAL_MORE = {"done_when": text("How anyone can check it is done."), "description": text(), "parent_goal_id": text("The longer-period goal it serves."),
             "target_value": number(), "target_unit": text()}

LEAN: Tuple[Lean, ...] = (
    # ---- goals and the day
    lean("add_goal", "A new goal is on a quest, or in their days with no quest, for a day, week, month, quarter or year.", "adds", "create_quest_goal create_goal create_or_update_quest_goal", add_goal,
         "title when", title=text("Verb first, their words. Their words for when that are no clock time, as after dinner, stay in it."), when=text(WHEN), time=text(CLOCK), minutes=number("Length when placed at a time."),
         of_no_quest=flag("It is part of their life and of none of their quests, as an evening with a friend."), assignee=text("A member of the quest, by name."), spec_solution_id=text("The strategy it serves."), spec_metric_id=text(), metric_target_value=number(), **GOAL_MORE),
    lean("change_goal", "An existing goal has a new title, day, time or other detail, or is marked done or not done.", "changes", "update_goal complete_goal", change_goal,
         "goal_id", goal_id=text(ID), title=text(), day=text("YYYY-MM-DD: moves it to this day."), time=text(CLOCK), minutes=number(), done=flag(),
         period=text("To move it to a week or longer: \"this\" or \"next\" with week, month, quarter or year, or \"week of YYYY-MM-DD\"."), target_date=text("YYYY-MM-DD: a new deadline."), outcome_id=text(),
         **{key: schema for key, schema in GOAL_MORE.items() if key not in ("target_value", "target_unit")}),      # update_goal takes no target
    lean("remove_goal", "A goal is deleted.", "removes", "delete_quest_goal", required="goal_id", goal_id=text(ID)),
    lean("hand_over_goal", "An existing goal is handed to a teammate, who is told why and what to do first.", "changes", "assign_goal",
         required="goal_id assigned_to_user_id reason next_step", goal_id=text(ID), assigned_to_user_id=text("The teammate."), reason=text(), next_step=text()),
    lean("list_goals", "A quest's goals are read, with ids, days and state. A list they call by a name of its own may be a table or log they keep, with items no goal holds: read_logs too.", "reads", "list_quest_goals",
         text_contains=text("Words of the title."), due_within_days=number(), include_overdue=flag(), changed_within_days=number("Done or added lately."),
         open_only=flag("false to include done goals."), assignee_user_id=text(), spec_solution_id=text(), offset=number(), limit=number()),
    lean("read_schedule", "One day of their schedule is read, across quests, with free time and overlaps.", "reads", "get_schedule",
         day=text("today (default), tomorrow, yesterday or YYYY-MM-DD.")),
    # ---- the quest
    lean("change_quest", "A quest's own text or settings are changed.", "changes",
         " ".join(["update_quest_fields", "update_quest_settings", *(f"quick_write_{f}" for f in QUEST_TEXT_FIELDS), *(f"update_quest_{f}" for f in QUEST_TEXT_FIELDS)]),
         change_quest, outcome=text("The end state the quest reaches, one sentence."), name=text("A short label."), purpose=text("Why it matters to them."),
         current_state=text("Where they are now."), preferences=text("How to plan and do things."), acceptance_criteria=text("How they will know it is reached."),
         scope=text(), how={**one_of("add", "replace", "merge"), "description": "add to the text (default for long ones), replace it, or merge a correction."},
         timeline_days=number(), end_date=text("YYYY-MM-DD the quest should end; the start is read for you."), start_date=text("YYYY-MM-DD."), area_of_life=text()),
    lean("set_quest_state", "A whole quest is archived (out of the way, everything in it kept), brought back, or marked as reached. A quest is deleted only by the person, on its page.", "changes", "update_quest_settings",
         required="state", state={**one_of("archived", "active", "completed"), "description": "completed cannot be taken back."}),
    lean("find_quest", "A quest is found by words of its name or outcome.", "reads", "find_quest", name=text()),
    lean("propose_quest", "A new quest is put on a card for them to approve.", "adds", "propose_quest", required="outcome",
         outcome=text("One short sentence that is true once it is reached, in the present or present perfect, in their words with their numbers and days: I have run a 10 km race by June."), end_date=text(), area_of_life=text()),
    lean("add_note", "A note is saved on a quest.", "adds", "add_quest_note", required="text", text=text()),
    lean("read_notes", "A quest's newest notes are read.", "reads", "list_quest_notes", limit=number(), since_days=number()),
    lean("add_outcome", "A measurable outcome is added to a quest.", "adds", "add_quest_measurable_outcome", asked("add_quest_measurable_outcome"), "text",
         text=text(), target_value=number(), target_unit=text(), start_value=number(), final=flag("It is the quest's final outcome.")),
    lean("record_progress", "How far along a measurable outcome is gets recorded.", "changes", "update_outcome_progress", required="outcome_id progress_pct note",
         outcome_id=text(ID), progress_pct=number(), note=text(), current_value=number()),
    lean("read_outcomes", "A quest's measurable outcomes and their progress are read.", "reads", "list_quest_outcomes"),
    lean("add_strategy", "A strategy is added to a quest.", "adds", "add_quest_strategy", asked("add_quest_strategy"), "title",
         title=text(), approach=text(), purpose=text(), description=text(), problem_ids=many()),
    lean("remember_preference", "A lasting preference or rule about how to plan or do things is kept, or how they want to be answered. A complaint about a reply, such as that it was too long, asks for that, and so does a number of words worked out from it. What they bound to this chat or this once is not kept: it holds because they said it here.", "adds", "remember_preference", required="text",
         text=text("In their words. About replies: with a measure, such as: At most 45 words. One idea at a time."), about=one_of("quest", "schedule", "replies"), replace=flag("true only when they ask to replace what is saved.")),
    # ---- habits and logs
    lean("add_habit", "A new recurring habit is on a quest.", "adds", "create_quest_habit", asked("create_quest_habit", minutes="duration"), "name",
         name=text("Verb first, with the smallest amount that counts. Their words for when that are no clock time stay in it."), frequency=one_of("daily", "weekly", "monthly", "quarterly", "yearly"),
         days=many("Weekdays, like Mon."), time=text(CLOCK), minutes=number(), description=text(), linked_goal_id=text(), start_date=text("YYYY-MM-DD."),
         strategy_id=text()),
    lean("change_habit", "A habit they have gets new minutes, days, time, frequency or name.", "changes", "update_quest_habit",
         lambda inputs, has, turn: [("update_quest_habit", given(inputs, minutes="duration"))], "habit",
         habit=text("Its name, their words."), minutes=number(), days=many("Weekdays."), time=text(CLOCK), frequency=text(), cue=text("What it follows."), new_name=text()),
    lean("add_log_entry", "An entry is logged in a log, tracker or journal, or a habit is ticked for a day. A file of past entries (CSV, JSON) they import "
         "themselves on the Collections screen with Import: read quest_guide, which gives the button, and say that.", "adds", "add_collection_entry",
         required="collection", collection=text("The log's or habit's name."), values=record("Field name to value, only what they said."), date=text("YYYY-MM-DD, default today."),
         status=one_of("done", "partly", "skipped"), minutes=number()),
    lean("change_log_entry", "An entry already logged is corrected.", "changes", "update_collection_entry", required="collection",
         collection=text(), date=text("The entry's day."), where=record("Field name to a value it holds now."), values=record("Field name to new value."),
         status=one_of("done", "partly", "skipped")),
    lean("remove_log_entry", "One entry of a log is deleted, with undo.", "changes", "remove_collection_entry", required="collection",
         collection=text(), date=text("The entry's day."), where=record("Field name to a value it holds.")),
    lean("add_log_field", "A field is added to a log or tracker.", "adds", "add_collection_field", required="collection name",
         collection=text(), name=text(), type=text(), options=many(), rating_max=number()),
    lean("remove_log_field", "A field just added, still empty, is removed.", "removes", "remove_collection_field", required="collection field",
         collection=text(), field=text()),
    lean("read_logs", "A log, habit, table or tracker is read with its totals; with no name, everything a quest logs.", "reads", "read_collection quest_records",
         by("collection", "read_collection", "quest_records"), collection=text(), from_date=text(), to_date=text(), field=text(), value=text(), limit=number(),
         quest_logs=text("The quest whose log, by name.")),
    # ---- where things stand
    lean("quest_status", "How a quest or every quest is going is read: open, done, overdue, newest notes and logs; with mine, what they are responsible for and due across quests.", "reads",
         "quest_status get_my_rundown", quest_status, all_quests=flag(), mine=flag(), period=one_of("day", "week", "month", "quarter", "year")),
    lean("recommend_next", "What to do next is worked out from goals, due days and notes.", "reads", "recommend_next", all_quests=flag(),
         finished=text("What their message says they just finished, their words: the records may still list it as open.")),
    # ---- people and their answers
    lean("ask_person", "A question, approval or action is raised with a person in their asks.", "adds", "create_decision", required="summary",
         summary=text("All they need to act without asking back."), assignee=text("The teammate, as named."), kind=one_of("approve", "choose", "answer", "do"),
         review_url=text(), severity=one_of("medium", "high"), saves_to=record(), blocked_goal_id=text("A goal stuck on this."), block_type=text(), block_reason=text(),
         ask_again=flag()),
    lean("read_asks", "What is waiting on people, and what people asked of the AI, are read; include_closed adds finished and declined ones.", "reads", "list_asks list_open_decisions_for_quest", read_asks,
         waiting_on=one_of("a person", "the AI"), include_closed=flag()),
    lean("read_team", "Their team is read: who is on it, with roles, and what each works on; with ai, what its people asked the AI and its AI tasks. "
         "The text of somebody else's daily reflection, and logs of their own, are private to them, so no read gives them: say that, and that they can be asked, or that notes "
         "they kept from it stand on a quest both share.", "reads",
         "get_team_rundown get_team_ai_activity", read_team, always="The text of somebody else's daily reflection, and logs of their own, are private to them, so no read gives them; they can be asked, or notes they kept from it stand on a quest both share.", person=text(), period=one_of("day", "week", "month", "quarter", "year"), ai=flag(), topic=text(), days=number(),
         team_id=text("Only when the read asks which team.")),
    lean("read_ai_tasks", "This conversation's AI tasks that are running or waiting are read, with their status.", "reads", "list_running_tasks"),
    lean("track_request", "A request someone made of the AI is recorded, or its state is updated.", "changes", "record_ask update_ask", track_request,
         text=text("A new request."), ask=text("An existing one's key."), author=text(), kind=text(), state=text(), note=text(), question=text()),
    lean("send_email", "An email is drafted for their approval, or sent about a quest once they approve.", "sends", "file_email_draft send_quest_email", send_email,
         "subject body", to=many("Addresses."), subject=text(), body=text(), cc=many(), about_quest=flag("Send from the quest.")),
    lean("block_calendar_time", "A calendar block is put up for their approval.", "adds", "propose_calendar_block", required="title start end",
         title=text(), start=text("ISO date-time, their time."), end=text("ISO date-time."), calendar=text("Only if they named one.")),
    lean("add_workflow", "A workflow of steps for people or AI, or a person's recurring reminder, is created. Work an AI does every week is hand_to_ai_agent.", "adds", "create_quest_workflow", required="title steps",
         title=text(), steps=many("In order, each: title, instructions, repeat (daily, weekly, monthly), by_weekday (0 Monday to 6 Sunday), and a person's assignee, starts_at and ends_at, or an AI rep's rep_id and run_at.", "object"),
         chain=flag("Arrows between steps."), status=one_of("draft")),
    lean("read_workflows", "A quest's workflow steps, their owners and due times are read.", "reads", "list_quest_workflows",
         text_contains=text(), assignee=text(), status=text(), open_only=flag(), offset=number(), limit=number()),
    # ---- experiments and research
    lean("add_experiment", "A new experiment, a question they test in their own life, is on a quest.", "adds", "create_quest_experiment", asked("create_quest_experiment"),
         "question", **EXPERIMENT),
    lean("change_experiment", "An experiment is edited, re-dated, concluded or reopened.", "changes", "update_quest_experiment", asked("update_quest_experiment"),
         "research_question_id", research_question_id=text(ID), status=one_of("open", "experimenting", "concluded"), conclusion=text(),
         confirm_default=flag("Editing the quest's own default question."), note_for_reevaluation=text("A thought to weigh at the reevaluation."),
         reevaluation=record("learned, changed, decision."), person_chose_to_reopen=flag("They said to change what is held fixed."), **EXPERIMENT),
    lean("delete_experiment", "An experiment is permanently deleted.", "removes", "delete_quest_experiment", asked("delete_quest_experiment"), "research_question_id",
         research_question_id=text(ID), confirm_delete=flag()),
    lean("list_experiments", "A quest's experiments are read, with ids, status and conclusions.", "reads", "find_quest_experiments", query=text(), limit=number()),
    lean("research", "Research on a question is looked up, graded and recorded on the quest.", "changes", "investigate_for_quest", required="question informs",
         question=text("One sentence."), informs=one_of("quest_decision", "experiment_question", "person_asked_for_research", "none"), decision=text("What it informs."),
         size=one_of("quick", "standard", "full"), person_asked_for_full_investigation=flag(), research_question_id=text(), goal_id=text(), look_again=flag()),
    lean("read_insights", "The insights people saved and tagged to a quest are read, with whose each is.", "reads", "quest_insights", limit=number()),
    lean("read_investigations", "What was already looked into on a quest is listed.", "reads", "find_earlier_quest_investigations",
         solution_id=text("A strategy's id."), research_question_id=text()),
    lean("mark_finding", "What a finding or insight changed, or why it changed nothing, is recorded.", "changes", "mark_quest_investigation_item mark_insight_acted_on",
         mark_finding, investigation_id=text(), item_id=text(), applied=flag(), what=text(), reason=text(), kind=text(), record_id=text(), insight=text(), note=text()),
    lean("search_literature", "Scientific papers on a question are searched.", "reads", "search_scientific_literature", required="query", query=text()),
    lean("read_metric", "A metric's questions, scales, recent values and evidence are read.", "reads", "get_metric_card", required="collection_id", collection_id=text()),
    lean("propose_metric_value", "A value for a metric is proposed for them to confirm.", "adds", "propose_metric_value", required="collection_id values evidence",
         collection_id=text(), values=record(), evidence=many("", "object"), confidence=number(), confidence_reason=text(), could_not_see=text(), period_start=text(),
         note=text()),
    # ---- the specification
    lean("read_spec", "A specification (problems, ideals, solutions, metrics) is read or searched.", "reads",
         "read_spec_records get_spec find_specs show_spec related_specs intent_specs search_cards_and_specs", read_spec,
         request=text("Words to search for."), id=text("One record to show."), related=flag("With id: what relates to it."), record_ids=many("Records to read whole."),
         intent_id=text(), subject_type=text(), subject_id=text()),
    lean("change_spec", "A quest's specification is changed.", "changes", "apply_spec_edit edit_spec_record change_whole_spec", change_spec, "change",
         change=text("Everything they ask, their words."), big=flag("More than two records: prepared whole for approval."), record_id=text("One record, with fields."),
         fields=record(), subject_type=text(), subject_id=text(), expected_revision=number()),
    lean("refresh_spec", "A specification is read again and brought up to date.", "changes", "refresh_spec", required="subject_type subject_id",
         subject_type=text(), subject_id=text(), reason=text(), force=flag()),
    lean("read_open_questions", "What their solutions ask is read, with the answer kept for each.", "reads", "read_open_questions"),
    lean("save_answer", "What they say about a question one of their solutions asks is kept as their answer to it, or replaces the one kept; saying it is asking for it, also in passing, beside a question, or when it answers only a part (a time and no place).",
         "changes", "save_answer", save_answer, required="question_id question answer",
         question_id=text("In the square brackets before the question."), question=text("The question, as written."), answer=text("Their answer in their words, whole when read alone, without what only leads up to it (\"actually\", a reason, an aside), and nothing that answers another question. Only what they said: no remark of yours, such as that a part is missing.")),
    lean("suggest_answer", "The answer you recommend to a question one of their solutions asks is put before them for their yes, also where they only gave a part of it.", "changes", "suggest_answer",
         required="question_id question answer", question_id=text("In the square brackets before the question."), question=text("The question, as written."),
         answer=text("The whole answer, short, as they would say it, with every part the question asks for.")),
    lean("place_quest", "A quest is moved under an intent, owner or place.", "changes", "place_quest", intent_id=text(), implementation_id=text(), owner_type=text(),
         owner_id=text()),
    lean("add_sub_intent", "A sub-intent is created under an intent.", "adds", "create_sub_intent", required="record_id name opportunity",
         record_id=text(), name=text(), opportunity=text(), vision_statement=text(), reveal=text()),
    lean("list_intents", "Intents are listed.", "reads", "list_intents", owner_type=text(), owner_id=text()),
    # ---- the account
    lean("read_settings", "Their account settings, or their booking links, are read.", "reads", "read_account_settings read_scheduling_links", read_settings,
         booking_links=flag()),
    lean("change_setting", "A safe account setting (notifications, time zone, language, appearance) is changed.", "changes", "change_account_setting",
         required="setting value", setting=text(), value=text()),
    lean("set_booking_link", "A booking link others book time through is made or changed.", "changes", "update_scheduling_link create_scheduling_link", set_booking_link,
         link=text("The link to change; left out for a new one."), title=text(), duration_minutes=number(), days=many(), start=text(CLOCK), end=text(CLOCK),
         description=text(), active=text("on or off")),
    # ---- reading around
    lean("search_my_records", "Their notes and context cards are searched.", "reads", "search_my_records", required="query", query=text()),
    lean("read_card", "One context card a search named is read whole.", "reads", "read_card", required="card_id", card_id=text()),
    lean("read_files", "Files and connected records are searched, listed or read. A file on their own computer is out of reach unless that computer is connected, by running Quest AI Runner on it: tell them that as the reason, and that attaching the file here or pasting its content works now.", "reads", "read_file search_files list_sources read_account_record", read_files,
         path=text("A file to read."), pattern=text("What to search files for."), scope=text(), start_line=number(), end_line=number(), heading=text(), name=text("A source to describe."),
         operation=text("A named read of a source."), args=record()),
    lean("web_search", "The public web is searched.", "reads", "web_search", required="query", query=text()),
    lean("read_web_page", "One public web page is read.", "reads", "read_web_page", required="url", url=text(), focus=text()),
    lean("quest_guide", "Quest's documentation is read: how to do something in Quest and what it can do.", "reads", "quest_guide", required="question", question=text()),
    lean("read_guidance", "The assistant's own guidance is listed or read.", "reads", "read_guidance", guidance_id=text()),
    lean("take_in_words", "Something new they want, or a solution they want to apply, said openly, is taken in for them to check.", "changes", "take_in_words",
         new=flag("It is a new quest of its own.")),
    lean("work_through_records", "Many of their records are worked through at once while they wait, when no other operation can. It keeps no script or file: hand_to_ai_agent makes those.",
         "hands_on", "hand_to_deep_worker", required="goal", goal=text(), brief=text()),
    lean("hand_to_ai_agent", "A task for an AI agent: it does a piece of work in the background, now, from the time they say or every week, and reports back here. It drafts, writes and runs code "
         "or a script, makes or exports a file, researches in depth, uses their own files or apps.", "hands_on", "hand_to_environment create_task", hand_to_ai_agent, "goal",
         goal=text("What is true when it is done, told to them (\u201cyour spending is totaled\u201d), with the names, dates and limits they gave."),
         brief=text("What they said that the agent needs. Of the quest, only what you have read in its records now: a date or plan in its current state may have been overtaken."),
         start=text("YYYY-MM-DD or YYYY-MM-DDTHH:MM, when they say a later start; of repeated work, the first time."),
         repeat=one_of("daily", "weekly", "monthly"), repeat_on=many("Weekdays, like Mon, of weekly work on other days than its start."), assignee_user_id=text("A teammate whose AI does it."), related_goal_id=text("The goal it serves.")),
)

#: Declared operations that are no tool of the flow: the undo of one change (``undo_last_change`` runs the calls a change recorded) and what only a scheduled run asks for.
NOT_OFFERED = frozenset(("record_metric_result", "undo_spec_change", "revert_account_setting", "revert_collection_entry", "revert_quest_habit",
                         "revert_quest_settings", "revert_quest_text", "revert_scheduling_link", "take_back_answer"))


#: What the AI may put on the card under its reply unasked: the plan of the person's days, whose values they can change there before anything is made.
PROPOSABLE = frozenset(("add_goal", "change_goal", "add_habit", "change_habit", "suggest_answer"))


class LeanOperations(SystemOperating):
    """``QuestOperations`` offered as ``LEAN``. A call by a declared operation's own name, as a button under a reply makes it, is carried out as before."""

    def __init__(self, quest: QuestOperations, done_before: Sequence[Tuple[str, Mapping[str, Any]]] = (),
                 last_change: Optional[Tuple[str, Sequence[Mapping[str, Any]]]] = None):
        self.quest, self.done_before, self.last_change = quest, tuple(done_before), last_change
        self.by_name = {entry.name: entry for entry in LEAN}

    def __getattr__(self, name: str) -> Any:      # ``waiting``, ``turn`` and ``means`` are the wrapped system's
        return getattr(self.quest, name)

    def has(self, target: str) -> bool:
        entry = self.quest.entries().get(target)
        return entry is not None and entry.operation.open

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        declared = {operation.name: operation for operation in self.quest.offered(request, person, subject)}
        entries = self.quest.entries()
        found = []
        for entry in LEAN:
            there = [declared[name] for name in entry.targets if name in declared]
            if not there:
                continue
            open_ones = [operation for operation in there if operation.open]
            properties = dict(entry.inputs)
            if any(entries[operation.name].takes_quest for operation in there) and "quest_logs" not in properties:
                properties["quest"] = {**QUEST_INPUT, "description": "A quest's name, when not the open one."}
            schema = {"type": "object", "properties": properties, "required": list(entry.required)}
            found.append(Operation(entry.name, entry.does, always=entry.always, inputs=schema, effect=entry.effect, open=bool(open_ones),
                                   closed_because="" if open_ones else there[0].closed_because, places=("quest",) if "quest" in properties else (), finds=entry.name in FINDING, explains_itself=entry.name == "quest_guide",
                                   proposable=self.quest.turn.cards and entry.name in PROPOSABLE,
                                   ends_only_talk=any(operation.ends_only_talk for operation in there)))
        covered = {target for entry in LEAN for target in entry.targets} | NOT_OFFERED | set(self.by_name)
        found += [operation for name, operation in declared.items() if name not in covered]      # one a deployment added
        if self.last_change:
            found.append(Operation(UNDO, f"The last change is taken back. {self.last_change[0]}", effect="changes"))
        return tuple(found)

    def routed(self, name: str, inputs: Mapping[str, Any]) -> Optional[Routed]:
        entry = self.by_name.get(name)
        return None if entry is None else entry.route(dict(inputs or {}), self.has, self.quest.turn)

    def standards(self, name: str, inputs: Mapping[str, Any]) -> Sequence[Mapping[str, Any]]:
        """How the texts this call writes are written well, for the flow to judge with the asking; nothing for a call that writes none."""
        return standards_for(name, inputs)

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        return self.through(self.quest.carry_out, name, inputs, person, subject)

    def hold(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        return self.through(self.quest.hold, name, inputs, person, subject)

    def through(self, act: Callable[..., Receipt], name: str, inputs: Mapping[str, Any], person: str, subject: str) -> Receipt:
        if name == UNDO and self.last_change:
            calls = [(str(step["call"]), dict(step["arguments"])) for step in self.last_change[1]]
            back = together(name, "changes", [self.quest.take_back(call, given_, person, subject) for call, given_ in calls])      # their own undo
            return replace(back, said=f"That is taken back. {self.last_change[0]}") if back.state == "done" else back
        calls = self.routed(name, inputs)
        if calls is None:
            return act(name, inputs, person, subject)
        effect = self.by_name[name].effect
        if effect != "reads" and name not in RECEIPT_DRAWN and calls and all(was_done(call, given_, self.done_before) for call, given_ in calls):
            return Receipt(name, "refused", effect, why="it was done before the request stopped, so it is not done again")
        if not calls:
            return Receipt(name, "refused", effect, missing=tuple(self.by_name[name].required) or ("what to change",), why="nothing to change was given")
        return together(name, effect, [act(call, given_, person, subject) for call, given_ in calls])


def was_done(call: str, inputs: Mapping[str, Any], done: Sequence[Tuple[str, Mapping[str, Any]]]) -> bool:
    values = {key: value for key, value in inputs.items() if key not in ("quest", "user_asked_for_this_field", "human_statement")}
    return bool(values) and any(call == made and all(held.get(key) == value for key, value in values.items()) for made, held in done)


def together(name: str, effect: str, receipts: Sequence[Receipt]) -> Receipt:
    """The receipts of the calls one operation became, as that operation's one receipt. Where one did not go as asked, the state is its, and both are said."""
    if len(receipts) == 1:
        return replace(receipts[0], operation=name)
    worst = next((r for r in receipts if r.state not in SUCCEEDED), receipts[0])
    said = " ".join(r.said for r in receipts if r.said)
    why = " ".join(r.why for r in receipts if r.why)
    if effect != "reads" and worst.state not in SUCCEEDED and said:
        why = f"{why} Done all the same: {said}"
    return replace(worst, operation=name, said=said, why=why or ("it could not be done" if worst.state not in SUCCEEDED else ""),
                   passages=tuple(p for r in receipts for p in r.passages), total=None, open_to_all=all(r.open_to_all for r in receipts),
                   missing=tuple(m for r in receipts for m in r.missing))

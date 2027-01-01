"""What each of Quest's changes leaves so, in a sentence a person reads, and what it was for when it did not happen.

Role: one row per writing operation, filled from the call's inputs and the result's data, never from a text that holds ids or instructions to a model."""
from __future__ import annotations

import re
from typing import Any, Mapping, Tuple

ID_TOKEN = re.compile(r"\b(?:quest|goal|task|dec|decision|conv|user|team|int|habit|entry)_[A-Za-z0-9]*\d[A-Za-z0-9_]*\b|\b[0-9a-f]{24}\b")
SHOWN_CHARS = 200

#: operation -> (what is now so, what was to be done). A name in braces is an input, or ``quest``, or ``goal`` (the goal's title).
SENTENCES: Mapping[str, Tuple[str, str]] = {
    "add_quest_note": ("Your note \u201c{text}\u201d is saved on {quest}", "save the note \u201c{text}\u201d on {quest}"),
    "update_quest_settings": ("The settings of {quest} are changed", "change the settings of {quest}"),
    "send_quest_email": ("The email \u201c{subject}\u201d is sent about {quest}", "send the email \u201c{subject}\u201d about {quest}"),
    "file_email_draft": ("The draft \u201c{subject}\u201d to {to} is filed", "send the email \u201c{subject}\u201d to {to}"),
    "add_quest_measurable_outcome": ("\u201c{text}\u201d is a measurable outcome of {quest}", "add the measurable outcome \u201c{text}\u201d to {quest}"),
    "create_quest_goal": ("The {period} goal \u201c{title}\u201d is on {quest}", "create the goal \u201c{title}\u201d on {quest}"),
    "create_goal": ("The {period} goal \u201c{title}\u201d is on {quest}", "create the goal \u201c{title}\u201d on {quest}"),
    "create_or_update_quest_goal": ("The goal \u201c{title}\u201d is saved on {quest}", "save the goal \u201c{title}\u201d on {quest}"),
    "add_quest_strategy": ("The strategy \u201c{title}\u201d is on {quest}", "add the strategy \u201c{title}\u201d to {quest}"),
    "create_quest_habit": ("The habit \u201c{name}\u201d is on {quest}{rhythm}", "create the habit \u201c{name}\u201d on {quest}"),
    "create_decision": ("The question \u201c{summary}\u201d is waiting for its owner to answer", "ask a person \u201c{summary}\u201d"),
    "record_ask": ("The request \u201c{text}\u201d is recorded on {quest}", "record the request \u201c{text}\u201d on {quest}"),
    "update_ask": ("The request \u201c{ask}\u201d on {quest} is updated", "update the request \u201c{ask}\u201d on {quest}"),
    "mark_insight_acted_on": ("The insight is marked as acted on: {note}", "mark the insight as acted on"),
    "update_outcome_progress": ("The outcome on {quest} stands at {progress_pct}%: {note}", "record {progress_pct}% on an outcome of {quest}"),
    "create_task": ("A task is queued on {quest} and has not run yet: {text}", "queue the task \u201c{text}\u201d"),
    "queue_tasks_in_order": ("These tasks are queued: {steps}", "queue these tasks in order: {steps}"),
    "assign_goal": ("{goal} is handed to the person you named, with the next step \u201c{next_step}\u201d", "hand over {goal}"),
    "update_goal": ("{goal} is updated", "update {goal}"),
    "complete_goal": ("{goal} is marked {done_word}", "mark {goal} {done_word}"),
    "delete_quest_goal": ("{goal} is removed", "remove {goal}"),
    "create_quest_workflow": ("The workflow \u201c{title}\u201d is on {quest}", "create the workflow \u201c{title}\u201d on {quest}"),
    "create_quest_experiment": ("The experiment \u201c{question}\u201d is on {quest}", "create the experiment \u201c{question}\u201d on {quest}"),
    "update_quest_experiment": ("The experiment on {quest} is updated", "update the experiment on {quest}"),
    "delete_quest_experiment": ("The experiment on {quest} is deleted", "delete the experiment on {quest}"),
    "investigate_for_quest": ("The question \u201c{question}\u201d is investigated for {quest}", "investigate \u201c{question}\u201d for {quest}"),
    "mark_quest_investigation_item": ("The finding is marked on {quest}", "mark the finding on {quest}"),
    "refresh_spec": ("The specification you asked about is refreshed", "refresh that specification"),
    "edit_spec_record": ("The specification entry is changed", "change that specification entry"),
    "apply_spec_edit": ("The specification of {quest} is changed", "change the specification of {quest}"),
    "suggest_answer": ("\u201c{answer}\u201d is kept as your answer to \u201c{question}\u201d", "keep \u201c{answer}\u201d as your answer to \u201c{question}\u201d"),
    "place_quest": ("{quest} is moved to the place you chose", "move {quest}"),
    "create_sub_intent": ("The sub-intent \u201c{name}\u201d is created", "create the sub-intent \u201c{name}\u201d"),
    "propose_metric_value": ("The value is recorded for the metric", "record a value for the metric"),
    "propose_quest": ("Your new quest is on an approval card: {outcome}", "create a new quest, \u201c{outcome}\u201d"),
    "update_quest_habit": ("The habit \u201c{habit}\u201d is changed", "change the habit \u201c{habit}\u201d"),
}
QUEST_FIELDS = ("outcome", "name", "purpose", "current_state", "preferences", "acceptance_criteria", "scope")
for name in QUEST_FIELDS:
    words = name.replace("_", " ")
    SENTENCES = {**SENTENCES, f"update_quest_{name}": (f"The {words} of {{quest}} now reads \u201c{{value}}\u201d", f"change the {words} of {{quest}} to \u201c{{value}}\u201d")}
SENTENCES = {**SENTENCES, "update_quest_fields": ("On {quest}, {fields_now}", "change {fields_aim} of {quest}")}
for name in QUEST_FIELDS:      # the quick writes may add to a text or replace it, so neither claims what the whole field now reads
    words = name.replace("_", " ")
    SENTENCES = {**SENTENCES, f"quick_write_{name}": (f"The {words} of {{quest}} is updated: \u201c{{value}}\u201d", f"write \u201c{{value}}\u201d in the {words} of {{quest}}")}

#: These tools already answer with a sentence that names what is now so and holds no id (records, settings, booking links, habits).
OWN_WORDS = frozenset(("add_collection_entry", "update_collection_entry", "remove_collection_entry", "add_collection_field", "change_account_setting", "remember_preference",
                       "update_quest_settings", "update_quest_habit", "create_scheduling_link", "update_scheduling_link", "propose_quest",
                       "revert_collection_entry", "remove_collection_field", "revert_account_setting", "revert_scheduling_link", "revert_quest_settings",
                       "revert_quest_habit", "message_running_task", "cancel_queued_task", "propose_quest_improvement", "revert_quest_text", "save_answer", "take_back_answer", *(f"quick_write_{name}" for name in QUEST_FIELDS)))


def plain(text: Any) -> str:  # standards-waive: logic-in-its-layer hides the id shapes Quest makes, listed in ID_TOKEN
    """One line with no id in it."""
    return " ".join(ID_TOKEN.sub("(one of them)", str(text or "")).split())


def shown(value: Any) -> str:
    """A value as it stands in a sentence."""
    text = ", ".join(str(v) for v in value) if isinstance(value, (list, tuple)) else str(value)
    text = plain(text).rstrip(".")
    return text if len(text) <= SHOWN_CHARS else text[:SHOWN_CHARS].rstrip() + "..."


def sentence(text: str) -> str:
    """``text`` as a whole sentence."""
    text = text.strip()
    if not text:
        return ""
    text = text[0].upper() + text[1:]
    return text if text.endswith((".", "?", "!", ".\u201d", "?\u201d")) else text + "."


EVERY = {"daily": "every day", "weekly": "every week", "monthly": "every month", "quarterly": "every quarter", "yearly": "every year"}


def rhythm_of(inputs: Mapping[str, Any]) -> str:
    """How often, when and how long a habit is, as it ends its sentence: only what the call gave, so that the person sees what was understood."""
    days = inputs.get("days")
    named = ", ".join(str(day) for day in days) if isinstance(days, (list, tuple)) else str(days or "")
    often = f"every week on {named}" if named else EVERY.get(str(inputs.get("frequency") or "").lower(), "")
    minutes = str(inputs.get("duration") or "")
    parts = (often, f"at {inputs['time']}" if inputs.get("time") else "", f"for {minutes} minutes" if minutes.isdigit() else "")
    said = " ".join(part for part in parts if part)
    return f", {said}" if said else ""


STEP_CHARS = 90
AFTER_WORDS = {"not_met": "only if something in {0} does not succeed", "always": "after {0}, however it ends"}


def steps_in_words(steps: Any) -> str:
    """Numbered tasks by name, each saying what it waits for. With no ``needs`` on any step they run one after another."""
    rows = [step for step in steps if isinstance(step, Mapping)]
    chain = not any("needs" in row for row in rows)
    found = []
    for number, row in enumerate(rows, 1):
        name = re.split(r"(?<=[.!?])\s", plain(row.get("task")))[0].rstrip(".")
        name = name if len(name) <= STEP_CHARS else name[:STEP_CHARS].rsplit(" ", 1)[0] + "..."
        needs = ([number - 1] if number > 1 else []) if chain else list(row.get("needs") or ())
        before = " and ".join(f"task {need}" for need in needs)
        waits = AFTER_WORDS.get(str(row.get("when")), "after {0} succeeds" if len(needs) == 1 else "after {0} succeed").format(before) if needs else "starts without waiting"
        found.append(f"{number}. {name} ({waits})")
    return "; ".join(found)


def values_of(inputs: Mapping[str, Any], data: Any, quest: str) -> dict:
    """What a sentence may name: the call's inputs without its ids, the quest, and the goal's title where the result gives it."""
    values = {key: shown(value) for key, value in inputs.items() if not key.endswith("_id") and value not in (None, "")}
    if isinstance(inputs.get("steps"), list) and inputs["steps"]:
        values["steps"] = steps_in_words(inputs["steps"])
    row = data if isinstance(data, Mapping) else {}
    row = row.get("goal") if isinstance(row.get("goal"), Mapping) else row
    title = str(row.get("title") or row.get("name") or "").strip()
    done = str(inputs.get("completed", True)).lower() not in ("false", "0", "no")
    values.update(quest=quest, goal=f"the goal \u201c{shown(title)}\u201d" if title else "the goal you named", done_word="done" if done else "not done")
    values.setdefault("period", "new")
    values["rhythm"] = rhythm_of(inputs)
    fields = inputs.get("fields")
    if isinstance(fields, Mapping) and fields:
        words = {str(field).replace("_", " "): shown(value) for field, value in fields.items()}
        values.update(fields_now=" and ".join(f"the {field} now reads \u201c{value}\u201d" for field, value in words.items()),
                      fields_aim=" and ".join(f"the {field}" for field in words))
    return values


def otherwise(name: str, values: Mapping[str, Any]) -> Tuple[str, str]:
    """The sentences for an operation with no row, such as one a deployment added: what it was given. Its name is ours, never a word a person reads."""
    given = "; ".join(f"{key.replace('_', ' ')}: {value}" for key, value in values.items() if key not in ("quest", "goal", "done_word", "period", "rhythm"))
    given = f" ({given})" if given else ""
    return f"A change was made{given}", f"make a change{given}"


def sentences_for(name: str, values: Mapping[str, Any]) -> Tuple[str, str]:
    """``(what is now so, what was to be done)`` for one call of ``name``."""
    fallback = otherwise(name, values)
    found = []
    for template, spare in zip(SENTENCES.get(name, fallback), fallback):
        try:
            found.append(template.format_map(values) if name in SENTENCES else template)
        except (KeyError, IndexError):
            found.append(spare)
    return sentence(found[0]), found[1]

"""A call that waits for the person's yes: the words they are shown, and the call handed to the host to keep.

Role: the host stores what is handed to it and carries it out once after a yes (``quest_operations.carry_out_approved``). The words name what each input points to,
so nobody is asked to approve something known only by its id; a call that cannot be named this way is not filed."""
from __future__ import annotations

from datetime import timedelta
from typing import Any, List, Mapping, Optional

from hubofhubs.api import Receipt

from quest_ai_runner.body.hands.quest_operations.tools_quest_records import pick, quest_day, quest_of_person

from quest_ai_runner.body.hands.system_operations.entries import Call, Entry, Held, Means
from quest_ai_runner.body.hands.system_operations.sentences import ID_TOKEN, sentences_for, values_of
from quest_ai_runner.body.hands.system_operations.which_quest import name_of

#: Inputs that only say the person asked or confirmed. Their yes settles them, so they are neither shown nor kept.
ASKED_FLAGS = ("user_asked_for_this_field", "confirm_delete")
#: id input -> (the client read that lists what it can point to, whether that read is per quest, what it is called).
NAMED_BY = {"goal_id": ("list_quest_goals", True, "Goal"), "research_question_id": ("list_experiments", True, "Experiment"),
            "link_id": ("list_scheduling_links", False, "Booking link"), "collection_id": ("list_collections", False, "Collection")}
ROW_IDS = ("id", "research_question_id", "goal_id", "link_id", "collection_id")
ROW_NAMES = ("title", "name", "question", "slug")
#: Quests searched for a goal that is not on the quest the chat is on.
SEARCHED_QUESTS = 10
NOT_NAMED = "it can't be said which one this would be, so it was not put up for your yes. Name it, or do it in the app"
NOT_FILED = "it could not be put up for your yes, so nothing was done. Do it in the app"
WAITS = "It waits for your yes {where}, and nothing has happened yet. What you are asked: "


def rows_in(found: Any) -> List[Mapping[str, Any]]:
    """Every record in a read's payload, however it is grouped."""
    if isinstance(found, Mapping):
        if any(key in found for key in ROW_IDS):
            return [found]
        return [row for value in found.values() for row in rows_in(value)]
    return [row for value in found for row in rows_in(value)] if isinstance(found, (list, tuple)) else []


def name_in(rows: List[Mapping[str, Any]], wanted: str) -> str:
    for row in rows:
        if any(str(row.get(key) or "") == wanted for key in ROW_IDS):
            return next((str(row[key]).strip() for key in ROW_NAMES if row.get(key)), "")
    return ""


def record_name(client: Any, call: Call, key: str, wanted: str) -> str:
    """The name of the record ``wanted`` that the input ``key`` points to, empty when it cannot be read."""
    read, per_quest, _ = NAMED_BY[key]
    if not per_quest:
        return name_in(rows_in(getattr(client, read)()), wanted)
    first = call.quest_id or call.subject
    others = [q.quest_id for q in (call.quests() or ())[:SEARCHED_QUESTS] if q.quest_id != first]
    for quest_id in ([first] if first else []) + others:
        found = name_in(rows_in(getattr(client, read)(quest_id)), wanted)
        if found:
            return found
    return ""


def person_name(client: Any, call: Call, value: str) -> str:
    """A person as they are known on the quest. A name or an address is shown as given; an id nobody is known by gives nothing."""
    quest_id = call.quest_id or call.subject
    for row in (client.list_assignable_members(quest_id) if quest_id else ()) or ():
        if value in (str(row.get("user_id") or ""), str(row.get("id") or "")):
            return str(row.get("name") or row.get("display_name") or row.get("email") or "")
    return "" if ID_TOKEN.search(value) else value


def label_of(key: str) -> str:
    return key.replace("_", " ").capitalize()


def end_date_line(client: Any, call: Call, inputs: Mapping[str, Any]) -> str:
    """A new timeline as the day the quest would end: the person asked about a date, not a number of days. Empty when no start is known."""
    quest_id = call.quest_id or call.subject
    try:
        days = int(float(str(inputs.get("timeline_days")).split()[0]))
        quest = quest_of_person(client, quest_id)
        begins = quest_day(inputs.get("start_date") or pick(quest, "start_date", "startDate") or pick(quest, "created_at", "createdAt"))
        ends = begins + timedelta(days=days)
    except Exception:      # noqa: BLE001  without a readable start, the number of days is all that can truly be said
        return ""
    return f"End date: {ends.strftime('%B %d, %Y').replace(' 0', ' ')} (the timeline becomes {days} days)"


def lines_of(client: Any, call: Call, inputs: Mapping[str, Any], people: tuple, indent: str = "") -> Optional[List[str]]:
    """One line for each thing the call was given, in full. None when an id in it cannot be named."""
    lines: List[str] = []
    for key, value in inputs.items():
        if value in (None, "", [], {}) or key in ASKED_FLAGS or key in ("quest", "quest_id", "of_no_quest") or (key == "question_id" and inputs.get("question")):
            continue
        many = value if isinstance(value, (list, tuple)) else [value]
        ending = end_date_line(client, call, inputs) if key == "timeline_days" else ""
        if key == "end_date" and quest_day(value):
            ending = f"End date: {quest_day(value).strftime('%B %d, %Y').replace(' 0', ' ')}"
        if ending:
            lines.append(f"{indent}{ending}")
        elif key in people:
            names = [person_name(client, call, str(v)) for v in many]
            if not all(names):
                return None
            lines.append(f"{indent}Who: {', '.join(names)}")
        elif key.endswith("_id"):
            found = record_name(client, call, key, str(value)) if key in NAMED_BY else ""
            if not found:
                return None
            lines.append(f"{indent}{NAMED_BY[key][2]}: {found}")
        elif isinstance(value, Mapping) or any(isinstance(v, Mapping) for v in many):
            lines.append(f"{indent}{label_of(key)}:")
            for part in many:
                inner = lines_of(client, call, part if isinstance(part, Mapping) else {key: part}, people, indent + "  ")
                if inner is None:
                    return None
                lines += inner
        else:
            lines.append(f"{indent}{label_of(key)}: {', '.join(str(v) for v in many)}")
    return lines


def words_for(means: Means, name: str, call: Call, people: tuple) -> str:
    """What the person is shown: what would be done, then everything it would be done with. Empty when it cannot all be named."""
    client = means.client_factory() if means.client_factory else None
    try:
        lines = lines_of(client, call, call.inputs, people)
    except Exception:      # noqa: BLE001  a read that failed names nothing
        return ""
    if lines is None:
        return ""
    quest = name_of(call.quest_id, call.quests()) if call.quest_id else "your own days" if call.inputs.get("of_no_quest") else "your account"
    title = next((line.split(": ", 1)[1] for line in lines if line.startswith("Goal: ")), "")
    aim = sentences_for(name, values_of(call.inputs, {"title": title}, quest))[1]
    aim = aim.split(" (", 1)[0] if aim.startswith("carry out ") else aim
    return "\n".join([f"{aim[:1].upper()}{aim[1:]}?", *lines])


def held_for_yes(entry: Entry, means: Means, call: Call, people: tuple) -> Receipt:
    """File one call for the person's yes. ``waiting`` is the only state that says it is filed."""
    name, effect = entry.operation.name, entry.operation.effect
    words = words_for(means, name, call, people)
    if not words:
        return Receipt(name, "refused", effect, why=NOT_NAMED)
    kept = {key: value for key, value in call.inputs.items() if key not in (*ASKED_FLAGS, "quest")}
    reference = str(means.hold(Held(name, kept, call.quest_id or call.subject, words)) or "")
    if not reference:
        return Receipt(name, "refused", effect, why=NOT_FILED)
    return Receipt(name, "waiting", effect, why=WAITS.format(where=means.held_where) + " ".join(line.strip() for line in words.split("\n")), reference=reference)

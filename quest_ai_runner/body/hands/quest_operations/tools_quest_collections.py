"""Operations on a person's collections (habits are collections), one direct call each: ``read_collection``, ``add_collection_entry`` (which is also how a habit is
ticked for a day), ``update_collection_entry``, ``remove_collection_entry`` and ``add_collection_field``, with the undo tools and the reading of a person's words into a collection's typed values.

Role: registry tools. Each names things by the person's own words and refuses, saying what there is to choose from, when the words fit none or several.
``tools_quest_records`` registers them with the account settings, scheduling link and quest settings tools, over the same helpers.
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo

from quest_ai_runner.world.tools.tools import ToolContext, ToolResult, ToolSpec, quest_client_from_env
from quest_ai_runner.world.tools.tools import data_of, result_of_write, write_failed
from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.logged_days import counts_as_done, logged_days_line
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import trim

#: Most entries one read returns, and most names listed when words fit none or several.
ENTRIES_SHOWN = 50
NAMES_SHOWN = 25
MATCHES_SHOWN = 10
ENTRY_PAGE = 500
#: An optional argument a quick operation fills when the person said nothing about it.
UNSAID: Sequence[Any] = (None, "", [], {})
#: Words a person wraps around a collection's name that are no part of it.
NAME_WRAPPERS = frozenset({"my", "the", "a", "an", "our", "collection", "tracker", "habit", "journal", "log"})
#: What a person calls a field type, to the type the app stores.
FIELD_TYPE_WORDS: Mapping[str, str] = {
    "text": "text", "short text": "text", "long text": "multiline", "multiline": "multiline", "paragraph": "multiline", "number": "number", "rating": "rating",
    "yes/no": "checkbox", "yes no": "checkbox", "checkbox": "checkbox", "boolean": "checkbox", "date": "date", "time": "time", "choice": "dropdown",
    "dropdown": "dropdown", "single choice": "dropdown", "radio": "radio", "multiple choice": "multiple_choice", "multiple_choice": "multiple_choice",
    "tags": "tags", "link": "url", "url": "url", "duration": "duration"}
TYPE_NAMES: Mapping[str, str] = {
    "multiline": "long text", "checkbox": "yes/no", "dropdown": "choice", "radio": "choice", "multiple_choice": "multiple choice", "url": "link"}
CHOICE_TYPES = ("dropdown", "radio", "multiple_choice")
NUMBER_TYPES = ("number", "currency", "percentage", "slider", "linear_scale")
#: Field types a value cannot be typed in for.
NOT_TYPED = ("image_upload", "file_upload", "audio", "video", "formula", "location", "json", "quests")
STATUS_WORDS: Mapping[str, str] = {"done": "yes", "yes": "yes", "completed": "yes", "partly": "started", "started": "started", "partial": "started",
                                   "skipped": "no", "no": "no", "missed": "no", "not done": "no"}
STATUS_NAMES: Mapping[str, str] = {"yes": "done", "started": "partly done", "partial": "partly done", "no": "skipped"}
STATUS_STORED: Mapping[str, str] = {"yes": "yes", "started": "partial", "no": "no"}


class Unfit(Exception):
    """A request these tools cannot carry out as given; the message says why and what there is to choose from, and nothing was changed."""


def pick(row: Mapping[str, Any], snake: str, camel: str = "") -> Any:
    """A key of a Quest payload in either spelling (the routes answer camelCase, stored records are snake_case)."""
    value = row.get(snake)
    return row.get(camel) if value is None and camel else value


def resolve_one(phrase: str, rows: Sequence[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    """The one row ``phrase`` names (``id``, ``name``, ``aliases``), settled by the hub's Resolve a Reference; None when it fits none or several."""
    from quest_ai_runner.body.hands.quest_operations.quest_references import resolve
    candidates = [{"id": str(r["id"]), "name": str(r.get("name") or ""), "aliases": list(r.get("aliases") or ())} for r in rows]
    bare = " ".join(w for w in re.findall(r"[\w']+", str(phrase).lower()) if w not in NAME_WRAPPERS)
    for attempt in (str(phrase), bare):
        if not attempt.strip():
            continue
        answer = resolve(attempt, candidates)
        if answer["outcome"] == "match":
            return next(r for r in rows if str(r["id"]) == answer["id"])
    return None


def listed(names: Sequence[str]) -> str:
    shown = ", ".join(list(names)[:NAMES_SHOWN])
    return shown + (f" and {len(names) - NAMES_SHOWN} more" if len(names) > NAMES_SHOWN else "") or "none"


def is_habit(collection: Mapping[str, Any]) -> bool:
    return collection.get("type") == "habit" or bool(collection.get("frequency"))


def fields_of(collection: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """The collection's fields a person sees (archived ones left out)."""
    return [f for f in (pick(collection, "custom_fields", "customFields") or []) if isinstance(f, dict) and not pick(f, "archived", "isArchived")]


def only_sharing_a_word(words: str, rows: Sequence[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    """The one row whose name shares a telling word with ``words`` ("bathroom list" for Bathroom Tasks), or None. Good enough to read from, never to write to."""
    asked = {w for w in re.findall(r"[\w']{4,}", words.lower()) if w not in NAME_WRAPPERS}
    sharing = [row for row in rows if asked & set(re.findall(r"[\w']{4,}", str(row.get("name") or "").lower()))]
    return sharing[0] if len(sharing) == 1 else None


def find_collection(client: Any, words: str, habits_first: bool = False, reading: bool = False) -> Mapping[str, Any]:
    words = str(words or "").strip()
    if not words:
        raise Unfit("Say which collection.")
    rows = [c for c in (client.list_collections() or []) if isinstance(c, Mapping) and c.get("id")]
    if not rows:
        raise Unfit("No collection could be read for this person, so nothing was changed.")
    by_id = next((c for c in rows if str(c["id"]) == words), None)
    if by_id is not None:
        return by_id
    own = [c for c in rows if not pick(c, "system_type", "systemType")]
    groups = ([[c for c in own if is_habit(c)]] if habits_first else []) + [own, rows]
    for group in groups:
        found = resolve_one(words, group)
        if found is not None:
            return found
    shared = only_sharing_a_word(words, own) if reading else None
    if shared is not None:
        return shared
    raise Unfit(f"{words!r} does not name exactly one collection, so nothing was changed. The collections are: {listed([str(c.get('name')) for c in own])}.")


def find_field(collection: Mapping[str, Any], name: str) -> Mapping[str, Any]:
    fields = fields_of(collection)
    found = resolve_one(name, fields) if fields else None
    if found is None:
        # "Amount" for "Amount USD": the one field whose name holds every word given; two such fields are still a question.
        words = set(re.findall(r"\w+", str(name).lower()))
        holding = [f for f in fields if words and words <= set(re.findall(r"\w+", str(f.get("name")).lower()))]
        found = holding[0] if len(holding) == 1 else None
    if found is None:
        have = listed([f"{f.get('name')} ({TYPE_NAMES.get(f.get('type'), f.get('type'))})" for f in fields])
        raise Unfit(f"{collection.get('name')} has no one field called {name!r}, so nothing was changed. Its fields are: {have}.")
    return found


def number_of(value: Any, field_name: str) -> float:
    if isinstance(value, bool):
        raise Unfit(f"{field_name} takes a number, not {value!r}.")
    if isinstance(value, (int, float)):
        return value
    found = re.fullmatch(r"\s*[$]?\s*(-?\d+(?:\.\d+)?)\s*[A-Za-z%]{0,8}\s*", str(value).replace(",", ""))
    if not found:
        raise Unfit(f"{field_name} takes a number, not {value!r}.")
    number = float(found.group(1))
    return int(number) if number.is_integer() else number


def option_of(field: Mapping[str, Any], value: Any) -> str:
    options = [str(o) for o in field.get("options") or ()]
    found = resolve_one(str(value), [{"id": o, "name": o} for o in options]) if options else None
    if found is None:
        raise Unfit(f"{value!r} is not an option of {field.get('name')}. The options are: {listed(options)}.")
    return found["id"]


def day_of(value: Any, today: date, what: str = "The date") -> str:
    text = str(value or "").strip().lower()
    if text in ("", "today"):
        return today.isoformat()
    if text == "yesterday":
        return (today - timedelta(days=1)).isoformat()
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError:
        raise Unfit(f"{what} has to be written YYYY-MM-DD, not {value!r}.") from None


def typed_value(field: Mapping[str, Any], value: Any, today: date) -> Any:
    """``value`` as the field's type stores it, or ``Unfit`` saying what the field takes."""
    name, kind = str(field.get("name")), str(field.get("type") or "text")
    if kind in NOT_TYPED:
        raise Unfit(f"{name} cannot be filled in from a chat: add it on the entry in the app.")
    if value is None or str(value).strip() == "":
        return None
    if kind in NUMBER_TYPES:
        return number_of(value, name)
    if kind == "rating":
        low = pick(field, "rating_min", "ratingMin")
        low, high = 1 if low is None else low, pick(field, "rating_max", "ratingMax") or 5
        number = number_of(value, name)
        if number != int(number) or not low <= number <= high:
            raise Unfit(f"{name} is a rating from {low} to {high}, not {value!r}.")
        return int(number)
    if kind == "checkbox":
        word = str(value).strip().lower()
        if value is True or word in ("true", "yes", "y", "done", "checked", "on", "1"):
            return True
        if value is False or word in ("false", "no", "n", "not done", "unchecked", "off", "0"):
            return False
        raise Unfit(f"{name} is yes or no, not {value!r}.")
    if kind in ("dropdown", "radio"):
        return option_of(field, value)
    if kind in ("multiple_choice", "tags"):
        items = value if isinstance(value, list) else [v.strip() for v in str(value).split(",") if v.strip()]
        return [option_of(field, v) for v in items] if kind == "multiple_choice" else [str(v) for v in items]
    if kind == "date":
        return day_of(value, today, name)
    if kind == "time":
        found = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*", str(value))
        if not found or int(found.group(1)) > 23 or int(found.group(2)) > 59:
            raise Unfit(f"{name} takes a time written HH:MM, not {value!r}.")
        return f"{int(found.group(1)):02d}:{found.group(2)}"
    if kind in ("duration", "timer"):
        found = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)?\s*", str(value).lower())
        if not found:
            raise Unfit(f"{name} takes a length of time such as 15 minutes, not {value!r}.")
        amount = float(found.group(1))
        unit = (found.group(2) or "minutes")[0]
        if kind == "timer":
            return {"value": int(amount * {"s": 1, "m": 60, "h": 3600}[unit]), "unit": "seconds"}
        return {"value": int(amount) if amount.is_integer() else amount, "unit": {"s": "seconds", "m": "minutes", "h": "hours"}[unit]}
    return str(value)


def named_values(values: Any) -> Dict[str, Any]:
    """The ``values`` argument as ``{field name: value}``: an object, or the text ``Name: value; Other: value`` (what an edited form sends back)."""
    if values in (None, "", {}):
        return {}
    if isinstance(values, Mapping):
        return dict(values)
    text = str(values).strip()
    if text.startswith("{"):
        try:
            return dict(json.loads(text))
        except (ValueError, TypeError):
            pass
    out: Dict[str, Any] = {}
    for part in re.split(r"[;\n]\s*(?=[^;:\n]{1,60}:)", text):
        name, colon, value = part.partition(":")
        if not colon:
            raise Unfit(f"Give each value as field name and value, not {part!r}.")
        out[name.strip()] = value.strip()
    return out


def lifted(args: Mapping[str, Any], holder: str, keys: Sequence[str], collection: Mapping[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """``(args, named values)``: the arguments named in ``keys`` that were written inside the ``holder`` object are moved out of it, unless the collection has a
    field of that name. A request is read in one call, where the day or the tick may be written beside the field values."""
    values, out = named_values(args.get(holder)), dict(args)
    own = {str(f.get("name")).strip().lower() for f in fields_of(collection)}
    for name in list(values):
        key = str(name).strip().lower()
        if key in keys and key not in own:
            moved = values.pop(name)
            out[key] = out.get(key) or moved
    return out, values


def typed_values(collection: Mapping[str, Any], values: Mapping[str, Any], today: date) -> Dict[str, Any]:
    """``{field id: stored value}`` for values given by field name; a name that is no field refuses the whole write."""
    out: Dict[str, Any] = {}
    for name, value in values.items():
        field = find_field(collection, str(name))
        out[str(field["id"])] = typed_value(field, value, today)
    return out


def shown_value(value: Any) -> str:
    if value is None or value == "":
        return "empty"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, Mapping):
        return f"{value.get('value')} {value.get('unit') or ''}".strip()
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    return trim(value, 200)


def unrun_timer(value: Any) -> bool:
    """A habit ticked without running its timer: no time was recorded, so a read says nothing of it rather than "0 seconds"."""
    return isinstance(value, Mapping) and value.get("unit") == "seconds" and not value.get("value")


def values_text(collection: Mapping[str, Any], stored: Mapping[str, Any]) -> str:
    """``Distance km 6; Effort 3`` for the stored values of the collection's fields, in field order."""
    parts = [f"{f.get('name')} {shown_value(stored[str(f['id'])])}" for f in fields_of(collection)
             if str(f["id"]) in stored and not unrun_timer(stored[str(f["id"])])]
    status = stored.get("completionType") or stored.get("status")
    if status:
        parts.insert(0, STATUS_NAMES.get(str(status), str(status)))
    return "; ".join(parts)


LARGEST_NAMED = 3


def largest_line(collection: Mapping[str, Any], field: Mapping[str, Any], stored: Sequence[Mapping[str, Any]]) -> str:      # standards-waive: logic-in-its-layer it reads the field definitions and stored values of a Quest collection
    """``Largest Amount first: 900 (Label printer), 420 (Wax), 380 (Jars)``, so that nobody has to put the entries in order by eye. Empty where there are too few to order."""
    key = str(field["id"])
    held = [values for values in stored if isinstance(values.get(key), (int, float)) and not isinstance(values.get(key), bool)]
    named_by = next((str(f["id"]) for f in fields_of(collection) if f.get("type") in ("text", "multiline") and any(values.get(str(f["id"])) for values in held)), "")
    if len(held) <= LARGEST_NAMED:
        return ""
    ranked = sorted(held, key=lambda values: values[key], reverse=True)[:LARGEST_NAMED]
    return f"Largest {field.get('name')} first: " + ", ".join(f"{values[key]:g}" + (f" ({shown_value(values[named_by])})" if values.get(named_by) else "") for values in ranked) + "."


def person_day(client: Any) -> Tuple[date, Any]:
    """``(today, zone)`` for the person, from Quest's settings answer; the machine's day and UTC when it cannot be read."""
    try:
        answer = client.read_account_settings() or {}
        zone = ZoneInfo(str(answer.get("timezone_in_use") or "UTC"))
    except Exception:  # noqa: BLE001 -- no zone is UTC, never a failed write
        return datetime.now(timezone.utc).date(), timezone.utc
    return datetime.now(zone).date(), zone


def entry_values(entry: Mapping[str, Any]) -> Dict[str, Any]:
    return dict(pick(entry, "field_values", "fieldValues") or {})


def entry_day(entry: Mapping[str, Any], zone: Any) -> str:
    """The calendar day of an entry: its own ``entry_date``, else the day it was made in the person's zone."""
    stated = str(entry_values(entry).get("entry_date") or "")[:10]
    if stated:
        return stated
    made = str(pick(entry, "created_at", "createdAt") or "")
    try:
        moment = datetime.fromisoformat(made.replace("Z", "+00:00"))
    except ValueError:
        return made[:10]
    return (moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)).astimezone(zone).date().isoformat()


def all_entries(client: Any, collection_id: str) -> List[Dict[str, Any]]:
    """Every entry of a collection, newest first."""
    out: List[Dict[str, Any]] = []
    page = 0
    while page < 40:
        answer = client.list_collection_entries(collection_id, page=page, limit=ENTRY_PAGE)
        if not answer or "items" not in answer:
            raise Unfit("The entries could not be read, so nothing was changed.")
        out.extend(e for e in answer["items"] if isinstance(e, dict))
        if not (answer.get("pagination") or {}).get("has_next"):
            break
        page += 1
    return out


def day_label(day: str) -> str:
    try:
        made = date.fromisoformat(day)
    except ValueError:
        return day or "no date"
    return f"{made.strftime('%a')} {made.strftime('%b')} {made.day}"


def day_read(day: str) -> str:
    """``day_label`` as an entry is read: with its year, which is wanted wherever the entry is written down again."""
    return f"{day_label(day)}, {day[:4]}" if day_label(day) != day and day else day_label(day)


def holds(field: Mapping[str, Any], stored: Any, wanted: Any, today: date) -> bool:
    """Whether an entry's stored value is the one the person named: text contains their words, anything else is equal once typed."""
    if str(field.get("type")) in ("text", "multiline", "url", "email", "phone", None):
        return str(wanted).strip().lower() in str(stored or "").lower()
    try:
        typed = typed_value(field, wanted, today)
    except Unfit:
        return False
    if isinstance(typed, list):
        return all(item in (stored or []) for item in typed)
    return stored == typed or (isinstance(typed, bool) and bool(stored) is typed)


def matching(client: Any, collection: Mapping[str, Any], where: Mapping[str, Any], day: str, today: date, zone: Any) -> List[Dict[str, Any]]:
    wanted = [(find_field(collection, str(name)), value) for name, value in where.items()]
    out = []
    for entry in all_entries(client, str(collection["id"])):
        stored = entry_values(entry)
        if day and entry_day(entry, zone) != day:
            continue
        if all(holds(field, stored.get(str(field["id"])), value, today) for field, value in wanted):
            out.append(entry)
    return out


def restorable(collection: Mapping[str, Any], stored: Mapping[str, Any]) -> Dict[str, Any]:
    """What puts an entry back: every field's earlier value (empty where it had none) and, for a habit, how the day was ticked."""
    keys = [str(f["id"]) for f in fields_of(collection) if str(f.get("type")) not in NOT_TYPED]
    out = {key: stored.get(key) for key in keys}
    if is_habit(collection):
        out.update({key: stored.get(key) for key in ("completionType", "status", "completed")})
    return out


def guarded(label: str, work: Callable[[], ToolResult]) -> ToolResult:
    try:
        return work()
    except Unfit as why:
        return ToolResult(ok=False, status=ToolStatus.REFUSED, text=str(why))
    except Exception as error:  # noqa: BLE001 -- QuestWriteError: the message carries Quest's reason
        return write_failed(error, label)


# ---------------------------------------------------------------- collections

def described_fields(collection: Mapping[str, Any]) -> str:
    """``Distance km (number); Kind (choice: Easy, Long)`` for the fields of a collection."""
    described = []
    for field in fields_of(collection):
        options = f": {listed([str(o) for o in field.get('options') or ()])}" if field.get("type") in CHOICE_TYPES else ""
        if field.get("type") == "rating":
            low = pick(field, "rating_min", "ratingMin")
            options = f" {1 if low is None else low} to {pick(field, 'rating_max', 'ratingMax') or 5}"
        described.append(f"{field.get('name')} ({TYPE_NAMES.get(field.get('type'), field.get('type'))}{options})")
    return "; ".join(described) or "none"


def collections_listed(client: Any) -> ToolResult:
    """The person's own collections with their fields, for a read that names none."""
    rows = [c for c in client.list_collections() or () if isinstance(c, Mapping) and c.get("id") and not pick(c, "system_type", "systemType")]
    lines = [f"- {c.get('name')}{' (habit)' if is_habit(c) else ''}: {described_fields(c)}" for c in rows[:NAMES_SHOWN * 2]]
    left = len(rows) - len(lines)
    text = "\n".join(lines) + (f"\n({left} more collections not shown)" if left else "") if lines else "You have no collections yet."
    return ToolResult(ok=True, text=text, data={"count": len(rows)})


def logs_elsewhere(client: Any, quest_id: str) -> str:
    """The person's own logs and habits that are not linked to this quest, by name, empty when there is none. A log that is not on the quest is still theirs to ask about."""
    names = [str(c.get("name")) for c in client.list_collections() or () if isinstance(c, Mapping) and c.get("id") and c.get("name")
             and not pick(c, "system_type", "systemType") and quest_id not in (pick(c, "linked_quest_ids", "linkedQuestIds") or [])]
    more = f", and {len(names) - NAMES_SHOWN * 2} more" if len(names) > NAMES_SHOWN * 2 else ""
    return f"They also have these logs, not linked to this quest: {', '.join(names[:NAMES_SHOWN * 2])}{more}. Each is read by its name." if names else ""


QUEST_LOGS, LOG_ENTRIES = 4, 3


def quest_log_entries(client: Any, quest_id: str) -> ToolResult:
    """The newest entries of a quest's logs and journals (habits left out): where what happened lately is written, such as an injury that holds something back."""
    today, zone = person_day(client)
    logs = [c for c in (client.list_collections() or []) if isinstance(c, Mapping) and c.get("id") and not is_habit(c)
            and quest_id in (pick(c, "linked_quest_ids", "linkedQuestIds") or [])][:QUEST_LOGS]
    lines: List[str] = []
    for log_of in logs:
        newest = sorted(all_entries(client, str(log_of["id"])), key=lambda e: (entry_day(e, zone), str(pick(e, "created_at", "createdAt") or "")), reverse=True)
        lines += [f"- {log_of.get('name')}, {day_read(entry_day(e, zone))}: {values_text(log_of, entry_values(e))}" for e in newest[:LOG_ENTRIES]]
    return ToolResult(ok=True, text="\n".join(lines) or "The quest's logs hold no entries.")


def read_collection_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            client = factory()
            if not str(args.get("collection") or "").strip():
                linked = str(args.get("quest_logs") or "").strip()
                return quest_log_entries(client, linked) if linked else collections_listed(client)
            collection = find_collection(client, args.get("collection"), reading=True)
            today, zone = person_day(client)
            entries = all_entries(client, str(collection["id"]))
            start = day_of(args.get("from_date"), today, "The first day") if args.get("from_date") else ""
            end = day_of(args.get("to_date"), today, "The last day") if args.get("to_date") else ""
            entries = [e for e in entries if (not start or entry_day(e, zone) >= start) and (not end or entry_day(e, zone) <= end)]
            if args.get("field"):
                field = find_field(collection, str(args["field"]))
                entries = [e for e in entries if holds(field, entry_values(e).get(str(field["id"])), args.get("value"), today)]
            entries.sort(key=lambda e: (entry_day(e, zone), str(pick(e, "created_at", "createdAt") or "")), reverse=True)
            limit = max(1, min(int(args.get("limit") or ENTRIES_SHOWN), ENTRIES_SHOWN))
            shown = entries[:limit]
            count = f"{len(shown)} {'entry' if len(shown) == 1 else 'entries'}"
            if len(entries) > len(shown):
                count += f" (the newest of {len(entries)} that fit; the figures below cover only these)"
            lines = [f"{collection.get('name')}{' (habit)' if is_habit(collection) else ''}. Fields: {described_fields(collection)}.", f"{count}, newest first:"]
            lines += [f"- {day_read(entry_day(e, zone))}: {values_text(collection, entry_values(e)) or 'no values'}" for e in shown]
            if not (start or end or args.get("field")):
                counted = logged_days_line((entry_day(e, zone) for e in entries if counts_as_done(entry_values(e))), today)
                lines += [counted] if counted else []
            figures: Dict[str, Any] = {}
            for field in fields_of(collection):
                if field.get("type") not in (*NUMBER_TYPES, "rating"):
                    continue
                numbers = [v for v in (entry_values(e).get(str(field["id"])) for e in shown) if isinstance(v, (int, float)) and not isinstance(v, bool)]
                if not numbers:
                    continue
                total, average = round(sum(numbers), 2), round(sum(numbers) / len(numbers), 2)
                figures[str(field.get("name"))] = {"sum": total, "average": average, "count": len(numbers)}
                said = f"average {average:g}" if field.get("type") == "rating" else f"total {total:g}, average {average:g}"
                lines.append(f"{field.get('name')}: {said} over {len(numbers)} of these entries.")
                ranked = "" if field.get("type") == "rating" else largest_line(collection, field, [entry_values(e) for e in shown])
                lines += [ranked] if ranked else []
            return ToolResult(ok=True, text="\n".join(lines), data={"collection_id": collection["id"], "count": len(shown), "matched": len(entries), "figures": figures,
                                                                        "quest_ids": list(pick(collection, "linked_quest_ids", "linkedQuestIds") or [])})

        return guarded("The collection could not be read", work)

    return ToolSpec(
        name="read_collection",
        handler=handler,
        description="Read one of the person's collections (a log, tracker, journal or habit) by name: its fields and entries, newest first, with totals and averages of its number fields.",
        when_to_use="The person asks what is in a collection or habit, for its entries, a total, an average or a count. Never generated code for this.",
        when_not_to_use=("Goals, notes or quest fields. It changes nothing: to change or tick an entry call update_collection_entry(collection, where={field: value it holds}, "
                         "values={field: new value}); to log one call add_collection_entry(collection, values={field: value}). Both can be called in this same turn."),
        parameters={"type": "object", "properties": {
            "collection": {"type": "string", "description": "The collection's name in the person's words (or its id); empty lists the collections and their fields."},
            "from_date": {"type": "string", "description": "Only entries from this day, YYYY-MM-DD."},
            "to_date": {"type": "string", "description": "Only entries up to this day, YYYY-MM-DD."},
            "field": {"type": "string", "description": "Only entries whose field of this name holds `value`."},
            "value": {"type": "string", "description": "The value `field` must hold."},
            "limit": {"type": "integer", "description": f"Newest entries to return (at most {ENTRIES_SHOWN})."},
            "quest_logs": {"type": "string", "description": "A quest id, with no collection: the newest entries of that quest's logs and journals."}}},
        mutates=False, origin="standard",
        keywords=("collection", "log", "tracker", "journal", "habit", "entries", "total", "average", "read"),
        timeout_seconds=45.0)


def add_collection_entry_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            client = factory()
            inside = named_values(args.get("values"))
            ticking = args.get("status") or args.get("minutes") or any(str(k).strip().lower() in ("status", "minutes") for k in inside)
            collection = find_collection(client, args.get("collection"), habits_first=bool(ticking))
            given, named = lifted(args, "values", ("status", "date", "minutes"), collection)
            said = str(given.get("status") or "").strip().lower()
            minutes = given.get("minutes")
            habit, name, cid = is_habit(collection), str(collection.get("name")), str(collection["id"])
            if said and said not in STATUS_WORDS:
                raise Unfit(f"A habit day is done, partly done or skipped, not {said!r}.")
            if (said or minutes) and not habit:
                raise Unfit(f"{name} is not a habit, so it has no done or skipped day. Give values for its fields.")
            today, zone = person_day(client)
            day = day_of(given.get("date"), today)
            values = typed_values(collection, named, today)
            if not habit:
                if not values:
                    raise Unfit(f"Nothing was added: say what to log. The fields of {name} are: {listed([str(f.get('name')) for f in fields_of(collection)])}.")
                for field in fields_of(collection):
                    if field.get("type") == "date" and str(field.get("name")).strip().lower() == "date":
                        values.setdefault(str(field["id"]), day)
                lacking = [str(f.get("name")) for f in fields_of(collection) if f.get("required") and values.get(str(f["id"])) in (None, "") and f.get("type") not in NOT_TYPED]
                if lacking:
                    raise Unfit(f"Nothing was added: {name} also needs {', '.join(lacking)}.")
                made = None if day == today.isoformat() else datetime.combine(date.fromisoformat(day), time(12), tzinfo=zone).isoformat()
                written = client.create_entry(cid, values, created_at=made)
                entry = data_of(written) or {}
                text = f"Added to {name} for {day_label(day)}: {values_text(collection, values)}."
                result = result_of_write(written, text, held=f"Not added yet: the entry in {name} is waiting for a person to approve it.",
                                         empty=f"Nothing was added to {name}.")
                if result.ok:
                    result.data = {"collection_id": cid, "entry_id": entry.get("id"), "undo_mode": "delete", "old": None, "new": values_text(collection, values)}
                return result
            before = {str(e.get("id")): e for e in all_entries(client, cid)}
            there = next((e for e in before.values() if entry_day(e, zone) == day), None)
            earlier = entry_values(there) if there else {}
            status = STATUS_WORDS.get(said) or earlier.get("completionType") or "yes"
            sent: Dict[str, Any] = {**values, "entry_date": day}
            if minutes not in (None, ""):
                seconds = int(number_of(minutes, "The minutes") * 60)
                spent = int((earlier.get("habit_timer") or {}).get("value") or 0) + seconds
                target = (collection.get("frequency") or {}).get("duration_goal_minutes") or (collection.get("frequency") or {}).get("durationGoalMinutes")
                if not said:
                    status = "yes" if not target or spent >= float(target) * 60 else "started"
                ended = datetime.now(timezone.utc)
                sent["session"] = {"start": (ended - timedelta(seconds=seconds)).isoformat(), "end": ended.isoformat(),
                                   "duration_seconds": seconds, "duration_seconds_total": spent}
            sent["completionType"] = status
            written = client.create_entry(cid, sent)
            entry = data_of(written) or {}
            entry_id = str(entry.get("id") or "")
            updated = entry_id in before
            old = entry_values(before[entry_id]) if updated else {}
            new = {**old, **values, "completionType": status}
            shown = values_text(collection, {**values, "completionType": status}) + (f"; {number_of(minutes, 'The minutes'):g} minutes" if minutes not in (None, "") else "")
            text = (f"Updated {name} for {day_label(day)}: {shown} (was: {values_text(collection, old) or 'nothing'})." if updated
                    else f"Ticked {name} for {day_label(day)}: {shown}.")
            result = result_of_write(written, text, held=f"Not ticked yet: the change to {name} is waiting for a person to approve it.",
                                     empty=f"Nothing was written to {name}.")
            if result.ok:
                data = {"collection_id": cid, "entry_id": entry_id, "new": values_text(collection, new), "old": values_text(collection, old) if updated else None}
                if not updated:
                    data["undo_mode"] = "delete"
                elif minutes in (None, ""):
                    data.update(undo_mode="restore", restore=restorable(collection, old))
                result.data = data
            return result

        return guarded("Nothing was added", work)

    return ToolSpec(
        name="add_collection_entry",
        handler=handler,
        description=("Log one entry in one of the person's collections, with values given by field name. For a habit collection this is how a day is ticked "
                     "done, partly done or skipped (the day's entry is updated, not duplicated)."),
        when_to_use=("The person asks to log, record or add something to a log, tracker, journal or collection, or to mark or tick a habit done or skipped "
                     "for a day. Never generated code or a background task for this."),
        when_not_to_use=("Marking a goal or task done (complete_goal). Making a new habit (create_quest_habit). Changing an entry that already exists "
                         "(update_collection_entry)."),
        parameters={"type": "object", "required": ["collection"], "properties": {
            "collection": {"type": "string", "description": "The collection's or habit's name in the person's words (or its id)."},
            "values": {"type": "object", "description": "Field name to value, only what the person said, such as {\"Distance km\": 6, \"Effort\": 3}."},
            "date": {"type": "string", "description": "The day it is for, YYYY-MM-DD (default today)."},
            "status": {"type": "string", "enum": ["done", "partly", "skipped"], "description": "Habits only: how the day is ticked (default done)."},
            "minutes": {"type": "number", "description": "Timed habits only: minutes spent, added to the day's time."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("log", "add", "entry", "record", "habit", "tick", "done", "skipped", "collection", "tracker", "journal"),
        timeout_seconds=45.0)


def update_collection_entry_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            client = factory()
            collection = find_collection(client, args.get("collection"), habits_first=bool(args.get("status")))
            name, cid = str(collection.get("name")), str(collection["id"])
            today, zone = person_day(client)
            picked, where = lifted(args, "where", ("date",), collection)
            day = day_of(picked.get("date"), today) if picked.get("date") else ""
            given, named = lifted(args, "values", ("status",), collection)
            values = typed_values(collection, named, today)
            said = str(given.get("status") or "").strip().lower()
            if said:
                if said not in STATUS_WORDS or not is_habit(collection):
                    raise Unfit("Only a habit day is marked done, partly done or skipped.")
            if not values and not said:
                raise Unfit("Say what to change: field names and their new values.")
            if not where and not day:
                raise Unfit("Say which entry: its day or a value it holds. Nothing was changed.")
            found = matching(client, collection, where, day, today, zone)
            if len(found) != 1:
                lines = [f"- {day_label(entry_day(e, zone))}: {values_text(collection, entry_values(e))}" for e in found[:MATCHES_SHOWN]]
                raise Unfit(f"Nothing was changed: {len(found) or 'no'} entries of {name} fit." + ("\n" + "\n".join(lines) if lines else ""))
            entry = found[0]
            old = entry_values(entry)
            sent: Dict[str, Any] = dict(values)
            if said:
                status = STATUS_WORDS[said]
                sent.update(completionType=status, status=STATUS_STORED[status], completed=status != "no")
            changed = {k: v for k, v in sent.items() if old.get(k) != v}
            label = day_label(entry_day(entry, zone))
            if not changed:
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"Nothing to change: the {label} entry of {name} already says that.",
                                  data={"collection_id": cid, "entry_id": entry.get("id")})
            written = client.update_entry(cid, str(entry.get("id")), sent)
            differences = [f"{f.get('name')} {shown_value(old.get(str(f['id'])))} to {shown_value(sent[str(f['id'])])}" for f in fields_of(collection) if str(f["id"]) in changed]
            if said and "completionType" in changed:
                differences.insert(0, f"{STATUS_NAMES.get(str(old.get('completionType')), 'not ticked')} to {STATUS_NAMES[sent['completionType']]}")
            result = result_of_write(written, f"Changed the {label} entry of {name}: {'; '.join(differences)}.",
                                     held=f"Not changed yet: the change to {name} is waiting for a person to approve it.", empty=f"Nothing was changed in {name}.")
            if result.ok:
                result.data = {"collection_id": cid, "entry_id": entry.get("id"), "old": values_text(collection, old), "new": values_text(collection, {**old, **sent}),
                               "undo_mode": "restore", "restore": restorable(collection, old)}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="update_collection_entry",
        handler=handler,
        description="Change named fields of one existing entry in a collection, picked by its day and/or a value it holds. Several matches change nothing and are listed.",
        when_to_use="The person asks to fix, correct or change an entry already logged, or to tick an item inside a collection. Never generated code for this.",
        when_not_to_use="Logging something new (add_collection_entry). Changing a goal (update_goal, complete_goal).",
        parameters={"type": "object", "required": ["collection"], "properties": {
            "collection": {"type": "string", "description": "The collection's name in the person's words (or its id)."},
            "where": {"type": "object", "description": "Field name to a value the entry holds now, to pick it, such as {\"Item\": \"Packaging boxes\"}."},
            "date": {"type": "string", "description": "The entry's day, YYYY-MM-DD, to pick it."},
            "values": {"type": "object", "description": "Field name to its new value."},
            "status": {"type": "string", "enum": ["done", "partly", "skipped"], "description": "Habits only: how that day is now ticked."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("change", "fix", "correct", "edit", "update", "entry", "collection", "tracker", "log", "mark"),
        timeout_seconds=45.0)


def totals_line(collection: Mapping[str, Any], entries: Sequence[Mapping[str, Any]]) -> str:      # standards-waive: logic-in-its-layer it reads the field definitions and stored values of a Quest collection
    """``4 entries; Amount USD total 2295.`` for the entries given, so that a new total is told without another read."""
    parts = [f"{len(entries)} {'entry' if len(entries) == 1 else 'entries'}"]
    for field in fields_of(collection):
        numbers = [v for v in (entry_values(e).get(str(field["id"])) for e in entries) if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if field.get("type") in NUMBER_TYPES and numbers:
            parts.append(f"{field.get('name')} total {round(sum(numbers), 2):g}")
    return "; ".join(parts) + "."


def remove_collection_entry_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    """One entry is taken out at once, since the undo puts it back whole. An entry that an undo could not give back whole is left to the person."""
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            from quest_ai_runner.body.muscle_memory.operation_actions import kept_whole      # it reads this module's names at import
            client = factory()
            collection = find_collection(client, args.get("collection"))
            name, cid = str(collection.get("name")), str(collection["id"])
            today, zone = person_day(client)
            picked, where = lifted(args, "where", ("date",), collection)
            day = day_of(picked.get("date"), today) if picked.get("date") else ""
            if not where and not day:
                raise Unfit("Say which entry: its day or a value it holds. Nothing was removed.")
            found = matching(client, collection, where, day, today, zone)
            if len(found) != 1:
                lines = [f"- {day_label(entry_day(e, zone))}: {values_text(collection, entry_values(e))}" for e in found[:MATCHES_SHOWN]]
                raise Unfit(f"Nothing was removed: {len(found) or 'no'} entries of {name} fit." + ("\n" + "\n".join(lines) if lines else ""))
            entry, old = found[0], entry_values(found[0])
            restore = {"values": old, "created_at": pick(entry, "created_at", "createdAt"), "tags": entry.get("tags") or [],
                       "linked_quest_ids": pick(entry, "linked_quest_ids", "linkedQuestIds") or []}
            if not kept_whole(restore) or pick(collection, "system_type", "systemType"):
                raise Unfit(f"Nothing was removed: this entry of {name} holds more than an undo could give back, so they delete it themselves, on the page of {name}.")
            text = values_text(collection, old)
            written = client.delete_entry(cid, str(entry.get("id")))
            left = [e for e in all_entries(client, cid) if str(e.get("id")) != str(entry.get("id"))]
            result = result_of_write(written, f"Removed the {day_label(entry_day(entry, zone))} entry of {name}: {text}. What is left: {totals_line(collection, left)}",
                                     held="Not removed yet: it is waiting for a person to approve it.", empty=f"Nothing was removed from {name}.")
            if result.ok:
                result.data = {"collection_id": cid, "entry_id": entry.get("id"), "old": text, "new": None, "undo_mode": "add", "restore": restore}
            return result

        return guarded("Nothing was removed", work)

    return ToolSpec(
        name="remove_collection_entry",
        handler=handler,
        description="Take one existing entry out of a collection, picked by its day and/or a value it holds. Several matches remove nothing and are listed. It can be undone.",
        when_to_use="The person asks to delete or remove an entry already logged: a refund, a double, a mistake. Never generated code for this.",
        when_not_to_use="Correcting an entry (update_collection_entry). Removing a goal, a habit or a whole collection.",
        parameters={"type": "object", "required": ["collection"], "properties": {
            "collection": {"type": "string", "description": "The collection's name in the person's words (or its id)."},
            "where": {"type": "object", "description": "Field name to a value the entry holds, to pick it, such as {\"Item\": \"Packaging boxes\"}."},
            "date": {"type": "string", "description": "The entry's day, YYYY-MM-DD, to pick it."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("delete", "remove", "entry", "collection", "tracker", "log", "refund", "duplicate"),
        timeout_seconds=45.0)


def add_collection_field_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            client = factory()
            name = " ".join(str(args.get("name") or "").split())
            if not name:
                raise Unfit("Say what the field is called.")
            kind = FIELD_TYPE_WORDS.get(str(args.get("type") or "text").strip().lower())
            if not kind:
                raise Unfit(f"There is no field type {args.get('type')!r}. The types are: text, long text, number, rating, yes/no, date, time, choice, "
                            "multiple choice, tags, link, duration.")
            collection = find_collection(client, args.get("collection"))
            label, cid = str(collection.get("name")), str(collection["id"])
            every = list(pick(collection, "custom_fields", "customFields") or [])
            same = next((f for f in fields_of(collection) if str(f.get("name")).strip().lower() == name.lower()), None)
            if same:
                return ToolResult(ok=True, status=ToolStatus.NOOP, data={"collection_id": cid},
                                  text=f"Nothing was added: {label} already has a field called {same.get('name')} ({TYPE_NAMES.get(same.get('type'), same.get('type'))}).")
            field: Dict[str, Any] = {"id": re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "field", "name": name, "type": kind, "required": False}
            if any(str(f.get("id")) == field["id"] for f in every):
                field["id"] = f"{field['id']}_{uuid.uuid4().hex[:6]}"
            options = args.get("options")
            options = [str(o).strip() for o in (options if isinstance(options, list) else str(options or "").split(",")) if str(o).strip()]
            if kind in CHOICE_TYPES:
                if not options:
                    raise Unfit("A choice field needs its options.")
                field["options"] = options
            if kind == "rating":
                field.update(ratingMin=1, ratingMax=int(args.get("rating_max") or 5))
            written = client.update_collection(cid, customFields=every + [field])
            extra = f" with the options {', '.join(options)}" if kind in CHOICE_TYPES else ""
            result = result_of_write(written, f"Added the field {name} ({TYPE_NAMES.get(kind, kind)}{extra}) to {label}. Its other fields and its entries are unchanged.",
                                     held=f"Not added yet: the new field of {label} is waiting for a person to approve it.", empty=f"Nothing was added to {label}.")
            if result.ok:
                result.data = {"collection_id": cid, "field_id": field["id"], "old": ", ".join(str(f.get("name")) for f in every),
                               "new": ", ".join(str(f.get("name")) for f in every + [field])}
            return result

        return guarded("Nothing was added", work)

    return ToolSpec(
        name="add_collection_field",
        handler=handler,
        description="Add one field to an existing collection; its other fields and entries stay as they are.",
        when_to_use="The person asks to add a field, column or property to a collection, tracker, log, journal or habit. Never generated code for this.",
        when_not_to_use="Making a new collection. Logging an entry (add_collection_entry).",
        parameters={"type": "object", "required": ["collection", "name"], "properties": {
            "collection": {"type": "string", "description": "The collection's name in the person's words (or its id)."},
            "name": {"type": "string", "description": "The new field's name."},
            "type": {"type": "string", "description": "text (default), long text, number, rating, yes/no, date, time, choice, multiple choice, tags, link or duration."},
            "options": {"type": "array", "items": {"type": "string"}, "description": "Choice fields only: the options."},
            "rating_max": {"type": "integer", "description": "Rating fields only: the highest value (default 5)."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("add", "field", "column", "property", "collection", "tracker", "log", "journal"),
        timeout_seconds=45.0)


def revert_collection_entry_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of an entry a quick operation wrote: remove the new one, put the earlier values back, or add the removed one again. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            cid, eid, mode = (str(args.get(k) or "") for k in ("collection_id", "entry_id", "mode"))
            if not cid or not eid or mode not in ("delete", "restore", "add"):
                return ToolResult(ok=False, text="Needs collection_id, entry_id and mode (delete, restore or add).")
            client = client_factory()
            if mode == "delete":
                written = client.delete_entry(cid, eid)
                return result_of_write(written, "Removed the entry.", held="Not removed yet: it is waiting for a person to approve it.")
            if mode == "add":
                was = dict(args.get("restore") or {})
                written = client.create_entry(cid, dict(was.get("values") or {}), created_at=was.get("created_at"), tags=was.get("tags"), linked_quest_ids=was.get("linked_quest_ids"))
                return result_of_write(written, "Put the entry back.", held="Not put back yet: it is waiting for a person to approve it.")
            written = client.update_entry(cid, eid, dict(args.get("restore") or {}))
            return result_of_write(written, "Put the entry back as it was.", held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The entry was not put back", work)

    return ToolSpec(
        name="revert_collection_entry", handler=handler, description="Undo an entry just written for the person: remove it, or put its earlier values back.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["collection_id", "entry_id", "mode"], "properties": {
            "collection_id": {"type": "string"}, "entry_id": {"type": "string"}, "mode": {"type": "string", "enum": ["delete", "restore", "add"]},
            "restore": {"type": "object"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "entry"), timeout_seconds=45.0)


def remove_collection_field_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of a field a quick operation added: taken off only while no entry holds a value for it. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            cid, field_id = str(args.get("collection_id") or ""), str(args.get("field_id") or "")
            client = client_factory()
            collection = find_collection(client, cid or args.get("collection"))
            cid = str(collection["id"])
            if not field_id and args.get("field"):
                field_id = str(find_field(collection, str(args["field"]))["id"])
            if not field_id:
                raise Unfit("Say which field.")
            every = list(pick(collection, "custom_fields", "customFields") or [])
            if not any(str(f.get("id")) == field_id for f in every):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text="The field is already gone.")
            if any(entry_values(e).get(field_id) not in (None, "", []) for e in all_entries(client, cid)):
                raise Unfit("The field was kept: entries already hold values in it. Remove it in the collection's settings if you still want to.")
            written = client.update_collection(cid, customFields=[f for f in every if str(f.get("id")) != field_id])
            return result_of_write(written, "Removed the field.", held="Not removed yet: it is waiting for a person to approve it.")

        return guarded("The field was not removed", work)

    return ToolSpec(
        name="remove_collection_field", handler=handler, description="Undo a field just added for the person, while it holds no values.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": [], "properties": {key: {"type": "string"} for key in ("collection_id", "field_id", "collection", "field")}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "field"), timeout_seconds=45.0)

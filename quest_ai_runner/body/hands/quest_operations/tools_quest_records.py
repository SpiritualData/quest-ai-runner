"""Operations on a person's collections (habits are collections), account settings and scheduling links, one direct call each.

Role: registry tools (see ``tools_quest_ops`` for how the registry shows an operation to a run). ``read_collection``, ``add_collection_entry`` (which is also how
a habit is ticked for a day), ``update_collection_entry``, ``add_collection_field``, ``read_account_settings``, ``change_account_setting``, ``read_scheduling_links``, ``create_scheduling_link`` and ``update_scheduling_link``
(links are never deleted here). Each names things by
the person's own words (a collection, a field, an option, a setting) and refuses, saying what there is to choose from, when the words fit none or several.

These only connect: Quest stores, authorizes and decides. Which settings may be changed, with their plain names and notes, is Quest's one list, read from it.
Every write returns old and new values, and what an undo needs (``delete`` or ``restore`` for an entry, the field id for a new field, the earlier value of a
setting). The ``revert_*`` tools and ``remove_collection_field`` exist only for that undo and are not standard tools.
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import date, datetime, time, timedelta, timezone
from functools import partial
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo

from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env
from quest_ai_runner.world.tools.tools import data_of, quest_credentials_present, result_of_write, write_failed
from quest_ai_runner.world.tools.tools_status import DONE_STATUSES, ToolStatus, status_of_error
from quest_ai_runner.body.internal_context.quest.logged_days import counts_as_done, logged_days_line
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_OPERATION_BUILDERS, quest_id_of, trim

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
    from quest_ai_runner.intelligence.mind.reference_resolver.quest_references import resolve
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


def values_text(collection: Mapping[str, Any], stored: Mapping[str, Any]) -> str:
    """``Distance km 6; Effort 3`` for the stored values of the collection's fields, in field order."""
    parts = [f"{f.get('name')} {shown_value(stored[str(f['id'])])}" for f in fields_of(collection) if str(f["id"]) in stored]
    status = stored.get("completionType") or stored.get("status")
    if status:
        parts.insert(0, STATUS_NAMES.get(str(status), str(status)))
    return "; ".join(parts)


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


QUEST_LOGS, LOG_ENTRIES = 4, 3


def quest_log_entries(client: Any, quest_id: str) -> ToolResult:
    """The newest entries of a quest's logs and journals (habits left out): where what happened lately is written, such as an injury that holds something back."""
    today, zone = person_day(client)
    logs = [c for c in (client.list_collections() or []) if isinstance(c, Mapping) and c.get("id") and not is_habit(c)
            and quest_id in (pick(c, "linked_quest_ids", "linkedQuestIds") or [])][:QUEST_LOGS]
    lines: List[str] = []
    for log_of in logs:
        newest = sorted(all_entries(client, str(log_of["id"])), key=lambda e: (entry_day(e, zone), str(pick(e, "created_at", "createdAt") or "")), reverse=True)
        lines += [f"- {log_of.get('name')}, {day_label(entry_day(e, zone))}: {values_text(log_of, entry_values(e))}" for e in newest[:LOG_ENTRIES]]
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
            lines += [f"- {day_label(entry_day(e, zone))}: {values_text(collection, entry_values(e)) or 'no values'}" for e in shown]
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
            return ToolResult(ok=True, text="\n".join(lines), data={"collection_id": collection["id"], "count": len(shown), "matched": len(entries), "figures": figures})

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
    """The undo of an entry a quick operation wrote: remove the new one, or put the earlier values back. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            cid, eid, mode = (str(args.get(k) or "") for k in ("collection_id", "entry_id", "mode"))
            if not cid or not eid or mode not in ("delete", "restore"):
                return ToolResult(ok=False, text="Needs collection_id, entry_id and mode (delete or restore).")
            client = client_factory()
            if mode == "delete":
                written = client.delete_entry(cid, eid)
                return result_of_write(written, "Removed the entry.", held="Not removed yet: it is waiting for a person to approve it.")
            written = client.update_entry(cid, eid, dict(args.get("restore") or {}))
            return result_of_write(written, "Put the entry back as it was.", held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The entry was not put back", work)

    return ToolSpec(
        name="revert_collection_entry", handler=handler, description="Undo an entry just written for the person: remove it, or put its earlier values back.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["collection_id", "entry_id", "mode"], "properties": {
            "collection_id": {"type": "string"}, "entry_id": {"type": "string"}, "mode": {"type": "string", "enum": ["delete", "restore"]},
            "restore": {"type": "object"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "entry"), timeout_seconds=45.0)


def remove_collection_field_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of a field a quick operation added: taken off only while no entry holds a value for it. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            cid, field_id = str(args.get("collection_id") or ""), str(args.get("field_id") or "")
            client = client_factory()
            collection = find_collection(client, cid)
            every = list(pick(collection, "custom_fields", "customFields") or [])
            if not field_id or not any(str(f.get("id")) == field_id for f in every):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text="The field is already gone.")
            if any(entry_values(e).get(field_id) not in (None, "", []) for e in all_entries(client, cid)):
                raise Unfit("The field was kept: entries already hold values in it. Remove it in the collection's settings if you still want to.")
            written = client.update_collection(cid, customFields=[f for f in every if str(f.get("id")) != field_id])
            return result_of_write(written, "Removed the field.", held="Not removed yet: it is waiting for a person to approve it.")

        return guarded("The field was not removed", work)

    return ToolSpec(
        name="remove_collection_field", handler=handler, description="Undo a field just added for the person, while it holds no values.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["collection_id", "field_id"], "properties": {"collection_id": {"type": "string"}, "field_id": {"type": "string"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "field"), timeout_seconds=45.0)


# ---------------------------------------------------------------- account settings

def setting_value_text(setting: Mapping[str, Any], value: Any) -> str:
    if setting.get("kind") == "on_off":
        return "on" if value else "off"
    labels = {str(c.get("value")): str(c.get("label")) for c in setting.get("choices") or ()}
    return labels.get(str(value), "not set" if value in (None, "") else str(value))


def elsewhere_text(answer: Mapping[str, Any]) -> str:
    return "; ".join(f"{row.get('what')}: {row.get('where')}" for row in answer.get("elsewhere") or ())


def read_account_settings_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            answer = factory().read_account_settings() or {}
            settings = answer.get("settings") or []
            if not settings:
                return ToolResult(ok=False, status=ToolStatus.FAILED, text="The settings could not be read.")
            lines = [f"- {s.get('name')}: {setting_value_text(s, s.get('value'))}" for s in settings]
            text = "Your settings:\n" + "\n".join(lines) + f"\nChanged only in the app. {elsewhere_text(answer)}."
            return ToolResult(ok=True, text=text, data={s.get("key"): s.get("value") for s in settings})

        return guarded("The settings could not be read", work)

    return ToolSpec(
        name="read_account_settings",
        handler=handler,
        description="Read the person's account settings: notifications and reminders, time zone, language, appearance and the AI task switches.",
        when_to_use="The person asks how a setting is set, or what they can change about notifications, reminders, time zone, language or appearance.",
        when_not_to_use="Quest, goal or collection questions.",
        parameters={"type": "object", "properties": {}},
        mutates=False, origin="standard",
        keywords=("settings", "notifications", "reminders", "timezone", "language", "theme", "preferences"),
        timeout_seconds=30.0)


def change_account_setting_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            words = str(args.get("setting") or "").strip()
            value = args.get("value")
            if not words or value in (None, ""):
                return ToolResult(ok=False, text="Needs the setting and its new value.")
            client = factory()
            answer = client.read_account_settings() or {}
            rows = [{"id": s["key"], "name": s.get("name"), "aliases": s.get("aliases") or [], "setting": s} for s in answer.get("settings") or ()]
            if not rows:
                return ToolResult(ok=False, status=ToolStatus.FAILED, text="The settings could not be read, so nothing was changed.")
            found = resolve_one(words, rows)
            if found is None:
                raise Unfit(f"Nothing was changed: {words!r} is not one setting I can change. I can change: {listed([str(r['name']) for r in rows])}. "
                            f"Changed only in the app: {elsewhere_text(answer)}.")
            setting = found["setting"]
            written = client.change_account_setting(setting["key"], value)
            done = data_of(written) or {}
            name = str(setting.get("name"))
            old, new = setting_value_text(setting, done.get("old")), setting_value_text(setting, done.get("new"))
            note = f" {done['note']}" if done.get("note") else ""
            devices = done.get("devices") or {}
            where = f" on your account and {len(devices)} {'device' if len(devices) == 1 else 'devices'}" if devices else ""
            if done and done.get("old") == done.get("new") and all(bool(v) == bool(done.get("new")) for v in devices.values()):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"{name} is already {new}; nothing was changed.{note}")
            result = result_of_write(written, f"{name} {'are' if str(name).endswith(('notifications', 'reminders')) else 'is'} now {new}{where} (was {old}).{note}",
                                     held=f"Not changed yet: {name} is waiting for a person to approve it.", empty=f"{name} was not changed.")
            if result.ok:
                result.data = {"key": setting["key"], "old": done.get("old"), "new": done.get("new"), **({"devices": devices} if devices else {})}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="change_account_setting",
        handler=handler,
        description=("Change one of the person's account settings that is safe to change and undo: notification channels, reminders and categories, time zone, "
                     "language, appearance, AI task switches. Never password, email address, billing, deletion or sharing: for those it says where in the app."),
        when_to_use="The person asks to turn a notification or reminder on or off, or to change their time zone, language or appearance. Never generated code for this.",
        when_not_to_use="A quest's or habit's own settings (update_quest_fields). Goals, notes or collections.",
        parameters={"type": "object", "required": ["setting", "value"], "properties": {
            "setting": {"type": "string", "description": "The setting in plain words, such as email notifications, push notifications, habit reminders, alarms, time zone, language, appearance."},
            "value": {"type": "string", "description": "on or off; a time zone as an IANA name such as America/Denver; a language; light or dark."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("setting", "settings", "notifications", "notification", "reminders", "alarm", "email", "push", "timezone", "language", "theme", "dark", "light", "turn", "off"),
        timeout_seconds=30.0)


def revert_account_setting_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of a setting a quick operation changed: its earlier value, and each device's own earlier value. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            key, value = str(args.get("key") or ""), args.get("value")
            if not key or value in (None, ""):
                return ToolResult(ok=False, text="Needs the setting's key and its earlier value.")
            written = client_factory().change_account_setting(key, value, devices=dict(args.get("devices") or {}) or None)
            return result_of_write(written, "Put the setting back.", held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The setting was not put back", work)

    return ToolSpec(
        name="revert_account_setting", handler=handler, description="Undo a setting just changed for the person.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["key", "value"], "properties": {"key": {"type": "string"}, "value": {}, "devices": {"type": "object"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "setting"), timeout_seconds=30.0)


# ---------------------------------------------------------------- a lasting preference

#: A preference about the person's day or week in general is their own, for every quest: it is kept where the planners read it.
SCHEDULE_ABOUT = ("schedule", "scheduling", "time", "times")
SHOWN_BEFORE = 300


def remember_preference_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            text = " ".join(str(args.get("text") or "").replace("\u2014", ", ").split())
            if not text:
                return ToolResult(ok=False, text="Needs the preference in the person's words.")
            about = str(args.get("about") or "").strip().lower()
            quest_id = "" if about in SCHEDULE_ABOUT else quest_id_of(args, ctx)
            replace = str(args.get("replace") or "").strip().lower() in ("true", "yes", "1")
            written = factory().remember_preference(text, quest_id=quest_id or None, replace=replace)
            done = data_of(written) or {}
            where = str(done.get("where") or "your preferences")
            if done.get("duplicate"):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"That is already saved in {where}, so nothing changed.")
            before = str(done.get("before") or "")
            said = before if len(before) <= SHOWN_BEFORE else before[:SHOWN_BEFORE].rstrip() + "..."
            what = (f"It replaced what was there, which read: \"{said}\"." if replace and before else "It was added to what was there." if before else "")
            result = result_of_write(written, f"Saved to {where}: \"{text}\" {what}".strip(), held="Not saved yet: it is waiting for a person to approve it.",
                                     empty="The preference was not saved.")
            if result.ok:
                result.data = {"revision_id": str(done.get("revision_id") or ""), "added": text, "quest_id": quest_id}
            return result

        return guarded("Nothing was saved", work)

    return ToolSpec(
        name="remember_preference",
        handler=handler,
        description=("Keep a lasting preference or rule the person states about how to plan or do things, added to what is already saved (never replacing it unless "
                     "they ask to replace it): in the preferences of the quest whose work it is about, or, when it is about their day or week in general, in their scheduling instructions."),
        when_to_use="The person states how things should be from now on (always, never, only, do not schedule), even in passing, or asks to remember it. Never generated code for this.",
        when_not_to_use="How to word this one reply. A one-off change to a goal, habit, collection or setting.",
        parameters={"type": "object", "required": ["text"], "properties": {
            "text": {"type": "string", "description": "The preference as one or two plain sentences in the person's own words, everything they said of it."},
            "about": {"type": "string", "description": "quest when a quest is open or named and it is about how or when they do that quest's work; schedule when it is about their day or week in general."},
            "quest_id": {"type": "string", "description": "The quest it is about."},
            "replace": {"type": "string", "description": "true only when the person asks to replace or overwrite what is saved."}}},
        mutates=True, workflow_step=False, origin="standard", context_args={"quest_id": "quest_id"},
        keywords=("preference", "preferences", "prefer", "remember", "always", "never", "only", "from", "now", "on"),
        timeout_seconds=30.0)


# ---------------------------------------------------------------- a quest's own texts, added to or replaced, with an undo

#: Field -> what a person calls it: the texts a quick operation writes, each through its own tool ``quick_write_<field>``.
QUEST_TEXTS: Mapping[str, str] = {"outcome": "outcome", "name": "name", "purpose": "purpose", "current_state": "current state",
                                  "acceptance_criteria": "acceptance criteria", "scope": "scope"}
#: The long texts words can be added to. A name and a vision statement are one sentence, only ever set whole.
ADDABLE_TEXTS = ("purpose", "current_state", "acceptance_criteria", "scope")


def quick_write_spec(field: str, env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))
    label = QUEST_TEXTS[field]

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            quest_id = quest_id_of(args, ctx)
            value = str(args.get("value") or "").replace("\u2014", ", ").strip()
            if not quest_id or not value:
                return ToolResult(ok=False, text=f"Needs the quest and the words for its {label}; nothing was written.")
            requested = str(args.get("user_asked_for_this_field") or "").strip().lower() in ("true", "yes", "1")
            if field == "scope" and not requested:      # the server's field gate does not cover the scope, so it is held here
                return ToolResult(ok=False, text="Not written: the person did not ask to change the scope. Suggest it in your reply instead.")
            change = str(args.get("change") or "").strip().lower()
            if change.startswith("merge") and field in ADDABLE_TEXTS:      # neither adding nor replacing keeps the text right: the full flow rewrites it
                return ToolResult(ok=False, text=f"Not written: the {label} has to be rewritten around this, keeping what still holds.")
            add = field in ADDABLE_TEXTS and not change.startswith("replace")
            written = factory().edit_quest_text(field, value, quest_id=quest_id, add=add, user_requested=requested,
                                                human_statement=str(args.get("human_statement") or "").strip())
            done = data_of(written) or {}
            where = str(done.get("where") or f"the quest's {label}")
            if done.get("duplicate"):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"{where[0].upper()}{where[1:]} already says that, so nothing changed.")
            before = str(done.get("before") or "")
            said = before if len(before) <= SHOWN_BEFORE else before[:SHOWN_BEFORE].rstrip() + "..."
            if add and before:
                text = f"Added to {where}: \"{value}\" What was there is kept."
            else:
                text = f"Changed {where} to: \"{value}\"" + (f" It read: \"{said}\"" if before else "")
            result = result_of_write(written, text, held=f"Not changed yet: the change to {where} is waiting for a person to approve it.", empty="Nothing was written.")
            if result.ok:
                result.data = {"revision_id": str(done.get("revision_id") or ""), "quest_id": quest_id, "old": said, "new": value}
            return result

        return guarded("Nothing was written", work)

    return ToolSpec(
        name=f"quick_write_{field}", handler=handler,
        description=f"Add to or set a quest's {label}, keeping the earlier text for an undo.",
        when_to_use="Only a quick operation.", when_not_to_use="Anything else: use update_quest_fields.",
        parameters={"type": "object", "required": ["value"], "properties": {
            "quest_id": {"type": "string", "description": "The quest it is about."},
            "value": {"type": "string", "description": "The words to add, or the whole new text, in the person's own words."},
            "change": {"type": "string", "description": "add, replace, or merge when the words change something already there."},
            "user_asked_for_this_field": {"type": "boolean", "description": "True when the person asked for this change."},
            "human_statement": {"type": "string", "description": "The person's own words asking for it."}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, context_args={"quest_id": "quest_id"},
        keywords=("quest", field.replace("_", " "), "add", "set", "change"), timeout_seconds=45.0)


def revert_quest_text_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of a preference or a quest text a quick operation wrote: the server puts the earlier text back from the copy it kept. Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            revision_id = str(args.get("revision_id") or "")
            if not revision_id:
                return ToolResult(ok=False, text="Needs the change to undo.")
            return result_of_write(client_factory().restore_quest_text(revision_id), "Put the earlier text back.",
                                   held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The earlier text was not put back", work)

    return ToolSpec(
        name="revert_quest_text", handler=handler, description="Undo a text just written for the person.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["revision_id"], "properties": {"revision_id": {"type": "string"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "text"), timeout_seconds=30.0)


# ---------------------------------------------------------------- scheduling (booking) links

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
DAY_GROUPS: Mapping[str, Sequence[int]] = {"weekdays": range(5), "weekends": (5, 6), "weekend": (5, 6), "every day": range(7), "daily": range(7), "all week": range(7)}


def weekdays_of(value: Any) -> List[int]:
    """``Tue, Thursday``, ``weekdays`` or ``Monday to Wednesday`` as the backend's day numbers (Monday 0)."""
    text = ", ".join(str(v) for v in value) if isinstance(value, list) else str(value or "")
    text = text.strip().lower()
    if text in DAY_GROUPS:
        return list(DAY_GROUPS[text])

    def day(word: str) -> int:
        found = [i for i, name in enumerate(WEEKDAYS) if len(word) >= 2 and name.startswith(word.rstrip("s."))]
        if len(found) != 1:
            raise Unfit(f"{word!r} is not a day of the week, so nothing was saved.")
        return found[0]

    days: set = set()
    for part in re.split(r"\s*(?:,|;|&|\band\b)\s*", text):
        if not part:
            continue
        span = re.split(r"\s*(?:-|\bto\b|\bthrough\b)\s*", part)
        if part in DAY_GROUPS:
            days.update(DAY_GROUPS[part])
        elif len(span) == 2:
            first, last = day(span[0]), day(span[1])
            days.update((first + i) % 7 for i in range((last - first) % 7 + 1))
        else:
            days.add(day(part))
    if not days:
        raise Unfit("Say which days.")
    return sorted(days)


def clock_of(value: Any, what: str) -> str:
    """``9``, ``9am``, ``2:30 pm`` or ``14:30`` as HH:MM."""
    found = re.fullmatch(r"\s*(\d{1,2})(?::(\d{2}))?\s*(a\.?m\.?|p\.?m\.?)?\s*", str(value).strip().lower())
    if not found:
        raise Unfit(f"{what} has to be a time such as 09:00 or 2pm, not {value!r}.")
    hour, minute, half = int(found.group(1)), int(found.group(2) or 0), (found.group(3) or "")[:1]
    if half:
        if not 1 <= hour <= 12:
            raise Unfit(f"{what} {value!r} is not a time of day.")
        hour = hour % 12 + (12 if half == "p" else 0)
    if hour > 23 or minute > 59:
        raise Unfit(f"{what} {value!r} is not a time of day.")
    return f"{hour:02d}:{minute:02d}"


def habit_time(value: Any) -> str:
    """A habit's time of day as the backend stores it (HH:MM)."""
    return clock_of(value, "The time")


def habit_days(value: Any, frequency: Any) -> List[str]:
    """A habit's days as the backend stores them for its frequency: weekday codes (``Mon`` to ``Sun``), or for a monthly, quarterly or yearly habit its dates
    (``15``; ``2-15``, the month of the quarter and the day; ``01-15``). The backend stores whatever it is sent, so anything else is refused here."""
    kind = str(frequency or "").strip().lower()
    if kind not in ("monthly", "quarterly", "yearly"):
        return [WEEKDAYS[d][:3].capitalize() for d in weekdays_of(value)]
    items = value if isinstance(value, (list, tuple)) else str(value or "").split(",")
    out: List[str] = []
    for word in (str(item).strip().lower() for item in items):
        if not word:
            continue
        day = re.fullmatch(r"(\d{1,2})(?:st|nd|rd|th)?", word)
        dated = re.fullmatch(r"(\d{1,2})-(\d{1,2})", word)
        if day and 1 <= int(day.group(1)) <= 31:
            out.append(str(int(day.group(1))))
        elif dated and kind == "quarterly" and 1 <= int(dated.group(1)) <= 3 and 1 <= int(dated.group(2)) <= 31:
            out.append(f"{int(dated.group(1))}-{int(dated.group(2))}")
        elif dated and kind == "yearly" and quest_day(f"2028-{int(dated.group(1)):02d}-{int(dated.group(2)):02d}"):     # a leap year, so 02-29 counts
            out.append(f"{int(dated.group(1)):02d}-{int(dated.group(2)):02d}")
        else:
            example = {"monthly": "1 or 15", "quarterly": "15, or 2-15 for the second month", "yearly": "01-15"}[kind]
            raise Unfit(f"This habit repeats {kind}, so its days are dates such as {example}, not {word!r}. Nothing was saved.")
    if not out:
        raise Unfit("Say which days.")
    return out


def days_text(days: Sequence[int]) -> str:
    days = sorted(days)
    short = [WEEKDAYS[d][:3].capitalize() for d in days]
    if len(days) > 2 and days == list(range(days[0], days[-1] + 1)):
        return f"{short[0]} to {short[-1]}"
    return ", ".join(short) or "no days"


def link_hours(link: Mapping[str, Any]) -> Dict[str, str]:
    return dict(pick(link, "working_hours", "workingHours") or {})


def link_text(link: Mapping[str, Any]) -> str:
    hours = link_hours(link)
    active = pick(link, "is_active", "isActive")
    parts = [f"{pick(link, 'duration_minutes', 'durationMinutes')} minutes", f"{days_text(pick(link, 'working_days', 'workingDays') or [])} {hours.get('start')} to {hours.get('end')}",
             "active" if active else "off (nobody can book it)"]
    return f"{link.get('title')}: {pick(link, 'booking_url', 'bookingUrl')} ({', '.join(parts)})"


def link_fields(args: Mapping[str, Any], existing: Mapping[str, Any]) -> Dict[str, Any]:
    """The backend's fields for only what the person said; a single new start or end keeps the other one."""
    fields: Dict[str, Any] = {}
    for key in ("title", "description"):
        if str(args.get(key) or "").strip():
            fields[key] = str(args[key]).strip()
    if args.get("duration_minutes") not in UNSAID:
        minutes = number_of(args["duration_minutes"], "The length")
        if minutes != int(minutes) or minutes <= 0:
            raise Unfit("The length is a whole number of minutes.")
        fields["duration_minutes"] = int(minutes)
    if args.get("days") not in UNSAID:
        fields["working_days"] = weekdays_of(args["days"])
    hours = {key: clock_of(args[key], f"The {key} time") for key in ("start", "end") if args.get(key) not in UNSAID}
    if hours:
        hours = {**link_hours(existing), **hours}
        if hours.get("start") and hours.get("end") and hours["start"] >= hours["end"]:
            raise Unfit(f"The hours have to start before they end, not {hours['start']} to {hours['end']}.")
        fields["working_hours"] = hours
    return fields


def find_link(client: Any, words: str) -> Mapping[str, Any]:
    links = [row for row in client.list_scheduling_links() or () if isinstance(row, Mapping) and row.get("id")]
    if not links:
        raise Unfit("There is no scheduling link yet.")
    words = str(words or "").strip()
    by_id = next((row for row in links if str(row["id"]) == words), None)
    if by_id is not None:
        return by_id
    if not words and len(links) == 1:
        return links[0]
    rows = [{"id": row["id"], "name": row.get("title"), "aliases": [str(row.get("slug") or "")], "link": row} for row in links]
    found = resolve_one(words, rows) if words else None
    if found is None and words:
        # "intro calls" for the link "Intro call": the one title whose words are the ones said, singular or plural.
        def stems(text: str) -> set:
            return {w.rstrip("s") for w in re.findall(r"\w+", text.lower()) if w not in NAME_WRAPPERS and w not in ("link", "booking", "scheduling", "page")}
        said = stems(words)
        near = [row for row in rows if said and said <= stems(str(row["name"]))]
        found = near[0] if len(near) == 1 else None
    if found is None:
        raise Unfit(f"Nothing was changed: say which scheduling link. You have: {listed([str(row.get('title')) for row in links])}.")
    return found["link"]


def read_scheduling_links_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            links = [row for row in factory().list_scheduling_links() or () if isinstance(row, Mapping)]
            text = "Your scheduling links:\n" + "\n".join(f"- {link_text(row)}" for row in links) if links else "You have no scheduling links yet."
            return ToolResult(ok=True, text=text, data={"count": len(links)})

        return guarded("The scheduling links could not be read", work)

    return ToolSpec(
        name="read_scheduling_links", handler=handler,
        description="Read the person's scheduling (booking) links: title, booking URL, days, hours, length and whether each can be booked.",
        when_to_use="The person asks for their booking or scheduling links, a booking URL, or the days, hours or length of one.",
        when_not_to_use="What is on their schedule (get_schedule). Changing a link.",
        parameters={"type": "object", "properties": {}}, mutates=False, origin="standard",
        keywords=("booking", "scheduling", "link", "url", "book", "availability"), timeout_seconds=30.0)


LINK_PARAMETERS: Mapping[str, Any] = {
    "duration_minutes": {"type": "integer", "description": "Length of one booking in minutes, only if said."},
    "days": {"type": "string", "description": "Days that can be booked, such as 'Tuesday, Thursday' or 'weekdays', only if said."},
    "start": {"type": "string", "description": "Earliest time of day, HH:MM, only if said."},
    "end": {"type": "string", "description": "Latest time of day, HH:MM, only if said."},
    "description": {"type": "string", "description": "Text shown on the booking page, only if said."}}


def create_scheduling_link_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            fields = link_fields(args, {})
            if not fields.get("title"):      # what people see when they book; the reply names it, and it can be renamed
                fields["title"] = f"{fields['duration_minutes']} minute meeting" if fields.get("duration_minutes") else "Meeting"
            written = factory().create_scheduling_link(fields)
            link = data_of(written) or {}
            hours = link_hours(link)
            days = [f"{WEEKDAYS[d].capitalize()}s" for d in sorted(pick(link, "working_days", "workingDays") or [])]
            when = f"{', '.join(days[:-1])} and {days[-1]}" if len(days) > 1 else "".join(days)
            assumed = [word for word, unsaid in (("length", "duration_minutes" not in fields), ("days", "working_days" not in fields),
                                                 ("hours", args.get("start") in UNSAID or args.get("end") in UNSAID)) if unsaid]
            text = (f"I created your booking link and named it \"{link.get('title')}\": {pick(link, 'booking_url', 'bookingUrl')}. "
                    f"People can book {pick(link, 'duration_minutes', 'durationMinutes')} minutes on {when} between {hours.get('start')} and {hours.get('end')} your time, "
                    f"up to {pick(link, 'window_days', 'windowDays')} days ahead."
                    + (f" You did not say the {' or '.join(assumed)}, so I used the usual {'ones' if len(assumed) > 1 or assumed[0] != 'length' else 'one'}." if assumed else ""))
            if pick(link, "location_type", "locationType") == "google_meet":
                text += " Bookings get a Google Meet link if your Google calendar is connected."
            result = result_of_write(written, text, held="Not created yet: the booking link is waiting for a person to approve it.", empty="No link was created.")
            if result.ok:
                result.data = {"link_id": link.get("id"), "url": pick(link, "booking_url", "bookingUrl"), "old": None, "new": link_text(link), "restore": {"is_active": False}}
            return result

        return guarded("No link was created", work)

    return ToolSpec(
        name="create_scheduling_link", handler=handler,
        description="Create a scheduling (booking) link others can book time with the person through.",
        when_to_use="The person asks for a new booking or scheduling link. Never generated code for this.",
        when_not_to_use="Putting a meeting or goal on their own schedule. Changing a link that exists (update_scheduling_link).",
        parameters={"type": "object", "required": [], "properties": {"title": {"type": "string", "description": "What the link is called; left out when the person names none."}, **LINK_PARAMETERS}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("booking", "scheduling", "link", "create", "book", "availability"), timeout_seconds=45.0)


def update_scheduling_link_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            client = factory()
            link = find_link(client, args.get("link"))
            fields = link_fields(args, link)
            if args.get("active") not in UNSAID:
                word = str(args["active"]).strip().lower()
                if word not in ("true", "false", "on", "off", "yes", "no"):
                    raise Unfit("A link is on or off.")
                fields["is_active"] = word in ("true", "on", "yes")
            if not fields:
                raise Unfit("Say what to change: title, length, days, hours, description, or on or off.")
            camel = {"duration_minutes": "durationMinutes", "working_days": "workingDays", "working_hours": "workingHours", "is_active": "isActive"}
            before = {key: pick(link, key, camel.get(key, "")) for key in fields}
            if before == fields:
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"Nothing to change: {link_text(link)}", data={"link_id": link["id"]})
            written = client.update_scheduling_link(str(link["id"]), fields)
            after = data_of(written) or {}
            text = f"Changed the booking link. Now: {link_text(after)}. Before: {link_text(link)}."
            if list(fields) == ["is_active"]:
                url = pick(after, "booking_url", "bookingUrl")
                text = (f"I turned your booking link \"{after.get('title')}\" on. People can book it again: {url}" if fields["is_active"] else
                        f"I turned off your booking link \"{after.get('title')}\", so nobody can book it for now. It is kept at {url} and you can turn it back on at any time.")
            result = result_of_write(written, text,
                                     held="Not changed yet: the change to the booking link is waiting for a person to approve it.", empty="The link was not changed.")
            if result.ok:
                result.data = {"link_id": link["id"], "old": link_text(link), "new": link_text(after),
                               "restore": {key: ("" if value is None else value) for key, value in before.items()}}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="update_scheduling_link", handler=handler,
        description="Change one of the person's scheduling (booking) links: title, length, days, hours, description, or turn it on or off. Links are never deleted here.",
        when_to_use="The person asks to change, turn off or turn on a booking link. Never generated code for this.",
        when_not_to_use="Making a new link (create_scheduling_link). Moving a goal or a meeting on their schedule.",
        parameters={"type": "object", "required": ["link"], "properties": {
            "link": {"type": "string", "description": "The link's title in the person's words (or its id)."},
            "title": {"type": "string", "description": "A new title, only if asked."}, **LINK_PARAMETERS,
            "active": {"type": "string", "enum": ["on", "off"], "description": "Whether people can book it, only if said."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("booking", "scheduling", "link", "change", "turn", "off", "hours", "days"), timeout_seconds=45.0)


def revert_scheduling_link_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    """The undo of a link a quick operation made or changed: earlier values put back; a new link is turned off (there is no delete). Offered only to that undo."""

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            link_id, restore = str(args.get("link_id") or ""), dict(args.get("restore") or {})
            if not link_id or not restore:
                return ToolResult(ok=False, text="Needs link_id and the earlier values.")
            written = client_factory().update_scheduling_link(link_id, restore)
            return result_of_write(written, "Turned the link off." if restore == {"is_active": False} else "Put the link back as it was.",
                                   held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The link was not put back", work)

    return ToolSpec(
        name="revert_scheduling_link", handler=handler, description="Undo a booking link just made or changed for the person.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["link_id", "restore"], "properties": {"link_id": {"type": "string"}, "restore": {"type": "object"}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, keywords=("undo", "link"), timeout_seconds=45.0)


# ---------------------------------------------------------------- a quest's plain settings

def quest_of_person(client: Any, quest_id: str) -> Mapping[str, Any]:
    state = client.get_my_quest(quest_id)
    quest = (state.get("state") if isinstance(state, Mapping) else None) or state
    if not isinstance(quest, Mapping) or not quest:
        raise Unfit("That quest could not be read, so nothing was changed.")
    return quest


def quest_day(value: Any) -> Optional[date]:
    try:
        return date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None


#: What each quest setting is called in a reply.
SETTING_NAMES: Mapping[str, str] = {"timeline_days": "the timeline", "start_date": "the start date", "area_of_life": "the area of life"}


def quest_field_write(client: Any, quest_id: str, key: str, value: Any) -> Callable[[], Any]:
    return lambda: client.edit_quest_field(quest_id, {key: value}, actor="ai", user_requested=True)


def write_each(writes: Sequence[Tuple[str, Callable[[], Any]]]) -> List[Tuple[str, ToolStatus, str]]:
    """``(setting, status, why)`` for every write. Each is its own request to Quest, so one that fails or waits says nothing about the others."""
    out: List[Tuple[str, ToolStatus, str]] = []
    for key, write in writes:
        try:
            out.append((key, result_of_write(write(), "", empty="").status, ""))
        except Exception as error:  # noqa: BLE001 -- QuestWriteError: the message carries Quest's reason
            out.append((key, status_of_error(error), str(error).rstrip(". ")))
    return out


def settings_result(outcomes: Sequence[Tuple[str, ToolStatus, str]], said: Mapping[str, str]) -> ToolResult:
    """One result saying what happened to each setting. It is ok when something was written (what to undo then travels with it), with the unwritten ones named."""
    lines: List[str] = []
    for key, status, why in outcomes:
        name, reason = SETTING_NAMES[key], f": {why}" if why else ""
        lines.append(said[key] if status in DONE_STATUSES else
                     f"The change to {name} is waiting for a person to approve it, so it has not changed yet." if status is ToolStatus.HELD else
                     f"It is not known whether {name} changed{reason}." if status is ToolStatus.UNKNOWN else
                     f"{name.capitalize()} was not changed{reason}.")
    statuses = [status for _, status, _ in outcomes]
    if ToolStatus.APPLIED in statuses:
        overall = ToolStatus.APPLIED
        if any(status not in DONE_STATUSES for status in statuses):
            lines.insert(0, "Only part of this was changed.")
    else:
        overall = next((s for s in (ToolStatus.UNKNOWN, ToolStatus.HELD, ToolStatus.REFUSED, ToolStatus.FAILED) if s in statuses), ToolStatus.NOOP)
    return ToolResult(ok=overall in DONE_STATUSES, status=overall, text=" ".join(lines))


def update_quest_settings_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            quest_id = str(args.get("quest_id") or ctx.quest_id or "").strip()
            if not quest_id:
                raise Unfit("Say which quest.")
            days, start, area = args.get("timeline_days"), args.get("start_date"), args.get("area_of_life")
            if days in UNSAID and start in UNSAID and area in UNSAID:
                raise Unfit("Say what to change: the timeline in days, the start date or the area of life.")
            client = factory()
            quest = quest_of_person(client, quest_id)
            fields: Dict[str, Any] = {}
            before: Dict[str, Any] = {}
            if days not in UNSAID:
                try:
                    number = int(float(str(days).split()[0]))
                except (ValueError, IndexError):
                    raise Unfit("The timeline is a number of days.")
                if not 1 <= number <= 3650:
                    raise Unfit("The timeline is between 1 and 3650 days.")
                fields["timeline_days"], before["timeline_days"] = number, pick(quest, "timeline_days", "timelineDays")
            if start not in UNSAID:
                day = quest_day(start)
                if day is None:
                    raise Unfit("The start date is a day, such as 2027-01-15.")
                fields["start_date"], before["start_date"] = day.isoformat(), pick(quest, "start_date", "startDate")
            chosen = None
            if area not in UNSAID:
                areas = [row for row in (client.list_areas() or []) if isinstance(row, Mapping) and row.get("id")]
                chosen = resolve_one(str(area), areas)
                if chosen is None:
                    raise Unfit(f"{area!r} does not name exactly one area of life, so nothing was changed. The areas are: {listed([str(a.get('name')) for a in areas])}.")
                before["area_of_life"] = pick(quest, "category_id", "categoryId")
            said: Dict[str, str] = {}
            writes = [(key, quest_field_write(client, quest_id, key, value)) for key, value in fields.items()]
            if chosen is not None:
                writes.append(("area_of_life", lambda: client.set_quest_area(quest_id, str(chosen["id"]))))
            outcomes = write_each(writes)
            written = [key for key, status, _ in outcomes if status is ToolStatus.APPLIED]
            if chosen is not None:
                said["area_of_life"] = f"The area of life is now {chosen.get('name')}" + (f" (was {quest.get('category')})." if quest.get("category") else ".")
            if "start_date" in fields:
                said["start_date"] = (f"The start date already is {fields['start_date']}, so nothing had to change." if str(before.get("start_date") or "")[:10] == fields["start_date"] else
                                      f"The start date is now {fields['start_date']}" + (f" (was {str(before['start_date'])[:10]})." if before.get("start_date") else "."))
            if "timeline_days" in fields:
                new_start = fields.get("start_date") if any(key == "start_date" and status in DONE_STATUSES for key, status, _ in outcomes) else None
                begins = quest_day(new_start or pick(quest, "start_date", "startDate") or pick(quest, "created_at", "createdAt"))
                ends = f", counted from its start on {begins.strftime('%B %d, %Y').replace(' 0', ' ')}, so it runs until {(begins + timedelta(days=fields['timeline_days'])).strftime('%B %d, %Y').replace(' 0', ' ')}" if begins else ""
                was = f" (was {before['timeline_days']} days)" if before.get("timeline_days") else ""
                already = before.get("timeline_days") == fields["timeline_days"]
                said["timeline_days"] = (f"The quest's timeline already is {fields['timeline_days']} days, so nothing had to change{ends}." if already else
                                         f"The quest's timeline is now {fields['timeline_days']} days{was}{ends}.")
            result = settings_result(outcomes, said)
            if result.ok:
                new = {**fields, **({"area_of_life": chosen["id"]} if chosen else {})}
                restore = {key: before[key] for key in written if before.get(key) not in (None, "")}
                result.data = {"quest_id": quest_id, "old": {key: before[key] for key in written}, "new": {key: new[key] for key in written},
                               "restore": restore if len(restore) == len(written) else {}}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="update_quest_settings", handler=handler,
        description="Change a quest's plain settings: its timeline (how many days it runs), its start date, or its area of life.",
        when_to_use="The person asks to change how long a quest runs, when it starts or which area of life it is in. Never generated code for this.",
        when_not_to_use="The quest's own words (vision, name, purpose, current state, preferences, criteria, scope) and its goals or habits.",
        parameters={"type": "object", "required": [], "properties": {
            "quest_id": {"type": "string", "description": "The quest (defaults to this chat's quest)."},
            "timeline_days": {"type": "integer", "description": "How many days the quest runs, only if said (weeks times 7, months times 30)."},
            "start_date": {"type": "string", "description": "YYYY-MM-DD, only if a new start date is said."},
            "area_of_life": {"type": "string", "description": "The area of life in the person's words, only if said."}}},
        mutates=True, workflow_step=False, origin="standard", context_args={"quest_id": "quest_id"},
        keywords=("quest", "timeline", "days", "duration", "start", "date", "area", "life"), timeout_seconds=45.0)


def revert_quest_settings_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            quest_id, restore = str(args.get("quest_id") or ""), dict(args.get("restore") or {})
            if not quest_id or not restore:
                return ToolResult(ok=False, text="Needs quest_id and the earlier values.")
            client = client_factory()
            area = restore.pop("area_of_life", None)
            writes = [(key, quest_field_write(client, quest_id, key, value)) for key, value in restore.items()]
            if area:
                writes.append(("area_of_life", lambda: client.set_quest_area(quest_id, str(area))))
            outcomes = write_each(writes)
            result = settings_result(outcomes, {key: f"Put {SETTING_NAMES[key]} back as it was." for key, _ in writes})
            if all(status in DONE_STATUSES for _, status, _ in outcomes):
                result.text = "Put the quest back as it was."
            return result

        return guarded("The quest was not put back", work)

    return ToolSpec(
        name="revert_quest_settings", handler=handler, description="Undo a change of a quest's settings just made for the person.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["quest_id", "restore"], "properties": {
            "quest_id": {"type": "string"}, "restore": {"type": "object", "description": "The earlier values."}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, timeout_seconds=45.0)


def habit_description(earlier: str, cue: str) -> str:
    """The habit's description with its cue (when in the day or after what it is done), kept on its own line."""
    kept = [line for line in str(earlier or "").splitlines() if not line.startswith("When: ")]
    return "\n".join(kept + [f"When: {cue}"]).strip()


def update_quest_habit_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            given = {key: args.get(key) for key in ("duration", "days", "time", "frequency", "new_name", "cue") if args.get(key) not in UNSAID and args.get(key) not in ([], 0)}
            if not given:
                raise Unfit("Say what to change on the habit: its length, days, time, when it is done or its name.")
            client = factory()
            habit = find_collection(client, args.get("habit"), habits_first=True)
            if not is_habit(habit):
                raise Unfit(f"{habit.get('name')} is not a habit, so nothing was changed.")
            schedule = habit.get("frequency") or {}
            changes: Dict[str, Any] = {}
            before: Dict[str, Any] = {}
            said: List[str] = []
            if "duration" in given:
                try:
                    changes["duration"] = int(float(str(given["duration"]).split()[0]))
                except (ValueError, IndexError):
                    raise Unfit("The length is a number of minutes.")
                before["duration"] = pick(schedule, "duration_minutes", "durationMinutes")
                said.append(f"{changes['duration']} minutes each time")
                # A timer habit keeps its target and often its description in minutes too: leaving them would contradict the new length.
                goal = pick(schedule, "duration_goal_minutes", "durationGoalMinutes")
                if goal is not None and goal != changes["duration"]:
                    changes["duration_goal_minutes"], before["duration_goal_minutes"] = changes["duration"], goal
                old = goal if goal is not None else before["duration"]
                earlier = str(habit.get("description") or "")
                renewed = re.sub(rf"\b{old}(?=[ -]?min)", str(changes["duration"]), earlier) if old is not None else earlier
                if renewed != earlier:
                    changes["description"], before["description"] = renewed, earlier
            if "days" in given:
                changes["days"] = habit_days(given["days"], given.get("frequency") or pick(schedule, "type", "type"))
                before["days"] = pick(schedule, "days", "days")
                said.append("on " + ", ".join(changes["days"]))
            if "frequency" in given:
                changes["frequency"], before["frequency"] = str(given["frequency"]).lower(), pick(schedule, "type", "type")
                said.append(changes["frequency"])
            if "time" in given:
                changes["time"], before["time"] = habit_time(given["time"]), pick(schedule, "time", "time")
                said.append(f"at {changes['time']}")
            if "cue" in given:
                earlier = str(habit.get("description") or "")
                changes["description"] = habit_description(changes.get("description", earlier), str(given["cue"]).strip())
                before["description"] = earlier
                said.append(str(given["cue"]).strip())
            if "new_name" in given:
                changes["name"], before["name"] = str(given["new_name"]).strip(), str(habit.get("name"))
                said.append(f"now called {changes['name']}")
            written = client.update_habit(str(habit["id"]), **changes)
            result = result_of_write(written, f"Changed the habit '{habit.get('name')}': {', '.join(said)}.",
                                     held="Not changed yet: the change to the habit is waiting for a person to approve it.", empty="The habit was not changed.")
            if result.ok:
                restore = {key: value for key, value in before.items() if value is not None}
                result.data = {"habit_id": str(habit["id"]), "old": before, "new": changes, "restore": restore if len(restore) == len(before) else {}}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="update_quest_habit", handler=handler,
        description="Change one habit the person already has: its minutes each time, weekdays, time of day, how often, when in the day it is done, or its name.",
        when_to_use="The person asks to change an existing habit, or adds a detail to a habit that already exists. Never generated code for this.",
        when_not_to_use="Making a new habit (create_quest_habit). Ticking a day done or logging minutes (add_collection_entry).",
        parameters={"type": "object", "required": ["habit"], "properties": {
            "habit": {"type": "string", "description": "The habit's name in the person's words (or its id)."},
            "duration": {"type": "integer", "description": "Minutes each time, only if said."},
            "days": {"type": "array", "items": {"type": "string"}, "description": "Weekday names (dates for a monthly, quarterly or yearly habit), only if said."},
            "time": {"type": "string", "description": "A clock time HH:MM, only if said."},
            "frequency": {"type": "string", "enum": ["daily", "weekly", "monthly", "quarterly", "yearly"], "description": "Only if said."},
            "cue": {"type": "string", "description": "When it is done, in words (after dinner), only if said."},
            "new_name": {"type": "string", "description": "Only if a rename is asked."}}},
        mutates=True, workflow_step=False, origin="standard",
        keywords=("habit", "change", "edit", "length", "minutes", "days", "time", "rename", "routine"), timeout_seconds=45.0)


def revert_quest_habit_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            habit_id, restore = str(args.get("habit_id") or ""), dict(args.get("restore") or {})
            if not habit_id or not restore:
                return ToolResult(ok=False, text="Needs habit_id and the earlier values.")
            return result_of_write(client_factory().update_habit(habit_id, **restore), "Put the habit back as it was.",
                                   held="Not restored yet: it is waiting for a person to approve it.")

        return guarded("The habit was not put back", work)

    return ToolSpec(
        name="revert_quest_habit", handler=handler, description="Undo a change of a habit just made for the person.",
        when_to_use="Only the undo of a quick operation.", when_not_to_use="Anything else.",
        parameters={"type": "object", "required": ["habit_id", "restore"], "properties": {
            "habit_id": {"type": "string"}, "restore": {"type": "object", "description": "The earlier values."}}},
        mutates=True, workflow_step=False, origin="standard", on_request_only=True, timeout_seconds=45.0)


#: A text that says when: a month, a year, or a length from now ("in 3 months").
DATE_SAID = re.compile(r"\b(?:january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|20\d\d|in \w+ (?:day|week|month|year)s?)\b", re.I)


def propose_quest_spec(env: Mapping[str, str], client_factory=None) -> ToolSpec:
    factory = client_factory or (lambda: quest_client_from_env(env))

    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            outcome = str(args.get("outcome") or "").strip()
            if not outcome:
                raise Unfit("Say what the new quest is for.")
            end = args.get("end_date")
            day = None if end in UNSAID or end == [] else quest_day(end)
            if end not in UNSAID and end != [] and day is None:
                raise Unfit("The end date is a day, such as 2027-03-31.")
            undated = day is not None and not DATE_SAID.search(outcome)
            if undated:      # a quest's outcome says by when, wherever it is read
                outcome = f"{outcome.rstrip(' .')} by {day.strftime('%B %d, %Y').replace(' 0', ' ')}"
            propose = getattr(factory(), "propose_quest", None)
            if propose is None:
                raise Unfit("A new quest is created in the app, under New quest.")
            area = args.get("area_of_life")
            written = propose(outcome, end_date=day.isoformat() if day else None, area=None if area in UNSAID or area == [] else str(area),
                              conv_id=str(ctx.value("conv_id") or "") or None)
            made = dict(getattr(written, "data", None) or {})
            until = quest_day(made.get("end_date"))
            ends = f", running until {until.strftime('%B %d, %Y').replace(' 0', ' ')}" if until and not undated else ""
            under = f", under {made['area']}" if made.get("area") else ""
            return ToolResult(ok=True, data=made, text=(f"Your new quest is on an approval card: '{outcome}'{ends}{under}. "
                                                        "It is not created yet. Approve the card and it is."))

        return guarded("No quest was proposed", work)

    return ToolSpec(
        name="propose_quest", handler=handler,
        description="Put a new quest on an approval card for the person: nothing is created until they approve it.",
        when_to_use="The person asks to start or create a new quest. Never generated code for this.",
        when_not_to_use="A goal, habit or anything else on a quest that already exists. Help with shaping what the quest should be.",
        parameters={"type": "object", "required": ["outcome"], "properties": {
            "outcome": {"type": "string", "description": "What the quest is for, in the person's words."},
            "end_date": {"type": "string", "description": "YYYY-MM-DD, only if a date or length is said."},
            "area_of_life": {"type": "string", "description": "Only if said."}}},
        mutates=True, workflow_step=False, origin="standard", keywords=("new", "quest", "create", "start"), timeout_seconds=60.0)


QUEST_RECORD_SPECS = (read_collection_spec, add_collection_entry_spec, update_collection_entry_spec, add_collection_field_spec,
                      read_account_settings_spec, change_account_setting_spec,
                      read_scheduling_links_spec, create_scheduling_link_spec, update_scheduling_link_spec,
                      update_quest_settings_spec, update_quest_habit_spec, propose_quest_spec, remember_preference_spec)
#: The quick writes of a quest's own texts, one tool each.
QUICK_WRITE_SPECS = tuple(partial(quick_write_spec, field) for field in QUEST_TEXTS)


def record_tool_specs(client_factory: Callable[[], Any], reads_only: bool = False) -> List[ToolSpec]:
    """The collection and settings tools over one client, for a chat host; the undo tools come along where writes are offered."""
    specs = [build({}, client_factory) for build in (*QUEST_RECORD_SPECS, *QUICK_WRITE_SPECS)]
    if reads_only:
        return [spec for spec in specs if not spec.mutates]
    return specs + [build(client_factory) for build in (revert_collection_entry_spec, remove_collection_field_spec, revert_account_setting_spec, revert_scheduling_link_spec, revert_quest_settings_spec, revert_quest_habit_spec, revert_quest_text_spec)]


def with_credentials(build):
    return lambda env: build(env) if quest_credentials_present(env) else None


QUEST_RECORD_BUILDERS = {build({}).name: with_credentials(build) for build in QUEST_RECORD_SPECS}
STANDARD_TOOL_BUILDERS.update(QUEST_RECORD_BUILDERS)
STANDARD_TOOL_BUILDERS.update({build({}).name: with_credentials(build) for build in QUICK_WRITE_SPECS})
QUEST_OPERATION_BUILDERS.update(QUEST_RECORD_BUILDERS)

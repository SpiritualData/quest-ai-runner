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

import re
from datetime import date, timedelta
from functools import partial
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS, ToolContext, ToolResult, ToolSpec, quest_client_from_env
from quest_ai_runner.world.tools.tools import data_of, quest_credentials_present, result_of_write
from quest_ai_runner.world.tools.tools_status import DONE_STATUSES, ToolStatus, status_of_error
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import QUEST_OPERATION_BUILDERS, quest_id_of
from quest_ai_runner.body.hands.quest_operations.tools_quest_collections import (UNSAID, NAME_WRAPPERS, Unfit, pick, resolve_one, listed, is_habit, find_collection, number_of, guarded, read_collection_spec, add_collection_entry_spec, update_collection_entry_spec,
    remove_collection_entry_spec, add_collection_field_spec, revert_collection_entry_spec, remove_collection_field_spec)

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
REPLIES_ABOUT = ("replies", "reply", "answers")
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
            quest_id = "" if about in SCHEDULE_ABOUT + REPLIES_ABOUT else quest_id_of(args, ctx)
            replace = str(args.get("replace") or "").strip().lower() in ("true", "yes", "1")
            written = factory().remember_preference(text, quest_id=quest_id or None, replace=replace, **({"about": "replies"} if about in REPLIES_ABOUT else {}))
            done = data_of(written) or {}
            where = str(done.get("where") or "your preferences")
            if done.get("duplicate"):
                return ToolResult(ok=True, status=ToolStatus.NOOP, text=f"That is already saved in {where}, so nothing changed.")
            before = str(done.get("before") or "")
            said = before if len(before) <= SHOWN_BEFORE else before[:SHOWN_BEFORE].rstrip() + "..."
            what = (f"It replaced what was there, which read: \"{said}\"." if replace and before else "It was added to what was there." if before else "")
            result = result_of_write(written, f"Saved to {where}: \"{text.rstrip('.')}\" {what}".strip(), held="Not saved yet: it is waiting for a person to approve it.",
                                     empty="The preference was not saved.")
            if result.ok:
                result.data = {"revision_id": str(done.get("revision_id") or ""), "added": text, "quest_id": quest_id}
            return result

        return guarded("Nothing was saved", work)

    return ToolSpec(
        name="remember_preference",
        handler=handler,
        description=("Keep a lasting preference or rule the person states about how to plan or do things, added to what is already saved (never replacing it unless "
                     "they ask to replace it): in the preferences of the quest whose work it is about, or, when it is about their day or week in general, in their scheduling instructions, "
                     "or, when it is about how they want to be answered (length, tone, one thing at a time), in how they like replies, which every later chat follows."),
        when_to_use="The person states how things should be from now on (always, never, only, do not schedule), even in passing, or asks to remember it. Never generated code for this.",
        when_not_to_use="A wish for this one reply only (shorten this, translate that). A one-off change to a goal, habit, collection or setting.",
        parameters={"type": "object", "required": ["text"], "properties": {
            "text": {"type": "string", "description": "The preference as one or two plain sentences in the person's own words, everything they said of it."},
            "about": {"type": "string", "description": "quest when a quest is open or named and it is about how or when they do that quest's work; schedule when it is about their day or week in general; replies when it is about how they want to be answered."},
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
SETTING_NAMES: Mapping[str, str] = {"timeline_days": "the timeline", "start_date": "the start date", "area_of_life": "the area of life", "state": "the state"}

#: The states a quest can be put in, with what is then so. A reached quest has no way back to active in Quest, so that change has no undo.
QUEST_STATES: Mapping[str, str] = {"archived": "is archived: out of their lists, with everything in it kept", "active": "is active", "completed": "is marked as reached"}


def quest_state(quest: Mapping[str, Any]) -> str:
    """The state a quest is in, in the words of ``QUEST_STATES``."""
    status = str(quest.get("status") or "").lower()
    if quest.get("archived") or status == "archived":
        return "archived"
    return "completed" if pick(quest, "goal_achieved", "goalAchieved") or status == "completed" else "active"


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
            state, end = args.get("state"), args.get("end_date")
            if all(value in UNSAID for value in (days, end, start, area, state)):
                raise Unfit("Say what to change: the timeline in days, the start date, the area of life or the state.")
            if state not in UNSAID and state not in QUEST_STATES:
                raise Unfit(f"A quest is {listed(list(QUEST_STATES))}.")
            client = factory()
            quest = quest_of_person(client, quest_id)
            fields: Dict[str, Any] = {}
            before: Dict[str, Any] = {}
            if end not in UNSAID:      # the day it should end is what a person says; how many days that is follows from the start
                ending = quest_day(end)
                if ending is None:
                    raise Unfit("The end date is a day, such as 2027-04-15.")
                begins = quest_day(start if start not in UNSAID else pick(quest, "start_date", "startDate") or pick(quest, "created_at", "createdAt"))
                if begins is None:
                    raise Unfit("The quest has no start date that could be read, so say when it starts too.")
                if ending <= begins:
                    raise Unfit(f"The end date has to be after the quest's start on {begins.isoformat()}.")
                days = (ending - begins).days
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
            if state not in UNSAID:
                before["state"] = quest_state(quest)
                if before["state"] == "completed" and state == "active":
                    raise Unfit("A quest that is marked as reached cannot be made active again.")
            said: Dict[str, str] = {}
            writes = [(key, quest_field_write(client, quest_id, key, value)) for key, value in fields.items()]
            if chosen is not None:
                writes.append(("area_of_life", lambda: client.set_quest_area(quest_id, str(chosen["id"]))))
            if "state" in before and state != before["state"]:
                writes.append(("state", lambda: client.set_quest_state(quest_id, state)))
            outcomes = write_each(writes)
            if "state" in before:
                if state == before["state"]:
                    outcomes.append(("state", ToolStatus.NOOP, ""))
                said["state"] = f"The quest {'already ' if state == before['state'] else ''}{QUEST_STATES[state]}."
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
                new = {**fields, **({"area_of_life": chosen["id"]} if chosen else {}), **({"state": state} if "state" in before else {})}
                restore = {key: before[key] for key in written if before.get(key) not in (None, "") and not (key == "state" and state == "completed")}
                result.data = {"quest_id": quest_id, "old": {key: before[key] for key in written}, "new": {key: new[key] for key in written},
                               "restore": restore if len(restore) == len(written) else {}}
            return result

        return guarded("Nothing was changed", work)

    return ToolSpec(
        name="update_quest_settings", handler=handler,
        description="Change a quest's plain settings: its timeline (how many days it runs, or the day it ends), its start date, its area of life, or whether it is active, archived or reached.",
        when_to_use="The person asks to change how long a quest runs, when it starts or which area of life it is in, or to archive it, bring it back or mark it as reached. Never generated code for this.",
        when_not_to_use="The quest's own words (vision, name, purpose, current state, preferences, criteria, scope) and its goals or habits.",
        parameters={"type": "object", "required": [], "properties": {
            "quest_id": {"type": "string", "description": "The quest (defaults to this chat's quest)."},
            "timeline_days": {"type": "integer", "description": "How many days the quest runs, only if said (weeks times 7, months times 30)."},
            "end_date": {"type": "string", "description": "YYYY-MM-DD the quest should end, when a date is said rather than a number of days. The start is read for you: never ask for it."},
            "start_date": {"type": "string", "description": "YYYY-MM-DD, only if a new start date is said."},
            "area_of_life": {"type": "string", "description": "The area of life in the person's words, only if said."},
            "state": {"type": "string", "enum": list(QUEST_STATES), "description": "Only if they ask for it: archived (out of the way, nothing is lost, it can come back), active (brought back) or completed (reached; it cannot be made active again)."}}},
        mutates=True, workflow_step=False, origin="standard", context_args={"quest_id": "quest_id"},
        keywords=("quest", "timeline", "days", "duration", "start", "date", "area", "life"), timeout_seconds=45.0)


def revert_quest_settings_spec(client_factory: Callable[[], Any]) -> ToolSpec:
    def handler(args: Dict[str, Any], ctx: ToolContext) -> ToolResult:
        def work() -> ToolResult:
            quest_id, restore = str(args.get("quest_id") or ""), dict(args.get("restore") or {})
            if not quest_id or not restore:
                return ToolResult(ok=False, text="Needs quest_id and the earlier values.")
            client = client_factory()
            area, state = restore.pop("area_of_life", None), restore.pop("state", None)
            writes = [(key, quest_field_write(client, quest_id, key, value)) for key, value in restore.items()]
            if area:
                writes.append(("area_of_life", lambda: client.set_quest_area(quest_id, str(area))))
            if state:
                writes.append(("state", lambda: client.set_quest_state(quest_id, str(state))))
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
            if made.get("created"):      # the host was told the person pressed the button for this: their press was the approval
                return ToolResult(ok=True, data=made, text=f"Created your new quest: '{outcome}'{ends}{under}.")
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


QUEST_RECORD_SPECS = (read_collection_spec, add_collection_entry_spec, update_collection_entry_spec, remove_collection_entry_spec, add_collection_field_spec,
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

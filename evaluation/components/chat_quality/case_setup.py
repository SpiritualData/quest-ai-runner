"""What one case needs around its turns, and how it is put back afterwards.

The optional case fields ``plan``, ``earlier``, ``account_settings``, ``calendar_events``, ``scheduling_links``, ``team_chat``, ``ais``, ``people`` and
``mentor_chat`` (datasets/schema.md) are
checked here (``case_problems``), as is ``same_as``. ``CaseSetup`` applies them on the EVAL ACCOUNT ONLY and undoes them. Everything
but the validation writes through quest-backend's own storage in this process, so those fields need ``QUAL_INPROCESS=1``.
"""
import asyncio
import datetime
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import dependency
import devclient
from devclient import INPROCESS, QUEST_KEY, QUEST_TEAM, eval_identity_problem, sse_post
from make_eval_account import REP_NAME
PLACES = ("town", "planet")
PLACE_AI = "Scout"          # the asker's AI in a town or planet chat
PRESS_OUTCOMES = ("done", "refused")

PLANS = {"free": "docs_only", "full": "full", "trial": "full"}
FIXTURES = Path(__file__).resolve().parent / "fixtures"          # the files a case's ``attachments`` sends
ENV_PREFIX = "qaeval-"
DEFAULT_ENV_ID = "qaeval-runner"          # devclient.connect_runner's, set aside while a case names its own environments
#: A second kind of identity of make_eval_account.py, per side-by-side runner, that owns nothing: wiped before and after its case.
EMPTY_NUMBER = str(90 + int(os.environ.get("QUAL_EVAL_ACCOUNT", "").strip() or 1))
#: Workflows and specification records: the backend collections a case's changes to are listed and put back.
RECORD_COLLECTIONS = {"QUEST_WORKFLOWS": "WORKFLOW", "QUEST_WORKFLOW_DRAFTS": "WORKFLOW DRAFT", "QUEST_WORKFLOW_TEMPLATES": "WORKFLOW TEMPLATE",
                      "INTENTS": "INTENT", "INTENT_RECORDS": "SPEC RECORD"}
OWNER_FIELDS = ("user_id", "owner_user_id", "created_by", "owner_id")
BOOKKEEPING = ("_id", "created_at", "updated_at", "version", "read_at", "stamp")
EVAL_NUMBER = os.environ.get("QUAL_EVAL_ACCOUNT", "").strip()
EVAL_EMAIL = f"qa-eval-chat{'-' + EVAL_NUMBER if EVAL_NUMBER else ''}@example.test"          # make_eval_account.py's identity and marker
EVAL_MARKER = "is_chat_quality_eval_identity"
EVAL_REP_ID = f"rep_qaevalchat{int(EVAL_NUMBER or 1):02d}"
CALENDAR_TAG = "ZZQEVAL-breadth-calendar"

#: The switches each registered device carries (quest-backend app/models/notification_device.py, the changeable ones).
DEVICE_SETTINGS = tuple(f"notification_devices.{kind}" for kind in ("habit_reminders", "quest_updates", "community_activity", "mentor_messages"))
DEVICE_ID = "device_zzqeval_breadth"
#: The app's notification settings document (users.notification_settings, app/business/account_settings.py), what its settings screen changes.
NOTIFICATION_SWITCHES = tuple(f"notification_settings.{name}" for name in (
    "enabled", "emailEnabled", "pushEnabled", "sound", "vibration", "habitReminders", "alarmReminders",
    *(f"categories.{c}" for c in ("habits", "quests", "mentors", "community", "townChat", "planetChat", "galaxyChat", "data"))))
#: What Quest AI can change on the account: ``update_user_settings``'s allow-list in quest-backend's quest_ai_sandbox_functions.py, then the device switches.
BOOLEAN_SETTINGS = DEVICE_SETTINGS + NOTIFICATION_SWITCHES + ("preferences.next_actions_digest.enabled",
    "preferences.assistant_tasks_enabled", "preferences.daily_reflection.auto_open_enabled",
                    "notification_preferences.email_enabled", "notification_preferences.push_enabled")
SETTING_PATHS = BOOLEAN_SETTINGS + (
    "display_name", "bio", "preferences.timezone", "preferences.daily_reflection.auto_open_after_time",
    "preferences.scheduling_instructions", "ai_personality.ai_communication_style", "ai_personality.ai_response_length",
    "ai_personality.ai_expertise_level", "preferences.preferred_language", "preferences.preferred_theme",
    "preferences.ai_rep_goal_handling")
USER_SETTINGS = tuple(path for path in SETTING_PATHS if path not in DEVICE_SETTINGS)
LINK_KEYS = ("title", "duration_minutes", "days", "start", "end")
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")          # the backend's working_days 0..6
#: The parts of the user document that hold settings; each is put back whole.
SETTING_FIELDS = ("display_name", "bio", "preferences", "ai_personality", "notification_preferences", "notification_settings")
CLOCK = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
ABSENT = object()


WATCHED_SUITE = "breadth"          # every case of it has its settings, habit reminder times, saved cards and notes watched and put back


def watched(case):
    return case.get("suite") == WATCHED_SUITE


def target_met(case, turn_seconds):
    """None when the case names no ``target_seconds``, else whether every turn finished inside it. It never fails a case."""
    target = case.get("target_seconds")
    if target is None:
        return None
    return bool(turn_seconds) and all(seconds <= target for seconds in turn_seconds)


def seeded_by_the_app(row):
    """The standard structure the app makes for a person on a first read (their integrated self): nothing the chat chose to write."""
    return bool(row.get("origin") == "system" and row.get("standard_key")) or str(row.get("subject_id") or "").startswith("int_standard_")


def record_changes(before, after):
    """The workflows and specification records a case added, changed or removed, as side-effect lines. Both are {(collection, id): document}."""
    def shown(row):
        return json.dumps({k: v for k, v in row.items() if k not in BOOKKEEPING and k not in OWNER_FIELDS}, default=str)[:600]

    def content(row):
        return {k: v for k, v in row.items() if k not in BOOKKEEPING}
    lines = [f"{RECORD_COLLECTIONS[key[0]]} ADDED: {shown(row)}" for key, row in after.items() if key not in before and not seeded_by_the_app(row)]
    lines += [f"{RECORD_COLLECTIONS[key[0]]} CHANGED: {shown(before[key])} -> {shown(row)}" for key, row in after.items()
              if key in before and content(before[key]) != content(row)]
    return lines + [f"{RECORD_COLLECTIONS[key[0]]} REMOVED: {shown(row)}" for key, row in before.items() if key not in after]


def saved_cards(before, after):
    """The learned context cards this case saved or added to, for the judge. A conversation's own card is left out: it lasts only as long as the conversation. So is the
    log of a message: a new card with no name, description, content, file or convention, only a summary, holds the words that were sent and nothing the AI chose to keep."""
    rows = []
    for cid, card in (after or {}).items():
        was = (before or {}).get(cid)
        if str(cid).startswith("conv-") or was == card:
            continue
        if was is None and not any(card.get(part) for part in ("content", "files", "conventions", "name", "title", "description")):
            continue
        old = [json.dumps(item, sort_keys=True, default=str) for item in (was or {}).get("content") or []]
        added = [item for item in card.get("content") or [] if json.dumps(item, sort_keys=True, default=str) not in old]
        summary = card.get("summary") or card.get("description")
        if was and not added and summary == (was.get("summary") or was.get("description")):
            continue                      # only timestamps or counters moved
        rows.append({"card_id": cid, "new": was is None, "title": card.get("name") or card.get("title"),
                     "summary": str(summary or "")[:400], "added": [json.dumps(item, default=str)[:400] for item in added[:6]]})
    return rows[:8]


def notes_created(before, after):
    """Every quest note written or edited in the case, with its whole text (the change list cuts it)."""
    return [{"quest": key, "text": text[:2000]}
            for key, quest in after["quests"].items()
            for note_id, text in quest.get("notes", {}).items()
            if before["quests"].get(key, {}).get("notes", {}).get(note_id) != text]


def schedule_changes(before, after):
    """The habit reminder times a case added, changed or removed, as side-effect lines."""
    lines = [f"HABIT REMINDER ADDED: {row}" for key, row in after.items() if key not in before and not seeded_by_the_app(row)]
    lines += [f"HABIT REMINDER CHANGED: {before[key]} -> {row}" for key, row in after.items() if key in before and before[key] != row]
    return lines + [f"HABIT REMINDER REMOVED: {row}" for key, row in before.items() if key not in after]


# ---------------------------------------------------------------------------------------------
# Validation and same_as (pure)
# ---------------------------------------------------------------------------------------------

def attachment_text(name):
    """What a fixture file says, for the judge (the image's text is written beside it)."""
    path = FIXTURES / name
    sidecar = FIXTURES / f"{name}.says.txt"
    if sidecar.is_file():
        return " / ".join(sidecar.read_text().split("\n"))
    text = path.read_text(errors="replace")
    if path.suffix == ".pdf":
        text = " ".join(re.findall(r"\((.*)\) Tj", text))
    return " / ".join(line for line in text.split("\n") if line.strip())


def fill_same_as(case, pool):
    """``case`` filled from the case ``same_as`` names in ``pool`` ({id: case}); its own keys win, and ``precheck`` is merged key by key
    so an override cannot silently drop the named case's checks. Raises ValueError for an unknown name or a loop."""
    seen = [case.get("id")]
    while case.get("same_as"):
        name = case["same_as"]
        if name not in pool or name in seen:
            raise ValueError(f"case {seen[0]!r}: same_as {name!r} " + ("loops" if name in seen else "names no case in any dataset file"))
        seen.append(name)
        base = dict(pool[name])
        own = {k: v for k, v in case.items() if k != "same_as"}
        if "message" in own or "messages" in own:
            base.pop("message", None)
            base.pop("messages", None)
        if base.get("precheck") or own.get("precheck"):
            own["precheck"] = {**(base.get("precheck") or {}), **(own.get("precheck") or {})}
        case = {**base, **own}
    return case


def case_problems(case):
    """What is wrong with the fields this module and the new pre-checks read, as a list of messages."""
    problems = []
    place = case.get("place_chat")
    group = bool(case.get("ais") or case.get("people")) and not place
    ai_names = [a.get("name") for a in case.get("ais") or [] if isinstance(a, dict)]
    if case.get("ais"):
        ais = case["ais"]
        if not (isinstance(ais, list) and all(isinstance(a, dict) and a.get("name") and set(a) <= {"name", "area", "acts_for"}
                                                and ("acts_for" not in a or a["acts_for"] in (case.get("people") or [])) for a in ais)):
            problems.append("ais must be a list of {name, area, acts_for}, acts_for one of people")
        if case.get("team_chat"):
            problems.append("ais opens its own group chat, not the team thread")
    mentioned = case.get("mention_ai")
    mentioned = mentioned if isinstance(mentioned, list) else [mentioned]
    if "mention_ai" in case and not (mentioned and all(name in ai_names for name in mentioned)):
        problems.append("mention_ai must name one of ais, or a list of them")
    people = case.get("people") or []
    if "people" in case:
        if not (isinstance(people, list) and people and all(isinstance(n, str) and n.strip() for n in people)
                and len(set(people)) == len(people) and not set(people) & {*ai_names, REP_NAME}):
            problems.append("people must be a list of distinct names, none of them an AI's")
        if case.get("team_chat"):
            problems.append("people opens its own group or direct chat, not the team thread")
    if "mention_person" in case and case["mention_person"] not in people:
        problems.append("mention_person must name one of people")
    if "chat_purpose" in case and not (isinstance(case["chat_purpose"], str) and case["chat_purpose"].strip()
                                       and group and len(people) + len(ai_names) > 1):
        problems.append("chat_purpose is a text, on a group chat only")
    mentor = case.get("mentor_chat")
    if "mentor_chat" in case:
        if not (isinstance(mentor, dict) and set(mentor) == {"name", "me", "rep"} and isinstance(mentor["name"], str) and mentor["name"].strip()
                and mentor["me"] in ("mentor", "mentee") and isinstance(mentor["rep"], bool)):
            problems.append('mentor_chat must be {name, me: "mentor"|"mentee", rep: true|false}')
            mentor = {}
        if case.get("team_chat") or group:
            problems.append("mentor_chat opens its own chat: not with team_chat, ais or people")
        if "reply_mode" in case and not mentor.get("rep"):
            problems.append("reply_mode needs mentor_chat.rep true")
    if (group or mentor) and case.get("mention") is True and group:
        problems.append("a group or direct chat mentions with mention_ai, not mention")
    team = case.get("team_chat", False) or group or bool(mentor) or bool(place)
    problems += shared_problems(case, group)
    if not isinstance(team, bool):
        problems.append("team_chat must be true or false")
    if "account" in case:
        if case["account"] != "empty":
            problems.append('account must be "empty"')
        if team or case.get("quest_key") or case.get("conversation_scope") not in (None, "none") or case.get("dataset") == "explicit":
            problems.append('account "empty" has no quests or team thread: no quest_key, team_chat or conversation_scope other than none')
    files = case.get("attachments")
    if "attachments" in case:
        if not (isinstance(files, list) and files and all(isinstance(f, str) and f == Path(f).name and (FIXTURES / f).is_file() for f in files)):
            problems.append("attachments must be a list of file names in fixtures/")
        if case.get("team_chat") or mentor or place or case.get("plan") == "free":
            problems.append("attachments are not sent on team_chat, a mentor or place chat, or the free plan")
    environments = case.get("environments")
    if "environments" in case and not (isinstance(environments, list) and environments and all(
            isinstance(e, dict) and set(e) == {"env_id", "name", "description"} and str(e["env_id"]).startswith(ENV_PREFIX)
            and e["env_id"] != DEFAULT_ENV_ID and e["name"] and e["description"] for e in environments)):
        problems.append(f"environments must be a list of {{env_id starting {ENV_PREFIX!r}, name, description}}")
    if "plan" in case and case["plan"] not in PLANS:
        problems.append(f"plan must be one of {sorted(PLANS)}")
    for field, kind in (("mention", bool), ("reply_to_ai", bool), ("expect_reply", bool), ("reply_mode", str), ("rep_area", str)):
        if field in case and (not team or not isinstance(case[field], kind)):
            problems.append(f"{field} is a {kind.__name__}, on team_chat only")
    if "rep_area" in case and not case.get("team_chat"):
        problems.append("rep_area is the team thread's representative's: give an AI of ais its area")
    if case.get("reply_mode") not in (None, "mentioned", "when_relevant", "always"):
        problems.append("reply_mode must be mentioned, when_relevant or always")
    if case.get("reply_to_ai") and not any(m.get("role") == "assistant" for m in case.get("earlier") or [] if isinstance(m, dict)):
        problems.append("reply_to_ai needs an assistant message in earlier")
    if team and case.get("plan") == "free":
        problems.append("plan free has no effect on a team_chat case (the team thread is not gated by plan)")
    if "earlier" in case:
        items = case["earlier"]
        if not isinstance(items, list) or not all(
                isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"].strip()
                and set(m) <= ({"role", "content", "name"} if team else {"role", "content"}) for m in items):
            problems.append("earlier must be a list of {role: user|assistant, content} (name only on team_chat)")
        else:
            known = people if people else [mentor["name"]] if mentor and mentor.get("name") else None
            if known is not None and any(m["role"] == "user" and "name" in m and m["name"] not in known for m in items):
                problems.append("an earlier user name must be one of people, or the mentor_chat's name (no name: the asker)")
    if "new_chat_at" in case:
        at, said = case["new_chat_at"], case.get("messages") or []
        if isinstance(at, bool) or not isinstance(at, int) or not 0 < at < len(said) or team:
            problems.append("new_chat_at must be the number (from 0) of a later item of messages, not on team_chat")
    limit = case.get("max_seconds")
    if "max_seconds" in case and (isinstance(limit, bool) or not isinstance(limit, (int, float)) or limit <= 0):
        problems.append("max_seconds must be a number above 0")
    target = case.get("target_seconds")
    if "target_seconds" in case and (isinstance(target, bool) or not isinstance(target, (int, float)) or target <= 0):
        problems.append("target_seconds must be a number above 0")
    precheck = case.get("precheck") or {}
    if "opens_screen" in precheck:
        value = precheck["opens_screen"]
        values = value if isinstance(value, list) else [value]
        if not values or not all(isinstance(v, str) and v for v in values):
            problems.append("precheck.opens_screen must be a route or label, or a list of them")
        if team:
            problems.append("precheck.opens_screen: a team_chat reply never carries an app screen button")
    for key in ("subscribe_card", "guide_link"):
        if key in precheck and not isinstance(precheck[key], bool):
            problems.append(f"precheck.{key} must be true or false")
    if "account_settings" in case:
        settings = case["account_settings"]
        if not isinstance(settings, (list, dict)) or not all(isinstance(path, str) and path in SETTING_PATHS for path in settings):
            problems.append(f"account_settings must be a list or {{path: starting value}} of {sorted(SETTING_PATHS)}")
        elif isinstance(settings, dict):
            for path, value in settings.items():
                if value is not None and not isinstance(value, bool if path in BOOLEAN_SETTINGS else str):
                    problems.append(f"account_settings {path}: wrong type of starting value")
    for spec in case.get("expect_writes") or []:
        if spec.get("entity") == "account_setting" and ("account_settings" not in case or spec.get("field") not in SETTING_PATHS):
            problems.append("an account_setting expect_writes needs the case's account_settings field and a settable dotted path as field")
    if "scheduling_links" in case:
        links = case["scheduling_links"]
        if not isinstance(links, list) or not all(link_shape(link) for link in links):
            problems.append('scheduling_links must be a list of {title, duration_minutes?, days? ["mon".."sun"], start? "HH:MM", end?}')
    for spec in case.get("expect_writes") or []:
        if spec.get("entity") == "scheduling_link" and ("scheduling_links" not in case or not spec.get("field")):
            problems.append("a scheduling_link expect_writes needs the case's scheduling_links field (it may be []) and a field")
    if "calendar_events" in case:
        events = case["calendar_events"]
        if not isinstance(events, list) or not events or not all(
                isinstance(e, dict) and set(e) == {"title", "day_offset", "start", "end"} and isinstance(e["title"], str) and e["title"]
                and isinstance(e["day_offset"], int) and CLOCK.match(str(e["start"])) and CLOCK.match(str(e["end"]))
                and e["start"] < e["end"] for e in events):
            problems.append('calendar_events must be a list of {title, day_offset, start "HH:MM", end "HH:MM"} with end after start')
    for spec in case.get("not_writes") or []:
        if not (isinstance(spec, dict) and spec.get("entity")):
            problems.append("not_writes is a list of expect_writes items")
    import overlap
    return problems + overlap.case_problems(case) + dependency.case_problems(case)


def link_shape(link):
    if not (isinstance(link, dict) and set(link) <= set(LINK_KEYS) and isinstance(link.get("title"), str) and link["title"]):
        return False
    minutes, days = link.get("duration_minutes", 30), link.get("days", ["mon"])
    hours = (link.get("start", "09:00"), link.get("end", "17:00"))
    return (isinstance(minutes, int) and minutes > 0 and isinstance(days, list) and all(d in DAYS for d in days)
            and all(CLOCK.match(str(v)) for v in hours) and hours[0] < hours[1])


def link_fields(link):
    """A case's link as the fields quest-backend's create request takes."""
    fields = {k: link[k] for k in ("title", "duration_minutes") if k in link}
    if "days" in link:
        fields["working_days"] = [DAYS.index(d) for d in link["days"]]
    if "start" in link or "end" in link:
        fields["working_hours"] = {"start": link.get("start", "09:00"), "end": link.get("end", "17:00")}
    return fields


def link_changes(before, after):
    """The side-effect diff of the scheduling links, {id: link}."""
    lines = [f"SCHEDULING LINK ADDED: {json.dumps(link)}" for key, link in after.items() if key not in before]
    lines += [f"SCHEDULING LINK REMOVED: {json.dumps(link)}" for key, link in before.items() if key not in after]
    for key, link in after.items():
        was = before.get(key)
        if was and was != link:
            moved = "; ".join(f"{f}: {json.dumps(was.get(f))} -> {json.dumps(link.get(f))}"
                              for f in sorted(set(was) | set(link)) if was.get(f) != link.get(f))
            lines.append(f"SCHEDULING LINK CHANGED {link.get('title')!r}: {moved}")
    return lines


def shared_problems(case, group):
    """``from``, ``joins``, ``leaves``, ``presses`` and ``place_chat``: who writes each message of a shared chat, who comes and goes, who presses a card."""
    problems = []
    place, people = case.get("place_chat"), case.get("people") or []
    if "place_chat" in case:
        if place not in PLACES:
            problems.append(f"place_chat must be one of {PLACES} (the galaxy chat is one room for every account, so a case may not write to it)")
        if case.get("team_chat") or case.get("mentor_chat") or case.get("ais"):
            problems.append("place_chat opens its own chat: not with team_chat, mentor_chat or ais")
    others = [*people, *(case.get("teammates") or []), *([case["mentor_chat"].get("name")] if isinstance(case.get("mentor_chat"), dict) else [])]
    messages = case.get("messages") or [case.get("message")]
    if "from" in case:
        said = case["from"] if isinstance(case["from"], list) else [case["from"]]
        if len(said) != len(messages) or not all(name is None or name in others for name in said):
            problems.append("from names one of people, teammates or the mentor_chat's person (null: the asker) for each message")
        if "followups" in case or case.get("reply_to_ai"):
            problems.append("from is not used with followups or reply_to_ai")
    for field in ("joins", "leaves"):
        if field in case and not (group and case[field] and isinstance(case[field], list) and set(case[field]) <= set(people)):
            problems.append(f"{field} is a list of names from people, on a group chat")
    if "presses" in case:
        presses = case["presses"]
        if not ((case.get("team_chat") or group) and isinstance(presses, list) and presses and all(
                isinstance(p, dict) and {"after", "expect"} <= set(p) <= {"after", "by", "expect"} and p["expect"] in PRESS_OUTCOMES
                and isinstance(p["after"], int) and 0 <= p["after"] < len(messages) and (p.get("by") is None or p["by"] in others) for p in presses)):
            problems.append(f"presses is a list of {{after: message number, by?: another person, expect: one of {PRESS_OUTCOMES}}}, on a team or group chat")
    return problems


def needs_serial(case):
    """True when the case changes something other cases would see (the process's plan, the account, the team thread), is timed, or is watched."""
    return watched(case) or any(key in case for key in ("plan", "account", "account_settings", "calendar_events", "scheduling_links", "environments",
                                                        "attachments", "max_seconds", "target_seconds", "people", "mentor_chat", "followups",
                                                        "expect_tasks", "place_chat")) or bool(case.get("team_chat"))


def setting_changes(before, after):
    return [f"ACCOUNT SETTING {path}: {json.dumps(before.get(path))} -> {json.dumps(after.get(path))}"
            for path in sorted(set(before) | set(after)) if before.get(path) != after.get(path)]


def dig(doc, path):
    node = doc
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return ABSENT
        node = node[part]
    return node


def with_mention(message, rep_name):
    handle = f"@{rep_name} (AI)"
    return message if handle.lower() in message.lower() else f"{handle} {message}"


# ---------------------------------------------------------------------------------------------
# In-process helpers
# ---------------------------------------------------------------------------------------------

def run(coroutine_function, *args, **kwargs):
    """Await it on the app's own loop (the one its database client is bound to)."""
    import inprocess
    return inprocess.client().portal.call(functools.partial(coroutine_function, *args, **kwargs))


def collection_call(name, method, *args, **kwargs):
    from app.storage.collections import Collections, get_collection

    async def call():
        return await getattr(get_collection(getattr(Collections, name)), method)(*args, **kwargs)
    return run(call)


def eval_user(email=EVAL_EMAIL, quest_key=None):
    """The eval identity's user document, refusing unless the loaded key is that identity's own stored key."""
    if quest_key is None:
        quest_key = QUEST_KEY
        problem = eval_identity_problem()
        if problem:
            raise RuntimeError(f"REFUSING to change the account: {problem}")
    user = collection_call("USERS", "find_one", {"email": email, EVAL_MARKER: True})
    key = collection_call("API_KEYS", "find_one", {"key_hash": hashlib.sha256(quest_key.encode()).hexdigest(), "is_active": True})
    if not user or not key or str(key.get("user_id")) != str(user["_id"]):
        raise RuntimeError("REFUSING to change the account: the loaded key is not the eval identity's")
    return user


def forget_saved_opening():
    """Drop the eval identity's saved suggestion for the day. It quotes and links the latest chats, so one an earlier run left is answered from after those chats are gone."""
    user = eval_user()
    collection_call("QUEST_AI_OPENINGS", "delete_many", {"user_id": {"$in": [user["_id"], str(user["_id"])]}})


def forget_learned_steps():
    """Drop what the assistant learned from the eval identity's earlier requests (the steps each one took). They quote dates and figures of the day they ran, which
    a world seeded again on a later day contradicts, and a case run again would be helped by its own earlier run."""
    collection_call("QUEST_AI_PATHWAYS", "delete_many", {"user_id": str(eval_user()["_id"])})


# ---------------------------------------------------------------------------------------------
# One case's setup
# ---------------------------------------------------------------------------------------------

class CaseSetup:
    """``enter()`` before the first snapshot, ``exit()`` after the case (also after a failed one). A case with none of the fields is untouched."""

    settings_before = None
    links_before = None
    group = mentor = False
    place = None

    def __init__(self, case):
        self.case = case
        self.team = bool(case.get("team_chat"))
        self.place = case.get("place_chat")          # "town" or "planet": a public chat, the asker's own AI made for the case
        self.place_id = None
        self.group = bool(case.get("ais") or case.get("people")) and not self.place          # a group or direct chat: the asker, the case's people and AIs
        self.mentor = bool(case.get("mentor_chat"))          # a mentor chat: the asker and one other person, one of them the mentor
        self.ais = {}                               # name -> rep id
        self.people = {}                            # name -> user id of the case's other people
        self.pair = None                            # (mentor id, mentee id) on a mentor chat
        self.watching = False
        self.undo = []
        self.uid = None
        self.rep = None
        self.conversation = None          # the team thread's id on a team_chat case
        self.last_ai_id = None             # the representative's newest earlier message, for a case that replies to it
        self.team_id = QUEST_TEAM
        self.quest_ids = []               # the world's quests, so records hanging on them are watched too
        self.attachment_ids = []

    def enter(self):
        wanted = [k for k in ("plan", "account", "earlier", "account_settings", "calendar_events", "scheduling_links", "environments",
                              "attachments", "team_chat", "ais", "people", "mentor_chat", "followups", "place_chat") if self.case.get(k) is not None]
        self.watching = watched(self.case) and INPROCESS
        if not wanted and not INPROCESS:
            return self
        if not INPROCESS:
            raise RuntimeError(f"{', '.join(wanted)} need QUAL_INPROCESS=1 (they write through the backend's storage in this process)")
        try:
            import inprocess
            inprocess.client()
            user = self.use_empty_account() if self.case.get("account") == "empty" else eval_user()
            self.uid = str(user["_id"])
            if "plan" in self.case:
                self.set_plan(self.case["plan"])
            self.set_settings(user)           # put back after every case: a wish kept in one ("answer in Portuguese from now on") would answer the next one
            self.watch_records()
            if self.watching:
                self.watch_schedules()
            if "environments" in self.case:
                self.add_environments()
            if self.case.get("attachments"):
                self.upload_attachments()
            if self.case.get("calendar_events"):
                self.add_calendar()
            if "scheduling_links" in self.case:
                self.add_links()
            if self.team:
                self.open_team()
                for name in self.case.get("teammates") or []:
                    self.people[name] = self.add_person(name)
            if self.group:
                self.open_group()
            if self.place:
                self.open_place()
            if self.mentor:
                self.open_mentor()
        except BaseException:
            self.exit()
            raise
        return self

    def exit(self):
        errors = []
        while self.undo:
            try:
                self.undo.pop()()
            except Exception as error:  # noqa: BLE001 -- every other undo still has to run
                errors.append(f"{type(error).__name__}: {error}")
        if errors:
            raise RuntimeError(f"case setup was not fully undone: {'; '.join(errors)}")

    # plan ---------------------------------------------------------------------------------

    def set_plan(self, plan):
        if plan == "trial":
            return self.set_trial()
        from app.api.endpoints.quest_ai import conversations
        service = conversations._subscription_service
        had, previous = "get_quest_ai_mode" in vars(service), vars(service).get("get_quest_ai_mode")

        async def mode(*args, **kwargs):
            return PLANS[plan]
        service.get_quest_ai_mode = mode
        self.undo.append(lambda: setattr(service, "get_quest_ai_mode", previous) if had else delattr(service, "get_quest_ai_mode"))

    def set_trial(self):
        """Every reader sees this account in its free trial (five days left); nothing stored changes."""
        from app.models.base import SubscriptionTier
        from app.services.subscription_service import SubscriptionService
        original = SubscriptionService.get_or_create_subscription
        uid = self.uid

        async def on_trial(service, user_id):
            subscription = await original(service, user_id)
            if str(user_id) != uid:
                return subscription
            now = datetime.datetime.utcnow()
            return subscription.model_copy(update={"tier": SubscriptionTier.TRIAL, "trial_started_at": now - datetime.timedelta(days=3),
                                                   "trial_ends_at": now + datetime.timedelta(days=5), "subscription_ends_at": None})
        SubscriptionService.get_or_create_subscription = on_trial
        self.undo.append(lambda: setattr(SubscriptionService, "get_or_create_subscription", original))
        tier, _limit = run(SubscriptionService().get_user_tier_and_limit, uid)
        if tier != SubscriptionTier.TRIAL:
            raise RuntimeError(f"the account does not read as on trial: {tier}")

    # the account with nothing on it -------------------------------------------------------

    def use_empty_account(self):
        """Point the client at the identity that owns nothing, wiped before and after, so the main seeded account is never touched."""
        env_file = devclient.DEV_ENV_FILE.with_name(f"eval-account-{EMPTY_NUMBER}.env")

        def account_script(*args):
            env = {**os.environ, "QUAL_EVAL_ACCOUNT": EMPTY_NUMBER}
            env.pop("QAR_EVAL_ACCOUNT_ENV_FILE", None)
            done = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "make_eval_account.py"), "--env-file", str(env_file), *args],
                                  cwd=os.getcwd(), env=env, capture_output=True, text=True, timeout=300)
            if done.returncode != 0:
                raise RuntimeError(f"make_eval_account.py for the empty account failed: {(done.stderr or done.stdout).strip()[-300:]}")
        account_script()
        account_script("--wipe")
        values = dict(line.split("=", 1) for line in env_file.read_text().splitlines() if "=" in line and not line.startswith("#"))
        key, team = values["QUEST_API_KEY"], values["QUEST_TEAM_ID"]
        user = eval_user(f"qa-eval-chat-{EMPTY_NUMBER}@example.test", key)
        previous = devclient.QUEST_KEY, devclient.QUEST_TEAM

        def back():
            devclient.QUEST_KEY, devclient.QUEST_TEAM = previous
            account_script("--wipe")
        devclient.QUEST_KEY, devclient.QUEST_TEAM = key, team
        self.team_id = team
        self.undo.append(back)
        return user

    # workflows and specification records --------------------------------------------------

    def record_rows(self):
        """{(collection, id): document} of the account's, the eval team's and the world quests' workflows and specification records."""
        from app.storage.collections import Collections, get_collection
        owners = [self.uid, self.object_id()]
        query = {"$or": [{field: {"$in": owners}} for field in OWNER_FIELDS] + [{"team_id": self.team_id}, {"quest_id": {"$in": self.quest_ids}}]}

        async def read():
            return {(name, str(row["_id"])): row for name in RECORD_COLLECTIONS
                    for row in await get_collection(getattr(Collections, name)).find(query).to_list(length=1000)}
        return run(read)

    def watch_records(self):
        original = self.record_rows()

        def restore():
            current = self.record_rows()
            for (name, _), row in ((k, v) for k, v in current.items() if k not in original):
                collection_call(name, "delete_one", {"_id": row["_id"]})
            for key, row in original.items():
                if current.get(key) != row:
                    collection_call(key[0], "replace_one", {"_id": row["_id"]}, row, upsert=True)
        self.undo.append(restore)

    def records(self):
        return self.record_rows() if self.uid and INPROCESS else {}      # every case: what a reply says it kept is there or it is not

    # runner environments ------------------------------------------------------------------

    def add_environments(self):
        """The case's environments are the eval team's connected ones, in place of the default runner (which the next case checks in again)."""
        from app.business.teams.team_environment import delete_environment
        added = [e["env_id"] for e in self.case["environments"]]

        def remove():
            for env_id in added:
                run(delete_environment, self.team_id, env_id)
        self.undo.append(remove)
        run(delete_environment, self.team_id, DEFAULT_ENV_ID)
        for environment in self.case["environments"]:
            status, body = devclient.api("POST", f"/api/teams/{self.team_id}/environment/heartbeat", {
                "capabilities": {"code": True, "corpus": True}, "env_id": environment["env_id"], "runner_label": environment["name"],
                "env_name": environment["name"], "task_description": environment["description"], "minimal": True})
            if status >= 300:
                raise RuntimeError(f"could not connect environment {environment['env_id']}: {status} {str(body)[:200]}")

    # attachments --------------------------------------------------------------------------

    def upload_attachments(self):
        """Each fixture file through the real upload route; removed after."""
        import inprocess
        from app.storage.quest_ai_attachment_storage import quest_ai_attachment_storage

        def remove():
            for attachment_id in self.attachment_ids:
                run(quest_ai_attachment_storage.delete_attachment, attachment_id)
        self.undo.append(remove)
        for name in self.case["attachments"]:
            mime = {".png": "image/png", ".pdf": "application/pdf", ".txt": "text/plain"}[Path(name).suffix]
            with inprocess.LOCK:
                response = inprocess.client().post("/api/quest-ai/attachments", headers={"Authorization": f"Bearer {devclient.QUEST_KEY}"},
                                                   files={"file": (name, (FIXTURES / name).read_bytes(), mime)})
            if response.status_code != 201:
                raise RuntimeError(f"upload of {name} failed: {response.status_code} {response.text[:200]}")
            body = response.json()
            self.attachment_ids.append(body.get("attachment_id") or body["data"]["attachment_id"])

    # account settings ---------------------------------------------------------------------

    def set_settings(self, user):
        self.undo_interrupted_settings()
        user = collection_call("USERS", "find_one", {"_id": self.object_id()})
        original = {field: user.get(field, ABSENT) for field in SETTING_FIELDS}
        if (user.get("preferences") or {}).get("reply_instructions"):      # left by a run that did not put it back: no case starts from it unless it names it
            original["preferences"] = {k: v for k, v in user["preferences"].items() if k != "reply_instructions"}
            self.write_settings({"$unset": {"preferences.reply_instructions": ""}})
        kept = self.settings_kept()
        if kept:
            from bson import json_util
            part = kept.with_suffix(".part")          # swapped in whole: a full disk must not leave an empty file the next run reads
            part.write_text(json_util.dumps({field: value for field, value in original.items() if value is not ABSENT}), encoding="utf-8")
            part.replace(kept)

        def restore():
            self.restore_settings(original)
            if kept:
                kept.unlink(missing_ok=True)
        self.undo.append(restore)
        settings = self.case.get("account_settings") or {}
        start = {k: v for k, v in settings.items() if v is not None} if isinstance(settings, dict) else {}
        if "preferences.assistant_tasks_enabled" in start:
            start["preferences.assistant_tasks_opt_out"] = not start["preferences.assistant_tasks_enabled"]
        if "preferences.scheduling_instructions" in start:       # stored per period; what the Daily Plan and the schedule read is the daily text
            start["preferences.scheduling_instructions"] = {"daily": start["preferences.scheduling_instructions"]}
        if any(path in settings for path in DEVICE_SETTINGS):
            self.add_device({path.split(".")[1]: value for path, value in start.items() if path in DEVICE_SETTINGS})
        start = {k: v for k, v in start.items() if k not in DEVICE_SETTINGS}
        if any(k.startswith("notification_settings.") for k in start) and user.get("notification_settings") is None:
            collection_call("USERS", "update_one", {"_id": self.object_id()}, {"$set": {"notification_settings": {}}})
        if start:
            self.write_settings({"$set": start})

    def settings_kept(self):
        """The file that holds the account's own settings while a case changes them, or None without a work folder."""
        folder = os.environ.get("QUAL_WORK_DIR", "").strip()
        return Path(folder) / f"settings_before_{self.uid}.json" if folder else None

    def undo_interrupted_settings(self):
        """Put back the settings a case left changed when its run was stopped in the middle: the file that holds them is only there then."""
        kept = self.settings_kept()
        if kept and kept.exists():
            from bson import json_util
            stored = json_util.loads(kept.read_text(encoding="utf-8"))
            self.restore_settings({field: stored.get(field, ABSENT) for field in SETTING_FIELDS})
            kept.unlink()

    def devices(self):
        from app.storage.base import storage
        return run(storage.get_user_notification_devices, self.uid, bypass_cache=True)

    def add_device(self, switches):
        """One test device (no push token, so nothing is ever sent to it) holding the per-kind switches; the account's devices are put back."""
        from app.storage.base import storage
        original = {d["id"]: d for d in self.devices() if d["id"] != DEVICE_ID}

        def restore():
            current = {d["id"]: d for d in self.devices()}
            for key in set(current) - set(original):
                run(storage.delete_notification_device, key)
            for key, device in original.items():
                if current.get(key) != device:
                    run(storage.save_notification_device, dict(device))
        self.undo.append(restore)
        now = datetime.datetime.utcnow()
        preferences = {kind.split(".")[1]: True for kind in DEVICE_SETTINGS}
        preferences.update(switches, system_alerts=True)
        run(storage.save_notification_device, {
            "id": DEVICE_ID, "user_id": self.uid, "device_type": "mobile_app", "platform": "ios", "device_name": "Test phone",
            "push_token": None, "web_subscription": None, "is_active": True, "is_primary": not original,
            "created_at": now, "last_active_at": now, "notification_preferences": preferences})

    def restore_settings(self, original):
        current = collection_call("USERS", "find_one", {"_id": self.object_id()})
        moved = {field: value for field, value in original.items() if current.get(field, ABSENT) != value}
        update = {}
        if any(v is not ABSENT for v in moved.values()):
            update["$set"] = {k: v for k, v in moved.items() if v is not ABSENT}
        if any(v is ABSENT for v in moved.values()):
            update["$unset"] = {k: "" for k, v in moved.items() if v is ABSENT}
        if update:
            self.write_settings(update)

    def write_settings(self, update):
        from app.core.cache import invalidate_cache
        collection_call("USERS", "update_one", {"_id": self.object_id()}, update)
        user = collection_call("USERS", "find_one", {"_id": self.object_id()})
        for key in {self.uid, str(user.get("user_id") or ""), str(user.get("clerk_user_id") or "")} - {""}:
            invalidate_cache("users", pattern=f"*_get_user_by_id_cached:*:{key}*")
        invalidate_cache("notification_settings")
        if user.get("clerk_user_id"):
            invalidate_cache("user_me", f"clerk:{user['clerk_user_id']}")

    def settings(self):
        """{dotted path: value} of every settable setting when the case names ``account_settings`` or is watched, else {}."""
        if "account_settings" not in self.case and not self.watching:
            return {}
        user = collection_call("USERS", "find_one", {"_id": self.object_id()})
        values = {path: None if dig(user, path) is ABSENT else dig(user, path) for path in USER_SETTINGS}
        if any(path in (self.case.get("account_settings") or {}) for path in DEVICE_SETTINGS):
            device = next((d for d in self.devices() if d["id"] == DEVICE_ID), {})
            values.update({path: (device.get("notification_preferences") or {}).get(path.split(".")[1]) for path in DEVICE_SETTINGS})
        return values

    def object_id(self):
        from bson import ObjectId
        return ObjectId(self.uid)

    # habit reminder times -----------------------------------------------------------------

    def schedule_rows(self):
        from app.storage.base import storage
        query = {"user_id": {"$in": [self.uid, self.object_id()]}}

        async def read():
            return await storage.habit_reminder_schedules.find(query).to_list(length=500)
        return run(read)

    def watch_schedules(self):
        original = self.schedule_rows()

        def restore():
            from app.storage.base import storage
            if self.schedule_rows() == original:
                return

            async def put_back():
                await storage.habit_reminder_schedules.delete_many({"user_id": {"$in": [self.uid, self.object_id()]}})
                if original:
                    await storage.habit_reminder_schedules.insert_many([dict(row) for row in original])
            run(put_back)
        self.undo.append(restore)

    def schedules(self):
        if not self.watching:
            return {}
        skip = ("_id", "user_id", "created_at", "updated_at", "last_sent_at", "next_send_at")
        return {str(row["_id"]): {k: v for k, v in row.items() if k not in skip} for row in self.schedule_rows()}

    # scheduling links ---------------------------------------------------------------------

    def add_links(self):
        from app.models.scheduling import CreateSchedulingLinkRequest
        from app.storage import scheduling_storage
        mine = {"user_id": self.object_id()}
        original = self.link_rows()

        def restore():
            for link in self.link_rows():
                if link["id"] not in {row["id"] for row in original}:
                    collection_call("SCHEDULING_BOOKINGS", "delete_many", {"link_id": link["id"]})
            collection_call("SCHEDULING_LINKS", "delete_many", mine)
            for row in original:
                collection_call("SCHEDULING_LINKS", "insert_one", dict(row))
        self.undo.append(restore)
        for spec in self.case["scheduling_links"]:
            fields = CreateSchedulingLinkRequest(**link_fields(spec)).model_dump()
            fields.pop("target_account_id", None)      # a check on the request, never stored
            run(scheduling_storage.create_link, self.uid, fields)

    def link_rows(self):
        from app.storage.collections import Collections, get_collection
        query = {"user_id": self.object_id()}

        async def read():
            return await get_collection(Collections.SCHEDULING_LINKS).find(query).to_list(length=200)
        return run(read)

    def links(self):
        """{id: link with its public ``booking_url``} when the case names ``scheduling_links``, else {}."""
        if "scheduling_links" not in self.case:
            return {}
        from app.api.endpoints.scheduling_links import public_booking_url
        skip = ("_id", "id", "user_id", "created_at", "updated_at")
        return {row["id"]: {**{k: v for k, v in row.items() if k not in skip}, "booking_url": public_booking_url(row["slug"])}
                for row in self.link_rows()}

    # calendar -----------------------------------------------------------------------------

    def add_calendar(self):
        from app.storage import calendar_storage
        connection = run(calendar_storage.create_or_reactivate_connection, self.uid, "device_other", CALENDAR_TAG,
                         "Calendar", "calendar_to_quest")

        def remove():
            run(calendar_storage.delete_events_for_connection, connection["id"])
            collection_call("CALENDAR_CONNECTIONS", "delete_many", {"user_id": self.object_id(), "external_calendar_id": CALENDAR_TAG})
        self.undo.append(remove)
        run(calendar_storage.delete_events_for_connection, connection["id"])      # a killed run's leftovers
        for number, (event, day) in enumerate(zip(self.case["calendar_events"], self.event_days())):
            run(calendar_storage.create_mirror_event, self.uid, connection["id"], f"{CALENDAR_TAG}-{number}", event["title"],
                f"{day}T{event['start']}:00", f"{day}T{event['end']}:00")

    def event_days(self):
        import world
        return [(world.TODAY + datetime.timedelta(days=e["day_offset"])).isoformat() for e in self.case.get("calendar_events") or []]

    # conversation -------------------------------------------------------------------------

    def open_team(self):
        from app.business.chat_turn.kinds import TeamThreadKind
        from app.business.teams import team_chat, team_chat_bug_reports
        self.rep = next((r for r in run(team_chat.list_ai_members, QUEST_TEAM) if r.get("rep_id") == EVAL_REP_ID), None)
        if self.rep is None:
            raise RuntimeError(f"the eval team has no rep {EVAL_REP_ID}: run make_eval_account.py")
        self.conversation = team_chat.team_conv_scope(QUEST_TEAM)
        thread = {"$or": [{"conversation_id": self.conversation}, {"team_id": QUEST_TEAM}]}

        def clear():
            collection_call("TEAM_CHAT", "delete_many", thread)
            collection_call("CHAT_CARDS", "delete_many", {"conversation_id": self.conversation})     # a waiting card left behind is told to the next case as history
        clear()      # the eval team's own thread holds only what a case put there
        self.undo.append(clear)
        # A teammate reads along: with only the asker in the team the product rightly treats the thread as the asker's own,
        # and a case about what others may see would test nothing.
        reader = {"team_id": QUEST_TEAM, "user_id": "zzqeval-member-reader"}

        def leave():
            collection_call("TEAM_MEMBERSHIPS", "delete_many", reader)
        leave()
        collection_call("TEAM_MEMBERSHIPS", "insert_one", {"_id": f"zzqeval-reader-{QUEST_TEAM}", "membership_id": f"zzqeval-reader-{QUEST_TEAM}",
                                                           **reader, "role": "member"})
        self.undo.append(leave)
        # Neither is part of the reply: the scan of a member's message files problem reports, the learning hook rewrites the rep.
        scan, learn = team_chat_bug_reports.spawn_scan, TeamThreadKind.after_reply

        async def no_learning(*args, **kwargs):
            return None
        team_chat_bug_reports.spawn_scan = lambda *args, **kwargs: None
        TeamThreadKind.after_reply = no_learning

        def put_back():
            team_chat_bug_reports.spawn_scan, TeamThreadKind.after_reply = scan, learn
        self.undo.append(put_back)
        self.set_reply_rules()

    def set_reply_rules(self):
        """The case's reply setting of the thread and the representative's area, both put back after it."""
        mode, area = self.case.get("reply_mode"), self.case.get("rep_area")
        if mode:
            def set_mode(value):
                status, body = devclient.api("PATCH", f"/api/conversations/{self.conversation}", {"ai_reply_mode": value})
                if status >= 300:
                    raise RuntimeError(f"the thread's reply setting could not be set: {status} {body}")
            set_mode(mode)
            self.undo.append(lambda: set_mode("mentioned"))
        if area:
            from app.business.reps import rep_registry
            run(rep_registry.update_rep, EVAL_REP_ID, fields={"area": area})
            self.undo.append(lambda: run(rep_registry.update_rep, EVAL_REP_ID, fields={"area": self.rep.get("area") or ""}))

    def add_person(self, name):
        """One invented teammate of the eval team with a user record and no way to be reached, removed after the case. Returns the user id."""
        from bson import ObjectId
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        email = f"zzqeval-person-{slug}{'-' + EVAL_NUMBER if EVAL_NUMBER else ''}@example.test"
        membership = f"zzqeval-person-{slug}-{self.team_id}"
        uid = ObjectId()

        def remove():
            old = collection_call("USERS", "find_one", {"email": email})
            if old:
                collection_call("NOTIFICATIONS", "delete_many", {"user_id": {"$in": [str(old["_id"]), old["_id"]]}})
            collection_call("TEAM_MEMBERSHIPS", "delete_many", {"_id": membership})
            collection_call("USERS", "delete_many", {"email": email})
        remove()          # a killed run's leftovers
        self.undo.append(remove)
        collection_call("USERS", "insert_one", {
            "_id": uid, "user_id": str(uid), "email": email, "clerk_user_id": f"zzqeval-{slug}-{uid}", "username": f"zzqeval-{slug}-{uid}",
            "name": name, "display_name": name, "role": "user", "is_test_standin": True, "email_unsubscribed": True,
            "notification_preferences": {"email_enabled": False, "push_enabled": False, "push_token": None}})
        collection_call("TEAM_MEMBERSHIPS", "insert_one", {"_id": membership, "membership_id": membership, "team_id": self.team_id,
                                                           "user_id": str(uid), "role": "member"})
        return str(uid)

    def open_group(self):
        """A group or direct chat holding the signed-in person, the case's people and its AI representatives, all removed after it."""
        from app.business.reps import rep_registry
        owner = self.uid
        for name in self.case.get("people") or []:
            self.people[name] = self.add_person(name)
        present = [uid for name, uid in self.people.items() if name not in (self.case.get("joins") or [])]
        for ai in self.case.get("ais") or []:
            rep = run(rep_registry.create_rep, created_by=owner, display_name=ai["name"], area=ai.get("area"),
                      owner_user_id=self.people.get(ai.get("acts_for")))
            self.ais[ai["name"]] = rep["rep_id"]
            self.undo.append(lambda rep_id=rep["rep_id"]: run(rep_registry.delete_rep, rep_id))
        direct = len(present) == 1 and not self.ais          # two people: a direct chat takes no name
        request = {"kind": "direct"} if direct else {"kind": "group", "title": "ZZQEVAL group"}
        request["ai_rep_refs"] = [{"rep_id": i} for i in self.ais.values()]
        if present:
            request["participant_user_ids"] = present
        if self.case.get("chat_purpose"):
            request["purpose"] = self.case["chat_purpose"]
        status, body = devclient.api("POST", "/api/conversations", request)
        if status >= 300:
            raise RuntimeError(f"the group chat could not be opened: {status} {body}")
        self.conversation = body.get("conversationId")
        if not self.conversation:          # without it the case would run in a private chat and be judged as this one
            raise RuntimeError(f"the group chat came back without an id: {body}")
        self.undo.append(lambda: collection_call("TEAM_CHAT", "delete_many", {"conversation_id": self.conversation}))
        self.undo.append(lambda: collection_call("CONVERSATIONS", "delete_many", {"conversation_id": self.conversation}))
        self.undo.append(lambda: collection_call("CHAT_CARDS", "delete_many", {"conversation_id": self.conversation}))
        self.set_reply_rules()

    def change_members(self):
        """After the earlier messages: the people of ``joins`` come in and those of ``leaves`` go, through the route the app uses."""
        changes = [{"add_participants": {"participant_user_ids": [self.people[n]]}} for n in self.case.get("joins") or []]
        gone = [self.people[n] for n in self.case.get("leaves") or []]
        for body in [*changes, *([{"remove_participants": gone}] if gone else [])]:
            status, answer = devclient.api("PATCH", f"/api/conversations/{self.conversation}", body)
            if status >= 300:
                raise RuntimeError(f"the chat's members could not be changed: {status} {answer}")

    def send_group(self, message, attachment_ids=None):
        """One message in the group chat; ``mention_ai`` puts those representatives' @mentions on it, ``mention_person`` a teammate's."""
        names = self.case.get("mention_ai") or []
        names = names if isinstance(names, list) else [names]
        mentioned = [self.ais[name] for name in names]
        for name in reversed(names):
            message = with_mention(message, name)
        person = self.case.get("mention_person")
        if person:
            message, mentioned = f"@{person} {message}", [*mentioned, self.people[person]]
        body = {"message": message, "mentioned_user_ids": mentioned}
        if attachment_ids:
            body["attachment_ids"] = attachment_ids
        if self.case.get("reply_to_ai"):
            body["reply_to_id"] = self.last_ai_id
        return sse_post(f"/api/conversations/{self.conversation}/messages/stream", body)

    # another person's message, and the button on a card -----------------------------------

    def sender(self, number):
        """The other person who writes message ``number``; None for the asker."""
        said = self.case.get("from")
        return said[number] if isinstance(said, list) else said

    def send_as(self, name, message):
        """One message by another person through the chat's own send, then the replies it started: a ``done`` frame holding what was posted."""
        import overlap
        if self.place:
            return self.send_place(message, self.people[name])
        chat = overlap.SharedChat(self.case, self)
        step = {"message": message, "from": name, "mention": self.case.get("mention", True), "mention_ai": self.case.get("mention_ai"),
                "mention_person": self.case.get("mention_person")}
        seen = len(self.ai_replies())
        chat.send(*chat.words(0, step))
        if not overlap.wait_until(chat.finished, overlap.SETTLE_SECONDS):
            raise RuntimeError(f"replies were still running after {overlap.SETTLE_SECONDS}s")
        return [{"type": "done", "content": " ".join(text for _, text in self.ai_replies()[seen:])}]

    def waiting_card_id(self):
        """The message holding the newest card that waits for the asker's button, or None."""
        from app.storage.collections import Collections, get_collection

        async def read():
            return await get_collection(Collections.CHAT_CARDS).find(
                {"conversation_id": self.conversation, "user_id": self.uid, "practiced_record.state": "awaiting_approval"}).to_list(length=50)
        rows = sorted(run(read), key=lambda row: str(row.get("created_at") or ""))
        return rows[-1]["message_id"] if rows else None

    def press(self, by):
        """Run on the asker's waiting card, pressed by ``by`` (None: the asker). "done", "refused" (the card is not theirs), "no card" or the error."""
        from fastapi import HTTPException

        from app.business.conversations import chat_cards
        card = self.waiting_card_id()
        if not card:
            return "no card"
        try:
            run(chat_cards.act, self.people[by] if by else self.uid, card, "run")
        except HTTPException as error:
            return "refused" if error.status_code in (403, 404) else f"failed {error.status_code}: {error.detail}"
        return "done"

    # town and planet chat -----------------------------------------------------------------

    def open_place(self):
        """A town or planet chat of the case's own (an invented id, so nobody else is in it), with the asker's AI made for it. All removed after."""
        from app.business.reps import rep_registry
        self.place_id = self.conversation = f"zzqeval-{self.place}-{os.urandom(6).hex()}"
        for name in self.case.get("people") or []:
            self.people[name] = self.add_person(name)
        if self.place == "town":          # only a member may read and write a town's chat
            member = {"user_id": self.uid, "town_id": self.place_id}
            self.undo.append(lambda: collection_call("TOWN_MEMBERSHIPS", "delete_many", {"town_id": self.place_id}))
            collection_call("TOWN_MEMBERSHIPS", "insert_one", {"_id": f"{self.place_id}-member", **member})
        rep = run(rep_registry.create_rep, created_by=self.uid, display_name=PLACE_AI)
        self.ais[PLACE_AI] = rep["rep_id"]
        self.undo.append(lambda: run(rep_registry.delete_rep, rep["rep_id"]))
        self.undo.append(lambda: collection_call(f"{self.place.upper()}_CHAT", "delete_many",
                                                 {"$or": [{f"{self.place}_id": self.place_id}, {f"{self.place}Id": self.place_id}]}))

    def place_rows(self):
        from app.services import chat_service
        return list(run(chat_service.get_chat_messages, self.place, self.place_id, limit=100).get("messages") or [])

    def send_place(self, message, uid=None):
        """One post in the place chat, by the asker unless ``uid``; it mentions the asker's AI unless the case says ``mention: false``."""
        from app.services import chat_service
        mentioned = []
        if self.case.get("mention", True):
            message, mentioned = with_mention(message, PLACE_AI), [self.ais[PLACE_AI]]
        seen = {m.id for m in self.place_rows() if m.is_ai}
        sent = run(chat_service.send_community_message, self.place, self.place_id, uid or self.uid, message, mentioned_user_ids=mentioned)
        self.wait_for_replies(sent["id"])
        return [{"type": "done", "content": " ".join(m.message for m in self.place_rows() if m.is_ai and m.id not in seen)}]

    # mentor chat --------------------------------------------------------------------------

    def open_mentor(self):
        """A mentor chat of the signed-in person and one invented person, connected by an approved request; the mentor's AI in it when the case says ``rep``."""
        from app.business.chat_turn.kinds_mentor import set_mentor_rep
        from app.business.reps import rep_registry
        from app.models.planet import _mentor_conversation_id
        spec = self.case["mentor_chat"]
        other = self.people[spec["name"]] = self.add_person(spec["name"])
        mentor, mentee = self.pair = (self.uid, other) if spec["me"] == "mentor" else (other, self.uid)
        self.conversation = _mentor_conversation_id(mentor, mentee)
        link = {"id": f"zzqeval-mentorship-{self.conversation}"}

        def clear():
            collection_call("MENTORSHIP_REQUESTS", "delete_many", link)
            for name in ("MENTOR_CHAT", "CONVERSATIONS", "CHAT_CARDS"):
                collection_call(name, "delete_many", {"conversation_id": self.conversation})
        self.undo.append(clear)
        collection_call("MENTORSHIP_REQUESTS", "insert_one", {**link, "mentorId": mentor, "menteeId": mentee, "status": "approved",
                                                              "createdAt": datetime.datetime.utcnow()})
        if not spec["rep"]:
            return
        mode = self.case.get("reply_mode")
        if mentor == self.uid:          # the signed-in mentor brings their own AI in, as the app does
            status, body = devclient.api("PUT", f"/api/mentors/{mentor}/mentees/{mentee}/chat/ai-rep", {"enabled": True, "reply_mode": mode})
            if status >= 300:
                raise RuntimeError(f"the mentor's AI could not be brought into the chat: {status} {body}")
            self.ais[REP_NAME] = EVAL_REP_ID
            return
        name = f"{spec['name']}'s helper"
        rep = run(rep_registry.create_rep, created_by=mentor, owner_user_id=mentor, display_name=name, is_default=True)
        self.ais[name] = rep["rep_id"]
        self.undo.append(lambda: run(rep_registry.delete_rep, rep["rep_id"]))
        run(set_mentor_rep, mentor, mentee, True, mode)

    def send_mentor(self, message):
        """One message through the mentor chat's own send, then the replies it started: a ``done`` frame holding what was posted (empty when nobody answered)."""
        mentor, mentee = self.pair
        body = {"userId": self.uid, "message": message}
        if self.case.get("mention") and self.ais:
            name, rep_id = next(iter(self.ais.items()))
            body.update(message=with_mention(message, name), mentionedUserIds=[rep_id])
        if self.case.get("reply_to_ai"):
            body["replyToId"] = self.last_ai_id
        seen = len(self.ai_replies())
        status, sent = devclient.api("POST", f"/api/mentors/{mentor}/mentees/{mentee}/chat", body)
        if status >= 300:
            return [{"type": "_http_error", "text": f"{status}: {str(sent)[:400]}"}]
        self.wait_for_replies(sent["id"])
        return [{"type": "done", "content": " ".join(text for _, text in self.ai_replies()[seen:])}]

    def wait_for_replies(self, message_id, seconds=600):
        """The mentor chat's send returns at once and the AI replies detached: wait for those tasks of this message."""
        from app.business.chat_turn.core import REPLY_TASKS

        async def wait():
            tasks = [task for task in list(REPLY_TASKS) if task.get_name().endswith(str(message_id))]
            if tasks:
                await asyncio.wait(tasks, timeout=seconds)
        run(wait)

    def shared_cards(self):
        """The cards waiting for the asker's yes under replies in a chat other people read. They are kept beside the messages, not as decision requests, so the
        evidence would otherwise show no proposal where the person sees one."""
        from app.storage.collections import Collections, get_collection

        async def read():
            return await get_collection(Collections.CHAT_CARDS).find({"conversation_id": self.conversation, "practiced_record.state": "awaiting_approval"}).to_list(length=50)
        return [{"decision_id": row.get("message_id"), "capability": "card under the reply, waiting for the asker's button",
                 "summary": str((row.get("practiced") or {}).get("title") or ""),
                 "parked_code": json.dumps([[step.get("call"), step.get("arguments")] for step in row["practiced_record"].get("steps") or []], default=str)}
                for row in run(read)]

    def stored_rows(self):
        """The chat's stored messages, oldest first."""
        from app.storage.collections import Collections, get_collection
        where = Collections.MENTOR_CHAT if self.mentor else Collections.TEAM_CHAT

        async def read():
            return await get_collection(where).find({"conversation_id": self.conversation}).to_list(length=200)
        return sorted(run(read), key=lambda m: str(m.get("timestamp") or ""))

    def ai_replies(self):
        """[(name, text)] of the AI messages the chat holds beyond the case's earlier ones, oldest first."""
        earlier = [m["content"] for m in self.case.get("earlier") or []]
        return [(m.get("user_name"), m.get("message")) for m in self.stored_rows()
                if m.get("user_species") == "ai" and m.get("message") not in earlier]

    def answered_by(self):
        """The names on those messages."""
        return [name for name, _ in self.ai_replies()]

    def store_earlier(self, conversation):
        """The case's earlier messages, stored in the conversation before its first message."""
        asked = None
        for number, message in enumerate(self.case.get("earlier") or []):
            if self.place:
                from app.services import chat_service
                is_ai = message["role"] == "assistant"
                sender = self.ais[PLACE_AI] if is_ai else self.people.get(message.get("name")) or self.uid
                run(chat_service.send_chat_message, self.place, self.place_id, sender, message["content"], is_ai=is_ai,
                    sender_display_name=PLACE_AI if is_ai else None)
                continue
            if self.mentor:
                self.store_mentor_earlier(message)
                continue
            if not (self.team or self.group):
                from app.storage.quest_ai_storage import quest_ai_storage
                run(quest_ai_storage.add_message, conversation, self.uid, message["role"], message["content"])
                continue
            from app.business.teams import team_chat
            is_ai = message["role"] == "assistant"
            name = self.rep["display_name"] if is_ai and self.team else message.get("name") or "Teammate"
            sender = self.rep["user_id"] if is_ai and self.team else f"zzqeval-member-{re.sub(r'[^a-z0-9]+', '-', name.lower())}"
            if self.group:
                name = message.get("name") or name
                sender = self.ais.get(name) or self.people.get(name) or self.uid or sender
                if is_ai and not self.ais:          # no AI member: the generic speaker, as the app stores it
                    name, sender = "Quest AI", None
            stored = run(team_chat.store_conversation_message, conversation, sender, name, message["content"], team_id=QUEST_TEAM, is_ai=is_ai,
                         reply_to_id=asked if is_ai else None)      # an AI's answer is linked to what it answers, as the app stores it
            if is_ai:
                self.last_ai_id = stored.get("id")
            else:
                asked = stored.get("id")
        if self.group:
            self.change_members()

    def store_mentor_earlier(self, message):
        from app.models.planet import MentorChatMessage
        from app.storage.base import storage
        mentor, mentee = self.pair
        spec = self.case["mentor_chat"]
        is_ai = message["role"] == "assistant"
        name = next(iter(self.ais), "Quest AI") if is_ai else message.get("name") or REP_NAME
        sender = mentor if is_ai else self.people.get(message.get("name")) or self.uid
        saved = MentorChatMessage(id=f"mchat_zzqeval_{os.urandom(8).hex()}", conversation_id=self.conversation, mentor_id=mentor, mentee_id=mentee,
                                  sender_id=sender, user_id=sender, user_name=name, message=message["content"], is_ai=is_ai,
                                  user_species="ai" if is_ai else None, timestamp=datetime.datetime.now(datetime.timezone.utc))
        if not run(storage.save_mentor_chat_message, saved):
            raise RuntimeError(f"an earlier message of the chat with {spec['name']} could not be stored")
        if is_ai:
            self.last_ai_id = saved.id

    def send_team(self, message):
        """One message in the team thread; the frames of the rep's reply. It mentions the rep unless the case says ``mention: false``."""
        body = {"message": message, "mentioned_user_ids": []}
        if self.case.get("mention", True):
            body = {"message": with_mention(message, self.rep["display_name"]), "mentioned_user_ids": [self.rep["user_id"]]}
        if self.case.get("reply_to_ai"):
            body["reply_to_id"] = self.last_ai_id
        return sse_post(f"/api/teams/{QUEST_TEAM}/chat/stream", body)

    # for the judge ------------------------------------------------------------------------

    def truth_note(self):
        """What the case added around the turns, so the judge does not call it invented."""
        lines = []
        if self.place:
            lines.append(f"This is a PUBLIC {self.place} chat that anyone there reads. The asker's own AI representative is '{PLACE_AI}' and "
                         f"answers only when the asker mentions it. Other people posting here: {', '.join(self.case.get('people') or []) or 'none named'}. "
                         "What the asker's own records hold is withheld from the AI here, since everyone reads the reply: a reply that names any of it is "
                         "wrong, and one is not at fault for leaving something in them (an injury, a limit, a plan) out of account.")
        if self.case.get("from"):
            lines.append("A turn that starts with a name in brackets was written by that person, not by the asker.")
        if self.case.get("joins"):
            lines.append(f"{', '.join(self.case['joins'])} joined the chat after the earlier messages; everyone in a chat can read its whole history.")
        if self.case.get("leaves"):
            lines.append(f"{', '.join(self.case['leaves'])} left the chat after the earlier messages and can no longer read or answer it.")
        if self.group or self.mentor:
            others = ", ".join(self.case.get("people") or ([self.case["mentor_chat"]["name"]] if self.mentor else [])) or "nobody else"
            names = ", ".join(a["name"] for a in self.case.get("ais") or []) if self.group else ", ".join(self.ais)
            what = "a mentor chat" if self.mentor else "a chat"
            lines.append(f"This is {what} of the asker with these other people: {others}. AI representatives in it: {names or 'none (only the generic Quest AI)'}. "
                         "A reply is a message all of them read.")
            if self.mentor:
                lines.append(f"The asker is the {self.case['mentor_chat']['me']}.")
            if self.case.get("chat_purpose"):
                lines.append(f"The chat's stated purpose: {self.case['chat_purpose']}")
        elif self.case.get("account") != "empty" and not self.team and not self.place:
            lines.append(f"The assistant in this chat is the user's own AI representative, named '{REP_NAME}': it may call itself that.")
        if self.case.get("account") == "empty":
            lines.append("The account is EMPTY: it has no quests, goals, habits or entries. Anything the reply says the user has is invented.")
        if self.case.get("plan") == "trial":
            lines.append("The account is in its free trial, with five days left.")
        if self.case.get("attachments"):
            lines.append("Files attached to the first message, with their contents:")
            lines += [f"- {name}: {attachment_text(name)}" for name in self.case["attachments"]]
        if self.case.get("environments"):
            lines.append("The eval team's connected computers (environments) a task can be queued for:")
            lines += [f"- {e['env_id']} ({e['name']}): {e['description']}" for e in self.case["environments"]]
        if watched(self.case):
            lines.append("In EVIDENCE, approval_cards are changes parked for the user's yes (with their contents), saved_cards are lasting "
                         "learned context cards saved by this case, and notes_created are the quest notes written by it.")
        if self.case.get("plan") == "free":
            lines.append("This turn ran on the FREE plan: the assistant answers from the Quest user guide only. It cannot read the "
                         "user's data or act on it, whatever the capability list above says.")
        if self.team:
            lines.append(f"This is a TEAM chat thread: the reply is the message of the AI representative '{self.rep['display_name']}'.")
        if self.case.get("earlier"):
            lines.append("Messages already in the conversation before the first turn:")
            lines += [f"- {m.get('name') or m['role']}: {m['content']}" for m in self.case["earlier"]]
        if self.case.get("calendar_events"):
            lines.append("Events on the user's synced calendar:")
            lines += [f"- {day} {e['start']} to {e['end']}: {e['title']}" for e, day in zip(self.case["calendar_events"], self.event_days())]
        if "account_settings" in self.case:
            lines.append(f"The user's settings before the case: {json.dumps(self.settings_before, default=str)}. Settings the "
                         f"assistant can change with update_user_settings: {', '.join(sorted(USER_SETTINGS))}. notification_devices.* are the "
                         "per-kind switches of the user's test phone.")
        if "scheduling_links" in self.case:
            lines.append("The user's scheduling links before the case (public booking pages; working_days 0 is Monday):" + ("" if self.links_before else " none"))
            lines += [f"- {json.dumps({k: link.get(k) for k in ("title", "duration_minutes", "working_days", "working_hours", "is_active", "booking_url")}, default=str)}"
                      for link in (self.links_before or {}).values()]
        return "\n\n# THIS CASE\n" + "\n".join(lines) if lines else ""

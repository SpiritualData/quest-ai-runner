"""A person's open words, taken into a quest: the part of Send a decision to the person it belongs to for asks that are answered in words.

``take_in_words`` gets the quest's ESOI folder, runs the hub's ``reply_in_words`` on it in a temporary folder, saves what changed (all of it or nothing) and then
puts what comes next with whoever it belongs to. The hub reads the words and ESOI lays out every screen; this module connects the two to Quest. What is AI's to do
before anyone is asked (``takes`` "work") is done with the hub's ``EsoiQueue.work``, what is somebody else's turn (``waiting``) is shown and not asked, and a line for a
machine whose result was not asked for now is kept (``later``):

| Who does a line | What happens |
|---|---|
| AI, or nobody is named and AI can do it | a queued AI task on the quest |
| an automation | it runs, nobody is asked; where Quest has none of that name the quest says so once |
| a person, not required | it is offered to them |
| a person, ``required`` | an ask with no deadline, one quest note saying who it waits for, and the other lines go on |

A line for AI that is kept for later is queued with its start day when they or the line name one, so Quest's own schedule brings it back.

A role is matched to a member by name, then by ``role_text``; with no single match the quest's current owner is asked once, and "the owner" means them. Who may reply is
Quest's to check (anyone who can edit the quest), and the hub is told it was checked (``may_decide``): the intent's ``owner`` says whose perspective it is, not who may act. What was already handed over is noted in the hub's
answers store, so a later reply does not hand it over again."""
from __future__ import annotations

import hashlib
import json
import logging
import sys
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import CompareThenRecommend, EsoiQueue, asked_for_now, lines_an_ai_can_do

from quest_ai_runner.body.internal_context.quest import esoi_folder
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError, QuestNotConfigured
from quest_ai_runner.self.integrity.prompts.prompt_specs import PromptSpec, register, render_prompt

log = logging.getLogger(__name__)

SUBJECT = "quest"
CARRY_OUT = "carry-out"
ASK_KIND = "check"
OWNER_WORDS = ("owner", "the owner", "the intent's owner")
NOT_IN_DIGEST = ("Last time",)
SUMMARIES = {"keep-applied": "Check what was understood, then reply in your own words.",
             "choose-option": "Choose what you will do. Reply in your own words.",
             "answer-application-question": "One thing is still open. Reply in your own words.",
             CARRY_OUT: "To do: {line}",
             "look-back": "Something did not work. Say what should change."}
STILL_RIGHT = "Check whether your earlier choice still holds. Reply in your own words."

AREA_SPEC = register(PromptSpec(  # standards-waive: logic-in-its-layer areas of life are Quest's own records, needed only to create a quest
    id="quest-decision-requests.area-of-a-new-quest", solution="quest-decision-requests", metric="metric-escalate-to-a-human", tier="fast", cache_layer="none",
    template=("A person wants this as a new quest: \"{outcome}\"\n\nWhich one of these areas of life does it belong to?\n{areas}\n\n"
              "Answer with one JSON object only: {{\"area\": number}}."),
    inputs=("outcome", "areas"), output_schema={"area": "integer"}))


def json_of(text: Any) -> Dict[str, Any]:
    text = str(text or "")
    try:
        found = json.loads(text[text.find("{"):text.rfind("}") + 1])
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def judged(ask_model: Callable[[str], str], prompt: str) -> Dict[str, Any]:
    try:
        return json_of(ask_model(prompt))
    except Exception:  # noqa: BLE001 -- a model call that fails states nothing
        log.warning("take_in_words: a judgement could not be made", exc_info=True)
        return {}


# ---- who does a line -------------------------------------------------------------------------------------------------------------------------------------------------

def operators_of(use: Mapping[str, Any]) -> List[Any]:
    """The operators of a line that are to be asked or run: the required ones when some are, else all of them."""
    from esoi.structure.intent_registry import operators

    written = next((str(i.get("value") or "") for i in use.get("items") or [] if i.get("label") == "Who does it"), "")
    try:
        named = [o for group in operators.groups(operators.parse(written, ("person",))) for o in group]
    except operators.OperatorError:
        return [operators.Operator(written, "human", (use.get("operator") or {}).get("how") == "wait")]      # a kind nobody declared: a person reads it
    return [o for o in named if o.required] or named


def current_owner(client: Any, quest_id: Optional[str], members: Sequence[Mapping[str, Any]], person: str) -> str:
    """The quest's current owner, the person responsible now: ``current_owner_id``, which empty reads as the creator. The intent's ``owner`` says whose
    perspective it is and plays no part in who is asked."""
    state = (client.get_my_quest(quest_id) or {}) if quest_id else {}
    state = state.get("state") or state
    return str(state.get("current_owner_id") or "") or next((str(m["user_id"]) for m in members if m.get("is_owner")), person)


def member_of(name: str, members: Sequence[Mapping[str, Any]], owner: str) -> Optional[str]:
    """The one member a role means: by name, then by ``role_text``. "The owner" is the quest's current owner."""
    wanted = " ".join(str(name or "").split()).casefold()
    if wanted in OWNER_WORDS:
        return owner
    for key in ("name", "role_text"):
        found = [m for m in members if " ".join(str(m.get(key) or "").split()).casefold() == wanted]
        if found:
            return str(found[0]["user_id"]) if len(found) == 1 else None
    return None


def automation_names(client: Any, quest_id: str) -> Optional[set]:
    """The names of what Quest runs by itself on this quest; None when that could not be read."""
    try:
        autopilots = (client.list_autopilots(quest_id) or {}).get("autopilots") or []
        workflows = client.list_quest_workflows(quest_id)
    except (QuestApiError, QuestNotConfigured):
        return None
    if workflows is None:
        return None
    return {" ".join(str(row.get(k) or "").split()).casefold() for row in [*autopilots, *workflows] for k in ("name", "title") if row.get(k)}


def digest_of(use: Mapping[str, Any]) -> str:
    said = [(i.get("label"), i.get("value")) for i in use.get("items") or [] if i.get("label") not in NOT_IN_DIGEST]
    return hashlib.sha256(json.dumps(said, default=str).encode("utf-8")).hexdigest()[:16]


def task_brief(use: Mapping[str, Any]) -> str:
    """What the queued AI task is told: the line, its values and its usage notes, as ESOI states them."""
    said = [f"{i['label']}: {i['value']}" for i in use.get("items") or [] if i.get("value") and i.get("label") not in ("Who does it", "To do")]
    return "\n".join([str(use.get("line") or ""), "", *said, "",
                      "Stay inside what is said above. Anything more that would spend, send, publish or change something of the person's needs their yes first: raise an ask."])


# ---- what comes next, and putting it with whoever does it ------------------------------------------------------------------------------------------------------------

def ask_step(ask: Mapping[str, Any], assignee: str, quest_id: Optional[str], *, line: str = "", summary: str = "", act_id: str = "") -> Dict[str, Any]:
    kind = str(ask.get("kind") or "")
    applied, intent = str(ask.get("applied_id") or ""), str(ask.get("intent") or "")
    said = STILL_RIGHT if ask.get("still_right") else SUMMARIES.get(kind, "A reply is needed from you.").format(line=line)
    return {"do": "ask", "applied_id": applied, "line": line, "to": assignee,
            "request": {"summary": summary or said, "kind": ASK_KIND, "takes": "words",
                        "screen": ask.get("screen") or [], "act": {"kind": kind, "intent": intent, "applied_id": applied, "id": act_id or str(ask.get("id") or "")},
                        "dedupe_key": f"esoi-words:{kind}:{applied or intent}:{assignee}", "assignee_user_id": assignee, "quest_id": quest_id}}


def offered_now(queue: Any, person: str, intent: str = "", ask_model: Optional[Callable[[str], str]] = None) -> Dict[str, Any]:
    """What the hub offers next, after doing what of it is AI's (``takes`` "work"): that is never put to a person."""
    offered = queue.offer(person, intent)
    if ask_model and any(a.get("takes") == "work" for a in offered.get("handed") or []):
        offered = queue.work(person, ask_model, intent)
    return offered


def plan_next(client: Any, queue: Any, person: str, quest_id: Optional[str], intent: str = "", ask_model: Optional[Callable[[str], str]] = None,
              answered: str = "", *, offered: Optional[Mapping[str, Any]] = None, words: str = "", kept: Optional[set] = None) -> List[Dict[str, Any]]:
    """The steps that put what ESOI offers next with whoever does it. What a step would do is marked in ``queue.answers`` here, so it is in what gets saved; a step
    that then fails takes its marks out again (``carry_out``). ``answered`` is the line whose ask was just replied to: it is asked again while it has no outcome.
    ``offered`` is what the hub just offered (else it is asked), ``words`` what the person just said and ``kept`` the lines the hub already held back for later:
    a line for AI is queued only when its result was asked for now or its time is now."""
    offered = offered if offered is not None else offered_now(queue, person, intent, ask_model)
    asks = [a for a in [*(offered.get("asks") or []), *(offered.get("handed") or [])] if a.get("takes") == "words"]
    if not asks:
        return []
    members = list(client.list_assignable_members(quest_id) or []) if quest_id else []
    owner = current_owner(client, quest_id, members, person)
    if asks[0]["kind"] != CARRY_OUT:
        return [ask_step(asks[0], owner, quest_id)]
    if not quest_id:
        return []
    act = queue.json(["next", "--json", "--person", person] + (["--focus", intent] if intent else []), as_ai=True).get("act") or {}
    uses = act.get("uses") or []
    by_line = {str(a.get("applied_id")): a for a in asks}
    book = dict(queue.answers.read())
    unnamed = [u for u in uses if not operators_of(u) and f"qar-handed:{u['applied_as']}" not in book]
    can = set()
    if unnamed and ask_model:
        can = {unnamed[n]["applied_as"] for n in lines_an_ai_can_do([str(u.get("line") or "") for u in unnamed], ask_model)}

    def for_ai(use: Mapping[str, Any]) -> bool:
        ident = use["applied_as"]
        if str((use.get("operator") or {}).get("how") or "") in ("wait", "run"):
            return False
        return any(o.type == "AI" for o in operators_of(use)) or ident in can or (book.get(f"qar-handed:{ident}") or {}).get("to") == "ai"

    # The hub judged the lines it handed over already (``kept``); a line only found to be AI's here is judged by the same rule. With no model nothing is run.
    judged_here = [by_line[u["applied_as"]] for u in uses if for_ai(u) and u["applied_as"] in by_line and (kept is None or u["applied_as"] in can)]
    held_back = set(kept or ())
    starts = {a.get("applied_id"): a["when"] for a in asks if a.get("when")}      # a kept line whose day is named: Quest starts its task then
    if judged_here:
        later = asked_for_now(judged_here, words, ask_model)[1] if ask_model else judged_here
        held_back |= {a["applied_id"] for a in later}
        starts.update({a["applied_id"]: a["when"] for a in later if a.get("when")})
    automations: Optional[set] = None
    steps: List[Dict[str, Any]] = []
    for position, use in enumerate(uses):
        line, ident, digest = str(use.get("line") or ""), str(use["applied_as"]), digest_of(use)
        mark = f"qar-handed:{ident}"
        again = ident == answered and not any(i.get("label") == "Last time" for i in use.get("items") or [])
        handed = (book.get(mark) or {}).get("digest") == digest
        named = operators_of(use)
        how = str((use.get("operator") or {}).get("how") or "")
        shown = by_line.get(ident) or (asks[0] if position == 0 else None)
        one: List[Dict[str, Any]] = []
        if how == "run" or named and all(o.type == "automation" for o in named):
            if handed:
                continue
            automations = automation_names(client, quest_id) if automations is None else automations
            if automations is None:
                continue      # not read: nothing is claimed, and it is tried again next time
            missing = [o.name for o in named if o.name.casefold() not in automations]
            name_of_owner = next((str(m.get("name") or "") for m in members if str(m.get("user_id")) == owner), "")
            told = f"For {name_of_owner}: " if name_of_owner else ""
            if len(missing) == len(named):
                one.append({"do": "note", "to": "automation", "applied_id": ident, "line": line,
                            "text": f"{told}Quest has no automation called \"{missing[0]}\", so this does not run by itself yet: {line}"})
            else:
                one.append({"do": "runs", "to": "automation", "applied_id": ident, "line": line})
        elif for_ai(use):
            if handed or ident in held_back and ident not in starts:
                continue      # queued already, or kept until it is wanted
            one.append({"do": "task", "to": "ai", "applied_id": ident, "line": line, "text": task_brief(use), **({"when": starts[ident]} if ident in held_back else {})})
        else:
            if handed and not again or shown is None:
                continue
            targets = [o for o in named if o.type != "automation"] or [None]
            if how != "wait":
                targets = targets[:1]      # anyone may do it: it is offered once
            for target in targets:
                member = owner if target is None else member_of(target.name, members, owner)
                suffix = f":{member}" if len(targets) > 1 else ""
                if member is None:
                    step = ask_step(shown, owner, quest_id, line=line, act_id=f"{shown['id']}:{target.name}" if len(targets) > 1 else "",
                                    summary=f"Who is {target.name}? Nobody on this quest matches, so reply with who does this: {line}")
                    step["request"]["dedupe_key"] += f":{target.name}"
                    one.append(step)
                    continue
                one.append(ask_step(shown, member, quest_id, line=line, act_id=f"{shown['id']}{suffix}" if suffix else ""))
                noted = f"qar-noted:{ident}:{hashlib.sha256(member.encode('utf-8')).hexdigest()[:12]}"      # the marks are read by every editor
                if how == "wait" and noted not in book:
                    who = next((str(m.get("name") or "") for m in members if str(m.get("user_id")) == member), "") or target.name
                    one.append({"do": "note", "to": member, "applied_id": ident, "line": line, "text": f"Waiting for {who}: {line}", "marks": [noted]})
                    book[noted] = {"digest": digest}
        for step in one:
            step.setdefault("marks", []).append(mark)
        if one:
            to = str(one[0]["to"])
            book[mark] = {"digest": digest, "to": to if to in ("ai", "automation") else "person"}      # the marks are read by every editor: no user id
            steps.extend(one)
    if steps:
        queue.answers.write(book)
    return steps


def carry_out(client: Any, steps: Sequence[Mapping[str, Any]], conv_id: str = "") -> Dict[str, Any]:
    """Do the planned steps: ``{"asks", "handed", "failed": [mark]}``. A step that fails is reported in ``handed`` with its reason and its marks are returned."""
    asks: List[Dict[str, Any]] = []
    handed: List[Dict[str, Any]] = []
    failed: List[str] = []
    for step in steps:
        entry = {"applied_id": step.get("applied_id", ""), "line": step.get("line", ""), "to": step["to"]}
        try:
            if step["do"] == "ask":
                request = dict(step["request"], **({"conv_id": conv_id} if conv_id else {}))
                made = client.create_decision(request.pop("summary"), **request)
                ident = str(getattr(made, "id", "") or "")
                asks.append({"decision_id": ident, "summary": step["request"]["summary"], "takes": "words", "screen": step["request"]["screen"],
                             "act": step["request"]["act"], "quest_id": step["request"]["quest_id"], "assigned_to": step["to"], "line": step.get("line", "")})
                entry["decision_id"] = ident
                if not step.get("line"):
                    continue      # a check or a question hands nothing over
            elif step["do"] == "task":
                when = step.get("when") or {}
                made = client.create_task(step["text"], goal_id=step.get("quest_id"), title=str(step["line"])[:120], source="chat",
                                          **({"scheduled_date": when["date"], "scheduled_time": when["time"] or None} if when else {}))
                entry["task_id"] = str(getattr(made, "id", "") or "")
                if when:
                    entry["starts"] = when
            elif step["do"] == "note":
                client.add_quest_note(step["quest_id"], step["text"])
                if step["to"] != "automation":
                    continue
        except (QuestApiError, QuestNotConfigured) as refused:
            failed.extend(step.get("marks") or [])
            entry["error"] = str(refused)
        handed.append(entry)
    return {"asks": asks, "handed": handed, "failed": failed}


def on_quest(steps: List[Dict[str, Any]], quest_id: Optional[str]) -> List[Dict[str, Any]]:
    for step in steps:
        step["quest_id"] = quest_id
    return steps


def without(answers: Any, marks: Sequence[str]) -> None:
    book = dict(answers.read())
    for mark in marks:
        book.pop(mark, None)
    answers.write(book)


# ---- the words themselves --------------------------------------------------------------------------------------------------------------------------------------------

def result_of(status: str, message: str, quest_id: str = "", **more: Any) -> Dict[str, Any]:
    return {"status": status, "message": message, "quest_id": quest_id, "ask": None, "handed": [], "written": [], "dropped": [], **more}


def reasons(refused: Sequence[Any]) -> str:
    return "; ".join(str(r.get("reason") or r) if isinstance(r, Mapping) else str(r) for r in refused)


def quest_of(client: Any, words: str, files: Mapping[str, str], ask_model: Callable[[str], str]) -> str:
    """A new quest for what the words made, through the client's own create path: its limits and access are Quest's."""
    row = next(iter(esoi_folder.rows_of(files.get(esoi_folder.INTENTS_FILE, ""))), {})
    outcome = str(row.get("vision_statement") or row.get("name") or "").strip() or words
    areas = list(client.list_areas() or [])
    listed = "\n".join(f"{n}. {a.get('name')}" for n, a in enumerate(areas, 1))
    number = judged(ask_model, render_prompt(AREA_SPEC.id, outcome=outcome, areas=listed)).get("area") if areas else None
    if not isinstance(number, int) or not 0 < number <= len(areas):
        raise QuestApiError("no area of life could be chosen for the new quest")
    made = client.start_quest(category_id=areas[number - 1]["id"], outcome=outcome, human_statement=words, creation_mode="quick")
    ident = str(made.get("quest_id") or getattr(made, "id", "") or "")
    if not ident:
        raise QuestApiError("Quest did not say which quest it created")
    return ident


def folder_of(client: Any, quest_id: str) -> Dict[str, Any]:
    """The quest's folder. A client that answers nothing instead of raising has said why in ``last_error``."""
    held = client.get_esoi_folder(SUBJECT, quest_id)
    if not held:
        raise QuestApiError(str(client.last_error or "the quest's folder could not be read"))
    return held


def take_in_words(client: Any, person: str, words: str, ask_model: Callable[[str], str], quest_id: str = "", new: bool = False, *,
                  act: Optional[Mapping[str, Any]] = None, conv_id: str = "", judge_width: int = 0) -> Dict[str, Any]:
    """Take what ``person`` said, in any words, into a quest. ``person`` is whoever replies: Quest decides who may (anyone who can edit the quest) and hands out the
    folder for them, so nothing here checks an owner or assumes they are who the ask was addressed to. The result is ``{"status", "message", "quest_id", "ask", "handed", "written", "dropped"}``, ``status`` being
    ``written``, ``contradiction``, ``not_understood`` or ``refused``. ``new`` begins another quest (``quest_id`` is then ignored). ``act`` is the ``act`` of the
    ask being replied to, when one is, so that the reply is read against its line; ``conv_id`` ties the next ask to a chat. ``judge_width``: how many of the comparing's
    model calls may be in flight at once, for a host whose model path wants another number than the hub's. Never raises for anything Quest or the
    hub refuses; the temporary folder is deleted whatever happens."""
    words = str(words or "").strip()
    quest_id = "" if new else str(quest_id or "")
    if not words or not person:
        return result_of("refused", "There is nothing to take in: a person and their words are both needed.", quest_id)
    if not new and not quest_id:
        return result_of("refused", "No quest was named, so nothing was changed.")
    try:
        held = {"files": {}, "revision": ""} if new else folder_of(client, quest_id)
        with esoi_folder.temporary_folder(held.get("files")) as root:
            try:
                judging = CompareThenRecommend(judge_width) if judge_width > 0 else None
                return within(root, client, person, words, ask_model, quest_id, new, held, dict(act or {}), conv_id, judging)
            except (QuestApiError, QuestNotConfigured, ValueError, OSError) as error:
                return result_of("refused", str(error).replace(str(root), "the quest's folder"), quest_id)
    except (QuestApiError, QuestNotConfigured, ValueError, OSError) as error:
        return result_of("refused", str(error), quest_id)


def within(root: Any, client: Any, person: str, words: str, ask_model: Callable[[str], str], quest_id: str, new: bool, held: Mapping[str, Any],
           act: Mapping[str, Any], conv_id: str, judging: Any = None) -> Dict[str, Any]:
    command = (sys.executable, "-m", "esoi")
    if new:
        made = EsoiQueue(command=command).run(["init", str(root), "--no-example"])
        if made.returncode != 0:
            return result_of("refused", "An empty folder could not be made for a new quest, so nothing was changed.")
    before = esoi_folder.read_files(root)
    esoi_folder.restore_choosing(root)
    answered = str(act.get("applied_id") or "") if act.get("kind") in (CARRY_OUT, "look-back") else ""
    queue = EsoiQueue(command=command, folder=str(root), answers_path=str(root / esoi_folder.ANSWERS_FILE), may_decide=True, judging=judging)      # Quest checked who may edit
    rows = esoi_folder.rows_of(before.get(esoi_folder.INTENTS_FILE, ""))
    intent = "" if new else str(act.get("intent") or (rows[0].get("intent_id") if rows else "") or "")
    read = queue.reply_in_words(person, words, ask_model, intent, new or not rows, answered)      # read against the line whose ask this answers
    message = str(read.get("message") or "").replace(str(root), "the quest's folder")
    if not read.get("ok"):
        status = str(read.get("status") or "refused")
        esoi_folder.keep_choosing(root)
        kept = {esoi_folder.ANSWERS_FILE: text for name, text in esoi_folder.read_files(root).items() if name == esoi_folder.ANSWERS_FILE and before.get(name) != text}
        if status == "contradiction" and kept and not new:
            client.apply_esoi_folder(SUBJECT, quest_id, kept, held.get("revision") or "", words=words)      # that they were asked which holds, so their answer is read as one
        return result_of(status, message, quest_id, dropped=read.get("dropped") or [])

    if read.get("status") == "all_options":      # the whole list is shown; nothing is chosen and nothing is written
        return result_of("all_options", message, quest_id)

    if new:
        esoi_folder.keep_choosing(root)      # so that it moves to the new quest's ids with the rest
        quest_id = quest_of(client, words, esoi_folder.read_files(root), ask_model)
        made_here = esoi_folder.read_files(root)
        held = folder_of(client, quest_id)
        before = dict(held.get("files") or {})
        esoi_folder.write_files(root, esoi_folder.moved_into(made_here, before))
        esoi_folder.restore_choosing(root)
        rows = esoi_folder.rows_of(before.get(esoi_folder.INTENTS_FILE, "")) or esoi_folder.rows_of((root / esoi_folder.INTENTS_FILE).read_text(encoding="utf-8"))
    intent = str((rows[0].get("intent_id") if new and rows else read.get("intent")) or intent)
    later = list(read.get("later") or [])
    offered = None if new else {"asks": read.get("asks") or [], "handed": [*(read.get("handed") or []), *later]}      # a new quest has new ids
    steps = on_quest(plan_next(client, queue, person, quest_id, intent, ask_model, answered, offered=offered, words=words,
                               kept=None if new else {a.get("applied_id") for a in later}), quest_id)
    waiting = [{"applied_id": a.get("applied_id", ""), "text": a.get("text", "")} for a in read.get("waiting") or []]
    esoi_folder.keep_choosing(root)
    after = esoi_folder.read_files(root)
    if new:      # the scaffold of the empty folder is not the quest's
        after = {name: text for name, text in after.items() if name in before or name.rpartition("/")[2] not in esoi_folder.SCAFFOLD_NAMES and name != "esoi.toml"}
    files = esoi_folder.changed(before, after)
    saved = client.apply_esoi_folder(SUBJECT, quest_id, files, held.get("revision") or "", words=words) if files else {}
    if saved.get("refused"):
        return result_of("refused", f"Nothing was saved. {reasons(saved['refused'])}", quest_id, dropped=read.get("dropped") or [])
    done = carry_out(client, steps, conv_id)
    if done["failed"]:
        was = esoi_folder.read_files(root)
        without(queue.answers, done["failed"])
        client.apply_esoi_folder(SUBJECT, quest_id, esoi_folder.changed(was, esoi_folder.read_files(root)), saved.get("revision") or held.get("revision") or "", words=words)
    mine = next((a for a in done["asks"] if not a["line"] or a["assigned_to"] == person), None)      # a check or a question is anyone's who may edit
    message = "\n\n".join([message, *(w["text"] for w in waiting if w["text"])])      # somebody else's turn: shown, not asked
    return result_of("written", message, quest_id, ask=mine, handed=done["handed"], written=saved.get("written") or [], dropped=read.get("dropped") or [],
                     waiting=waiting, later=[a.get("applied_id", "") for a in later])

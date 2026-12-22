"""A correction in the person's own words becomes one offered change to the record that allowed it (hub: learn-from-feedback, its arm ``recognised_correction``).

"That's not what I meant" usually changes one reply and nothing else. Here a fast call reads whether the message corrects the previous reply; when it does, a second names the one record
of the open quest that allowed it, the field, and the better wording. The reply then ends with one plain question showing the text now and the text proposed, and the change waits as the
conversation's one open offer (``structure_reply``): code carries it out only when the person says yes, with the words of their correction. Nothing is written before that.

The records shown to the model are the few the message matches, with the problems and ideals they serve, never the whole specification. The host decides whether any of this runs, and on
which text, through its records port: ``previous_reply(conversation_id)`` gives the reply the message answers; a port without it, or an empty answer, leaves every turn as it was. A message
that corrects nothing, an unsure or unreadable answer, a field the port shows cut short, and a turn that already made or answered an offer add nothing.
"""
from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Mapping, Optional

from hubofhubs.api import RecognisedCorrection, SolutionNetwork
from quest_ai_runner.intelligence.critical_thinking.esoi_application.solution_consideration import ask_for
from quest_ai_runner.intelligence.mind.response_writer.structure_reply import Plumbing, rows_of, single_quest_id

log = logging.getLogger("quest-ai-runner.correction_offer")

PIECE = "correction"
SOLUTIONS_SHOWN = 3
RECORDS_SHOWN = 8
MAX_WORK_CHARS = 2500
CUT = "..."      # how a port marks a value it cut for length: such a value is never rewritten from the part that is shown
#: What a correction may change: the words that say what is meant. Links, milestones and measured values have writers of their own.
FIELDS = {"problems": ("description", "significance", "constraints"), "ideals": ("name", "principle", "state_description"),
          "solutions": ("name", "purpose", "approach", "description", "out_of_scope"), "metrics": ("name", "purpose")}
WORD = {"problems": "problem", "ideals": "ideal", "solutions": "solution", "metrics": "metric"}
KIND = {"problems": "problem_edit", "ideals": "ideal_edit", "solutions": "spec_edit", "metrics": "metric_edit"}


def ids(value: Any) -> List[str]:
    return [str(v) for v in value] if isinstance(value, (list, tuple)) else [v.strip() for v in str(value or "").split(";") if v.strip()]


def candidates(records: Mapping[str, Any], text: str) -> List[Dict[str, str]]:
    """At most ``RECORDS_SHOWN`` records the text may be about: the best matching solutions with their problems, ideals and metric, then the quest's own problems and ideals when there is room
    (a small quest is shown whole)."""
    network = SolutionNetwork.from_rows(rows_of(records))
    chosen: List[tuple] = []
    for hit in network.classify(text, SOLUTIONS_SHOWN):
        sid = str(hit["solution_id"])
        row = (records.get("solutions") or {}).get(sid) or {}
        chosen += [("solutions", sid)] + [("problems", p) for p in ids(row.get("problem_ids"))] + [("ideals", i) for i in ids(row.get("ideal_ids"))]
        chosen += [("metrics", m) for m, held in (records.get("metrics") or {}).items() if sid in ids(held.get("solution_ids"))]
    if len(chosen) < RECORDS_SHOWN:
        chosen += [(table, rid) for table in ("ideals", "problems", "solutions") if len(records.get(table) or {}) <= RECORDS_SHOWN for rid in records.get(table) or {}]
    out = []
    for table, rid in dict.fromkeys(chosen):
        row = (records.get(table) or {}).get(rid)
        if row and len(out) < RECORDS_SHOWN:
            shown = "; ".join(f"{name}: {row[name]}" for name in FIELDS[table] if row.get(name))
            out.append({"id": rid, "kind": WORD[table], "name": str(row.get("name") or ""), "text": shown, "table": table})
    return out


def change_from(found: Mapping[str, Any], shown: List[Mapping[str, str]], records: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The recognised correction as one field edit, or None when it names a record that was not shown, a field a correction may not change, a value cut short, or no real change."""
    edit = found.get("edit") or {}
    table = next((s["table"] for s in shown if s["id"] == edit.get("target")), "")
    field, value = str(edit.get("field") or "").strip().lower().replace(" ", "_"), " ".join(str(edit.get("value") or "").replace("—", ",").split())
    if not table or field not in FIELDS[table] or not value:
        return None
    held = str(records[table][edit["target"]].get(field) or "")
    if held.endswith(CUT) or value.casefold() == held.strip().casefold():
        return None
    return {"kind": KIND[table], "target": str(edit["target"]), "field": field, "value": value, "before": held, "what": WORD[table]}


def question_for(change: Mapping[str, Any], name: str) -> str:
    """The one question, written by code from the change: what the record says now and what it would say."""
    named = f' "{name}"' if name and change["field"] != "name" else ""
    stop = "" if str(change["before"]).rstrip().endswith((".", "!", "?")) else "."
    now = f'It now says: "{change["before"]}"{stop} ' if change["before"] else "It says nothing yet. "
    return f'That sounds like the {change["what"]}{named} in this quest should change too. {now}Shall I make its {change["field"].replace("_", " ")} "{change["value"]}"?'


def offer_correction(orch: Any, rs: Any, res: Any, ask: Optional[Callable[[str], str]] = None) -> bool:
    """After the reply is final: add the one question and park the change, when the message corrected the previous reply and a record allowed it. True when it was added. Never raises.
    ``ask`` is the one-argument fast-tier call; without it the turn's own provider is used, and only once there is a previous reply to read."""
    port = getattr(orch.cfg, "structure_records", None)
    meta = getattr(rs, "_ctx_meta", None) or {}
    quest_id = single_quest_id(meta)
    if (port is None or not callable(getattr(port, "previous_reply", None)) or not quest_id or not getattr(rs, "message_is_user_turn", False)
            or getattr(res, "kind", "") != "answer" or not (res.text or "").strip() or getattr(rs, "offer_receipt", "") or getattr(getattr(rs, "structure", None), "offer", None)):
        return False
    try:
        conversation_id, message = str(meta.get("conversation_id") or ""), str(getattr(rs, "user_message", "") or "")
        work = str(port.previous_reply(conversation_id) or "")
        if not work or not message.strip() or port.write_mode(quest_id) not in ("auto", "ask_first"):
            return False
        ask = ask or ask_for(orch.provider)
        if ask is None:
            return False
        records = port.read(quest_id)
        shown = candidates(records, message + "\n" + work[:MAX_WORK_CHARS])
        if not shown:
            return False
        found = RecognisedCorrection(Plumbing(ask)).recognise(message, work[:MAX_WORK_CHARS], specifications=shown, ask=ask)
        change = change_from(found, shown, records) if found.get("is_correction") else None
        key = f"{PIECE}:{change['target']}:{change['field']}:{change['value']}" if change else ""
        if not change or key in set(port.declined(quest_id) or ()):
            return False
        question = question_for(change, next(s["name"] for s in shown if s["id"] == change["target"]))
        edit = {name: change[name] for name in ("kind", "target", "field", "value")}
        port.park_offer(quest_id, conversation_id, {"key": key, "pieces": [PIECE], "edit": edit, "words": message, "what": change["what"]}, question)
        res.text = res.text.rstrip() + "\n\n" + question
        log.info("correction offered: %s %s", change["what"], change["field"])
        return True
    except Exception as error:  # noqa: BLE001 -- the reply stands as it was; a correction never costs the person their answer
        log.warning("correction not offered: %s: %s", type(error).__name__, str(error)[:200])
        return False

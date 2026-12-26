"""The specification of one quest as the hub's Specify what work settles reads and adds to it.

Role: ``QuestSpecRecords`` for one quest, with the two things a quest keeps in another shape than a folder does. The intent is the quest itself: its name and its vision are the person's, so they
are read here and never written. What is known is kept by a solution, one line for each thing in its ``knowledge``, so a rule for the whole quest goes to its first solution, where every chat on the quest reads it; the rest of that text stays
as it is. Every write is the AI's own: Quest keeps a field a person wrote as theirs. Three are made there too, with the words they rest on: a change the person said yes to (``approved``), and one more
line of what is known or one more milestone, since that is what the person just said and it leaves theirs as it was."""
from __future__ import annotations

import hashlib
import re
from typing import Any, Dict, List, Mapping, Tuple

from quest_ai_runner.body.internal_context.quest.spec_records import QuestSpecRecords, outcome, same

KNOWN = re.compile(r"^- (?P<claim>.+) \((?P<kind>assumption|best guess|evidence|theory|perspective|lesson); source: (?P<source>.*)\)$")
DUE = re.compile(r"^Due (?P<day>\d{4}-\d{2}-\d{2}): (?P<sentence>.+)$")
KEPT_ELSEWHERE = ("Two things have a home already, so leave them out, also when they are all that is settled. How they want to be answered (the language, length, tone or form of the replies to "
                  "them) is kept with the person, for every chat. And what they ask to have saved in the quest (a note, a goal, a deadline, a habit, an entry of a log) is saved there by the request "
                  "itself, where it is found again: neither its content nor anything that only follows from it is kept a second time.")
NEEDS_A_SOLUTION = "a quest keeps what is known with a solution, and it has none yet: add the one this belongs to first and name it in about"
THEIR_FIELD = "so it is theirs"                  # how ``spec_records.said_plainly`` says that a person wrote the field
TRIES = 4                                        # a write finds that somebody else changed the solution meanwhile, and is made again on what is there now
NO_SUCH_MILESTONE = "no milestone of that solution says this; give its sentence exactly as it stands"
THEIRS = "the name and the vision of a quest are the person's own, and they change them on the quest"
UNKNOWN_FIELDS = {"metrics": ("intent_id",), "solutions": ("intent_id",), "problems": ("intent_id",), "ideals": ("intent_id",)}


def line_of(claim: str, kind: str, source: str) -> str:
    return f"- {' '.join(claim.split())} ({kind}; source: {' '.join(source.split())})"


def known_id(solution_id: str, line: str) -> str:
    return f"{solution_id}#k{hashlib.sha1(line.encode('utf-8')).hexdigest()[:8]}"


def known_in(solution_id: str, text: str) -> Dict[str, Tuple[str, Dict[str, Any]]]:
    """What a solution's knowledge says, line by line, by the id each line is given here: ``(the line, what it says)``. A line somebody wrote in another shape is known too."""
    found = {}
    for line in (part.strip() for part in str(text or "").splitlines()):
        if not line:
            continue
        told = KNOWN.match(line)
        row = told.groupdict() if told else {"claim": line.removeprefix("- "), "kind": "", "source": "as written on the quest"}
        found[known_id(solution_id, line)] = (line, {**row, "solution_ids": [solution_id], "status": "active"})
    return found


def ladder_told(entries: List[Mapping[str, Any]]) -> str:
    """The milestones in order, each with whether it was reached."""
    return " ".join(f"{number}. {entry.get('sentence')} ({'met ' + str(entry['metAt'])[:10] if entry.get('metAt') else 'not met yet'})" for number, entry in enumerate(entries, 1))


class QuestSpecifications(QuestSpecRecords):
    """What is specified for the quest ``quest_id``. ``name`` and ``vision`` are what the quest says of itself."""

    def __init__(self, client: Any, quest_id: str, name: str = "", vision: str = "", approved: bool = False):
        super().__init__(client)
        self.quest_id, self.name, self.vision, self.approved = quest_id, name, vision, approved
        self.said: Dict[str, str] = {}                # their words, on a write that needs them

    def about(self) -> str:
        """Where the work is done, and what has a home of its own there and so is never written here."""
        return f"The quest “{self.name or self.vision or 'without a name'}”, which others may share. {KEPT_ELSEWHERE}"

    def read(self, subject: str = "") -> Mapping[str, Mapping[str, Mapping[str, Any]]]:
        tables: Dict[str, Dict[str, Any]] = {name: dict(rows) for name, rows in super().read(self.quest_id).items()}
        tables["intents"] = {self.quest_id: {"name": self.name or "This quest", "vision_statement": self.vision}}
        tables["knowledge"] = {}
        for ident, row in tables.get("solutions", {}).items():
            tables["knowledge"].update({known: told for known, (_, told) in known_in(ident, row.get("knowledge", "")).items()})
            row["milestones"] = ladder_told(self.seen[ident].get("milestoneEntries") or []) or row.get("milestones", "")
        return tables

    def apply(self, edit: Mapping[str, Any]) -> Mapping[str, Any]:
        self.said = {}
        answer = self.write(edit)
        fields = edit.get("fields") or {}
        one_more = edit.get("op") == "milestone" and not fields.get("dropped") and not fields.get("met")
        if (self.approved or one_more) and edit.get("words") and THEIR_FIELD in str(answer.get("reason") or ""):
            self.said = {"human_statement": str(edit["words"])}
            answer = self.write(edit)
        return answer

    def write(self, edit: Mapping[str, Any]) -> Mapping[str, Any]:
        words = str(edit.get("words") or "")
        edit = {**{name: value for name, value in edit.items() if name != "words"}, **({"words": self.said["human_statement"]} if self.said else {})}      # else the words stay in the source of what is known; as a statement of theirs they would unlock what a person wrote
        op, table, target = edit.get("op"), str(edit.get("table") or ""), str(edit.get("target") or "")
        if table == "intents" or target == self.quest_id:
            return {"status": "refused", "reason": THEIRS}
        if op == "add" and table == "knowledge":
            return self.add_known(dict(edit["fields"]), words)
        fields = dict(edit.get("fields") or {})
        if op == "retire" and "#k" in target:
            return self.without_known([target], words)
        if op == "milestone" and fields.get("dropped"):
            return self.dropped(target, str(edit["key"]), words)
        if op == "milestone" and fields.get("met"):
            return self.reached(target, str(edit["key"]), words)
        if op == "milestone" and fields.get("target"):
            return self.due(super().apply({**edit, "subject": self.quest_id}), target, str(edit["key"]), str(fields["target"]), words)
        if op == "add":
            fields = {name: value for name, value in dict(edit["fields"]).items() if name not in UNKNOWN_FIELDS.get(table, ())}
            return super().apply({**edit, "subject": self.quest_id, "fields": fields})
        return super().apply({**edit, "subject": self.quest_id})

    # ---- what is known ----------------------------------------------------------------------------------------------------------------------------------------------------------------

    def write_known(self, solution_id: str, without: List[str], new: str = "", words: str = "") -> Mapping[str, Any]:
        """The solution's knowledge without the lines of those ids and with ``new`` after it, every other character as it was. ``words``: what the person said, when the new line is theirs."""
        said, answer = dict(self.said), {}
        for _ in range(TRIES):
            record = self.seen[solution_id]
            lines = str((record.get("fields") or {}).get("knowledge") or "").splitlines()
            text = "\n".join(line for line in lines if not (line.strip() and known_id(solution_id, line.strip()) in without))
            text = "\n".join(part for part in (text.rstrip("\n"), new) if part)
            got = self.client.edit_spec_record(solution_id, {"knowledge": text}, int(record.get("revision") or 1), **said)
            answer = outcome(got) or {"status": "applied"}
            if answer["status"] == "applied":
                return answer
            code = str(got.get("code") or "") if isinstance(got, Mapping) else ""
            if code == "FIELD_LOCKED" and words and not said:
                said = {"human_statement": words}
            elif code != "REVISION_CONFLICT":
                return answer
            self.read()
        return answer

    def add_known(self, fields: Mapping[str, Any], words: str = "") -> Mapping[str, Any]:
        tables = self.read()
        solutions = [ident for ident, row in tables.get("solutions", {}).items() if not row.get("archived")]
        about = [ident for ident in str(fields.get("solution_ids") or "").split(";") if ident in solutions] or solutions[:1]
        if not about:
            return {"status": "refused", "reason": NEEDS_A_SOLUTION}
        claim = str(fields["claim"])
        if any(same(row["claim"], claim) for row in tables["knowledge"].values()):
            return {"status": "unchanged"}
        replaced = [ident for ident in str(fields.get("replaces") or "").split(";") if ident in tables["knowledge"]]
        elsewhere = [ident for ident in replaced if ident.split("#")[0] != about[0]]
        new = line_of(claim, str(fields.get("kind") or "lesson"), str(fields.get("source") or ""))
        answer = self.write_known(about[0], replaced, new, words if str(fields.get("source") or "").startswith("person:") else "")
        if answer["status"] != "applied":
            return answer
        if elsewhere:      # where the old one can't be taken out the new one is not left beside it: two that contradict each other are worse than the old one alone
            gone = self.without_known(elsewhere, words)
            if gone["status"] != "applied":
                self.without_known([known_id(about[0], new)], words)
                return {"status": gone["status"], "reason": f"what it replaces could not be taken out: {gone.get('reason') or 'Quest did not say why'}"}
        return {"status": "applied", "target": known_id(about[0], new)}

    def without_known(self, idents: List[str], words: str = "") -> Mapping[str, Any]:
        """Lines that no longer hold are taken out; Quest's history of the solution keeps them. ``words``: what the person said, where a line stands in a field they wrote."""
        self.read()
        for solution in dict.fromkeys(ident.split("#")[0] for ident in idents):
            answer = self.write_known(solution, idents, words=words)
            if answer["status"] != "applied":
                return answer
        return {"status": "applied"}

    def due(self, answer: Mapping[str, Any], solution_id: str, sentence: str, day: str, words: str) -> Mapping[str, Any]:
        """The day a milestone is due. A milestone in Quest has no day of its own, so it is kept beside it as what is known."""
        if answer.get("status") not in ("applied", "unchanged"):
            return answer
        told = self.add_known({"claim": f"Due {day}: {sentence}", "kind": "assumption", "source": f'person: "{words}"', "solution_ids": solution_id, "replaces": ";".join(self.days_of(solution_id, sentence, day))}, words)
        return answer if answer["status"] == "applied" and told["status"] in ("applied", "unchanged") else {**told, "before": ""}

    def days_of(self, solution_id: str, sentence: str, but: str = "") -> List[str]:
        """The lines that give a milestone's day, without the one of the day ``but``: a day that moved, or of a step that is dropped, no longer holds."""
        found = ((ident, DUE.match(str(row["claim"]))) for ident, row in self.read()["knowledge"].items() if ident.split("#")[0] == solution_id)
        return [ident for ident, told in found if told and same(told["sentence"], sentence) and told["day"] != but]

    def dropped(self, solution_id: str, sentence: str, words: str) -> Mapping[str, Any]:
        """A milestone that is no longer planned is taken off the ladder, with the words in which the person said so; Quest's history of the solution keeps it."""
        self.read()
        record = self.seen.get(solution_id) or {}
        entries = [dict(entry) for entry in record.get("milestoneEntries") or []]
        left = [entry for entry in entries if not same(entry.get("sentence"), sentence)]
        if len(left) == len(entries):
            return {"status": "refused", "reason": NO_SUCH_MILESTONE}
        answer = outcome(self.client.edit_spec_record(solution_id, {}, int(record.get("revision") or 1), milestone_entries=left, human_statement=words))
        if answer:
            return answer
        days = self.days_of(solution_id, sentence)
        gone = self.without_known(days, words) if days else {"status": "applied"}
        return {"status": "applied", "before": sentence} if gone["status"] == "applied" else gone

    def reached(self, solution_id: str, sentence: str, words: str) -> Mapping[str, Any]:
        """A milestone that is there is marked reached; Quest gives it the day, and takes it only with the words in which the person said so."""
        self.read()
        entry = next((entry for entry in (self.seen.get(solution_id) or {}).get("milestoneEntries") or [] if same(entry.get("sentence"), sentence)), None)
        if entry is None:
            return {"status": "refused", "reason": NO_SUCH_MILESTONE}
        if entry.get("metAt"):
            return {"status": "unchanged"}
        return outcome(self.client.set_milestone_met(solution_id, str(entry["id"]), True, human_statement=words)) or {"status": "applied", "before": ""}

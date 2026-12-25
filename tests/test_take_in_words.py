"""A person's open words taken into a quest: the real hub and the real ``esoi`` command line in a temporary folder, a scripted model and a fake Quest."""
import inspect
import datetime
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("esoi.structure.library_adoption.carry_out")

from quest_ai_runner.api import take_in_words, take_in_words_spec
from quest_ai_runner.body.internal_context.quest import esoi_folder
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestWriteError, WriteResult
from quest_ai_runner.intelligence.higher_mind.objectives.esoi_next import raise_decisions
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry
from quest_ai_runner.world.tools.tools_status import ToolStatus

MEMBERS = [{"user_id": "creator", "name": "Cleo", "is_owner": True}, {"user_id": "u1", "name": "Uma"}, {"user_id": "kim", "name": "Kim"},
           {"user_id": "lee", "name": "Lee", "role_text": "Coordinator"}]
SAID = ("I'm wiped after work because I'm on my phone till 1. I'd love to be asleep by 11 on work nights, Kim has to lock the router, "
        "the coordinator has to book the room, and the lights can dim by themselves.")
ROUTER, ROOM, LIGHTS, LIST, BED = "Lock the router at 10", "Book the quiet room", "Dim the lights", "Draft a wind-down list", "Be asleep by 11"


def line(text, operator="", **more):
    return {"about": "solution", "answer": text, "origin": "stated", "words": "I'd love to be asleep by 11 on work nights", "certainty_words": "I'd love to",
            "operator": operator, "new": {"name": text, "purpose": text, "application_question": "When?"}, **more}


def first(*lines):
    return {"answers": [
        {"about": "intent", "field": "name", "answer": "Energy after work", "origin": "implied", "words": "I'm wiped after work"},
        {"about": "intent", "field": "vision_statement", "answer": "I have energy after work", "origin": "implied", "words": "I'm wiped after work"}, *lines]}


ALL_LINES = (line(BED), line(ROUTER, "Kim (human, required)"), line(ROOM, "Coordinator (human, required)"), line(LIGHTS, "lights timer (automation)"),
             line(LIST, "AI (AI)"))


class Model:
    """The caller's model: the readings of replies in order; the small judgements answer from fixed data."""

    def __init__(self, *replies, ai=(), changed=(), later=()):
        self.replies, self.ai, self.changed, self.later = list(replies), list(ai), list(changed), list(later)

    def judging(self, prompt):
        """Comparing the options, and whether a line is wanted now."""
        if "Name ONE" in prompt:
            return '{"option": ""}'
        if "are the same action" in prompt:
            return '{"same": []}'
        if "can_do_now" in prompt:
            return '{"can_do_now": true, "helps": 2}'
        if "A suggestion:" in prompt:
            return '{"needs": ""}'
        if "in this order" in prompt:
            return '{"better": 1}'
        if "Recommended to do next" in prompt:
            return '{"why": "It cannot wait.", "first_if": "it rains"}'
        if "has the time the line itself names come" in prompt:
            numbered = re.findall(r"^(\d+)\. (.*)$", prompt, re.M)
            return json.dumps({"now": [{"n": int(n), "words": text} for n, text in numbered if text not in self.later]})
        return ""

    def __call__(self, prompt):
        if judged := self.judging(prompt):
            return judged
        if "Copy out of their words" in prompt:      # the first reading of open words: what is to be done
            lines = [a for a in self.replies[0]["answers"] if a["about"] == "solution"]
            return json.dumps({"problems": [], "wishes": ["I'd love to be asleep by 11 on work nights"], "signs": [], "conflicting": [],
                               "actions": [{"action": a["answer"], "sure": "would like to", "sure_words": "I'd love to", "options": [], "by": "", "reason": ""} for a in lines]})
        if "THE NUMBERED THINGS" in prompt:
            return json.dumps({"name": "Energy after work", "vision": "I have energy after work", "lines": []})
        if "SOLUTIONS HERE:" in prompt:
            return '{"same": []}'
        if "SETTLED ANSWERS" in prompt:
            return json.dumps({"changed": self.changed})
        if "nobody is named to do it" in prompt:
            return json.dumps({"ai": self.ai})
        if "areas of life" in prompt:
            return '{"area": 1}'
        if "WHAT THEY SAY NOW" not in prompt:
            return '{"level": "Leaning", "sureness": {"level": "Decided"}}'
        reply = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        return reply if isinstance(reply, str) else json.dumps(reply)


class Quest:
    """A quest held in memory: its folder, its asks, tasks and notes."""

    def __init__(self, files=None, members=MEMBERS, owner=""):
        self.files = dict(files if files is not None else empty_folder(owner))
        self.members, self.revision, self.refuse, self.current_owner = list(members), 1, [], ""
        self.asks, self.tasks, self.notes, self.created, self.applied = [], [], [], [], []

    def get_esoi_folder(self, subject_type, subject_id):
        return {"files": dict(self.files), "revision": str(self.revision)}

    def apply_esoi_folder(self, subject_type, subject_id, files, revision, *, words="", dry_run=False):
        assert revision == str(self.revision)
        if self.refuse:
            return {"written": [], "refused": self.refuse, "revision": str(self.revision)}
        for name, text in files.items():
            self.files.pop(name, None) if text is None else self.files.__setitem__(name, text)
        self.applied.append(sorted(files))
        self.revision += 1
        return {"written": [{"type": "file", "id": name, "field": ""} for name in files], "refused": [], "revision": str(self.revision)}

    def create_decision(self, summary, **kwargs):
        self.asks.append({"summary": summary, **kwargs})
        return WriteResult({}, id=f"d{len(self.asks)}")

    def get_my_quest(self, quest_id):
        return {"quest_id": quest_id, "state": {"current_owner_id": self.current_owner}}

    def list_assignable_members(self, quest_id):
        return self.members

    def create_task(self, text, **kwargs):
        self.tasks.append({"text": text, **kwargs})
        return WriteResult({}, id=f"t{len(self.tasks)}")

    def add_quest_note(self, quest_id, text):
        self.notes.append(text)

    def list_autopilots(self, quest_id):
        return {"autopilots": []}

    def list_quest_workflows(self, quest_id):
        return []

    def list_areas(self):
        return [{"id": "area-1", "name": "Health"}]

    def start_quest(self, **kwargs):
        self.created.append(kwargs)
        return WriteResult({"quest_id": "quest-new"})

    def specs(self):
        return {name: text for name, text in self.files.items() if name.endswith(".csv")}


def empty_folder(owner=""):
    with tempfile.TemporaryDirectory() as root:
        made = subprocess.run([sys.executable, "-m", "esoi", "init", root, "--no-example"], capture_output=True, text=True, timeout=120)
        assert made.returncode == 0, made.stderr
        files = esoi_folder.read_files(Path(root))
    header = files["esoi/intent.csv"].strip().split(",")
    row = {"intent_id": "int-1", "owner": owner, "name": "Energy after work", "vision_statement": "I have energy after work"}      # held already, so a reply is read against it
    files["esoi/intent.csv"] += ",".join(row.get(c, "") for c in header) + "\n"
    return {name: text for name, text in files.items() if name.rpartition("/")[2] not in esoi_folder.SCAFFOLD_NAMES}


@pytest.fixture(autouse=True)
def temp_root(tmp_path, monkeypatch):
    """Every temporary folder is made here, so that none left behind is seen."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    yield tmp_path
    assert not list(tmp_path.glob("quest_esoi_*"))


def told(quest, *lines, person="u1", **more):
    return take_in_words(quest, person, SAID, Model(first(*lines), **more), "q1")


def chosen(quest, person="u1", ai=()):
    """Several things to do are options first: every one of them is chosen, by number."""
    if not quest.asks or quest.asks[-1]["act"]["kind"] != "choose-option":
        return None
    every = len(esoi_folder.rows_of(quest.files["esoi/applied_solutions.csv"]))      # the screen shows the best few; all can be named
    numbers = ", ".join(str(n) for n in range(1, every + 1))
    return take_in_words(quest, person, numbers, Model({"answers": []}, ai=ai), "q1", act=quest.asks[-1]["act"])


def settled(quest, person="u1", ai=()):
    chosen(quest, person, ai)
    return take_in_words(quest, person, "All good", Model({"keep": "all", "keep_words": "All good"}, ai=ai), "q1")


def summaries(quest, start=0):
    return [(a["assignee_user_id"], a["summary"]) for a in quest.asks[start:]]


def test_a_rambling_message_gives_one_screen_and_a_short_reply_settles_it():
    quest = Quest()
    read = told(quest, *ALL_LINES)
    assert read["status"] == "written" and len(quest.asks) == 1 and not quest.tasks and not quest.notes
    ask = quest.asks[0]
    assert ask["takes"] == "words" and ask["kind"] == "check" and ask["act"]["kind"] == "choose-option" and "deadline" not in ask and "options" not in ask
    assert ask["summary"] == "Choose what you will do. Reply in your own words."
    assert ask["assignee_user_id"] == "creator", "addressed to the quest's current owner, which empty reads as the creator"
    assert any(e["field"] for e in read["ask"]["screen"]) and "esoi/applied_solutions.csv" in quest.files

    assert chosen(quest)["status"] == "written" and quest.asks[-1]["act"]["kind"] == "keep-applied" and not quest.tasks, "chosen, then checked"
    checked = len(quest.asks)
    done = settled(quest, ai=[1])
    assert done["status"] == "written", done
    asked = dict((who, said) for who, said in summaries(quest, checked))
    assert asked["kim"] == f"To do: {ROUTER}" and asked["lee"] == f"To do: {ROOM}", "two required persons, one matched by name and one by role"
    assert sorted(quest.notes)[-2:] == [f"Waiting for Kim: {ROUTER}", f"Waiting for Lee: {ROOM}"]
    assert [t["title"] for t in quest.tasks] == [BED, LIST], "the unnamed line an AI can do and the AI line go on while two persons are waited for"
    assert any("no automation called \"lights timer\"" in n for n in quest.notes) and not any(a["act"]["applied_id"].startswith("dim") for a in quest.asks[checked:])
    assert {h["to"] for h in done["handed"]} == {"ai", "automation", "kim", "lee"}

    before = (len(quest.asks), len(quest.tasks), len(quest.notes))
    again = take_in_words(quest, "u1", "Thanks", Model({"answers": []}), "q1")
    assert again["status"] == "written" and (len(quest.asks), len(quest.tasks), len(quest.notes)) == before, "nothing is handed over twice"


def test_an_automation_that_quest_has_asks_nobody():
    quest = Quest()
    quest.list_quest_workflows = lambda quest_id: [{"title": "Lights timer"}]
    told(quest, line(LIGHTS, "lights timer (automation)"))
    done = settled(quest)
    assert done["handed"] == [{"applied_id": done["handed"][0]["applied_id"], "line": LIGHTS, "to": "automation"}]
    assert len(quest.asks) == 1 and not quest.tasks and not quest.notes


def test_a_contradiction_writes_nothing():
    quest = Quest()
    told(quest, line(BED))
    settled(quest)
    held, asks, tasks = quest.specs(), len(quest.asks), len(quest.tasks)
    applied = next(r["applied_id"] for r in esoi_folder.rows_of(held["esoi/applied_solutions.csv"]))
    said = "Midnight, really"
    reply = {"answers": [{"about": applied, "answer": "Be asleep by midnight", "origin": "implied", "words": said}]}
    read = take_in_words(quest, "u1", said, Model(reply), "q1")
    assert read["status"] == "contradiction" and "two different things" in read["message"] and read["ask"] is None and read["written"] == []
    assert quest.specs() == held and (len(quest.asks), len(quest.tasks)) == (asks, tasks)


def test_a_failure_gives_a_look_back():
    quest = Quest()
    told(quest, line(ROUTER, "Kim (human, required)"))
    settled(quest)
    act = quest.asks[-1]["act"]
    said = "It failed, the router restarted"
    reply = {"answers": [{"about": "outcome", "for": act["applied_id"], "answer": "fail", "origin": "stated", "words": said}]}
    read = take_in_words(quest, "kim", said, Model(reply), "q1", act=act)
    assert read["status"] == "written", read
    assert quest.asks[-1]["act"]["kind"] == "look-back" and read["ask"]["summary"] == "Something did not work. Say what should change."


def test_a_reply_to_a_line_that_is_not_the_first_is_read_against_it():
    quest = Quest()
    told(quest, line(ROUTER, "Kim (human, required)"), line(ROOM, "Coordinator (human, required)"))
    settled(quest)
    act = next(a["act"] for a in quest.asks if a["assignee_user_id"] == "lee")
    model = Model({"answers": [{"about": "outcome", "for": "", "answer": "pass", "origin": "stated", "words": "Done"}]})
    seen = []
    read = take_in_words(quest, "lee", "Done", lambda p: seen.append(p) or model(p), "q1", act=act)
    assert read["status"] == "written" and any("handed line B" in p and '"letter": "B"' in p and f'"answer": "{ROOM}"' in p for p in seen)
    record = json.loads(quest.files["esoi/interactions/lee.json"])
    assert [o["id"] for o in record["outcomes"]] == [act["applied_id"]]


def test_a_refusal_from_the_folder_leaves_nothing_written():
    quest = Quest()
    held = dict(quest.files)
    quest.refuse = [{"type": "applied_solution", "id": "x", "field": "operator", "reason": "Quest has no field for this."}]
    read = told(quest, line(BED))
    assert read["status"] == "refused" and "Quest has no field for this." in read["message"]
    assert quest.files == held and not quest.asks and not quest.tasks and not quest.notes


def test_a_folder_that_cannot_be_read_is_a_refusal_that_says_why():
    quest = Quest()
    quest.get_esoi_folder = lambda *args: None
    quest.last_error = "You cannot edit this quest."
    assert told(quest, line(BED))["message"] == "You cannot edit this quest." and not quest.asks


def test_the_temporary_folder_goes_after_an_error_and_a_failed_read_is_a_refusal():
    quest = Quest()

    def gone(*args, **kwargs):
        raise QuestWriteError("Saving the quest's folder was refused by Quest (409): it changed", write_status=ToolStatus.REFUSED, status=409)

    quest.apply_esoi_folder = gone
    assert told(quest, line(BED))["status"] == "refused" and not quest.asks
    with pytest.raises(RuntimeError):
        with esoi_folder.temporary_folder({"esoi.toml": ""}):
            raise RuntimeError("x")
    with pytest.raises(ValueError):
        with esoi_folder.temporary_folder({"../out": ""}):
            pass


def test_anyone_who_may_edit_settles_it_whoever_the_intents_owner_is():
    from hubofhubs.api import EsoiQueue
    if "may_decide" not in inspect.signature(EsoiQueue.__init__).parameters:
        pytest.skip("the hub does not pass may_decide to ESOI yet")
    quest = Quest(owner="A volunteer's point of view")
    told(quest, line(BED))
    assert take_in_words(quest, "lee", "All good", Model({"keep": "all", "keep_words": "All good"}), "q1")["status"] == "written"
    assert "A volunteer's point of view" in quest.files["esoi/intent.csv"]


def test_the_owner_in_an_operator_and_an_unmatched_role_go_to_the_quests_current_owner():
    quest = Quest()
    quest.current_owner = "lee"
    told(quest, line(BED, "the owner (human, required)"), line(ROOM, "Gardener (human, required)"))
    assert quest.asks[0]["assignee_user_id"] == "lee"
    chosen(quest)
    checked = len(quest.asks)
    settled(quest)
    assert sorted(summaries(quest, checked)) == [("lee", f"To do: {BED}"), ("lee", f"Who is Gardener? Nobody on this quest matches, so reply with who does this: {ROOM}")]


def test_a_new_quest_is_made_by_the_clients_own_create_and_the_folder_saved_under_it():
    quest = Quest()
    read = take_in_words(quest, "u1", SAID, Model(first(line(BED))), new=True)
    assert read["status"] == "written" and read["quest_id"] == "quest-new", read
    assert quest.created == [{"category_id": "area-1", "outcome": "I have energy after work", "human_statement": SAID, "creation_mode": "quick"}]
    rows = esoi_folder.rows_of(quest.files["esoi/intent.csv"])
    assert [(r["intent_id"], r["name"]) for r in rows] == [("int-1", "Energy after work")]
    assert "esoi/README.md" not in quest.files and quest.asks[0]["quest_id"] == "quest-new" and quest.asks[0]["act"]["intent"] == "int-1"
    assert take_in_words(quest, "u1", "All good", Model({"keep": "all", "keep_words": "All good"}, ai=[1]), "quest-new")["status"] == "written"
    assert [t["title"] for t in quest.tasks] == [BED]


def test_the_chat_operation_shows_the_screen_as_an_ask_and_takes_the_reply_to_it():
    quest = Quest()
    ledger = []
    spec = take_in_words_spec(lambda: quest, "u1", SAID, Model(first(line(BED))), conv_id="c1")
    result = ToolRegistry([spec]).invoke("take_in_words", {"quest_id": "q1"}, ctx=ToolContext(meta={"turn_asks": ledger}))
    assert result.ok and result.data["answered"] == "" and ledger == [{"decision_id": "d1", "assignee_user_id": "creator", "summary": quest.asks[0]["summary"]}]
    assert BED not in result.text and quest.asks[0]["conv_id"] == "c1"

    open_ask = {"decision_id": "d1", "quest_id": "q1", "act": quest.asks[0]["act"], "summary": quest.asks[0]["summary"]}
    spec = take_in_words_spec(lambda: quest, "u1", "All good", Model({"keep": "all", "keep_words": "All good"}, ai=[1]), open_ask=open_ask)
    assert "A check is open" in spec.when_to_use
    assert ToolRegistry([spec]).invoke("take_in_words", {}).data["answered"] == "d1"


def test_the_lanes_raise_decisions_files_a_words_ask_with_no_default_or_buttons(tmp_path):
    ask = {"kind": "keep-applied", "act_id": "a-1", "choice_ids": ["keep"], "intent": "i", "screen": [{"is": "heading", "text": "WHAT YOU TOLD ME"}],
           "choices": [{"id": "keep", "command": "esoi answer --keep all --apply"}]}
    from hubofhubs.api import EsoiQueue
    queue = EsoiQueue(runner=lambda argv, env, timeout: type("R", (), {"returncode": 0, "stderr": "", "stdout": json.dumps({"kind": "intent", "act": ask})})())
    quest = Quest(files={})
    asked_model = []
    done = raise_decisions(quest, "u1", "u1", queue, facts=lambda a: asked_model.append(a) or {})
    assert done["raised"] == ["a-1"] and not asked_model
    made = quest.asks[0]
    assert made["takes"] == "words" and not {"options", "buttons", "deadline", "default_on_silence"} & set(made)


def test_a_line_not_wanted_yet_is_kept_and_the_whole_list_writes_nothing():
    quest = Quest()
    told(quest, line(LIST, "AI (AI)"))
    done = take_in_words(quest, "u1", "All good", Model({"keep": "all", "keep_words": "All good"}, later=[LIST]), "q1")
    assert done["status"] == "written" and done["later"] and not quest.tasks

    many = Quest()
    told(many, *ALL_LINES)
    held, saved = many.specs(), len(many.applied)
    listed = take_in_words(many, "u1", "show me all of them", Model({"answers": []}), "q1", act=many.asks[-1]["act"])
    assert listed["status"] == "all_options" and LIST in listed["message"] and many.specs() == held and len(many.applied) == saved


def test_a_line_held_for_a_named_day_is_queued_to_start_then():
    day = (datetime.date.today() + datetime.timedelta(days=2)).isoformat()

    class OnADay(Model):
        def judging(self, prompt):
            if "has the time the line itself names come" in prompt:
                text = re.findall(r"^1\. (.*)$", prompt, re.M)[0]
                return json.dumps({"now": [], "later": [{"n": 1, "date": day, "time": "", "words": text}]})
            return super().judging(prompt)

    quest = Quest()
    told(quest, line(LIST, "AI (AI)"))
    done = take_in_words(quest, "u1", "All good", OnADay({"keep": "all", "keep_words": "All good"}), "q1")
    assert [(t["scheduled_date"], t["scheduled_time"]) for t in quest.tasks] == [(day, None)] and done["handed"][0]["starts"]["date"] == day, done

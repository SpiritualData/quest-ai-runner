"""A world quest's field the AI changed must be restorable: an API key's PATCH is only parked as a proposal."""
import json
import subprocess

import world as W


def test_restore_writes_in_process_then_busts_the_server_cache(monkeypatch):
    calls = {"plan": None, "api": []}

    def fake_run(argv, **kwargs):
        calls["plan"] = json.load(open(argv[-1]))
        return subprocess.CompletedProcess(argv, 0, stdout='{"ok": true}\n', stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(W, "api", lambda method, path, body=None, **kw: calls["api"].append((method, path)) or (200, []))
    monkeypatch.setattr(W, "notes_of", lambda qid: [{"id": "n1", "text": f"{W.TAG} cache bust"}])
    W.restore_quest_fields("research", "quest_x")
    fields = calls["plan"]["quest_x"]
    assert fields["current_state"] == W.QUESTS["research"]["current_state"]
    assert fields["acceptance_criteria"].endswith(f"({W.TAG})")
    assert fields["name"] == ""          # a name one case gave a quest was in the records of every later case, where the judge took it for invented
    assert ("PATCH", "/api/quests/quest_x/field") not in calls["api"]
    assert ("POST", "/api/quests/quest_x/notes") in calls["api"]
    assert ("DELETE", "/api/quests/quest_x/notes/n1") in calls["api"]


def test_task_line_shows_the_scheduled_start():
    line = W.task_line({"text": "Draft a note", "scheduled_date": "2026-11-06", "scheduled_time": "07:30"})
    assert line == "Draft a note [starts 2026-11-06 07:30]"
    assert W.task_line({"text": "Draft a note"}) == "Draft a note"


def test_a_name_given_to_a_quest_is_a_change_and_is_put_back(monkeypatch):
    base = {"collections": {}, "tasks": {}, "all_collection_ids": [], "all_quest_ids": []}
    quest = {"notes": {}, "goals": {}}
    before, after = ({**base, "quests": {"fitness": {**quest, "name": name}}} for name in (None, "Riverside sub-52"))
    assert "quest[fitness].name: None -> 'Riverside sub-52'" in W.diff(before, after)
    monkeypatch.setattr(W, "quest_state", lambda qid: {**W.QUESTS["fitness"], "name": "Riverside sub-52"})
    put_back = []
    monkeypatch.setattr(W, "restore_quest_fields", lambda key, qid: put_back.append(key))
    monkeypatch.setattr(W, "records_of", lambda qid: {"esr_left": {"fields": {"name": "left behind"}}})
    dropped = []
    monkeypatch.setattr(W, "drop_record", dropped.append)
    W.restore_drifted_fields({"quests": {"fitness": "quest_x"}})
    assert put_back == ["fitness"] and dropped == ["esr_left"]

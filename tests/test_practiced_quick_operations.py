"""Quick operations a person can see, approve, correct and undo: QAR's declarations over the hub's records. No model, no network: a scripted ask and run_step."""
import json

import pytest

from quest_ai_runner.body.muscle_memory import practiced_actions, practiced_outcomes
from quest_ai_runner.body.muscle_memory.operation_actions import original_of
from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request, count_outcome, standard_operations

QUESTS = "- q-spa: Reach B1 Spanish (learn)\n- q-news: Launch the weekly newsletter (publish)"
CONFIRM_ADD = ('{"operation": "add_goal", "confidence": 0.95, "whole_request": true, "calls": [{"call": "create_quest_goal", "arguments": '
               '{"quest_id": "q-spa", "title": "Buy stamps", "period": "2026-12-14", "user_asked_for_this_field": true}}]}')


@pytest.fixture(autouse=True)
def outcomes_file(tmp_path, monkeypatch):
    monkeypatch.setattr(practiced_outcomes, "DEFAULT_PATH", str(tmp_path / "outcomes.jsonl"))


def scripted(replies):
    calls = []

    def ask(prompt):
        calls.append(prompt)
        return replies[len(calls) - 1]
    return ask, calls


def world():
    log = []

    def run_step(name, arguments):
        log.append((name, dict(arguments)))
        if name == "find_quest":
            return {"ok": True, "text": QUESTS, "data": [{"quest_id": "q-spa", "name": "Reach B1 Spanish"}, {"quest_id": "q-news", "name": "Launch the weekly newsletter"}]}
        if name == "create_quest_goal":
            return {"ok": True, "text": "Created", "data": {"id": "goal-1", "name": arguments["title"]}}
        if name == "list_quest_goals":
            return {"ok": True, "text": "No goals.", "data": []}
        return {"ok": True, "text": "ok", "data": {"id": "goal-1"}}
    return run_step, log


def test_the_declared_operations_carry_fields_correct_and_undo():
    by = {operation["name"]: operation for operation in standard_operations()}
    assert [f["name"] for f in by["add_goal"]["fields"]] == ["title", "quest_id", "period"]
    assert by["add_goal"]["undo"]["steps"][0]["call"] == "delete_quest_goal" and by["add_goal"]["correct"]["steps"][0]["call"] == "update_goal"
    assert by["place_goal_at_time"]["undo"] and by["move_goal"]["undo"]["requires"] == ["before.due_date"] and by["complete_goal"]["undo"]["steps"][0]["arguments"]["completed"] is False
    assert "undo" not in by["add_quest_note"] and "correct" not in by["add_quest_note"]
    assert "user_asked_for_this_field" not in {f["name"] for f in by["update_quest_name"]["fields"]}


def test_with_allow_all_off_nothing_is_created_until_the_edited_run():
    ask, calls = scripted([CONFIRM_ADD])
    run_step, log = world()
    out = carry_out_request("add 'Buy stamps' to my Spanish quest today", None, None, ask, run_step, context="Today is Monday, December 14, 2026.", approve="writes")
    assert out["direct"] and out["state"] == "awaiting_approval" and len(calls) == 1
    assert "create_quest_goal" not in [name for name, _ in log]
    view = out["practiced"]
    json.dumps(view)
    by = {p["name"]: p for p in view["parameters"]}
    assert view["state"] == "awaiting_approval" and by["quest_id"]["display"] == "Reach B1 Spanish" and by["title"]["value"] == "Buy stamps"
    assert {o["label"] for o in by["quest_id"]["options"]} == {"Reach B1 Spanish", "Launch the weekly newsletter"}
    run_step2, log2 = world()
    ran = practiced_actions.run_waiting(out["record"], {"title": "Buy envelopes"}, run_step2)
    assert ran["ok"] and ("create_quest_goal", {"quest_id": "q-spa", "title": "Buy envelopes", "period": "2026-12-14", "user_asked_for_this_field": True}) in log2
    assert "Buy envelopes" in ran["reply"] and "goal-1" not in ran["reply"] and ran["view"]["state"] == "done"


def test_a_correction_edits_the_same_goal_and_an_undo_removes_it():
    ask, _ = scripted([CONFIRM_ADD])
    run_step, log = world()
    out = carry_out_request("add 'Buy stamps' to my Spanish quest today", None, None, ask, run_step, context="Today is Monday, December 14, 2026.")
    assert out["state"] == "done" and out["practiced"]["correctable"] and out["practiced"]["undoable"]
    run_step2, log2 = world()
    fixed = practiced_actions.correct_item(out["record"], {"title": "Draft intro"}, run_step2)
    assert fixed["ok"] and [name for name, _ in log2 if name in ("create_quest_goal", "delete_quest_goal")] == []
    assert ("update_goal", {"goal_id": "goal-1", "title": "Draft intro"}) in log2 and fixed["view"]["state"] == "corrected"
    undone = practiced_actions.undo_item(fixed["record"], run_step2)
    assert undone["ok"] and ("delete_quest_goal", {"goal_id": "goal-1", "user_asked_for_this_field": True}) in log2 and undone["view"]["state"] == "undone"
    assert practiced_actions.correct_item(undone["record"], {"title": "x"}, run_step2)["ok"] is False
    counts = practiced_outcomes.counts()
    assert counts["corrected"] == 1 and counts["undone"] == 1


def test_a_follow_up_corrects_the_last_operation_with_two_model_calls():
    ask, _ = scripted([CONFIRM_ADD])
    run_step, _ = world()
    first = carry_out_request("add 'Buy stamps' to my Spanish quest today", None, None, ask, run_step, context="Today is Monday, December 14, 2026.")
    ask2, calls = scripted(['{"operation": "correct_last_operation", "confidence": 0.95, "whole_request": true, "calls": []}',
                            '{"action": "correct", "confidence": 0.95, "changes": {"title": "Buy envelopes"}}'])
    run_step2, log2 = world()
    out = carry_out_request("actually call it Buy envelopes", None, None, ask2, run_step2, last_operation=first["record"])
    count_outcome(out)
    assert practiced_outcomes.counts()["corrected"] == 1
    assert out["direct"] and out["state"] == "corrected" and out["model_calls"] == 2 and len(calls) == 2
    assert out["practiced_target"]["view"]["state"] == "corrected" and "practiced" not in out or not out.get("practiced")
    assert ("update_goal", {"goal_id": "goal-1", "title": "Buy envelopes"}) in log2


def test_a_move_records_the_original_day_and_time_for_its_undo():
    schedule = {"call": "get_schedule", "data": {"day": "2026-12-15", "scheduled": [{"id": "g9", "start": "09:30", "duration_minutes": 45}], "unscheduled": []}}
    done = [schedule, {"call": "update_goal", "arguments": {"goal_id": "g9", "due_date": "2026-12-16", "start_time": "11:00"}}]
    assert original_of("move_goal", {}, done) == {"due_date": "2026-12-15", "start_time": "09:30", "duration_minutes": 45}
    assert original_of("move_goal", {}, [{"call": "get_schedule", "data": {"day": "2026-12-15", "scheduled": [], "unscheduled": []}}, done[1]]) == {}
    assert original_of("add_goal", {}, done) == {}


def test_the_undo_of_a_move_needs_what_was_recorded():
    from hubofhubs.api import operation_record, practiced_view
    move = next(operation for operation in standard_operations() if operation["name"] == "move_goal")
    from quest_ai_runner.body.muscle_memory.operation_actions import original_of as capture
    steps = [{"call": "get_schedule", "arguments": {"day": "2026-12-15"}, "ok": True, "text": "", "data": {"day": "2026-12-15", "scheduled": [{"id": "g9", "start": "09:30", "duration_minutes": 45}]}},
             {"call": "update_goal", "arguments": {"goal_id": "g9", "due_date": "2026-12-16", "start_time": "11:00"}, "ok": True, "text": "", "data": {"id": "g9"}}]
    from hubofhubs.body.muscle_memory.operation_records import declared_of
    result = {"direct": True, "state": "done", "operation": "move_goal", "steps": steps, "declared": declared_of(move), "request": "move it",
              "arguments": {"goal_id": {"value": "g9", "source": "stated"}, "due_date": {"value": "2026-12-16", "source": "stated"}}}
    assert practiced_view(operation_record(result, capture))["undoable"] is True
    steps[0]["data"]["scheduled"] = []
    assert practiced_view(operation_record(result, capture))["undoable"] is False


def test_the_counter_reads_what_nobody_had_to_fix(tmp_path):
    path = str(tmp_path / "c.jsonl")
    for kind in ("direct", "direct", "direct", "corrected", "undone"):
        practiced_outcomes.record(kind, "add_goal", path)
    assert practiced_outcomes.counts(path) == {"direct": 3, "corrected": 1, "undone": 1, "held": 1}

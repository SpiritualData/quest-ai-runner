"""Quick operations a person can see, approve, correct and undo: QAR's declarations over the hub's records. No model, no network: a scripted ask and run_step."""
import json

import pytest

from quest_ai_runner.body.muscle_memory import practiced_actions, practiced_outcomes
from quest_ai_runner.body.muscle_memory.operation_actions import original_of
from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request, count_outcome, standard_operations, learnable_wording, request_words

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
    assert [f["name"] for f in by["add_goal"]["fields"]] == ["title", "quest_id", "period", "criteria", "description"]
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


def sources_of(out):
    return {name: entry["source"] for name, entry in out["record"]["arguments"].items() if entry.get("value") not in (None, "")}


PLACE_FIRST = '{"operation": "place_goal_at_time", "confidence": 0.95, "whole_request": true, "calls": [{"call": "get_schedule", "arguments": {"day": "2026-12-15"}}]}'
PLACE_FILL = ('{"confidence": 0.95, "inferred": %s, "calls": [{"arguments": {"quest_id": "q-spa", "title": "Call the dentist", "period": "2026-12-15", '
              '"due_date": "2026-12-15", "start_time": "%s", "duration_minutes": 30, "user_asked_for_this_field": true}}]}')
CONTEXT = "Today is Monday, December 14, 2026."


def place(request, start, inferred, quest_id=None):
    ask, _ = scripted([PLACE_FIRST, PLACE_FILL % (json.dumps(inferred), start)])
    run_step, _ = world()
    return carry_out_request(request, None, None, ask, run_step, context=CONTEXT, quest_id=quest_id)


def test_a_relative_day_a_time_and_a_title_the_request_states_are_stated_whatever_the_model_labelled():
    for labelled in ([], ["due_date", "start_time", "title"]):
        out = place("schedule 'Call the dentist' on my Spanish quest tomorrow at 3pm", "15:00", labelled)
        assert out["direct"], out
        got = sources_of(out)
        assert got["due_date"] == "stated" and got["start_time"] == "stated" and got["title"] == "stated" and got["quest_id"] == "stated"
        assert {p["name"]: p["source"] for p in out["practiced"]["parameters"]}["start_time"] == "stated"


def test_the_pinned_quest_is_known_and_a_slot_the_model_chose_is_inferred():
    for labelled in ([], ["quest_id", "start_time"]):
        out = place("put 'Call the dentist' tomorrow at a free time", "10:30", labelled, quest_id="q-spa")
        got = sources_of(out)
        assert got["quest_id"] == "known" and got["start_time"] == "inferred" and got["due_date"] == "stated" and got["title"] == "stated"


def test_a_follow_up_confirms_shortly_and_the_earlier_message_carries_the_full_statement():
    ask, _ = scripted([PLACE_FIRST, PLACE_FILL % ("[]", "15:00")])
    run_step, _ = world()
    first = carry_out_request("schedule 'Call the dentist' on my Spanish quest tomorrow at 3pm", None, None, ask, run_step, context=CONTEXT)
    ask2, _ = scripted(['{"operation": "correct_last_operation", "confidence": 0.95, "whole_request": true, "calls": []}',
                        '{"action": "correct", "confidence": 0.95, "changes": {"start_time": "16:00"}}'])
    fixed = carry_out_request("no, make it 4pm", None, None, ask2, world()[0], last_operation=first["record"], context=CONTEXT)
    assert fixed["reply"] == "Changed the start time to 4:00 PM."
    full = fixed["practiced_target"]["content"]
    assert full != fixed["reply"] and "Call the dentist" in full and "4:00 PM" in full
    assert fixed["practiced_target"]["record"]["arguments"]["start_time"]["source"] == "stated"
    assert fixed["practiced_target"]["record"]["arguments"]["due_date"]["source"] == "stated"       # unchanged values keep what the first request said
    ask3, _ = scripted(['{"operation": "undo_last_operation", "confidence": 0.95, "whole_request": true, "calls": []}', '{"action": "undo", "confidence": 0.95}'])
    undone = carry_out_request("undo that", None, None, ask3, world()[0], last_operation=first["record"], context=CONTEXT)
    assert undone["reply"] == "Undone." and undone["practiced_target"]["content"].startswith("Removed 'Call the dentist'")


def test_a_quest_is_named_by_its_name_or_title_never_its_outcome():
    from quest_ai_runner.body.muscle_memory.reply_presentation import Names
    names = Names("")
    names.note("find_quest", [{"quest_id": "q1", "name": None, "title": "Reach B1 Spanish", "outcome": "I hold a ten minute conversation in Spanish"}], "")
    assert names.quests == {"q1": "Reach B1 Spanish"}
    names = Names("")
    names.note("find_quest", None, "- q1: Reach B1 Spanish (I hold a ten minute conversation in Spanish)")
    assert names.quests == {"q1": "Reach B1 Spanish"}


GOALS_BY_QUEST = {"q-spa": "- g-1 [open] due 2026-12-20 (day) for me: Book the Spanish tutor", "q-news": "- g-2 [done] due 2026-12-01 (day) for me: Order the newsletter stickers"}
READ_GOALS = ('{"operation": "list_quest_goals", "confidence": 0.95, "whole_request": true, "narrow": true, "calls": '
              '[{"call": "list_quest_goals", "arguments": {"open_only": true%s}}]}')


def goals_entry():
    """The candidate the vector arm would offer (the wording arm alone finds none for these requests)."""
    return [dict(operation, score=0.9) for operation in standard_operations() if operation["name"] == "list_quest_goals"]


def goals_world():
    log = []

    def run_step(name, arguments):
        log.append((name, dict(arguments)))
        if name == "find_quest":
            return {"ok": True, "text": QUESTS, "data": [{"quest_id": "q-spa"}, {"quest_id": "q-news"}]}
        if name == "list_quest_goals":
            return {"ok": True, "text": GOALS_BY_QUEST.get(arguments.get("quest_id"), "No goals."), "data": []}
        return {"ok": True, "text": "ok", "data": {}}
    return run_step, log


def test_a_thing_named_in_the_request_finds_its_quest_through_the_goals_before_the_person_is_asked():
    ask, calls = scripted([READ_GOALS % "", READ_GOALS % "", "{}", READ_GOALS % ', "quest_id": "q-news"', "The stickers order is done."])
    run_step, log = goals_world()
    out = carry_out_request("what is my next step for the newsletter stickers?", None, None, ask, run_step, context=CONTEXT, found=goals_entry())
    assert out["direct"] and out.get("state", "done") == "done"
    assert "(quest q-news)" in calls[3] and "g-2 [done]" in calls[3]                 # done goals count for finding the thing, each with its quest
    assert ("list_quest_goals", {"quest_id": "q-news", "open_only": True}) in log


def test_the_person_is_still_asked_which_quest_when_no_goal_shares_a_word_with_the_request():
    ask, calls = scripted([READ_GOALS % "", READ_GOALS % "", "{}"])
    run_step, log = goals_world()
    out = carry_out_request("what is next for the zebra project?", None, None, ask, run_step, context=CONTEXT, found=goals_entry())
    assert out["direct"] and out["state"] == "asking" and "quest_id" in out["missing"] and len(calls) == 3


def test_a_request_that_asks_for_more_than_the_operation_hands_on_what_was_read():
    ask, _ = scripted(['{"operation": "list_quest_goals", "confidence": 0.95, "whole_request": false, "calls": []}',
                       '{"beyond": "the notes too"}'])
    run_step, log = goals_world()
    out = carry_out_request("list the goals on my Spanish quest and the notes", None, None, ask, run_step, context=CONTEXT, quest_id="q-spa", found=goals_entry())
    assert not out["direct"] and out["candidate"] == "list_quest_goals"
    assert out["reads"] and "q-spa" in out["reads"][0]["text"] and out["reads"][0]["locator"]
    assert "add_quest_note" not in [name for name, _ in log]


def test_a_practiced_reads_raw_tool_text_is_never_the_reply():
    """A quest lookup the confirming call took for the whole of a wider request ("do I have a quest about the bathroom, and what is its deadline") is worded from what it read: the
    tool's own list (short ids, an instruction to the calling model) is not the reply."""
    raw = ("Quests you can reach (pass the id as quest_id):\n- q_fit: Sub-50 10K (Run a sub-50 10K by 8 Jan 2027.)\n"
           "- q_home: Bathroom renovation (Finish the bathroom retile by 5 Feb 2027.)")
    asked = []

    def ask(prompt):
        asked.append(prompt)
        if len(asked) == 1:
            return '{"operation": "find_quest", "confidence": 0.9, "whole_request": true, "calls": [{"call": "find_quest", "arguments": {"name": "bathroom"}}]}'
        return "Yes, the Bathroom renovation quest is due 5 Feb 2027."

    out = carry_out_request("Do I have a quest about the bathroom, and what is its deadline?", None, None, ask,
                            lambda name, arguments: {"ok": True, "text": raw, "data": [{"quest_id": "q_fit", "name": "Sub-50 10K"}, {"quest_id": "q_home", "name": "Bathroom renovation"}]},
                            context="")
    assert out["direct"] and "q_fit" not in out["reply"] and "pass the id" not in out["reply"] and "5 Feb 2027" in out["reply"]


def test_a_goal_sharing_the_requests_words_hands_the_turn_on_to_place_the_quest_instead_of_asking_which_quest():
    ask, calls = scripted([READ_GOALS % "", READ_GOALS % "", "{}", READ_GOALS % ""])
    run_step, log = goals_world()
    out = carry_out_request("what is next for the newsletter stickers?", None, None, ask, run_step, context=CONTEXT, found=goals_entry())
    assert out["direct"] is False and "places the request" in out["why"]
    assert "stickers" in out["reads"][0]["text"]


ADD_COMPLETE = ('{"operation": "complete_goal", "confidence": 0.95, "whole_request": true, "narrow": false, "inferred": [], '
                '"calls": [{"call": "complete_goal", "arguments": {%s}}]}')


def test_the_goals_of_a_confirmed_operation_are_read_when_the_best_candidate_did_not_need_them():
    wanted = [dict(next(o for o in standard_operations() if o["name"] == name)) for name in ("add_quest_note", "complete_goal")]
    run_step, log = goals_world()
    listed = run_step("list_quest_goals", {"quest_id": "q-news", "open_only": True})["text"]
    goal_id = listed.splitlines()[0].split()[1] if listed.startswith("- ") else listed.split("- ")[1].split()[0]
    log.clear()
    ask, calls = scripted([ADD_COMPLETE % '"goal_id": "the stickers one"', ADD_COMPLETE % f'"goal_id": "{goal_id}"'])
    out = carry_out_request("the newsletter stickers goal is done", None, None, ask, run_step, context=CONTEXT, found=wanted)
    assert out["direct"] and out["state"] == "done" and len(calls) == 2
    assert [args["goal_id"] for name, args in log if name == "complete_goal"] == [goal_id]


def test_several_separate_changes_in_one_message_are_each_carried_out_and_none_when_one_cannot_be():
    split = '{"requests": [{"request": "add \'Buy stamps\' to my Spanish quest", "changes": true}, {"request": "add \'Water the plants\' to my newsletter quest", "changes": true}]}'
    none = '{"operation": "", "confidence": 0.9, "whole_request": false, "narrow": false, "inferred": [], "calls": []}'

    def answers(second):
        def ask(prompt):
            if prompt.startswith("A person wrote one message"):
                return split
            both = "stamps" in prompt and "plants" in prompt          # the whole message: nothing takes it
            if both:
                return none
            if "stamps" in prompt:
                return CONFIRM_ADD
            if "plants" in prompt:
                return second
            return none
        return ask

    message = "add 'Buy stamps' to my Spanish quest, and add 'Water the plants' to my newsletter quest"
    run_step, log = world()
    out = carry_out_request(message, None, None, answers(CONFIRM_ADD.replace("Buy stamps", "Water the plants").replace("q-spa", "q-news")), run_step, context=CONTEXT)
    assert out["direct"] and out["parts"] and [a["title"] for n, a in log if n == "create_quest_goal"] == ["Buy stamps", "Water the plants"]
    run_step, log = world()
    out = carry_out_request(message, None, None, answers(none), run_step, context=CONTEXT)
    assert not out["direct"] and "create_quest_goal" not in [n for n, _ in log]


def test_a_bare_yes_is_read_with_the_conversation_and_its_wording_is_never_learned():
    seen = []

    def ask(prompt):
        seen.append(prompt)
        return CONFIRM_ADD

    run_step, log = world()
    out = carry_out_request("yes go ahead", None, None, ask, run_step, context=CONTEXT,
                            conversation="user: what goal would you add to my Spanish quest?\nassistant: I suggest the goal 'Buy stamps'. Add a goal?")
    assert out["direct"] and out["from_conversation"] and "I suggest the goal" in seen[0]
    assert learnable_wording("yes go ahead", out) == ""


def test_the_words_of_a_quoted_name_are_the_name_without_its_quotes():
    assert {"book", "plumber"} <= request_words("Mark the 'Book the plumber' goal done")


def test_a_message_of_questions_only_is_never_split_into_operations():
    from quest_ai_runner.body.muscle_memory.standard_operations import split_request
    questions = '{"requests": [{"request": "what have I spent", "changes": false}, {"request": "how long until I fly", "changes": false}]}'
    assert split_request("what have I spent and how long until I fly?", lambda prompt: questions) == []
    mixed = '{"requests": [{"request": "log a 14 km ride", "changes": true}, {"request": "what is left on my bathroom list", "changes": false}]}'
    assert split_request("log a 14 km ride, what is left?", lambda prompt: mixed) == [("log a 14 km ride", True), ("what is left on my bathroom list", False)]


def test_a_question_beside_a_change_is_answered_from_its_own_read_in_one_reply():
    run_step, log = world()
    split = ('{"requests": [{"request": "add \'Buy stamps\' to my Spanish quest", "changes": true}, '
             '{"request": "what is on my schedule today", "changes": false}]}')
    read = '{"operation": "get_schedule", "confidence": 0.95, "whole_request": true, "calls": [{"call": "get_schedule", "arguments": {"day": "today"}}]}'

    def ask(prompt):
        if "may ask for several separate things" in prompt:
            return split
        adds, asks = "add 'Buy stamps'" in prompt, "what is on my schedule today" in prompt
        if adds and asks:                     # the whole message: no one operation covers it
            return '{"operation": "", "confidence": 0.9, "whole_request": false, "calls": []}'
        return read if asks else CONFIRM_ADD

    out = carry_out_request("add 'Buy stamps' to my Spanish quest, and what is on my schedule today?", None, None, ask, run_step, context=CONTEXT)
    called = [name for name, _ in log]
    assert out["direct"] and out["operation"] == "several_operations", out
    assert "create_quest_goal" in called and "get_schedule" in called
    assert "Buy stamps" in out["reply"]


def test_a_waiting_change_that_got_no_answer_says_so_and_is_not_called_done():
    """Promise: when nobody knows whether an approved change was made, the person reads that, and it is not counted as carried out."""
    from quest_ai_runner.body.muscle_memory.practiced_actions import run_waiting
    declared = {"name": "add_item", "when": "add an item", "examples": [], "reply": "say", "read_only": False,
                "steps": [{"call": "create_item", "arguments": {"title": "the title"}, "from": "request", "writes": True}]}
    record = {"state": "awaiting_approval", "declared": declared, "operation": "add_item", "request": "add milk", "arguments": {},
              "proposed_steps": [{"call": "create_item", "from": "request", "arguments": {"title": "Milk"}}]}

    def run_step(call, arguments):
        raise TimeoutError("no answer")
    out = run_waiting(record, {}, run_step)
    assert out["ok"] is False and out["unfinished"] and "don't know whether it was made" in out["why"]


def test_a_day_changed_on_a_card_that_shows_it_once_is_saved_under_both_its_names():
    fields = [{"name": "1.period", "type": "text"}, {"name": "1.due_date", "type": "date"}, {"name": "2.period", "type": "text"}, {"name": "2.due_date", "type": "date"}, {"name": "title", "type": "text"}]
    record = {"declared": {"fields": fields}, "arguments": {"1.period": {"value": "2026-12-28"}, "1.due_date": {"value": "2026-12-28"}, "2.period": {"value": "2026_W53"}, "2.due_date": {"value": "2026-12-28"}}}
    given = practiced_actions.with_same_day(record, {"1.due_date": "2026-12-31", "2.due_date": "2026-12-30"})
    assert given == {"1.due_date": "2026-12-31", "1.period": "2026-12-31", "2.due_date": "2026-12-30"}      # a week is no second name of a day
    assert practiced_actions.with_same_day(record, {"title": "Buy envelopes"}) == {"title": "Buy envelopes"}


def test_a_card_names_every_quest_and_goal_by_reading_each_one_and_never_shows_an_id():
    """1 Jan 2027: a card showed goal_7f385771a14f, quest_257426024f82 and a day goal's UUID: a quest past the list's first page, a goal on no quest."""
    from quest_ai_runner.body.hands.system_operations.cards import record_of
    day_goal = "25bfd80b-55d5-465f-8a1c-bd4ec6ff2e2f"

    def run_step(call, arguments):
        if call == "find_quest":
            one = arguments.get("quest_id")
            return {"ok": True, "text": "", "data": [{"quest_id": one, "name": "Grow the Academy"}] if one else [{"quest_id": "quest_aaaaaaaaaaaa", "name": "First page"}]}
        if call == "list_quest_goals" and arguments.get("goal_id"):
            rows = [{"id": day_goal, "title": "Daily Manifestation"}] if arguments["goal_id"] == day_goal else []
            return {"ok": bool(rows), "text": "", "data": rows}
        return {"ok": True, "text": "", "data": []}
    changes = [("update_goal", {"goal_id": day_goal, "start_time": "11:00", "quest_id": "quest_257426024f82"}),
               ("update_goal", {"goal_id": "goal_7f385771a14f", "start_time": "17:00"})]
    record = record_of("awaiting_approval", changes, "update my goals today", lambda name: None)
    for view in (practiced_actions.view_of(record, run_step), practiced_actions.cancel_item(record, run_step)["view"]):
        shown = {p["name"]: p["display"] for p in view["parameters"]}
        if view["state"] == "cancelled" and not shown:
            continue
        assert shown["1.goal_id"] == "Daily Manifestation" and shown["1.quest_id"] == "Grow the Academy"
        assert shown["2.goal_id"] == practiced_actions.UNREAD["goal"]
        assert "quest_257426024f82" not in json.dumps([[p["display"], [o["label"] for o in p.get("options", [])]] for p in view["parameters"]])


def test_the_read_tools_take_an_id_through_the_registry():
    """The registry drops an argument a read tool does not declare, so reading one quest or goal by id must be declared."""
    from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import find_quest_spec, list_quest_goals_spec
    from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry

    class Client:
        def list_my_quests(self):
            return [{"quest_id": f"quest_{n:012d}", "name": f"Quest {n}"} for n in range(20)]

        def list_teams(self):
            return []

        def get_goal(self, goal_id):
            return {"id": goal_id, "name": "Daily Manifestation"}

    registry = ToolRegistry([find_quest_spec({}, Client), list_quest_goals_spec({}, Client)])
    assert registry.invoke("find_quest", {"quest_id": "quest_000000000019"}, ToolContext()).data[0]["name"] == "Quest 19"
    assert registry.invoke("list_quest_goals", {"goal_id": "goal_7f385771a14f"}, ToolContext()).data[0]["title"] == "Daily Manifestation"

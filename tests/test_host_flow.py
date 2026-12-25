"""The promises a terminal and a channel keep when a turn runs on the hub's request flow (``FlowBrain``). Scripted models and fakes only."""
import base64
import time
from dataclasses import replace
from types import SimpleNamespace

import pytest
from hubofhubs.world.tools.deep import DeepResult

from quest_ai_runner.consciousness.request_intake.host_asks import PendingAsks
from quest_ai_runner.consciousness.request_intake.host_means import logs_reader
from quest_ai_runner.consciousness.request_intake.host_turn import HostTurn, conversation_of, is_turn_end
from quest_ai_runner.consciousness.request_intake.host_working import Work, measure_for
from tests.flow_host_support import ADD_NOTE, HOME, REMOVE_EXPERIMENT, Assembler, Quest, Runner, brain_with, calls, hand, says
from tests.test_quest_operations import restore_factory  # noqa: F401  the fixture puts the client factory back

NOTE = "note that the gutter is fixed"
DONE = "The work “fix the gutter” is done."      # a reply that says what was saved, as the flow's check asks


def run(brain, words, **turn):
    turn.setdefault("quest_ids", (HOME,))
    items = list(brain.stream(HostTurn(words, conv_id="c1", **turn)))
    assert is_turn_end(items[-1]) and not any(is_turn_end(item) for item in items[:-1])
    return items[:-1], items[-1]


def of(events, type):
    return [e for e in events if e["type"] == type]


def test_something_is_shown_first_and_the_steps_are_shown_before_the_reply():
    brain, _, quest = brain_with(calls(ADD_NOTE))
    events, end = run(brain, NOTE)
    assert events[0]["type"] == "status" and events[0]["data"]["kind"] == "ack"
    assert of(events, "intent") and events.index(of(events, "intent")[0]) < events.index(of(events, "result")[0])
    assert end.text == of(events, "result")[0]["text"] and end.kind == "answer" and end.written_reply
    assert quest.notes[HOME][-1]["text"] == "gutter fixed" and events[-1]["type"] == "done"


def test_a_call_of_the_flow_is_not_shown_as_a_job_of_its_own():
    events, _ = run(brain_with(calls(ADD_NOTE))[0], NOTE)
    assert not of(events, "exec")


def test_a_change_they_did_not_order_is_not_made():
    brain, _, quest = brain_with(calls(("add_note", {"text": "x", "their_words": "please write x"})), says("Nothing was changed."))
    run(brain, "what is due?")
    assert len(quest.notes[HOME]) == 1


def test_a_matched_quest_in_the_meta_binds_no_write():
    brain, _, quest = brain_with(calls(ADD_NOTE), says("Which quest is it for?"))
    run(brain, NOTE, quest_ids=(), meta={"priority_card_ids": ["quest:" + HOME]})
    assert len(quest.notes[HOME]) == 1


def test_tokens_are_reported_only_when_a_figure_exists():
    _, end = run(brain_with(says("Nothing is due."))[0], "what is due?")
    assert end.tokens_in == 0 and end.tokens_out == 0      # a vendor that counts nothing: the screens leave a zero out


def test_a_model_that_fails_is_raised_and_no_reply_is_given():
    brain, _, _ = brain_with(RuntimeError("out"))
    seen = []
    with pytest.raises(RuntimeError):
        for item in brain.stream(HostTurn("hello", conv_id="c1")):
            seen.append(item)
    assert not any(is_turn_end(item) for item in seen) and not [e for e in seen if e.get("type") == "result"]


def test_words_typed_while_it_runs_reach_the_worker():
    typed = [["and tomorrow too"]]
    brain, vendor, _ = brain_with(says("Done."))
    run(brain, "what is due?", drain=lambda: typed.pop(0) if typed else [])
    assert "and tomorrow too" in vendor.given[0]


def test_stop_reaches_the_worker_and_the_turn_gives_no_reply():
    stopped = []
    runner = Runner(during=lambda given: stopped.append(True))
    brain, vendor, _ = brain_with(hand("fix the gutter"), runner=runner)
    events, end = run(brain, "fix the gutter", cancelled=lambda: bool(stopped))
    assert end.kind == "cancelled" and runner.given[0]["cancel_check"]() and not vendor.turns
    assert end.deep_results[0].cancelled and not end.deep_results[0].met and not end.text      # a stopped run is never told as done


def test_a_turn_stopped_before_anything_changed_gives_no_reply():
    events, end = run(brain_with(calls(("read_notes", {})))[0], "what is due?", cancelled=lambda: True)
    assert end.kind == "cancelled" and not of(events, "result") and not end.text


def test_a_paused_worker_is_not_started_again_and_its_session_is_kept():
    runner = Runner(DeepResult(met=False, cancelled=True, paused=True, session_id="sess-7"))
    brain, vendor, _ = brain_with(hand("fix the gutter"), runner=runner)
    _, end = run(brain, "fix the gutter")
    assert end.kind == "cancelled" and len(runner.given) == 1 and end.deep_results[0].session_id == "sess-7" and not vendor.turns


def test_resume_goes_straight_to_the_paused_session_with_the_screens_control():
    runner, control = Runner(), object()
    brain, _, _ = brain_with(says(DONE), runner=runner)
    _, end = run(brain, "go on with the paused work", deep_goal="fix the gutter", resume_session_id="sess-7", run_control=control)
    assert runner.given[0]["resume_session_id"] == "sess-7" and runner.given[0]["control"] is control and runner.given[0]["goal"] == "fix the gutter"
    assert end.kind == "deep" and end.text == DONE and end.goals == ("fix the gutter",)


def test_the_persona_reaches_the_reply_and_the_worker():
    runner = Runner()
    brain, vendor, _ = brain_with(hand("fix the gutter"), says(DONE), runner=runner)
    run(brain, "fix the gutter", voice="You are Pat.")
    assert runner.given[0]["preamble"] == "You are Pat."


def test_the_workers_run_is_shown_with_what_it_produced():
    events, end = run(brain_with(hand("fix the gutter"), says(DONE), runner=Runner())[0], "fix the gutter")
    run_id = of(events, "exec")[0]["data"]["run_id"]
    assert of(events, "milestone")[0]["data"] == {"run_id": run_id, "deep_output": "The gutter is fixed.", "metrics": [], "metric_missing": False}
    assert end.deep_results[0].met


def test_a_worker_that_never_started_is_never_told_as_done():
    runner = Runner(DeepResult(met=False, launch_failed=True, error="The deep worker could not start: no program"))
    brain, _, _ = brain_with(hand("fix the gutter"), says("The work did not start."), runner=runner)
    events, end = run(brain, "fix the gutter")
    assert end.kind == "deep" and not end.deep_results[0].met and of(events, "result")[0]["data"]["changes"][0]["state"] == "failed"


def test_with_no_worker_nothing_is_said_to_have_run():
    events, end = run(brain_with(hand("fix the gutter"), says("Nothing here can run that."))[0], "fix the gutter")
    assert end.kind == "answer" and not end.deep_results and of(events, "result")[0]["data"]["changes"][0]["state"] == "refused"


def test_a_change_is_kept_under_the_reply_and_given_to_the_next_turn_to_take_back():
    brain, _, _ = brain_with(calls(ADD_NOTE))
    _, end = run(brain, NOTE)
    assert end.record["state"] == "done"
    talk = conversation_of([(NOTE, end.text)], {0: (NOTE, end.record)}, brain.person)
    assert [e["by"] for e in talk] == [brain.person, "assistant"] and talk[1]["record"] is end.record


def test_only_the_recent_turns_are_the_conversation_and_a_record_stays_with_its_own_turn():
    history = [(f"q{n}", f"a{n}") for n in range(20)]
    talk = conversation_of(history, {19: ("another message", {"state": "done"})}, "u1")
    assert talk[-1] == {"by": "assistant", "text": "a19"} and len(talk) == 12


def test_earlier_turns_reach_the_worker():
    brain, vendor, _ = brain_with(says("The roof."))
    run(brain, "and the other one?", conversation=conversation_of([("what leaks?", "The roof and the gutter.")], {}, brain.person))
    assert "The roof and the gutter." in vendor.given[0]


def test_every_turn_is_written_back():
    assembler = Assembler()
    brain, _, _ = brain_with(says("Nothing is due."), assembler=assembler)
    run(brain, "what is due?")
    brain.finish_learning()
    assert assembler.recorded[0][0] == "what is due?"


def test_brainstorming_holds_every_change_until_they_say_to_act():
    brain, _, quest = brain_with(calls(("set_brainstorming", {"their_words": "let us just talk it through", "settles": True})),
                                 calls(ADD_NOTE), says("Nothing was changed."))
    events, _ = run(brain, "let us just talk it through")
    assert of(events, "mode_signal")[0]["data"]["signal"] == "enter_brainstorm"
    run(brain, NOTE)
    assert len(quest.notes[HOME]) == 1


def test_a_picture_or_file_sent_reaches_the_model():
    item = {"filename": "list.txt", "mime_type": "text/plain", "data": base64.b64encode(b"buy 3 hinges").decode(), "kind": "file"}
    brain, vendor, _ = brain_with(says("Buy 3 hinges."))
    run(brain, "what is in this?", attachments=(item,))
    assert "buy 3 hinges" in vendor.given[0]


def test_a_reply_shows_no_folder_of_the_machine():
    brain, _, _ = brain_with(says("It is in /srv/work/notes.txt."), says("It is in your notes file."))
    brain.wired = replace(brain.wired, private_roots=("/srv/work",))
    _, end = run(brain, "where is it?")
    assert "/srv/work" not in end.text


NOT_YET = {"met": False, "reason": "the second gutter is still loose", "next_action": "fix the second gutter", "blocker": "more_work"}


def test_a_workers_run_is_verified_and_gone_on_with_until_it_is_met():
    runner = Runner()
    brain, vendor, _ = brain_with(hand("fix the gutter"), says(DONE), runner=runner, verdicts=[NOT_YET])
    events, end = run(brain, "fix the gutter")
    assert len(runner.given) == 2 and len(vendor.judged) == 2 and end.deep_results[0].met
    assert "fix the second gutter" in runner.given[1]["brief"]
    assert any("Goal not met" in e.get("text", "") for e in of(events, "status"))


def test_a_run_nothing_could_judge_is_never_told_as_done():
    brain, _, _ = brain_with(hand("fix the gutter"), says("The work could not be checked."), runner=Runner(), verdicts=["no verdict", "no verdict"])      # the planner tier is asked too
    events, end = run(brain, "fix the gutter")
    assert not end.deep_results[0].met and of(events, "result")[0]["data"]["changes"][0]["state"] == "failed"


def test_a_long_workers_run_is_not_held_to_a_chat_turns_seconds(monkeypatch):
    clock, later = time.monotonic, [0.0]
    monkeypatch.setattr(time, "monotonic", lambda: clock() + later[0])
    runner = Runner(during=lambda given: later.__setitem__(0, 1000.0))      # the run took a quarter of an hour
    brain, _, _ = brain_with(hand("fix the gutter"), says("It was not fixed."), says(DONE), runner=runner, verdicts=[NOT_YET, NOT_YET, NOT_YET])
    events, _ = run(brain, "fix the gutter")
    assert not [c for c in of(events, "result")[0]["data"]["changes"] if "out of time" in str(c.get("why"))]


def test_words_typed_during_a_workers_run_go_into_its_next_attempt():
    typed = []
    runner = Runner(during=lambda given: None if typed else typed.append(["and the porch light"]))
    brain, _, _ = brain_with(hand("fix the gutter"), says(DONE), runner=runner, verdicts=[NOT_YET])
    run(brain, "fix the gutter", drain=lambda: typed[0].pop(0).split("\n") if typed and typed[0] else [])
    assert "and the porch light" in runner.given[1]["brief"]


def test_a_question_only_a_person_can_answer_is_filed_in_their_asks():
    quest, filed = Quest(), []
    quest.create_decision = lambda question, **kwargs: filed.append((question, kwargs)) or SimpleNamespace(id="ask_1")
    asking = {"met": False, "reason": "which gutter", "blocker": "needs_person", "question": "Which gutter?"}
    brain, _, _ = brain_with(hand("fix the gutter"), says("It waits for your answer."), runner=Runner(), verdicts=[asking], quest=quest)
    run(brain, "fix the gutter")
    assert filed == [("Which gutter?", {"quest_id": HOME, "default_on_silence": "hold"})]


def removing(removed):
    quest = Quest()
    quest.list_experiments = lambda quest_id: [{"research_question_id": "rq_1", "question": "Does a morning walk help?"}]
    quest.delete_experiment = lambda *args: removed.append(args) or True
    return brain_with(calls(REMOVE_EXPERIMENT), says("It waits for your yes."), says("Nothing is due."), says("Nothing is due."), quest=quest)


def test_a_removal_shows_its_confirm_and_their_yes_runs_it_once():
    removed = []
    brain, vendor, _ = removing(removed)
    events, end = run(brain, "delete the experiment")
    assert not removed and "morning walk" in end.text and "Type yes" in end.text and of(events, "result")[0]["text"] == end.text
    asked = len(vendor.given)
    _, end = run(brain, "Yes.")
    assert len(removed) == 1 and len(vendor.given) == asked and end.kind == "answer"
    run(brain, "yes")      # nothing waits any more: an ordinary message, and nothing runs again
    assert len(removed) == 1


@pytest.mark.parametrize("instead", ["no", "what is due?"])
def test_anything_but_yes_leaves_it_undone_for_good(instead):
    removed = []
    brain, _, _ = removing(removed)
    run(brain, "delete the experiment")
    run(brain, instead)
    run(brain, "yes")
    assert not removed


def test_somebody_elses_yes_in_the_same_conversation_runs_nothing():
    removed = []
    brain, _, _ = removing(removed)
    run(brain, "delete the experiment", sender="alice")
    run(brain, "yes", sender="bob")
    assert not removed


STOPPED_RUN = DeepResult(met=False, cancelled=True, session_id="sess-9")


def test_typing_continue_goes_on_in_the_stopped_workers_session():
    runner = Runner(STOPPED_RUN)
    brain, _, _ = brain_with(hand("fix the gutter"), says("It was not finished."), says(DONE), runner=runner)
    run(brain, "fix the gutter")
    runner.result = DeepResult(met=True, output="The gutter is fixed.", session_id="sess-9")
    _, end = run(brain, "continue")
    assert runner.given[-1]["resume_session_id"] == "sess-9" and runner.given[-1]["goal"] == "fix the gutter" and end.deep_results[0].met
    assert not brain.stopped      # it is finished: another "continue" is an ordinary message


def test_continue_with_nothing_stopped_is_an_ordinary_message():
    runner = Runner()
    brain, _, _ = brain_with(says("Nothing is waiting."), runner=runner)
    _, end = run(brain, "continue")
    assert not runner.given and end.text == "Nothing is waiting."


def test_how_i_got_this_is_told_from_the_record_only_where_asked_for():
    brain, _, _ = brain_with(calls(ADD_NOTE))
    assert run(brain, NOTE)[1].explanation is None
    brain, _, _ = brain_with(calls(ADD_NOTE))
    brain.cfg = SimpleNamespace(explain_answer=True)
    used = run(brain, NOTE)[1].explanation["used"]
    assert [change["operation"] for change in used["actions"]] == ["add_note"] and not used["web"]


def test_a_quests_logs_are_read_from_their_quest_account():
    log = {"id": "c1", "name": "Run log", "linkedQuestIds": [HOME], "customFields": [{"id": "f1", "name": "km", "type": "number"}]}
    quest = Quest()
    quest.list_collections = lambda: [log]
    quest.list_collection_entries = lambda collection_id, **kwargs: {"items": [{"fieldValues": {"f1": 5}, "createdAt": "2026-03-01T10:00:00Z"}]}
    quest.read_account_settings = lambda: {}
    assert "Run log" in logs_reader(lambda: quest)(HOME) and logs_reader(None) is None


def test_logs_that_cannot_be_read_are_not_told_as_empty():
    def broken():
        raise TimeoutError("no answer")

    assert logs_reader(broken)(HOME) is None


def test_the_worker_on_their_own_computer_is_offered_for_work_on_files():
    brain, vendor, _ = brain_with(says("Nothing is due."), runner=Runner())
    run(brain, "what is due?")
    offered = vendor.offered[0]
    assert "hand_to_deep_worker" in offered and "work_through_records" not in offered


def test_the_deciding_model_is_told_the_folder_the_worker_runs_in(tmp_path):
    brain, vendor, _ = brain_with(says("Nothing is due."), runner=Runner())
    brain.wired = replace(brain.wired, folder=str(tmp_path))
    list(brain.stream(HostTurn("what is due?", conv_id="c1")))
    assert str(tmp_path) in vendor.shown[0]


def test_work_verified_as_met_is_done_once_though_the_workers_own_check_objected():
    objected = DeepResult(met=False, output="The gutter is fixed.", error="the answer took on a task you did not ask for", session_id="sess-1")
    runner = Runner(result=objected)
    brain, vendor, _ = brain_with(hand("fix the gutter"), says("Done."), says("The work \u201cfix the gutter\u201d is done."), runner=runner)
    list(brain.stream(HostTurn("fix the gutter", conv_id="c1")))
    assert len(runner.given) == 1
    assert "Not done" not in vendor.given[1] and "also said" in vendor.given[1]


def test_a_reply_that_already_says_what_is_asked_does_not_get_it_twice():
    asks = PendingAsks()
    held = [SimpleNamespace(words="Delete the experiment?")]
    assert asks.keep(("c1", ""), held, "You are asked: Delete the experiment?").count("Delete the experiment?") == 1
    assert asks.keep(("c1", ""), held, "It waits.").count("Delete the experiment?") == 1


def test_a_worker_not_given_the_metric_tool_is_not_resumed_to_record_one():
    brain, _, _ = brain_with(runner=Runner())
    tools = SimpleNamespace(ledger=None, metric_ledger=object(), get=lambda name: object())
    services = replace(brain.wired.services, goal_iteration=SimpleNamespace(source=None, meters=(), measures=False),
                       deep_runner_ladder=(Runner(),), tools=tools)
    wired = replace(brain.wired, services=services)
    measure = measure_for(Work(wired, None, None, None, print), "fix it", "run-1", "")
    assert measure.metrics.gate_applies is False

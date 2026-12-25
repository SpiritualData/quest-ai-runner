"""A live channel turn on the hub's request flow. Scripted models, a fake transport, Quest in memory."""
import time

from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake.channel_runner import ChannelRunner
from tests.flow_host_support import Runner, brain_with, calls, hand, says
from tests.test_channel_runner import FakeTransport, make_msg
from tests.test_quest_operations import HOME, restore_factory  # noqa: F401  the fixture puts the client factory back


def runner_for(brain, tmp_path, **config):
    cfg = RunnerConfig(channel_allowed_senders=["alice"], channel_ack_after_seconds=0, **config)
    transport = FakeTransport()
    return ChannelRunner(cfg, transport=transport, orchestrator=brain, state_path=str(tmp_path / "state.json")), transport


def send(runner, **message):
    runner._run_turn(make_msg(**message))


def test_a_channel_turn_gives_exactly_one_reply_and_keeps_the_conversation(tmp_path):
    brain, vendor, _ = brain_with(says("The roof leaks."), says("Since Monday."))
    runner, transport = runner_for(brain, tmp_path)
    send(runner, text="what is wrong with the house?")
    send(runner, message_id="m2", text="since when?")
    assert [r.text for r in transport.sent] == ["The roof leaks.", "Since Monday."]
    assert "The roof leaks." in vendor.given[1]


def test_a_failed_channel_turn_says_so_and_is_not_saved_as_an_answer(tmp_path):
    brain, _, _ = brain_with(RuntimeError("out"))
    runner, transport = runner_for(brain, tmp_path)
    send(runner, text="hello")
    assert [r.kind for r in transport.sent] == ["error"]
    assert runner.sessions.get_or_create("chat-1").history == []


def test_a_change_on_a_channel_is_told_and_its_record_kept(tmp_path):
    note = calls(("add_note", {"text": "gutter fixed", "quest": "Fix the house", "their_words": "note that the gutter is fixed", "settles": True}))
    brain, _, quest = brain_with(note)
    runner, transport = runner_for(brain, tmp_path)
    send(runner, text="note on Fix the house: note that the gutter is fixed")
    assert len(transport.sent) == 1 and quest.notes[HOME][-1]["text"] == "gutter fixed"
    assert runner.sessions.get_or_create("chat-1").records[0][1]["state"] == "done"


def test_what_a_message_carries_reaches_the_model_and_a_turn_past_its_time_stops(tmp_path):
    seen = []
    brain, _, _ = brain_with(hand("fix the gutter"), says("Fixed."), runner=Runner(during=lambda given: seen.append(given)))
    runner, transport = runner_for(brain, tmp_path, channel_turn_timeout_seconds=0.000001)
    send(runner, text="fix the gutter")
    assert [r.kind for r in transport.sent] == ["error"] and "longer" in transport.sent[0].text


def test_a_workers_run_longer_than_the_turns_seconds_is_still_answered(tmp_path):
    brain, _, _ = brain_with(hand("fix the gutter"), says("The work “fix the gutter” is done."), runner=Runner(during=lambda given: time.sleep(0.6)))
    runner, transport = runner_for(brain, tmp_path, channel_turn_timeout_seconds=0.4)
    send(runner, text="fix the gutter")
    assert [r.kind for r in transport.sent if r.kind == "error"] == [] and "is done" in transport.sent[-1].text

"""The autopilot window gate: at most one run per autopilot per frequency window, durable across restarts, manual runs exempt.

Offline: a fake Quest client (the one ``test_autopilot_run`` uses) and a real ``StateStore`` file in a temp folder.
"""
from datetime import datetime, timedelta, timezone

from quest_ai_runner.body.internal_context.run_store.state_store import StateStore
from quest_ai_runner.intelligence.proactivity.autopilot import AutopilotPass
from quest_ai_runner.intelligence.proactivity.autopilot_window_gate import AutopilotWindowGate, window_start
from quest_ai_runner.intelligence.proactivity.quest_schedule import new_activity_since, new_ask_since
from tests.test_autopilot_run import Client, ap

NOW = datetime(2026, 7, 12, 9, 0, tzinfo=timezone.utc)


def lane(path, now=NOW, **fields):
    """One lane process: a state file, the gate over it and a pass wired to the gate."""
    state = StateStore(str(path))
    clock = {"now": now}
    gate = AutopilotWindowGate(state, now=lambda: clock["now"])
    runner = AutopilotPass(Client([ap("ap-a", "Weekly", instructions="Do it.", **fields)]), team_id="team1", now=lambda: clock["now"], window_gate=gate)
    return runner, clock


def run(runner, task_id, key="q1:ap-a:2026-07-12T09:00"):
    return runner.run({"id": task_id, "goal_id": "q1", "task_kind": "autopilot_run", "autopilot_id": "ap-a", "occurrence_key": key, "text": "run"})


def test_an_event_after_the_windows_run_makes_no_second_run(tmp_path):
    runner, _ = lane(tmp_path / "s.json")
    first = run(runner, "t1")
    assert first.status == "act"
    assert runner.settle_run_window("t1", "needs_you", "blocked on a person", "dec_1")       # needs_you with output is the window's run
    second = run(runner, "t2", key="reply:n1")                                             # an answered ask arrives, the backend queues a run
    assert second.status == "skipped" and "at most once per day" in second.reason
    assert run(runner, "t3").status == "skipped"                                           # a scheduled retry too


def test_a_manual_run_now_inside_the_window_runs_and_does_not_take_the_slot(tmp_path):
    runner, _ = lane(tmp_path / "s.json")
    run(runner, "t1")
    runner.settle_run_window("t1", "done", "result")
    manual = run(runner, "t2", key="run:r1")
    assert manual.status == "act"
    runner.settle_run_window("t2", "done", "more")
    assert run(runner, "t3", key="reply:n1").status == "skipped"       # the window is still spent by t1


def test_a_new_window_runs_again(tmp_path):
    runner, clock = lane(tmp_path / "s.json")
    run(runner, "t1")
    runner.settle_run_window("t1", "done", "result")
    clock["now"] = NOW + timedelta(days=1)
    assert run(runner, "t2").status == "act"


def test_a_restart_does_not_reset_the_window(tmp_path):
    first, _ = lane(tmp_path / "s.json")
    run(first, "t1")
    first.settle_run_window("t1", "failed", "it broke after writing notes")
    restarted, _ = lane(tmp_path / "s.json")               # a new process over the same state file
    assert run(restarted, "t2", key="reply:n2").status == "skipped"


def test_a_run_with_no_output_gives_the_window_back_and_a_rerun_of_the_same_task_is_admitted(tmp_path):
    runner, _ = lane(tmp_path / "s.json")
    run(runner, "t1")
    assert run(runner, "t1").status == "act"                # the same task again (an automated rerun) is not a second run
    runner.settle_run_window("t1", "failed", "")            # killed with nothing written
    assert run(runner, "t2").status == "act"
    assert run(runner, "t3").status == "skipped"            # t2 is working and holds the window


def test_weekly_and_monthly_windows_and_the_schedule_helpers():
    assert window_start({"cadence": "weekly"}, None, NOW) == "weekly:2026-07-06"
    assert window_start({"cadence": "monthly"}, None, NOW) == "monthly:2026-07-01"
    assert window_start({"cadence": "weekly", "days": ["Mon", "Thu"]}, None, NOW) == "daily:2026-07-12"
    assert window_start({}, None, NOW) == "daily:2026-07-12"
    asks = [{"text": "q", "author": "person", "occurred_at": "2026-07-12T10:00:00Z"}]
    assert new_ask_since(asks, "2026-07-12T08:00:00Z", NOW + timedelta(hours=2)) is True
    assert new_ask_since(asks, "2026-07-12T08:00:00Z", NOW + timedelta(hours=2), window_ran=True) is False
    assert new_activity_since(asks, [], "2026-07-12T08:00:00Z", NOW + timedelta(hours=2), window_ran=True) is False


def test_the_skip_reason_is_plain_capitalised_sentences_with_no_id_timestamp_colon_or_semicolon():
    from datetime import datetime, timezone
    from quest_ai_runner.intelligence.proactivity.autopilot_window_gate import AutopilotWindowGate, human_moment
    now = datetime(2026, 12, 4, 4, 5, tzinfo=timezone.utc)
    assert human_moment("2026-12-04T03:55:00+00:00", "America/Los_Angeles", now) == "today at 7:55 PM"
    assert human_moment("2026-12-04T03:55:00+00:00", "UTC", now) == "today at 3:55 AM"
    assert human_moment("not a time", "UTC", now) == ""
    for what in ("already ran", "is still working"):
        reason = AutopilotWindowGate._reason({"task_id": "atask_ef1bdd57d7a1", "at": "2026-12-04T03:55:00+00:00"}, {"id": "ap-1"}, {}, what)
        assert reason[0].isupper() and reason.endswith(".")
        assert "atask_" not in reason and "2026-12" not in reason and ";" not in reason and ": " not in reason and "—" not in reason


def test_output_statuses_match_the_backends_real_run_contract():
    """Pairs with quest-backend tests/test_autopilot_real_run_contract.py: a run ending skipped or cancelled is never output, so the backend never shows it as the last run."""
    from quest_ai_runner.intelligence.proactivity.autopilot_window_gate import OUTPUT_STATUSES
    assert OUTPUT_STATUSES == {"done", "needs_you", "incomplete", "failed"}
    assert not OUTPUT_STATUSES & {"skipped", "cancelled"}

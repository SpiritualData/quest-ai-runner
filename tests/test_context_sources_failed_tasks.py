"""Failed tasks reach every reader of the quest as context updates, with no instruction asking for them."""
from datetime import datetime, timedelta, timezone

from quest_ai_runner.body.intake_sources.context_updates import DEFAULT_ALWAYS, UpdateEngine, Watermarks

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


class Client:
    def __init__(self, tasks):
        self.tasks = tasks

    def list_tasks(self, goal_id=None, without_progress=False):
        return list(self.tasks)


def _t(tid, status, hours_ago, title="Draft the report", autopilot_id="", result=""):
    return {"id": tid, "status": status, "title": title, "autopilot_id": autopilot_id, "result": result,
            "updated_at": (NOW - timedelta(hours=hours_ago)).isoformat()}


def _collect(tasks, marks=None):
    engine = UpdateEngine(Client(tasks), watermarks=marks or Watermarks(None), always=("failed_tasks",),
                          now_fn=lambda: NOW)
    return engine.collect({"quest_id": "q1"}, card_id="q1", consumer="ap1")


def test_failed_tasks_is_on_by_default():
    assert "failed_tasks" in DEFAULT_ALWAYS


def test_a_failure_is_offered_with_its_reason_and_a_recovered_one_is_not():
    bundle = _collect([_t("t1", "failed", 5, result="Prompt is too long"),
                       _t("t2", "failed", 6, title="Weekly digest", autopilot_id="apX"),
                       _t("t3", "done", 2, title="Weekly digest", autopilot_id="apX"),
                       _t("t4", "done", 1, title="Something else")])
    assert [u.item_id for u in bundle.updates] == ["t1"]
    assert "Prompt is too long" in bundle.updates[0].body
    assert bundle.updates[0].kind == "failed task"


def test_a_failure_is_handed_to_each_reader_once(tmp_path):
    marks = Watermarks(str(tmp_path / "w.json"))
    first = _collect([_t("t1", "failed", 5)], marks)
    first.mark_seen()
    assert _collect([_t("t1", "failed", 5)], Watermarks(str(tmp_path / "w.json"))).updates == []


def test_a_failed_task_never_wakes_a_reactive_pass():
    """Else a reactive pass whose run failed would wake itself on every poll and fail in a loop."""
    from quest_ai_runner.intelligence.proactivity.quest_schedule import activity_rows
    bundle = _collect([_t("t1", "failed", 1)])
    assert bundle.updates and activity_rows(bundle.updates) == []

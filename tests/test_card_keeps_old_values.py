"""A card that changes something keeps what stood before in its own record, so the saved card still says it (data level, no model, no server)."""
from quest_ai_runner.body.hands.system_operations.cards import record_of
from quest_ai_runner.body.hands.system_operations.held_values import standing
from quest_ai_runner.body.muscle_memory.practiced_actions import run_waiting, view_of

GOAL = {"id": "g1", "title": "Run", "scheduled_date": "2026-12-27", "scheduled_start": "2026-12-27T11:00:00", "scheduled_duration": 30}


class Client:
    def list_quest_goals(self, quest_id, **options):
        return {"period_groups": [{"goals": [GOAL]}]}

    def get_my_quest(self, quest_id):
        return {"state": {"timeline_days": 30, "start_date": "2026-12-01", "category": "Health"}}


def shown(view):
    return {p["name"]: (p["display"], p.get("was")) for p in view["parameters"]}


def test_saved_card_keeps_each_old_value():
    inputs = {"goal_id": "g1", "quest_id": "q1", "title": "Long run", "due_date": "2026-12-29", "start_time": "07:30", "duration_minutes": 45}
    record = record_of("awaiting_approval", [("update_goal", inputs)], "move it", lambda name: None)
    record["was"] = standing(Client, "update_goal", inputs, "q1")

    def run_step(call, arguments):
        if call == "update_goal":      # after the change the goal reads the new values, and no old one is given back
            return {"ok": True, "text": "Moved.", "data": {}, "before": {}}
        return {"ok": False, "text": ""}

    out = run_waiting(record, {}, run_step)
    assert out["ok"], out
    assert out["record"]["was"] == {"title": "Run", "due_date": "2026-12-27", "start_time": "11:00", "duration_minutes": 30}
    saved = shown(view_of(out["record"]))      # what a later read of the stored record shows
    for name in out["record"]["was"]:
        assert saved[name][1] and saved[name][1] != saved[name][0], (name, saved[name])


def test_settings_and_unknown_values():
    assert standing(Client, "update_quest_settings", {"timeline_days": 60}, "q1") == {"timeline_days": 30}
    assert standing(Client, "update_goal", {"goal_id": "gone", "start_time": "07:30"}, "q1") == {}

"""update_goal moves a milestone goal's date: Joshua, 17 and 25 Nov 2026, "AI should keep these dates maintained on its own"."""
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import update_goal_spec
from quest_ai_runner.world.tools.tools import ToolContext


class Client:
    def __init__(self):
        self.writes = []

    def update_goal(self, goal_id, fields):
        self.writes.append((goal_id, dict(fields)))
        return {"id": goal_id, **fields}


def test_a_target_date_is_sent_as_a_custom_period_ending_that_day():
    c = Client()
    spec = update_goal_spec({}, client_factory=lambda: c)
    r = spec.handler({"goal_id": "g1", "target_date": "2026-12-20", "description": "Re-planned."}, ToolContext(quest_id="q1"))
    assert r.ok, r.text
    assert c.writes == [("g1", {"description": "Re-planned.", "period": "2026-12-20", "time_scope": "custom", "scheduled_date": "2026-12-20"})]


def test_a_target_date_that_is_not_a_day_writes_nothing():
    c = Client()
    r = update_goal_spec({}, client_factory=lambda: c).handler({"goal_id": "g1", "target_date": "December"}, ToolContext(quest_id="q1"))
    assert not r.ok and c.writes == []

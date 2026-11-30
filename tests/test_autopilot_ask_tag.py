"""An ask raised during a named autopilot's run carries that autopilot's id; an ask outside a run does not."""
from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import ASK_AUTOPILOT_ID
from quest_ai_runner.body.internal_context.quest.client.quest_client_decisions import DecisionsMixin


class _Client(DecisionsMixin):
    team_id = "team_x"
    default_assignee_user_id = None

    def __init__(self):
        self.bodies = []

    def _write(self, method, path, *, label, body=None, idempotency_key=None):
        self.bodies.append(body)
        return {"decision_id": "d1"}


def test_ask_raised_in_an_autopilot_run_names_that_autopilot():
    client = _Client()
    token = ASK_AUTOPILOT_ID.set("ap-a")
    try:
        client.create_decision("Need a yes", quest_id="quest_q", assignee_user_id="user_u")
    finally:
        ASK_AUTOPILOT_ID.reset(token)
    assert client.bodies[-1]["autopilot_id"] == "ap-a"


def test_ask_outside_an_autopilot_run_names_no_autopilot():
    client = _Client()
    client.create_decision("Need a yes", quest_id="quest_q", assignee_user_id="user_u")
    assert "autopilot_id" not in client.bodies[-1]


def test_child_environment_carries_the_run_autopilot_and_clears_a_stale_one():
    from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import AUTOPILOT_ID_ENV, apply_autopilot_env
    from quest_ai_runner.intelligence.mind.delegation.goal_runner_contract import goal_settings
    token = ASK_AUTOPILOT_ID.set("ap-a")
    try:
        env = goal_settings().apply_requester({}, "user_u")
    finally:
        ASK_AUTOPILOT_ID.reset(token)
    assert env[AUTOPILOT_ID_ENV] == "ap-a"
    assert AUTOPILOT_ID_ENV not in apply_autopilot_env({AUTOPILOT_ID_ENV: "ap-stale"})


def test_tools_call_process_reads_the_autopilot_from_its_environment(monkeypatch):
    from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import AUTOPILOT_ID_ENV
    monkeypatch.setenv(AUTOPILOT_ID_ENV, "ap-b")
    client = _Client()
    client.create_decision("Need a yes", quest_id="quest_q", assignee_user_id="user_u")
    assert client.bodies[-1]["autopilot_id"] == "ap-b"


def test_ask_is_raised_untagged_when_its_autopilot_was_deleted_mid_run():
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestWriteError
    from quest_ai_runner.world.tools.tools_status import ToolStatus

    class Gone(_Client):
        def _write(self, method, path, *, label, body=None, idempotency_key=None):
            self.bodies.append(dict(body))
            if "autopilot_id" in body:
                raise QuestWriteError("refused", write_status=ToolStatus.REFUSED, status=422,
                                      detail="autopilot_id ap-a is not an autopilot of quest quest_q")
            return {"decision_id": "d1"}

    client = Gone()
    token = ASK_AUTOPILOT_ID.set("ap-a")
    try:
        client.create_decision("Need a yes", quest_id="quest_q", assignee_user_id="user_u")
    finally:
        ASK_AUTOPILOT_ID.reset(token)
    assert len(client.bodies) == 2 and "autopilot_id" not in client.bodies[1]


def test_other_422_refusals_are_not_retried():
    import pytest
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestWriteError
    from quest_ai_runner.world.tools.tools_status import ToolStatus

    class Bad(_Client):
        def _write(self, method, path, *, label, body=None, idempotency_key=None):
            self.bodies.append(dict(body))
            raise QuestWriteError("refused", write_status=ToolStatus.REFUSED, status=422, detail="something else")

    client = Bad()
    token = ASK_AUTOPILOT_ID.set("ap-a")
    try:
        with pytest.raises(QuestWriteError):
            client.create_decision("Need a yes", quest_id="quest_q", assignee_user_id="user_u")
    finally:
        ASK_AUTOPILOT_ID.reset(token)
    assert len(client.bodies) == 1

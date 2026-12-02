"""The failed-task automated rerun gate: at most two automated reruns of a failed task, then an ask to its creator.

Joshua's rule (2026-12-01): a task whose run failed (killed mid-run, abandoned ``in_progress``) is re-run automatically at
most twice. A third would-be rerun does not run: its creator is asked, approve re-queues the SAME task with the count at 0,
decline dismisses it, silence keeps it on hold. The count lives in the lane's state file so a restart cannot reset it.
"""
from types import SimpleNamespace

from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.body.internal_context.run_store.state_store import StateStore
from quest_ai_runner.consciousness.request_intake.executor_contracts import earlier_run_block
from quest_ai_runner.consciousness.request_intake.poller import Poller
from quest_ai_runner.consciousness.request_intake.rerun_gate import (
    DISMISSED_STATUS, HOLD_STATUS, MAX_AUTOMATED_RERUNS, NOTE_KEY, FailedTaskRerunGate, rerun_note_of)

from .conftest import StubProvider, StubRetrieval

LANE = "user_lane"
CREATOR = "user_creator"


class FakeGateClient:
    configured = True

    def __init__(self, tasks):
        self.tasks = {k: dict(v) for k, v in tasks.items()}
        self.updates = []
        self.progress = []
        self.decisions = {}
        self.asks = []
        self.withdrawn = []

    def get_task(self, task_id, slim=True):
        if task_id not in self.tasks:
            raise RuntimeError("no such task")
        return dict(self.tasks[task_id])

    def update_task(self, task_id, fields):
        self.updates.append((task_id, dict(fields)))
        self.tasks.setdefault(task_id, {}).update(fields)
        return {"id": task_id, **fields}

    def report_progress(self, task_id, kind, *, text=None, output=None, data=None):
        self.progress.append((task_id, kind, text, data))
        return {}

    def own_user_id(self):
        return LANE

    def get_quest(self, quest_id):
        return {"owner_user_ids": ["user_quest_owner"]}

    def create_decision(self, summary, **kw):
        decision_id = f"dec_{len(self.asks) + 1}"
        self.asks.append({"summary": summary, **kw})
        self.decisions[decision_id] = {"decision_id": decision_id, "status": "open"}
        return SimpleNamespace(id=decision_id)

    def get_decision(self, decision_id):
        return dict(self.decisions[decision_id])

    def withdraw_decision(self, decision_id):
        self.withdrawn.append(decision_id)
        self.decisions[decision_id]["status"] = "withdrawn"


def killed_task(**extra):
    return {"task_id": "atask_1", "status": "in_progress", "title": "Draft the newsletter", "created_by": CREATOR,
            "user_id": LANE, "goal_id": "quest_1", "team_id": "team1", **extra}


def poller(client, state_path):
    cfg = RunnerConfig(quest_base_url="http://x", quest_api_key="qsk_test", team_id="team1",
                       retrieval=StubRetrieval({}), model_provider=StubProvider(decisions=[]))
    return Poller(cfg, state_path=state_path, client=client)


def kill_and_restart(client, state_path):
    """A lane claims the task, dies mid-run, and a new lane process starts and recovers it."""
    StateStore(state_path).claim_in_flight("atask_1")
    client.tasks["atask_1"]["status"] = "in_progress"
    lane = poller(client, state_path)
    lane._recover_orphans()
    return lane


def test_two_automated_reruns_then_an_ask_and_the_count_survives_restarts(tmp_path):
    state_path = str(tmp_path / "state.json")
    client = FakeGateClient({"atask_1": killed_task()})

    kill_and_restart(client, state_path)
    kill_and_restart(client, state_path)
    assert [u for u in client.updates if u[1].get("status") == "queued"] == [("atask_1", {"status": "queued"})] * 2
    assert not client.asks

    # The third would-be rerun, in a third process: the count came from the state file, so it becomes an ask.
    kill_and_restart(client, state_path)
    assert len([u for u in client.updates if u[1].get("status") == "queued"]) == MAX_AUTOMATED_RERUNS
    assert len(client.asks) == 1
    ask = client.asks[0]
    assert ask["assignee_user_id"] == CREATOR and ask["default_on_silence"] == "hold"
    assert "Draft the newsletter" in ask["summary"] and "approve" in ask["summary"].lower()
    assert "rerun 2 of 2" in ask["summary"] and "restarted" in ask["summary"]
    assert "—" not in ask["summary"]
    # Held, not pickable, and the ask is not linked to the task (Quest would answer it with a NEW child task).
    hold = client.updates[-1]
    assert hold[1]["status"] == HOLD_STATUS and "decision_id" not in hold[1]


def test_each_automated_rerun_leaves_a_note_the_rerun_reads(tmp_path):
    state_path = str(tmp_path / "state.json")
    client = FakeGateClient({"atask_1": killed_task()})
    lane = kill_and_restart(client, state_path)
    kill_and_restart(client, state_path)
    notes = [data[NOTE_KEY] for _tid, _kind, _text, data in client.progress if data and NOTE_KEY in data]
    assert [(n["number"], n["limit"]) for n in notes] == [(1, 2), (2, 2)]
    assert notes[0]["at"] and "restarted" in notes[0]["reason"]
    # The lane's own copy reaches the rerun even when the queue read carried no progress.
    assert lane.rerun_gate.pending_note("atask_1")["number"] == 1


def test_approve_requeues_the_same_task_with_its_count_reset(tmp_path):
    state_path = str(tmp_path / "state.json")
    client = FakeGateClient({"atask_1": killed_task()})
    for _ in range(MAX_AUTOMATED_RERUNS + 1):
        lane = kill_and_restart(client, state_path)
    client.decisions["dec_1"].update(status="resolved", resolution="approved")
    client.updates.clear()

    assert lane.rerun_gate.settle_asks() == ["atask_1"]
    assert client.updates == [("atask_1", {"status": "queued"})]
    assert StateStore(state_path).rerun_record("atask_1") == {}

    # The count is back at 0: the next failure is automated rerun 1 again, not another ask.
    kill_and_restart(client, state_path)
    assert client.updates[-1] == ("atask_1", {"status": "queued"})
    assert len(client.asks) == 1


def test_decline_or_withdrawal_dismisses_the_task(tmp_path):
    for resolution, status in (("declined", "resolved"), ("pass", "resolved"), (None, "withdrawn")):
        state_path = str(tmp_path / f"state_{status}_{resolution}.json")
        client = FakeGateClient({"atask_1": killed_task()})
        for _ in range(MAX_AUTOMATED_RERUNS + 1):
            lane = kill_and_restart(client, state_path)
        client.decisions["dec_1"].update(status=status, resolution=resolution)
        lane.rerun_gate.settle_asks()
        assert client.updates[-1][1]["status"] == DISMISSED_STATUS
        assert client.tasks["atask_1"]["status"] == DISMISSED_STATUS
        assert StateStore(state_path).rerun_record("atask_1") == {}


def test_silence_keeps_the_task_on_hold(tmp_path):
    state_path = str(tmp_path / "state.json")
    client = FakeGateClient({"atask_1": killed_task()})
    for _ in range(MAX_AUTOMATED_RERUNS + 1):
        lane = kill_and_restart(client, state_path)
    before = list(client.updates)
    assert lane.rerun_gate.settle_asks() == []          # still open
    client.decisions["dec_1"]["status"] = "expired"
    lane.rerun_gate.settle_asks()
    assert client.updates == before                     # never re-queued, never dismissed
    assert client.tasks["atask_1"]["status"] == HOLD_STATUS


def test_a_task_the_person_moved_by_hand_has_its_ask_withdrawn(tmp_path):
    state_path = str(tmp_path / "state.json")
    client = FakeGateClient({"atask_1": killed_task()})
    for _ in range(MAX_AUTOMATED_RERUNS + 1):
        lane = kill_and_restart(client, state_path)
    client.tasks["atask_1"]["status"] = "queued"      # they pressed Run on the task itself
    lane.rerun_gate.settle_asks()
    assert client.withdrawn == ["dec_1"]
    assert StateStore(state_path).rerun_record("atask_1") == {}


def test_a_run_that_ends_on_its_own_terms_clears_the_count(tmp_path):
    client = FakeGateClient({"atask_1": killed_task()})
    gate = FailedTaskRerunGate(client, StateStore(str(tmp_path / "state.json")))
    gate.admit_automated_rerun("atask_1", "killed")
    gate.admit_automated_rerun("atask_1", "killed")
    gate.run_ended("atask_1")
    assert gate.admit_automated_rerun("atask_1", "killed").action == "requeued"


def test_the_ask_skips_the_lanes_own_account(tmp_path):
    client = FakeGateClient({})
    gate = FailedTaskRerunGate(client, StateStore(None))
    assert gate.creator_of({"created_by": LANE, "user_id": "user_owner"}) == "user_owner"
    assert gate.creator_of({"created_by": LANE, "user_id": LANE, "goal_id": "quest_1"}) == "user_quest_owner"


def test_a_killed_task_with_no_result_or_session_still_gets_the_earlier_run_block():
    note = {"reason": "the runner was restarted while this task was running", "number": 2, "limit": 2,
            "at": "2026-12-01T10:00:00+00:00"}
    for task in ({NOTE_KEY: note, "progress": []},
                 {"progress": [{"kind": "started", "text": "Started"},
                               {"kind": "status", "text": "Automated rerun 2 of 2", "data": {NOTE_KEY: note}}]}):
        block = earlier_run_block(task)
        assert "interrupted" in block and "restarted" in block
        assert "automated rerun 2 of 2" in block and "2026-12-01T10:00:00" in block
        assert "do not redo finished work" in block and "check the files and notes" in block


def test_a_note_from_a_rerun_that_already_started_is_not_reused():
    note = {"reason": "killed", "number": 1, "limit": 2, "at": "2026-12-01T10:00:00+00:00"}
    task = {"progress": [{"kind": "status", "data": {NOTE_KEY: note}}, {"kind": "started", "text": "Started"}]}
    assert rerun_note_of(task) is None

"""One dispatch path: the short-cadence dispatch loop picks up any due task, a waiting human's
task first, while the long scan is housekeeping only."""
from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor

from .test_context_request_fast_lane import _poller_with_assembler
from .test_runner import MockQuestClient


def _ctx(i, **extra):
    return {"id": f"ctx-{i}", "status": "queued", "team_id": "team1",
            "context_request": {"query": "q", "max_chars": None}, **extra}


def test_housekeeping_alone_dispatches_nothing():
    client = MockQuestClient([_ctx(1)])
    poller, _ = _poller_with_assembler(client)

    assert poller._housekeeping() is True

    assert client.claimed == []


def test_dispatch_goes_real_time_first_then_oldest():
    client = MockQuestClient([
        _ctx(1, created_at="2026-10-05T10:00:00Z"),
        _ctx(2, created_at="2026-10-05T09:00:00Z"),
        _ctx(3, created_at="2026-10-05T11:00:00Z", real_time=True),
    ])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=1)

    with ThreadPoolExecutor(max_workers=1) as pool:
        submitted = poller._dispatch_due(pool)

    assert submitted == ["ctx-3"]            # one free slot: the waiting human's task takes it


def test_dispatch_only_submits_free_slots_and_leaves_the_rest_queued():
    client = MockQuestClient([_ctx(1), _ctx(2), _ctx(3)])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=2, reserved_real_time_slots=0)
    gate = threading.Event()
    poller._handle_one = lambda t: (gate.wait(5), str(t["id"]))[1]

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = poller._dispatch_due(pool)
        again = poller._dispatch_due(pool)   # slots still held by the running tasks
        gate.set()

    assert len(first) == 2
    assert again == []


def test_dispatch_interval_defaults_to_seconds():
    poller, _ = _poller_with_assembler(MockQuestClient([]))
    assert 0 < poller.cfg.dispatch_interval_seconds <= 30


def test_run_forever_dispatches_on_its_own_short_loop_not_the_long_scan():
    import time
    from quest_ai_runner.body.configuration.config import RunnerConfig
    from quest_ai_runner.consciousness.request_intake.poller import Poller
    from .conftest import StubProvider, StubRetrieval

    client = MockQuestClient([_ctx(1)])
    cfg = RunnerConfig(
        quest_base_url="http://x", quest_api_key="qsk_test", team_id="team1",
        retrieval=StubRetrieval({"README.md": "fact"}), model_provider=StubProvider(decisions=[]),
        poll_interval_seconds=3600, dispatch_interval_seconds=0.05,
        wait_channel_enabled=False, context_poll_seconds=0,
    )
    poller = Poller(cfg, state_path=None, client=client)
    stop = threading.Event()
    t = threading.Thread(target=poller.run_forever, kwargs={"stop_event": stop}, daemon=True)
    t.start()
    deadline = time.time() + 5
    while not client.claimed and time.time() < deadline:
        time.sleep(0.05)
    stop.set()
    t.join(5)

    assert client.claimed == ["ctx-1"]   # picked up within seconds, with a one-hour scan interval


def test_unclaimable_old_tasks_do_not_starve_newer_ones():
    """2026-10-06: two old tasks owned by another account 404'd on claim every tick, took both
    slots (oldest first) and the autopilot passes behind them never ran."""
    client = MockQuestClient([
        _ctx(1, created_at="2026-09-18T00:00:00Z"),
        _ctx(2, created_at="2026-09-20T00:00:00Z"),
        _ctx(3, created_at="2026-10-04T00:00:00Z"),
    ])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=2)
    client.claim = lambda task_id, **kw: None if task_id in ("ctx-1", "ctx-2") else {"id": task_id}
    poller._handle_one = lambda t: poller.client.claim(str(t["id"])) and None

    with ThreadPoolExecutor(max_workers=2) as pool:
        poller._dispatch_due(pool)
        for _ in range(3):
            if not poller._inflight:
                break
            threading.Event().wait(0.05)
        poller._claim_cooldown.update({"ctx-1": 1e12, "ctx-2": 1e12})
        again = poller._dispatch_due(pool)

    assert again == ["ctx-3"]


def _work(i, kind="autopilot_work", **extra):
    return {"id": f"work-{i}", "status": "queued", "team_id": "team1", "task_kind": kind,
            "created_at": f"2026-11-11T0{i}:00:00Z", **extra}


def test_one_autopilot_run_at_a_time_and_the_next_starts_when_it_ends():
    client = MockQuestClient([_work(1), _work(2), _work(3, kind="")])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=3, max_concurrent_autopilot_tasks=1)
    gates = {f"work-{i}": threading.Event() for i in (1, 2, 3)}

    def finish(task):                                  # a finished run is no longer queued
        gates[str(task["id"])].wait(5)
        client._due = [t for t in client._due if t["id"] != task["id"]]
        return str(task["id"])
    poller._handle_one = finish

    with ThreadPoolExecutor(max_workers=3) as pool:
        first = poller._dispatch_due(pool)
        again = poller._dispatch_due(pool)            # the first autopilot run still holds the slot
        gates["work-1"].set()
        for _ in range(200):
            if not poller._inflight_autopilot:
                break
            threading.Event().wait(0.01)
        after = poller._dispatch_due(pool)
        for gate in gates.values():
            gate.set()

    assert first == ["work-1", "work-3"]              # oldest autopilot run, and the person's task is not held
    assert again == []
    assert after == ["work-2"]


def test_autopilot_runs_are_not_limited_unless_configured():
    client = MockQuestClient([_work(1), _work(2)])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=2, reserved_real_time_slots=0)
    gate = threading.Event()
    poller._handle_one = lambda t: (gate.wait(5), str(t["id"]))[1]

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = poller._dispatch_due(pool)
        gate.set()

    assert len(first) == 2


def test_waiting_autopilot_runs_start_in_the_order_they_were_queued_today():
    # A standing thread: created long ago, queued (updated) today after a newer thread.
    client = MockQuestClient([
        _work(1, updated_at="2026-11-11T22:30:05Z"),                                   # old thread, second on today's roster
        {**_work(2), "created_at": "2026-11-11T22:30:01Z", "updated_at": "2026-11-11T22:30:01Z"},   # first on today's roster
    ])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=2, max_concurrent_autopilot_tasks=1)
    gate = threading.Event()
    poller._handle_one = lambda t: (gate.wait(5), str(t["id"]))[1]

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = poller._dispatch_due(pool)
        gate.set()

    assert first == ["work-2"]


def test_the_fast_lane_and_the_no_pool_scan_count_against_the_autopilot_limit_too():
    """The limit was checked only on the pool path: the no-pool scan and the fast lane ran autopilot work without counting it,
    so a second autopilot run could share the browser or branch the limit exists to protect."""
    client = MockQuestClient([_work(1), _work(2)])
    poller, _ = _poller_with_assembler(client, max_concurrent_tasks=3, max_concurrent_autopilot_tasks=1)
    ran = []
    poller._handle_one = lambda t: (ran.append(str(t["id"])), str(t["id"]))[1]
    assert poller._claim_slot("work-1", _work(1)) is True          # an autopilot run already in flight
    poller._dispatch_fast_task(_work(2))
    assert poller._handle_one_guarded(_work(2)) is None
    assert ran == [] and poller._inflight_autopilot == {"work-1"}
    poller._release_slot("work-1")
    poller._dispatch_fast_task(_work(2))
    assert ran == ["work-2"] and poller._inflight_autopilot == set()  # released when it ended
    assert poller._claim_slot("person-1", _work(3, kind="")) is True and poller._claim_slot("work-9", _work(9)) is True


def test_five_slots_by_default_and_background_work_leaves_two_for_people():
    client = MockQuestClient([_ctx(i, context_request=None) for i in range(1, 7)])
    poller, _ = _poller_with_assembler(client)
    gate = threading.Event()
    poller._handle_one = lambda t: (gate.wait(5), str(t["id"]))[1]
    waiting = lambda i: _ctx(i, context_request=None, real_time=True)

    with ThreadPoolExecutor(max_workers=5) as pool:
        first = poller._dispatch_due(pool)
        started = [poller._dispatch_fast_task(waiting(i), pool) for i in (7, 8, 9)]
        gate.set()

    assert poller.cfg.max_concurrent_tasks == 5
    assert len(first) == 3                      # background work takes three at most
    assert started == [True, True, False]       # the two kept slots, then all five are busy


def test_fast_lane_returns_while_the_task_is_still_running():
    poller, _ = _poller_with_assembler(MockQuestClient([]))
    gate, done = threading.Event(), []
    poller._handle_one = lambda t: (gate.wait(5), done.append(t["id"]))[1]

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert poller._dispatch_fast_task(_ctx(1, context_request=None, real_time=True), pool) is True
        assert poller._dispatch_fast_task(_ctx(2, context_request=None, real_time=True), pool) is True
        assert done == []
        gate.set()

    assert sorted(done) == ["ctx-1", "ctx-2"]

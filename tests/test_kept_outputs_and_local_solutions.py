"""Stopped work goes on from Quest's database, a person's own local solutions are looked at before anything new, and a worker is told to ask only what is worth asking."""
import json

import pytest

from quest_ai_runner.body.internal_context.quest.client.quest_client_kept import QuestKept
from quest_ai_runner.consciousness.request_intake.executor import wire_quest_ports
from quest_ai_runner.intelligence.critical_thinking.esoi_application import solution_consideration as SC
from quest_ai_runner.intelligence.critical_thinking.esoi_application.application_answers import draft_lines
from quest_ai_runner.intelligence.higher_mind.objectives.local_solutions import brief_block, local_solution
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig


class Client:
    """The three calls of the Quest client over rows in memory, as the server keeps them."""

    def __init__(self):
        self.rows = {}

    def kept_rows(self, path):
        return json.loads(json.dumps(self.rows.get(path, {})))

    def put_kept_row(self, path, slot, row):
        self.rows.setdefault(path, {})[slot] = dict(row)

    def claim_kept_row(self, path, slot, row, held_stamp=None):
        held = self.rows.setdefault(path, {}).get(slot)
        if (held is None) != (held_stamp is None) or (held is not None and held.get("stamp") != held_stamp):
            return False
        self.rows[path][slot] = dict(row)
        return True

    def local_solutions(self, request, count=8):
        return []


FOUND = [{"name": "Water on time", "purpose": "Water each plant when its soil is dry.", "solutionId": "water-on-time", "projectName": "Garden", "home": "https://example.org/garden", "metricId": "metric-dry", "readAt": "2026-01-02T00:00:00"},
         {"name": "Plan the beds", "purpose": "Say what grows where.", "solutionId": "plan-the-beds", "projectName": "Garden"}]


def test_a_task_taken_up_again_does_not_pay_for_the_same_passes(tmp_path, monkeypatch):
    paid = []

    class Provider:
        def answer(self, messages, model=None, **rest):
            paid.append(messages[0]["content"])
            return json.dumps({"applies": True, "needs": "water", "values": {}})
    monkeypatch.setattr(SC, "ask_for", lambda provider, tier="fast": (lambda prompt: provider.answer([{"role": "user", "content": prompt}])) if provider else None)
    monkeypatch.setattr(SC, "chosen_for", lambda request, root, min_score=0.0: [{"solution_id": "s1"}, {"solution_id": "s2"}])
    monkeypatch.setattr("quest_ai_runner.intelligence.critical_thinking.esoi_application.repo_specs.slice_root", lambda folder: tmp_path)

    def consider(request, root, ask, found, **rest):
        for f in found:
            ask(f"{f['solution_id']}: {request}")
        return {"briefs": {"solutions": []}, "considered": {"findings": []}}
    monkeypatch.setattr(SC, "consider", consider)
    store = QuestKept(Client())
    run = lambda request, path="task:1": SC.brief_block(request, str(tmp_path), Provider(), kept=store, path=path)  # noqa: E731
    run("water the garden")
    run("water the garden")                     # the task stopped and goes on
    assert len(paid) == 2
    run("water the garden", "task:2")           # another task shares nothing
    run("water the greenhouse")                 # the request itself changed
    assert len(paid) == 6


def test_a_store_that_fails_costs_only_the_calls(tmp_path):
    from hubofhubs.api import KeptAsk

    class Broken:
        def read(self, path):
            raise RuntimeError("404")

        def put(self, path, slot, row):
            raise RuntimeError("404")
    assert KeptAsk(lambda p: "said", Broken(), "task:1")("x") == "said"


def test_the_hub_goes_on_through_the_client_and_writes_once():
    from hubofhubs.api import KeptByDigest, PathStep
    client, sent, thought = Client(), [], []
    path = lambda: [PathStep("think", lambda v: thought.append(1) or {"value": "Friday", "sure": 0.5}, question="When?"),  # noqa: E731
                    PathStep("send", lambda v: sent.append(v["think"]) or "sent", ("think",), writes=True, harm="never")]
    assert KeptByDigest(QuestKept(client)).carry_on("p", path()).status == "waiting" and not sent
    assert KeptByDigest(QuestKept(client)).carry_on("p", path(), {"think": "Monday"}).status == "done"
    KeptByDigest(QuestKept(client)).carry_on("p", path())
    assert sent == ["Monday"] and len(thought) == 1


def test_a_lane_fills_the_ports_from_its_client_and_never_replaces_a_consumers():
    class Orch:
        cfg = OrchestratorConfig()
    client = Client()
    wire_quest_ports(client, Orch)
    assert Orch.cfg.kept_outputs.client is client and Orch.cfg.local_solutions == client.local_solutions
    mine = object()
    Orch.cfg = OrchestratorConfig(kept_outputs=mine, local_solutions=mine)
    wire_quest_ports(client, Orch)
    assert Orch.cfg.kept_outputs is mine and Orch.cfg.local_solutions is mine
    wire_quest_ports(object(), Orch)            # an older client has neither


@pytest.mark.parametrize("reply, fits", [('{"number": 1}', "water-on-time"), ('{"number": 0}', None), ('{"number": 9}', None), ('{"number": true}', None), ("I think the first", None), ("", None)])
def test_one_call_picks_from_the_ranked_few_or_none(reply, fits):
    asked = []
    found = local_solution("my plants dry out", lambda request: FOUND, lambda prompt: asked.append(prompt) or reply)
    assert (found or {}).get("solutionId") == fits and len(asked) == 1 and "2. Plan the beds" in asked[0]


def test_nothing_is_asked_when_there_is_nothing_to_choose_and_a_failure_is_none():
    def never(prompt):
        raise AssertionError("no model is needed")
    assert local_solution("water", lambda request: [], never) is None and local_solution("water", None, never) is None and local_solution("", lambda request: FOUND, never) is None

    def down(request):
        raise RuntimeError("away")
    assert local_solution("water", down, never) is None
    assert brief_block(None) == "" and "Water on time (water-on-time)" in brief_block(FOUND[0])


def test_a_worker_asks_what_is_worth_asking_and_lists_the_rest():
    def entry(name, sure):
        return {"solution_id": "trip", "drafts": [name], "values": {name: {"value": "x", "source": "inferred"}}, "sure": {name: sure}}
    lines = draft_lines([entry("place", 0.0), entry("pace", 0.75), entry("month", None)])
    assert "ask the person before" in lines[0] and "list it at the end" in lines[1] and "ask the person before" in lines[2]
    many = draft_lines([entry(f"v{n}", 0.0) for n in range(8)])
    assert sum("ask the person before" in line for line in many) == 3 and sum("list it at the end" in line for line in many) == 5
    assert draft_lines([{"solution_id": "s", "drafts": []}]) == []


def test_a_framed_reply_names_the_persons_own_solution_and_offers_nothing_new(monkeypatch):
    from quest_ai_runner.intelligence.mind.response_writer import structure_reply as S

    class Records:
        def read(self, quest):
            return {"solutions": {"a": {"name": "Run", "purpose": "Run far"}, "b": {"name": "Sleep", "purpose": "Sleep well"}}, "problems": {"p": {"name": "Dry plants", "description": "Plants die"}}}

        def write_mode(self, quest):
            return "auto"

        def declined(self, quest):
            return []

    class Plan:
        structure_move, action, reply_shape = "frame", "answer", None
    monkeypatch.setattr(S, "solution_choice", lambda records, message="", ask=None: "")
    monkeypatch.setattr(S, "asks_definition", lambda message, ask: False)
    read = lambda source: S.structure_reply(Plan(), {"quest_ids": ["q"]}, Records(), True, "my plants dry out", lambda prompt: '{"number": 1}', local_source=source)  # noqa: E731
    with_own, without = read(lambda request: FOUND), read(None)
    assert "Water on time" in with_own.facts and with_own.offer is None and S.NONE_FITS not in with_own.facts
    assert without.offer and S.NONE_FITS in without.facts

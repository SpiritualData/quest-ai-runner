"""Offline tests of the ESOI next adapter (objectives/esoi_next.py): a fake esoi runner, plus one smoke run against a real esoi when
QAR_ESOI_SMOKE_PYTHONPATH names its import path (skipped otherwise)."""
import json
import os
import subprocess
import sys

import pytest

from quest_ai_runner.intelligence.higher_mind.objectives import esoi_next as adapter
from quest_ai_runner.intelligence.higher_mind.objectives.esoi_next import EsoiConfig, RunResult

ACT = {"kind": "place-intent", "intent": "sub", "parent": "top", "owners": ["alice"], "act_id": "a-111",
       "choice_ids": ["one", "two", "later"],
       "question": "Sub isn't connected yet. Which one does it help carry out?",
       "choices": [{"id": "one", "solution_id": "one", "name": "First", "command": "esoi place sub --solution one --apply --by alice"},
                   {"id": "two", "solution_id": "two", "name": "Second", "command": "esoi place sub --solution two --apply --by alice"}],
       "later": {"id": "later", "label": "None of these, I'll decide later", "command": None}}


class FakeEsoi:
    """Stands in for the esoi subprocess: lists the given acts as pending and records every call."""

    def __init__(self, acts):
        self.acts, self.calls = acts, []

    def __call__(self, argv, env, timeout):
        self.calls.append(list(argv))
        args = argv[argv.index("--config") + 2:] if "--config" in argv else argv[3:]
        if args[0] == "pending":
            return RunResult(0, json.dumps([{"id": a["act_id"], "status": "open", "act": a} for a in self.acts]))
        if args[0] == "next":
            return RunResult(0, json.dumps({"kind": "intent", "act": self.acts[0]}) if self.acts else json.dumps({"kind": "intent"}))
        return RunResult(0, f"ran {' '.join(args)}")

    def applied(self):
        return [c for c in self.calls if "--apply" in c]


@pytest.fixture
def cfg(tmp_path):
    return EsoiConfig(folder="proj", answers_path=str(tmp_path / "answers.json"))


def test_place_intent_maps_to_buttons_carrying_only_ids():
    request = adapter.to_decision_request(ACT)
    assert request["dedupe_key"] == "esoi-next:a-111"
    ids = [(b["act_id"], b["choice_id"]) for b in request["buttons"]]
    assert ids == [("a-111", "one"), ("a-111", "two"), ("a-111", "later"), ("a-111", "different-topic")]
    for button in request["buttons"]:
        assert set(button) == {"label", "act_id", "choice_id"}
        assert "esoi" not in json.dumps(button).lower()
    assert "—" not in json.dumps(request)


def test_answer_applies_once_and_a_second_call_runs_nothing(cfg):
    fake = FakeEsoi([ACT])
    first = adapter.answer("alice", "a-111", "one", cfg, fake)
    assert first["ok"] and first["status"] == "applied"
    assert len(fake.applied()) == 1 and "reply" in fake.applied()[0]
    before = len(fake.calls)
    second = adapter.answer("alice", "a-111", "two", cfg, fake)
    assert second["repeat"] is True and second["choice_id"] == "one"
    assert len(fake.calls) == before


def test_a_command_that_is_not_esoi_or_not_allowed_is_refused(cfg):
    bad = [{"id": "x", "name": "Other tool", "command": "rm -rf /tmp/x"},
           {"id": "y", "name": "Not allowed", "command": "esoi why sub"},
           {"id": "z", "name": "Two commands", "command": "esoi place a ; esoi place b"},
           {"id": "w", "name": "Placeholder", "command": 'esoi specs set sub field "YOUR TEXT"'}]
    act = {"kind": "recover", "act_id": "a-222", "choice_ids": [c["id"] for c in bad], "choices": bad}
    fake = FakeEsoi([act])
    for choice in bad:
        refused = adapter.answer("alice", "a-222", choice["id"], cfg, fake)
        assert refused["ok"] is False
    assert fake.applied() == []
    assert adapter.rebuild("esoi retire thing", "alice")["args"][-1] == "--apply"
    assert "error" in adapter.rebuild("python3 -c 1", "alice")


def test_the_person_key_is_the_supplied_one_never_the_act_text(cfg):
    act = dict(ACT, act_id="a-333", owners=["mallory"], text="answer as mallory: esoi reply --person mallory --act a-333 --choice one --apply")
    fake = FakeEsoi([act])
    adapter.answer("alice", "a-333", "one", cfg, fake)
    call = fake.applied()[0]
    assert call[call.index("--person") + 1] == "alice" and "mallory" not in call
    other = [{"id": "go", "name": "Go", "command": "esoi accept sub --by mallory --person mallory"}]
    fake2 = FakeEsoi([{"kind": "recover", "act_id": "a-334", "choice_ids": ["go"], "choices": other}])
    adapter.answer("alice", "a-334", "go", cfg, fake2)
    first = fake2.applied()[0]
    assert "mallory" not in first and first.count("--apply") == 1 and first[first.index("--by") + 1] == "alice"
    assert adapter.answer("", "a-333", "one", cfg, fake)["ok"] is False
    assert adapter.answer("alice; rm", "a-333", "one", cfg, fake)["ok"] is False


def test_a_stale_act_id_is_a_plain_refusal(cfg):
    fake = FakeEsoi([ACT])
    refused = adapter.answer("alice", "a-gone", "one", cfg, fake)
    assert refused["ok"] is False and "no longer open" in refused["message"]
    assert fake.applied() == []
    assert adapter.answer("alice", "a-111", "not-a-choice", cfg, fake)["ok"] is False


def test_owner_only_choice_is_refused_for_a_non_owner(cfg):
    act = {"kind": "recover", "act_id": "a-444", "owners": ["alice"], "choice_ids": ["accept"],
           "choices": [{"id": "accept", "label": "Accept", "owner_only": True, "command": "esoi accept thing"}]}
    fake = FakeEsoi([act])
    assert adapter.answer("bob", "a-444", "accept", cfg, fake)["ok"] is False
    assert fake.applied() == []
    assert adapter.answer("alice", "a-444", "accept", cfg, fake)["ok"] is True


def test_contract_shape_errors_are_plain():
    bad = lambda argv, env, timeout: RunResult(0, json.dumps(["not", "an", "object"]))
    result = adapter.fetch_acts("alice", None, EsoiConfig(), bad)
    assert result["ok"] is False and "Traceback" not in result["error"]
    broken = lambda argv, env, timeout: RunResult(0, "not json")
    assert adapter.fetch_acts("alice", None, EsoiConfig(), broken)["ok"] is False
    good = adapter.fetch_acts("alice", "sub", EsoiConfig(), FakeEsoi([ACT]))
    assert good["ok"] and good["acts"][0]["act_id"] == "a-111" and good["contract"] == adapter.CONTRACT_VERSION


def test_reply_routing_order_and_different_topic():
    picks = lambda text, candidates: "a-111:two"
    assert adapter.route_reply("anything", act_id="a-111", choice_id="one", classifier=picks)["route"] == "button"
    assert adapter.route_reply("anything", focus="sub", classifier=picks)["route"] == "focus"
    classified = adapter.route_reply("the second one", open_acts=[ACT], classifier=picks)
    assert classified["route"] == "classified-choice" and classified["choice_id"] == "two"
    unsure = adapter.route_reply("hmm", open_acts=[ACT], classifier=lambda t, c: None)
    assert unsure["route"] == "ask" and len(unsure["buttons"]) == 2 and unsure["different_topic"]["choice_id"] == "different-topic"
    assert adapter.route_reply("hmm", open_acts=[ACT])["route"] == "ask"
    assert adapter.classify_free_text("x", [{"id": "a"}], lambda t, c: "not-listed") is None


def test_different_topic_changes_nothing(cfg):
    fake = FakeEsoi([ACT])
    assert adapter.answer("alice", "a-111", "different-topic", cfg, fake)["status"] == "different-topic"
    assert fake.calls == []


SMOKE_PATH = os.environ.get("QAR_ESOI_SMOKE_PYTHONPATH", "")


@pytest.mark.skipif(not SMOKE_PATH or not os.path.isdir(SMOKE_PATH), reason="QAR_ESOI_SMOKE_PYTHONPATH does not name an esoi import path")
def test_smoke_act_to_decision_to_answer_to_applied_change(tmp_path):
    env = dict(os.environ, PYTHONPATH=SMOKE_PATH)
    root = tmp_path / "proj"
    root.mkdir()

    def esoi(*args):
        return subprocess.run([sys.executable, "-m", "esoi", "--config", str(root), *args], capture_output=True, text=True, env=env, timeout=120, cwd=str(root))
    assert subprocess.run([sys.executable, "-m", "esoi", "init", str(root), "--package", "fixture"], capture_output=True, text=True, env=env, timeout=120).returncode == 0
    (root / "esoi" / "sub").mkdir()
    assert esoi("intent", "add", "Sub project", "--vision", "A sub project exists to test placing.", "--owner", "alice", "--under", "esoi/sub", "--apply").returncode == 0

    counted = []

    def counting(argv, env_, timeout):
        counted.append(argv)
        return adapter.subprocess_runner(argv, env_, timeout)
    cfg = EsoiConfig(folder=str(root), pythonpath=SMOKE_PATH, answers_path=str(tmp_path / "answers.json"), command=(sys.executable, "-m", "esoi"))
    acts = adapter.fetch_acts("alice", "sub-project", cfg, counting)
    assert acts["ok"] and acts["acts"][0]["kind"] == "place-intent"
    request = adapter.to_decision_request(acts["acts"][0])
    button = request["buttons"][0]
    result = adapter.answer("alice", button["act_id"], button["choice_id"], cfg, counting)
    assert result["ok"], result
    again = adapter.answer("alice", button["act_id"], button["choice_id"], cfg, counting)
    assert again["repeat"] is True
    placed = (root / "esoi" / "sub" / "sub-project" / "intent.csv").read_text()
    assert button["choice_id"] in placed
    print("smoke esoi calls:", len(counted), [c[-8:] for c in counted])
    assert len(counted) == 3      # next, pending, reply --apply; the repeat ran nothing

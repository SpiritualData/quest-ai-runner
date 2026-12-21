"""Quest's side of the ESOI next loop (objectives/esoi_next.py). What is generic (contract check, allowlist, answering once, routing) is tested in the hub of hubs
(hubofhubs/consciousness/asks_and_answers/tests, against a stand-in and a real esoi); here only the environment to configuration, the person key, the decision-request payload, the
wiring to Quest's decision client, and that the hub's entry is what is called."""
import ast
import json
from pathlib import Path

from hubofhubs.api import EsoiQueue

from quest_ai_runner.intelligence.higher_mind.objectives import esoi_next as adapter

ASK = {"id": "a-1", "kind": "place-intent", "text": "Which one does it help carry out?",
       "buttons": [{"choice_id": "one", "label": "First"}, {"choice_id": "later", "label": "Later", "later": True}, {"choice_id": "different-topic", "label": "Something else, a different topic"}]}


class Done:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


def test_environment_becomes_the_hub_queue_configuration(tmp_path):
    queue = adapter.queue_from_env({"QAR_ESOI_COMMAND": "mypy -m esoi", "QAR_ESOI_PYTHONPATH": "/opt/esoi", "QAR_ESOI_CONFIG": "/proj", "QAR_STATE_PATH": str(tmp_path / "state.json")})
    assert isinstance(queue, EsoiQueue)
    assert (queue.command, queue.pythonpath, queue.folder) == (("mypy", "-m", "esoi"), "/opt/esoi", "/proj")
    assert queue.answers.path == str(tmp_path / "esoi_next_answers.json")
    assert adapter.queue_from_env({"QAR_ESOI_ANSWERS_PATH": "/x/a.json"}).answers.path == "/x/a.json"
    assert adapter.queue_from_env({}).command == ("python3", "-m", "esoi")


def test_the_ask_becomes_a_decision_request_whose_buttons_carry_only_ids():
    request = adapter.to_decision_request(ASK)
    assert request["dedupe_key"] == "esoi-next:a-1" and request["kind"] == "choose" and request["summary"] == ASK["text"]
    assert [(b["act_id"], b["choice_id"]) for b in request["buttons"]] == [("a-1", "one"), ("a-1", "later"), ("a-1", "different-topic")]
    assert all(set(b) == {"label", "act_id", "choice_id"} for b in request["buttons"]) and "—" not in json.dumps(request)


def test_raise_decisions_calls_the_hub_offer_and_the_quest_client():
    act = {"kind": "place-intent", "act_id": "a-1", "choice_ids": ["one"], "choices": [{"id": "one", "name": "First", "command": "esoi place sub --solution one --apply"}]}
    runner = lambda argv, env, timeout: Done(0, json.dumps({"kind": "intent", "act": act}))
    seen = []

    class Client:
        def create_decision(self, summary, **kwargs):
            seen.append((summary, kwargs))
    done = adapter.raise_decisions(Client(), "alice", "user-1", EsoiQueue(runner=runner), quest_id="q1")
    assert (done["ok"], done["raised"], done["error"]) == (True, ["a-1"], "") and seen[0][1]["assignee_user_id"] == "user-1" and seen[0][1]["dedupe_key"] == "esoi-next:a-1"
    failed = adapter.raise_decisions(Client(), "", "user-1", EsoiQueue(runner=runner))
    assert failed["ok"] is False and len(seen) == 1


def test_answer_and_route_are_the_hub_entry_and_nothing_else():
    calls = []

    class Stub:
        def answer(self, person, ask_id, choice_id):
            calls.append(("answer", person, ask_id, choice_id))
            return {"ok": True, "status": "applied"}

        def route(self, text, **kw):
            calls.append(("route", text, kw))
            return {"route": "ask"}
    assert adapter.answer("alice", "a-1", "one", Stub())["status"] == "applied" and calls[0] == ("answer", "alice", "a-1", "one")
    assert adapter.route_reply("hmm", queue=Stub(), act_id="a-1", focus="f")["route"] == "ask" and calls[1][2] == {"ask_id": "a-1", "focus": "f"}


def test_quest_holds_no_copy_of_the_hub_logic():
    """Fails if the allowlist, the contract check, the command rebuild or the routing is written again here."""
    source = Path(adapter.__file__).read_text()
    tree = ast.parse(source)
    defined = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert defined == {"queue_from_env", "to_decision_request", "pending_of", "choose_who_answers", "facts_from_model", "state", "standing_names", "apply_due_defaults", "model_from_provider", "ask", "facts_from_provider", "raise_decisions", "answer", "route_reply"}
    for word in ("ALLOWED_COMMANDS", "CONTRACT_VERSION", "subprocess", "shlex.split(command", "pending --json", "--apply"):
        assert word not in source, word
    assert "from hubofhubs.api import" in source and adapter.EsoiQueue.__module__.startswith("hubofhubs.")

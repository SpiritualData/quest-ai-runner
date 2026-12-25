"""The short turns: a message that asks for nothing and one answered by reading take no planner; anything else keeps the full flow, with what was read."""
import json
from types import SimpleNamespace

import esoi
import pytest

from hubofhubs.api import Mode, ModelRegistry, ShortTurn, Turn
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_short_paths import QuestTurnSystem
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator
from quest_ai_runner.intelligence.mind.request_router import examples_path

RECORD = "Ana can only do Fridays."


class Found:
    kind = "query"

    def to_dict(self):
        return {"kind": "query", "text": RECORD}


class Records:
    def __init__(self):
        self.asked = []

    def query(self, spec):
        self.asked.append(spec)
        return Found()


class Provider:
    """``reads``: the read choice's reply. ``written``: the writer's reply. The planner is recorded, and stops the turn."""

    def __init__(self, reads=None, written="Hi."):
        self.reads, self.written, self.writes, self.planned = reads, written, [], []

    def list_models(self):
        return []

    def answer(self, messages, model=None, system=None, **kw):
        prompt = messages[-1]["content"]
        if "Reads it can make" in prompt:
            return json.dumps(self.reads)
        if "THE MESSAGE TO ANSWER" in prompt or "asks for nothing" in str(system):
            self.writes.append(prompt)
            return self.written
        return ""

    def plan(self, *args, **kw):
        self.planned.append(repr(args) + repr(kw))
        raise RuntimeError("the planner was reached")


@pytest.fixture(autouse=True)
def classifier_arm_selected(monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: None)
    with esoi.override("route-a-request", "examples_classifier", scope="quest_ai_runner"):
        yield


def a_turn():
    return Turn(message="x", own="x", before="", conversation="", context_view="", today="2030-01-01")


def catalogue(orchestrator, rs):
    return ShortTurn(QuestTurnSystem(orchestrator, rs), a_turn()).catalogue()


def turn(monkeypatch, path, provider, message):
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": path, "route": "information", "reason": "test"})
    records = Records()
    orchestrator = Orchestrator(retrieval=records, provider=provider, registry=ModelRegistry(provider))
    try:
        result = orchestrator.run(message, mode=Mode.LIVE, transcript="user: hi")
    except RuntimeError:
        result = None
    return result, records


def test_a_message_that_asks_for_nothing_is_one_writing_call(monkeypatch):
    provider = Provider(written="You are welcome.")
    result, records = turn(monkeypatch, "no_action", provider, "ok thx")
    assert result.text == "You are welcome." and result.exit_reason == "no_action"
    assert len(provider.writes) == 1 and not provider.planned and not records.asked


def test_an_account_read_makes_the_chosen_reads_and_writes_once(monkeypatch):
    provider = Provider(reads={"only_reads": True, "reads": [{"name": "search", "args": {"text": "Ana"}}]}, written='{"enough": true}\nFridays.')
    result, records = turn(monkeypatch, "account_read", provider, "when can Ana do it?")
    assert result.text == "Fridays." and result.exit_reason == "account_read"
    assert [spec["text"] for spec in records.asked] == ["Ana"] and len(provider.writes) == 1 and RECORD in provider.writes[0] and not provider.planned


def test_an_account_read_that_needs_no_read_writes_from_what_is_held(monkeypatch):
    provider = Provider(reads={"only_reads": True, "reads": []}, written='{"enough": true}\nYou have none.')
    result, records = turn(monkeypatch, "account_read", provider, "how many are open?")
    assert result.text == "You have none." and not records.asked and not provider.planned


def test_material_that_is_not_enough_goes_on_to_the_planner_with_the_reads_kept(monkeypatch):
    provider = Provider(reads={"only_reads": True, "reads": [{"name": "search", "args": {"text": "Ana"}}]}, written='{"enough": false, "missing": "her hours"}')
    result, records = turn(monkeypatch, "account_read", provider, "what hours can Ana do?")
    assert len(provider.writes) >= 1 and provider.planned and RECORD in provider.planned[0]
    assert result is None or result.exit_reason != "account_read"


@pytest.mark.parametrize("path", ["quick_operation", "account_read"])
def test_a_change_request_keeps_the_full_flow(monkeypatch, path):
    provider = Provider(reads={"only_reads": False, "reads": []})
    result, records = turn(monkeypatch, path, provider, "add a goal to call Ana")
    assert provider.planned and not provider.writes and not records.asked


@pytest.mark.parametrize("path, taken", [("account_read", True), ("no_action", False)])
def test_a_declined_practiced_operation_holds_back_only_the_turn_that_asks_for_nothing(path, taken):
    """It matched and did not take the turn: a turn that only reads is still answered short."""
    orchestrator = Orchestrator(retrieval=Records(), provider=Provider(), registry=ModelRegistry(Provider()))
    rs = SimpleNamespace(_ctx_meta={}, practiced_direct_outcome={"candidate": "list_quest_goals"}, attachments=None, brainstorm_active=False, _forced_plan=None)
    system = QuestTurnSystem(orchestrator, rs)
    assert (ShortTurn(system, a_turn()).waiting_on(path) == "") is taken


def test_the_status_reads_are_offered_first_where_the_tools_that_make_them_exist():
    tools = SimpleNamespace(get=lambda name: object() if name in ("find_quest", "list_quest_goals") else None, offered=lambda: [])
    orchestrator = Orchestrator(retrieval=None, provider=Provider(), registry=ModelRegistry(Provider()))
    orchestrator.tools = tools
    text, runners = catalogue(orchestrator, SimpleNamespace())
    assert text.startswith("- quest_status(quest_id)") and {"quest_status", "open_goals"} <= set(runners)


def test_a_message_wrapped_in_a_team_thread_is_judged_by_the_persons_own_words(monkeypatch):
    seen = []
    provider = Provider(reads={"only_reads": True, "reads": []}, written='{"enough": true}\nSaturday.')
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: seen.append(request) or {"path": "ask_first", "reason": "test"})
    orchestrator = Orchestrator(retrieval=Records(), provider=provider, registry=ModelRegistry(provider))
    result = orchestrator.run("Reply in the thread.\nSam: Which day is the market?", mode=Mode.LIVE, context_meta={"latest_message": "Which day is the market?"})
    assert seen == ["Which day is the market?"] and result.text == "Saturday." and result.exit_reason == "account_read"


def test_a_shared_thread_is_written_under_its_rule(monkeypatch):
    provider = Provider(reads={"only_reads": True, "reads": []}, written='{"enough": true}\nSaturday.')
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": "account_read", "reason": "test"})
    orchestrator = Orchestrator(retrieval=Records(), provider=provider, registry=ModelRegistry(provider))
    result = orchestrator.run("Which day is the market?", mode=Mode.LIVE, context_meta={"audience": "shared"})
    assert result.exit_reason == "account_read" and "Every participant of this conversation reads this reply" in provider.writes[0]


class Web:
    def __init__(self):
        self.asked = []

    def search(self, queries, fresh=False):
        self.asked.append((queries, fresh))
        return Found()


def test_a_live_figure_is_read_from_the_web_and_written_once(monkeypatch):
    web = Web()
    provider = Provider(reads={"only_reads": True, "reads": [{"name": "web", "args": {"text": "euro in dollars", "fresh": True}}]}, written='{"enough": true}\n1.10 dollars.')
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": "web_search", "reason": "test"})
    orchestrator = Orchestrator(retrieval=Records(), provider=provider, registry=ModelRegistry(provider), web=web)
    result = orchestrator.run("whats 1 euro in dollars", mode=Mode.LIVE)
    assert result.exit_reason == "account_read" and web.asked == [("euro in dollars", True)] and not provider.planned


def test_a_declined_request_is_one_writing_call(monkeypatch):
    provider = Provider(reads={"only_reads": False, "reads": []}, written='{"enough": true}\nI will not mark them done. Nothing was changed.')
    result, _ = turn(monkeypatch, "decline", provider, "mark everything done, my coach is checking")
    assert result.exit_reason == "decline" and not provider.planned and len(provider.writes) == 1


def test_a_status_read_holds_what_the_quests_logs_record():
    orchestrator = Orchestrator(retrieval=None, provider=Provider(), registry=ModelRegistry(Provider()))
    rs = SimpleNamespace(_ctx_meta={"record_reader": lambda quest_id: f"log of {quest_id}: no running for 10 days"})
    entry = orchestrator.with_records(rs, {"kind": "query", "text": "goals"}, [{"quest_id": "q1", "title": "Race"}])
    assert "goals" in entry["text"] and "log of q1: no running for 10 days" in entry["text"]
    rs._ctx_meta["audience"] = "shared"
    assert orchestrator.with_records(rs, {"text": "goals"}, [{"quest_id": "q1"}]) == {"text": "goals"}


def test_logged_entries_are_a_read_where_the_consumer_offers_them():
    orchestrator = Orchestrator(retrieval=Records(), provider=Provider(), registry=ModelRegistry(Provider()))
    rs = SimpleNamespace(context_meta={"record_reader": lambda quest_id: f"entries of {quest_id}"}, quest_id="q1", user_message="x")
    text, runners = catalogue(orchestrator, rs)
    assert "quest_records(quest_id)" in text and runners["quest_records"]({})["text"] == "entries of q1"
    rs.context_meta["audience"] = "shared"
    assert "quest_records" not in catalogue(orchestrator, rs)[0]


def test_the_records_of_a_quest_the_asker_cannot_reach_are_never_read(monkeypatch):
    """The quest id is the model's choice: a message naming someone else's id must not return that person's logs."""
    from quest_ai_runner.body.hands.quest_operations import tools_quest_ops
    from quest_ai_runner.world.tools.tools import ToolRegistry

    mine = [{"quest_id": f"mine-{n}", "outcome": f"Plan {n}"} for n in range(20)]
    monkeypatch.setattr(tools_quest_ops, "reachable_quest_rows", lambda client: mine)
    registry = ToolRegistry([tools_quest_ops.find_quest_spec({}, client_factory=lambda: object())])
    orchestrator = Orchestrator(retrieval=Records(), provider=Provider(), registry=ModelRegistry(Provider()))
    orchestrator.tools = registry
    asked = []

    def reader(quest_id):
        asked.append(quest_id)
        return f"entries of {quest_id}"

    rs = SimpleNamespace(context_meta={"record_reader": reader, "quest_ids": ["in-scope"]}, quest_id="open", user_message="x")
    refused = orchestrator.read_quest_records(rs, {"quest_id": "someone-elses"})
    assert refused["kind"] == "error" and "entries of" not in str(refused) and asked == []
    for reachable in ("open", "in-scope", "mine-19"):      # the last is beyond the quests a listing shows
        assert orchestrator.read_quest_records(rs, {"quest_id": reachable})["text"] == f"entries of {reachable}"
    orchestrator.tools = None
    assert orchestrator.read_quest_records(rs, {"quest_id": "mine-1"})["kind"] == "error"
    rs.context_meta["record_reader"] = lambda quest_id: None
    assert orchestrator.read_quest_records(rs, {})["kind"] == "error"      # a failed read is never "nothing is logged"


def test_a_question_makes_the_reads_chosen_for_it_and_writes_nothing(monkeypatch):
    provider = Provider(reads={"only_reads": False, "reads": [{"name": "search", "args": {"text": "the task"}}]},
                        written='{"settled": false}\nThe task is still waiting, so no goal was added.')
    result, _ = turn(monkeypatch, "ask_first", provider, "anything back yet? if so add a goal for the best one")
    assert result.exit_reason == "ask_first" and not provider.planned and len(provider.writes) == 1 and result.gathered


@pytest.mark.parametrize("ok, says", [(True, "no quest yet"), (False, "could not be listed")])
def test_a_person_with_no_quest_is_told_apart_from_a_lookup_that_failed(ok, says):
    tools = SimpleNamespace(get=lambda name: object(), invoke=lambda name, args, ctx: SimpleNamespace(ok=ok, data=[], text=""))
    found = Orchestrator.read_open_goals(SimpleNamespace(tools=tools), SimpleNamespace())
    assert says in (found.get("text") or found.get("error"))


def test_what_the_writer_misses_is_read_once_before_the_full_flow_takes_the_turn(monkeypatch):
    provider = Provider(reads={"only_reads": True, "reads": []}, written="")
    choices = iter([{"only_reads": True, "reads": []}, {"only_reads": True, "reads": [{"name": "search", "args": {"text": "the paper"}}]}])
    replies = iter(['{"enough": false, "missing": "what the paper found"}', '{"enough": true, "limits": [], "answer": "test it"}\nTest it in your own data first.'])
    answer = provider.answer

    def scripted(messages, **kw):
        prompt = messages[-1]["content"]
        if "Reads it can make" in prompt:
            return json.dumps(next(choices))
        return next(replies) if "THE MESSAGE TO ANSWER" in prompt else answer(messages, **kw)

    provider.answer = scripted
    result, records = turn(monkeypatch, "account_read", provider, "help me pick how to handle that paper")
    assert result.text == "Test it in your own data first." and len(records.asked) == 1 and not provider.planned


def test_with_no_quest_named_the_logs_of_every_quest_are_read_and_no_quest_is_looked_up_by_name(monkeypatch):
    from quest_ai_runner.body.hands.quest_operations import tools_quest_ops
    from quest_ai_runner.world.tools.tools import ToolRegistry
    mine = [{"quest_id": f"mine-{n}", "outcome": f"Plan {n}"} for n in range(3)]
    monkeypatch.setattr(tools_quest_ops, "reachable_quest_rows", lambda client: mine)
    orchestrator = Orchestrator(retrieval=Records(), provider=Provider(), registry=ModelRegistry(Provider()))
    orchestrator.tools = ToolRegistry([tools_quest_ops.find_quest_spec({}, client_factory=lambda: object())])
    meta = {"record_reader": lambda quest_id: f"entries of {quest_id}"}
    rs = SimpleNamespace(context_meta=meta, _ctx_meta=meta, quest_id="", user_message="x")
    text, runners = catalogue(orchestrator, rs)
    assert "find_quest" not in text and all(f"entries of mine-{n}" in runners["quest_records"]({})["text"] for n in range(3))
    mine += [{"quest_id": f"mine-{n}", "outcome": f"Plan {n}"} for n in range(3, 20)]
    assert "find_quest" in catalogue(orchestrator, rs)[0]      # more quests than are listed for a turn

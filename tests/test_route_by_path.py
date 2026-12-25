"""A live turn asks the selected Route a Request arm for its path first; a documentation path reads the documentation and answers from it, any other path leaves the planner alone."""
from types import SimpleNamespace as NS

import esoi
import pytest

from quest_ai_runner.intelligence.mind.context_intake.orchestrator_run_begin import RunBeginMixin as Begin
from quest_ai_runner.intelligence.mind.context_intake.orchestrator_short_paths import ShortPathsMixin as Short
from quest_ai_runner.intelligence.mind.request_router import examples_path


class Emit:
    def status(self, text):
        pass


class Read:
    kind = "query"

    def to_dict(self):
        return {"kind": "query", "text": "how the product works"}


def turn(retrieval):
    return NS(retrieval=retrieval, registry=None, collect_started=lambda future: future.result(), own_words=Short.own_words)


def route(orch, rs):
    """The path call starts at the turn's start, then the documentation step reads its result, as ``_run_begin`` does it."""
    call = Short.path_call(orch, rs)
    rs.path_ahead = None if call is None else NS(result=call)
    Begin.route_to_documentation(orch, rs, Emit())


@pytest.fixture(autouse=True)
def classifier_arm_selected():
    """The turn follows the selection cascade: here the one-call arm is selected through ``esoi.override``, as a caller choosing it would."""
    with esoi.override("route-a-request", "examples_classifier", scope="quest_ai_runner"):
        yield


def route_returning(path, monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: None)
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": path, "route": "information", "reason": "test"})


def test_a_documentation_path_reads_the_documentation_and_sets_an_answer_plan(monkeypatch):
    route_returning("product_docs", monkeypatch)
    asked = []
    orch = turn(NS(query=lambda spec: asked.append(spec) or Read()))
    rs = NS(user_message="how does a workflow start", transcript="", quest_id="", gathered=[], _forced_plan=None)
    route(orch, rs)
    assert asked == [{"text": "how does a workflow start"}] and rs.chosen_path == "product_docs"
    assert rs.gathered == [{"kind": "query", "text": "how the product works"}] and rs._forced_plan.action == "answer"


@pytest.mark.parametrize("path", ["account_read", "quick_operation", "direct_reply"])
def test_any_other_path_leaves_the_turn_to_the_planner(path, monkeypatch):
    route_returning(path, monkeypatch)
    orch = turn(NS(query=lambda spec: 1 / 0))
    rs = NS(user_message="x", transcript="", quest_id="", gathered=[], _forced_plan=None)
    route(orch, rs)
    assert rs.chosen_path == path and rs._forced_plan is None and rs.gathered == []


def test_a_failure_of_the_arm_leaves_the_turn_to_the_planner(monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: 1 / 0)
    rs = NS(user_message="x", transcript="", quest_id="", gathered=[], _forced_plan=None)
    route(turn(None), rs)
    assert rs._forced_plan is None and not hasattr(rs, "chosen_path")


def test_an_arm_that_does_not_decide_the_path_leaves_every_turn_to_the_planner(monkeypatch):
    route_returning("product_docs", monkeypatch)
    rs = NS(user_message="how does a workflow start", transcript="", quest_id="", gathered=[], _forced_plan=None)
    with esoi.override("route-a-request", "planner_derived", scope="quest_ai_runner"):
        route(turn(NS(query=lambda spec: 1 / 0)), rs)
    assert rs._forced_plan is None and not hasattr(rs, "chosen_path")


def test_the_no_model_vote_arm_also_decides_the_path_first(monkeypatch):
    monkeypatch.setattr(examples_path.NearestPath, "__init__", lambda self, labelled=None, k=8: None)
    monkeypatch.setattr(examples_path.NearestPath, "route", lambda self, request, context=None: {"path": "product_docs", "route": "information", "reason": "vote"})
    rs = NS(user_message="how does a workflow start", transcript="", quest_id="", gathered=[], _forced_plan=None)
    with esoi.override("route-a-request", "nearest_vote", scope="quest_ai_runner"):
        route(turn(NS(query=lambda spec: Read())), rs)
    assert rs.chosen_path == "product_docs" and rs._forced_plan.action == "answer"


def test_a_short_turn_answers_from_the_documentation_read_and_no_plan_is_set(monkeypatch):
    route_returning("product_docs", monkeypatch)
    rs = NS(user_message="how does a workflow start", transcript="", quest_id="", gathered=[], _forced_plan=None, short_turn=NS(enabled=True))
    route(turn(NS(query=lambda spec: Read())), rs)
    assert rs.gathered == [{"kind": "query", "text": "how the product works"}] and rs._forced_plan is None

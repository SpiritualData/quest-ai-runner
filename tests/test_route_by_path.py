"""A live turn asks the selected Route a Request arm for its path first; a documentation path reads the documentation and answers from it, any other path leaves the planner alone."""
from types import SimpleNamespace as NS

import pytest

from quest_ai_runner.intelligence.mind.context_intake.orchestrator_run_begin import RunBeginMixin as Begin
from quest_ai_runner.intelligence.mind.request_router import examples_path


class Emit:
    def status(self, text):
        pass


class Read:
    kind = "query"

    def to_dict(self):
        return {"kind": "query", "text": "how the product works"}


def turn(retrieval):
    return NS(route_to_documentation=Begin.route_to_documentation, retrieval=retrieval, registry=None)


def route_returning(path, monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: None)
    monkeypatch.setattr(examples_path.ExamplesPath, "route", lambda self, request, context=None: {"path": path, "route": "information", "reason": "test"})


def test_a_documentation_path_reads_the_documentation_and_sets_an_answer_plan(monkeypatch):
    route_returning("quest_docs", monkeypatch)
    asked = []
    orch = turn(NS(query=lambda spec: asked.append(spec) or Read()))
    rs = NS(user_message="how does a workflow start", transcript="", gathered=[], _forced_plan=None)
    Begin.route_to_documentation(orch, rs, Emit())
    assert asked == [{"text": "how does a workflow start"}] and rs.chosen_path == "quest_docs"
    assert rs.gathered == [{"kind": "query", "text": "how the product works"}] and rs._forced_plan.action == "answer"


@pytest.mark.parametrize("path", ["account_read", "quick_operation", "direct_reply"])
def test_any_other_path_leaves_the_turn_to_the_planner(path, monkeypatch):
    route_returning(path, monkeypatch)
    orch = turn(NS(query=lambda spec: 1 / 0))
    rs = NS(user_message="x", transcript="", gathered=[], _forced_plan=None)
    Begin.route_to_documentation(orch, rs, Emit())
    assert rs.chosen_path == path and rs._forced_plan is None and rs.gathered == []


def test_a_failure_of_the_arm_leaves_the_turn_to_the_planner(monkeypatch):
    monkeypatch.setattr(examples_path.ExamplesPath, "__init__", lambda self, plumbing, labelled=None, k=8: 1 / 0)
    rs = NS(user_message="x", transcript="", gathered=[], _forced_plan=None)
    Begin.route_to_documentation(turn(None), rs, Emit())
    assert rs._forced_plan is None and not hasattr(rs, "chosen_path")

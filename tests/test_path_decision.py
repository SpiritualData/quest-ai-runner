"""Decision-only path mapping: plan fields to the nine path names, and decide_path with a stand-in turn."""
from types import SimpleNamespace as NS

from quest_ai_runner.intelligence.mind.planner import path_decision as pd


class Registry:
    def __init__(self, acts):
        self.acts = acts

    def get(self, name):
        return NS(mutates=self.acts.get(name, True))


def plan(**kw):
    base = dict(action="answer", reads=[], tool_calls=[], deep_target=None, deferred_deep=None, act_declined=False, asks_first=False, user_intent="ask")
    base.update(kw)
    return NS(**base)


def test_plan_paths():
    reg = Registry({"read_a": False, "read_b": False})
    cases = [
        (plan(action="clarify"), "ask_first"), (plan(action="confirm"), "ask_first"),
        (plan(action="deep"), "external_environment"), (plan(action="deep", deep_target="records"), "quick_operation"),
        (plan(action="deep", deep_target="draft_in_chat"), "direct_reply"),
        (plan(action="tool", tool_calls=[{"name": "read_a"}]), "quick_operation"),
        (plan(action="tool", tool_calls=[{"name": "read_a"}, {"name": "read_b"}]), "account_read"),
        (plan(action="read", reads=[{"web": "q"}]), "web_search"),
        (plan(action="read", reads=[{"grep": "x"}, {"rel_path": "p"}]), "product_docs"),
        (plan(action="read", reads=[{"list_operations": True}]), "account_read"),
        (plan(deferred_deep={"goal": "g"}), "external_environment"), (plan(act_declined=True), "decline"),
        (plan(asks_first=True), "ask_first"), (plan(user_intent="inform"), "no_action"), (plan(), "direct_reply"),
    ]
    for p, want in cases:
        assert pd.plan_path(p, reg)["path"] == want


def test_decide_path_uses_the_plan_and_never_raises(monkeypatch):
    monkeypatch.setenv("ESOI_SELECT_ROUTE_A_REQUEST", "planner_derived")
    orch = NS(provider=NS(call_count=0), tools=None, cfg=NS(muscle_memory_enabled=False, practiced_operations_direct=False),
              reach_verdict=lambda m: {"asks_status": False}, _plan=lambda *a, **k: plan(action="read", reads=[{"web": "q"}]))
    out = pd.decide_path(orch, "x")
    assert out["path"] == "web_search" and out["model_calls"] == 0 and set(out) == {"path", "operation", "reason", "seconds", "model_calls"}
    orch.reach_verdict = lambda m: {"asks_status": True, "asks_change": False}
    assert pd.decide_path(orch, "x")["operation"] == "status_snapshot"
    orch._plan = None
    orch.reach_verdict = lambda m: {}
    assert pd.decide_path(orch, "x")["path"] == "error"


def test_the_selected_one_call_arm_decides_the_path_once_from_the_nearest_labelled_requests(monkeypatch):
    monkeypatch.setenv("ESOI_SELECT_ROUTE_A_REQUEST", "examples_classifier")      # the suite pins the arm that adds no call; this test is about the one that adds one
    from hubofhubs.api import LabelledPaths
    asked = []
    provider = NS(call_count=0, answer=lambda messages, model=None, system=None, **kw: asked.append(messages[0]["content"]) or '{"path": "web_search", "reason": "needs the web"}')
    orch = NS(provider=provider, registry=NS(resolve_tier=lambda tier: tier, resolve_role=lambda role, tier=None: tier or role), get_provider_for_model=lambda model: provider,
              reach_verdict=lambda m: 1 / 0, _plan=lambda *a, **k: 1 / 0)
    words = ["alpha", "beta"]
    labelled = LabelledPaths([{"label": "web_search", "example": "beta beta one"}, {"label": "no_action", "example": "alpha alpha one"}],
                             lambda texts: [[float(t.count(w)) for w in words] for t in texts])
    out = pd.decide_path(orch, "beta beta two", {"labelled": labelled, "facts": "a shared team chat", "before": "an earlier line"})
    asked = [prompt for prompt in asked if "Decide the path" in prompt or "path for this request" in prompt]      # the vague-ending question runs beside it
    assert out["path"] == "web_search" and len(asked) == 1
    assert "Path: web_search" in asked[0] and "Place: a shared team chat" in asked[0] and "Earlier message: an earlier line" in asked[0]

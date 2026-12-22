"""The structure watch bound to an autopilot run: the adapter maps a quest to the hub's digest, items become decision requests, nothing is edited, and no call is made when nothing changed."""
import json
from datetime import datetime, timezone

from quest_ai_runner.intelligence.proactivity import autopilot_structure_watch as binding
from .autopilot_effective import AutopilotPass

NOW = "2026-11-10T09:00:00Z"


class Client:
    def __init__(self):
        self.decisions, self.edits, self.configured = [], [], True

    def list_quest_goals(self, quest_id, **kw):
        return {"period_groups": [{"goals": [{"id": "g1", "name": "Ship the first version", "deadline": "2026-10-01", "completed": False},
                                              {"id": "g2", "name": "Build on it", "deadline": "2026-12-01", "completed": False, "parent_goal_id": ""}]}]}

    def list_experiments(self, quest_id):
        return [{"id": "e1", "status": "running", "reevaluate_time": "2026-11-01", "held_fixed": "plan = a"}]

    def list_investigations(self, quest_id):
        return []

    owners = ["ai1", "u1"]

    def get_quest(self, quest_id):
        return {"quest_id": quest_id, "owner_user_ids": self.owners}

    def own_user_id(self):
        return "ai1"

    def create_decision(self, summary, **kw):
        self.decisions.append((summary, kw))

    def update_goal(self, *a, **k):
        self.edits.append(a)


def ask_for(subject):
    calls = []

    def ask(prompt, tier, cap):
        calls.append((len(prompt), tier, cap))
        return json.dumps({"items": [{"subject": subject, "what": "An experiment is past its reevaluation.", "why_now": "work continues on it", "risk": "choices stay fixed too long",
                                      "severity": "high", "step": "reevaluate", "step_text": "Reevaluate it now."}]})
    ask.calls = calls
    return ask


def test_a_quests_records_map_to_the_hubs_digest_shape():
    c = Client()
    s = binding.structure_of("q1", "outcome", binding.goals_of(c.list_quest_goals("q1")), c.list_experiments("q1"), [], [], NOW)
    assert [m["id"] for m in s["tables"]["milestones"]] == ["g1", "g2"] and s["tables"]["experiments"][0]["reevaluate_time"] == "2026-11-01" and "review" not in s


def test_an_item_is_a_decision_request_and_no_record_is_edited():
    from hubofhubs.body.internal_context.run_store.runs import RunStore
    c, ask = Client(), ask_for("experiments:e1")
    out = binding.watch_quest(c, "q1", now=NOW, store=RunStore(""), ask=ask)
    assert out["called"] and out["filed"] == 1 and len(c.decisions) == 1 and c.edits == []
    assert c.decisions[0][1]["default_on_silence"] == "hold" and c.decisions[0][1]["quest_id"] == "q1" and ask.calls[0][1] in ("best", "strong")


def test_an_item_is_asked_of_the_quests_owner_never_the_runners_own_account_and_not_filed_when_no_person_owns_it():
    from hubofhubs.body.internal_context.run_store.runs import RunStore
    c = Client()
    binding.watch_quest(c, "q1", now=NOW, store=RunStore(""), ask=ask_for("experiments:e1"))
    assert c.decisions[0][1]["assignee_user_id"] == "u1"
    alone = Client()
    alone.owners = ["ai1"]
    out = binding.watch_quest(alone, "q1", now=NOW, store=RunStore(""), ask=ask_for("experiments:e1"))
    assert out["filed"] == 0 and alone.decisions == []


def test_no_call_when_nothing_changed_since_the_last_run_and_none_in_a_dry_run():
    from hubofhubs.body.internal_context.run_store.runs import RunStore
    c, ask, store = Client(), ask_for("experiments:e1"), RunStore("")
    binding.watch_quest(c, "q1", now=NOW, store=store, ask=ask)
    again = binding.watch_quest(c, "q1", now="2026-11-10T10:00:00Z", store=store, ask=ask)
    assert again["called"] is False and again["reason"] == "unchanged" and len(ask.calls) == 1
    assert binding.watch_quest(c, "q1", now=NOW, store=store, ask=ask, dry_run=True)["reason"] == "off" and len(ask.calls) == 1


def test_a_run_at_its_ceiling_makes_no_watch_call_and_the_pass_holds_the_watch():
    from hubofhubs.body.internal_context.run_store.runs import RunStore
    c, ask = Client(), ask_for("experiments:e1")
    out = binding.watch_quest(c, "q1", now=NOW, store=RunStore(""), ask=ask, ceilings={"spent_usd": 9.0, "ceiling_usd": 10.0})
    assert out["called"] is False and out["reason"] == "ceiling" and ask.calls == []
    seen = []
    run = AutopilotPass(c, structure_watch=lambda quest_id, dry: seen.append((quest_id, dry)))
    assert run._structure_watch is not None and seen == []


class Provider:
    """A provider that counts tokens and cost like the real ones (per-call counters read before and after)."""
    def __init__(self):
        self.tokens_in = self.tokens_out = 0
        self.cost_usd = 0.0
        self.models = []

    def answer(self, messages, *, model, **kw):
        self.models.append(model)
        self.tokens_in += 1200
        self.tokens_out += 80
        self.cost_usd += 0.03
        return json.dumps({"items": []})


def test_the_lane_builds_the_watch_by_default_and_a_switch_or_no_provider_leaves_it_off():
    c, p = Client(), Provider()
    assert binding.build_structure_watch(c, p, "") is not None
    assert binding.build_structure_watch(c, p, "", enabled=False) is None and binding.build_structure_watch(c, None, "") is None


class KeyedProvider(Provider):
    """The same counting provider holding a key, so the hub's public choice names a best-tier model for it. Since ca18b36c a lane whose providers hold
    no key and no login fails the watch with the reason (pinned below), so a watch that is meant to make its call needs a provider the hub can choose for."""
    api_key = "test-key"

    @property
    def providers(self):
        return {"anthropic": self}


def test_the_built_watch_asks_by_role_tier_reads_the_calls_usage_and_makes_no_call_in_a_dry_run():
    c, p = Client(), KeyedProvider()
    watch = binding.build_structure_watch(c, p, "", now=lambda: datetime(2026, 11, 10, 9, tzinfo=timezone.utc))
    assert watch("q1", True) is None and p.models == []
    out = watch("q1", False)
    assert out["called"] and out["tokens_in"] == 1200 and out["tokens_out"] == 80 and len(p.models) == 1 and c.edits == []
    assert watch("q1", False)["reason"] == "unchanged" and len(p.models) == 1


def test_the_poller_passes_the_watch_to_both_passes_and_the_config_switch_turns_it_off():
    from quest_ai_runner.body.configuration.config import RunnerConfig
    from quest_ai_runner.consciousness.request_intake.poller import Poller
    from .conftest import StubProvider, StubRetrieval
    def poller(**kw):
        cfg = RunnerConfig(quest_base_url="http://x", quest_api_key="qsk_test", team_id="team1", retrieval=StubRetrieval({}), model_provider=StubProvider(decisions=[]), **kw)
        return Poller(cfg, state_path=None, client=Client())
    on, off = poller(), poller(autopilot_structure_watch=False)
    assert on._structure_watch is not None and on._autopilot._structure_watch is on._structure_watch
    assert off._structure_watch is None and off._autopilot._structure_watch is None


def test_a_login_only_lane_resolves_best_to_the_hubs_best_choice_and_a_lane_with_none_fails_with_the_reason():
    from hubofhubs.api import claude_cli
    from hubofhubs.api import ModelRegistry
    login = claude_cli.ClaudeCliProvider()
    top = ModelRegistry(login).top_models()
    assert top["best"] != top["quality"] and "fable" in top["best"] and ModelRegistry(login).resolve_role("watch-the-structure") == top["best"]
    ask = binding.provider_ask(Provider())      # a provider that is no login and holds no key: the hub names no model for it
    try:
        ask("x", "best", 500)
        raise AssertionError("expected the reason")
    except RuntimeError as error:
        assert "no model is chosen for the best tier" in str(error)


def test_an_abandoned_goal_is_no_milestone_and_an_overdue_date_is_never_filed_as_an_ask():
    from hubofhubs.body.internal_context.run_store.runs import RunStore
    goals = [{"id": "g1", "name": "Create a demo video", "deadline": "2026-04-21", "completed": False, "abandoned": True},
             {"id": "g2", "name": "Build on it", "deadline": "2026-12-01", "completed": False, "parent_goal_id": "g1"}]
    s = binding.structure_of("q1", "outcome", goals, [], [], [], NOW)
    assert [m["id"] for m in s["tables"]["milestones"]] == ["g2"]
    c = Client()
    overdue = {"subject": "milestones:g3", "severity": "high", "step": "restrategize", "what": "target passed.", "why_now": "x", "risk": "y"}
    other = {"subject": "experiments:e1", "severity": "high", "step": "reevaluate", "what": "past due.", "why_now": "x", "risk": "y"}
    assert binding.raise_proposals(c, "q1", [overdue, other]) == 1 and len(c.decisions) == 1 and "past due." in c.decisions[0][0]
    c2 = Client()
    assert binding.raise_proposals(c2, "q1", [overdue]) == 0 and c2.decisions == []


def test_a_passed_milestone_date_worded_as_a_phase_plan_or_a_decision_is_still_upkeep_never_an_ask():
    """Joshua, 25 Nov 2026: the same date upkeep came back as 'set one revised phase plan' and 'close, re-date or drop'."""
    phase = {"subject": "milestones:g4", "severity": "high", "step": "other", "what": "One of eight that share the passed 2026-11-15 target.",
             "why_now": "x", "risk": "y", "step_text": "Review all eight milestones together and set one revised phase plan."}
    decide = {"subject": "milestones:g5", "severity": "high", "step": "reevaluate", "what": "Its 2026-11-15 target has passed.", "why_now": "x", "risk": "y",
              "step_text": "Decide whether to close, re-date or drop this milestone."}
    metric = {"subject": "milestones:g6", "severity": "medium", "step": "add-metric", "what": "No metric measures the registration targets.", "why_now": "x", "risk": "y"}
    c = Client()
    assert binding.raise_proposals(c, "q1", [phase, decide, metric]) == 1 and "registration targets" in c.decisions[0][0]


def test_an_ask_names_goals_by_title_and_shows_no_record_id():
    """Joshua, 25 Nov 2026: "Please don't expect me to understand IDs"."""
    c = Client()
    item = {"subject": "experiments:e1", "severity": "medium", "step": "reevaluate", "what": "Records g1 and goal_ab6500de4690, and 65ad448e-a99e-4116-83a2-39e492b4abe3, wait on it.",
            "why_now": "x", "risk": "y", "step_text": "Reevaluate it."}
    assert binding.raise_proposals(c, "q1", [item]) == 1
    said = c.decisions[0][0]
    assert "goal_ab6500de4690" not in said and "65ad448e" not in said and "wait on it." in said
    assert binding.readable("Waits on g1 (goal_0123456789ab).", {"g1": "Ship the first version"}) == "Waits on g1."
    assert binding.readable("Waits on goal_0123456789ab.", {"goal_0123456789ab": "Ship the first version"}) == 'Waits on "Ship the first version".'


SPEC = {"records": [
    {"recordId": "esr_00000001", "type": "solution", "author": "ai", "fields": {"name": "Post weekly", "purpose": "Reach new readers every week"}, "fieldMeta": {}},
    {"recordId": "esr_00000002", "type": "solution", "author": "user", "fields": {"name": "Write a book"}, "fieldMeta": {"name": {"editedByUser": True}}},
    {"recordId": "esr_00000003", "type": "metric", "author": "ai", "fields": {"name": "New readers", "solution_ids": ["esr_00000001"]}, "fieldMeta": {}},
    {"recordId": "derived:x", "type": "implementation", "derived": True, "fields": {"name": "A placed quest"}, "fieldMeta": {}}]}


def test_the_watch_sees_the_quests_solutions_and_metrics_and_marks_only_the_ais_own():
    s = binding.structure_of("q1", "outcome", [], [], [], [], NOW, SPEC)
    assert [r["solution_id"] for r in s["tables"]["solutions"]] == ["esr_00000001", "esr_00000002"] and s["tables"]["solutions"][0]["metric_ids"] == "esr_00000003"
    assert not s["tables"]["implementations"] and s["review"] == {"solutions:esr_00000001": "ai", "metrics:esr_00000003": "ai"}


def test_a_gap_the_ai_can_close_is_not_asked_of_a_person_and_an_ask_names_the_solution():
    c = Client()
    item = {"severity": "high", "why_now": "x", "risk": "y", "what": "esr_00000002 overlaps esr_00000001.", "subject": "solutions:esr_00000002", "step": "merge", "route": "proposal"}
    items = [dict(item, step="add-metric"), dict(item, route="noted"), item]
    names = binding.record_names(binding.structure_of("q1", "", [], [], [], [], NOW, SPEC))
    assert binding.raise_proposals(c, "q1", items, names) == 1 and '"Write a book" overlaps "Post weekly".' in c.decisions[0][0]

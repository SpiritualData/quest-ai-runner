"""A stop is claimed only with a real decision, and a gap that is only FORM is fixed by one fast-tier call (never a deep run).

Offline: model calls are stubbed.
"""
from types import SimpleNamespace

from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestApiError, QuestClient
from quest_ai_runner.intelligence.mind.delegation import goal_runner_contract as grc
from quest_ai_runner.intelligence.mind.planner import orchestrator_understanding as ou
from quest_ai_runner.intelligence.mind.planner.orchestrator_understanding import UnderstandingMixin
from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report as kpi
from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import role_of


def test_none_is_not_a_decision_id():
    assert grc.extract_escalation_id("done\nQAR-ESCALATED: none") is None
    assert grc.extract_escalation_id("QAR-ESCALATED: None") is None
    assert grc.extract_escalation_id("QAR-ESCALATED: dec_1234") == "dec_1234"
    assert grc.is_placeholder_decision_id("null") and not grc.is_placeholder_decision_id("dec_1234")


def test_a_decision_quest_has_no_record_of_is_not_an_open_decision():
    sink = SimpleNamespace(decision_exists=lambda d: d != "dec_gone")
    orch = SimpleNamespace(escalation=sink)
    real = lambda raw: UnderstandingMixin.real_decision_id(orch, raw)
    assert real("none") is None and real(None) is None and real("dec_gone") is None
    assert real("dec_ok1") == "dec_ok1"
    unknown = SimpleNamespace(escalation=SimpleNamespace(decision_exists=lambda d: None))
    assert UnderstandingMixin.real_decision_id(unknown, "dec_x1") == "dec_x1"      # cannot tell: the id stands


def test_decision_exists_is_false_only_on_a_404():
    client = QuestClient("https://quest.example", "k", team_id="team_1")
    def request(status):
        def fake(method, path, **kw):
            if status == 200:
                return {"decision_id": "dec_1"}
            raise QuestApiError("x", status=status)
        return fake
    for status, expected in ((200, True), (404, False), (500, None)):
        client._request = request(status)
        assert client.decision_exists("dec_1") is expected


class Orch:
    FORM_FIX_MIN_KEEP = UnderstandingMixin.FORM_FIX_MIN_KEEP
    registry = SimpleNamespace(resolve_role=lambda call: "fast-model")
    get_provider_for_model = staticmethod(lambda model: "provider")


def test_form_fix_is_one_fast_call_and_returns_the_fixed_text(monkeypatch):
    calls = []
    original = "The work is done. " * 20
    def fake(provider, messages, **kw):
        calls.append(kw["model"])
        return original + "\n\nKPI REPORT\n{\"values\": [{\"name\": \"Replies\", \"value\": 3, \"blocker\": \"\"}]}\nEND KPI REPORT"
    monkeypatch.setattr(ou, "answer_with_reasoning", fake)
    brief = "## KPIs\nEnd your output with the block.\nKPI REPORT"
    fixed = UnderstandingMixin.fix_result_form(Orch, original, gap="the KPI REPORT block is missing", brief=brief)
    assert kpi.parse_report(fixed)["values"][0]["value"] == 3 and calls == ["fast-model"]


def test_form_fix_that_drops_the_work_or_still_lacks_the_block_is_refused(monkeypatch):
    original = "The work is done. " * 20
    monkeypatch.setattr(ou, "answer_with_reasoning", lambda *a, **k: "short")
    assert UnderstandingMixin.fix_result_form(Orch, original, gap="reorder the sections") is None
    monkeypatch.setattr(ou, "answer_with_reasoning", lambda *a, **k: original)
    assert UnderstandingMixin.fix_result_form(Orch, original, gap="KPI block missing", brief="## KPIs\nKPI REPORT") is None
    def boom(*a, **k):
        raise RuntimeError("down")
    monkeypatch.setattr(ou, "answer_with_reasoning", boom)
    assert UnderstandingMixin.fix_result_form(Orch, original, gap="reorder") is None


def test_the_form_fix_call_has_a_fast_role():
    from hubofhubs.api import role_tiers
    assert role_tiers.tier_for(role_of("fix-result-form.rewrite")) == "fast"

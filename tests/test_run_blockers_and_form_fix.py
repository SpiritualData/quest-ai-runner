"""A stop is claimed only with a real decision, and a gap that is only FORM is fixed by one fast-tier call (never a deep run).

Offline: model calls are stubbed.
"""
from types import SimpleNamespace

from quest_ai_runner.intelligence.critical_thinking.goal_completion import result_form
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestApiError, QuestClient
from quest_ai_runner.body.configuration import deep_settings as grc
from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report as kpi
from quest_ai_runner.world.model_plumbing.model_tier_chooser.call_roles import role_of


def test_no_marker_is_parsed_from_worker_text():
    assert grc.goal_settings().escalation_marker == ""
    assert not hasattr(grc, "extract_escalation_id") and not hasattr(grc, "ESCALATION_MARKER")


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
    registry = SimpleNamespace(resolve_role=lambda call: "fast-model")
    get_provider_for_model = staticmethod(lambda model: "provider")


def test_the_form_fix_call_has_a_fast_role():
    from hubofhubs.api import role_tiers
    assert role_tiers.tier_for(role_of("fix-result-form.rewrite")) == "fast"

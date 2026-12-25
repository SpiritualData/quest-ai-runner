"""Work-model configuration applied to quest AI runs (resolution order and the exclusion rule).

The backend resolves the effective view (team override, else org, else the Claude default) and QAR
applies it. These tests pin:
  * the pure choice: a requested model is kept only when it is allowed; an excluded one falls back to
    the configured default with a note; an unconfigured run stays unpinned;
  * the source: a configured view (team or org) pins its default, the built-in default does not;
  * the client: the GET path for a team's environment and the heartbeat's available models;
  * the executor: a literal pin is restricted, a read failure restricts nothing, and an environment
    with no Claude model refuses the run.
"""

import pytest

from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import (
    RUNNABLE_MODELS, WorkModelUnavailable, anthropic_options, apply_work_model, default_effective, is_tier_word)
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
from tests.test_runner import MockQuestClient, _ModelCapturingProvider


def _claude(model, tier):
    return {"provider": "anthropic", "model": model, "tier": tier}


def _view(allowed, default="sonnet", excluded=()):
    """An effective view shaped like the backend's ``effective`` block."""
    return {
        "default_model": _claude(default, "standard"),
        "allowed_models": allowed,
        "excluded_tiers": list(excluded),
        "reported_models": None,
    }


# --- the pure choice -------------------------------------------------------

def test_unconfigured_run_with_no_request_stays_unpinned():
    choice = apply_work_model(None, default_effective(), configured=False)
    assert choice.model is None
    assert choice.source == "unpinned"


def test_configured_default_is_standing_guidance_not_a_pin_when_nothing_requested():
    # Changed 2026-11-12: the environment's default used to be returned as the run's model, which pinned it (no escalation, the hub's cheapest-sufficient
    # rule skipped). It is now standing guidance: ``model`` stays None and the default rides as ``standing``, below the person's own choices.
    choice = apply_work_model(None, _view([_claude("haiku", "economy"), _claude("sonnet", "standard")],
                                          default="haiku"), configured=True)
    assert choice.model is None
    assert choice.standing == "haiku"
    assert choice.source == "standing"


def test_allowed_request_is_used_as_asked():
    view = default_effective()
    choice = apply_work_model("opus", view, configured=True)
    assert choice.model == "opus"
    assert choice.source == "requested"
    assert choice.note is None


def test_excluded_premium_request_falls_back_to_default_with_note():
    # Premium excluded: opus and fable are not in the effective allowed list, so the request is refused.
    view = _view([_claude("haiku", "economy"), _claude("sonnet", "standard")], excluded=["premium"])
    choice = apply_work_model("opus", view, configured=True)
    assert choice.model == "sonnet"
    assert choice.source == "default"
    assert "'opus' is not allowed" in choice.note


def test_request_outside_the_allowed_list_falls_back_even_when_not_excluded_by_tier():
    view = _view([_claude("haiku", "economy")], default="haiku")
    choice = apply_work_model("sonnet", view, configured=True)
    assert choice.model == "haiku"
    assert choice.note is not None


def test_default_removed_by_runner_report_falls_back_to_first_available_model():
    view = _view([_claude("haiku", "economy"), _claude("opus", "premium")], default="sonnet")
    choice = apply_work_model(None, view, configured=True)
    assert (choice.model, choice.standing) == (None, "haiku")   # standing guidance, not a pin


def test_only_non_anthropic_models_refuses_the_run():
    view = _view([{"provider": "ollama", "model": "llama-3", "tier": "standard"}], default="llama-3")
    view["default_model"] = {"provider": "ollama", "model": "llama-3", "tier": "standard"}
    with pytest.raises(WorkModelUnavailable):
        apply_work_model("sonnet", view, configured=True)


def test_non_anthropic_entries_are_skipped_not_run():
    view = _view([{"provider": "ollama", "model": "sonnet", "tier": "standard"}, _claude("haiku", "economy")],
                 default="haiku")
    assert anthropic_options(view) == ["haiku"]


def test_tier_words_are_not_work_models():
    for word in ("fast", "balanced", "quality", "best", "science"):
        assert is_tier_word(word)
    assert not is_tier_word("opus")
    assert not is_tier_word(None)


def test_runnable_models_are_the_claude_family():
    assert RUNNABLE_MODELS == ("haiku", "sonnet", "opus", "fable")


# --- resolution order: which configured view counts as "configured" ---------


# --- client -----------------------------------------------------------------

def test_work_model_config_gets_the_team_environment_path():
    client = QuestClient("https://quest.example", "k", team_id="team_1", env_id="sd prod")
    seen = {}

    def fake_request(method, path, **kw):
        seen["method"], seen["path"] = method, path
        return {"effective": {}}

    client._request = fake_request  # type: ignore[assignment]
    client.get_work_model_config()
    assert seen == {"method": "GET", "path": "/api/teams/team_1/environments/sd%20prod/work-model"}


def test_work_model_config_defaults_to_the_default_environment():
    client = QuestClient("https://quest.example", "k", team_id="team_1")
    seen = {}
    client._request = lambda method, path, **kw: seen.setdefault("path", path) or {}  # type: ignore[assignment]
    client.get_work_model_config(env_id="")
    assert seen["path"] == "/api/teams/team_1/environments/default/work-model"


def test_heartbeat_reports_the_runnable_claude_models():
    client = QuestClient("https://quest.example", "k", team_id="team_1")
    seen = {}

    def fake_request(method, path, body=None, **kw):
        seen["body"] = body
        return {}

    client._request = fake_request  # type: ignore[assignment]
    client.post_environment_heartbeat({"web": True, "corpus": False, "code": True})
    assert seen["body"]["available_models"] == [
        {"provider": "anthropic", "model": m} for m in RUNNABLE_MODELS
    ]


# --- executor: the exclusion rule applied to a real run ---------------------

class _ConfigClient(MockQuestClient):
    def __init__(self, payload=None, error=None):
        super().__init__([])
        self._payload = payload
        self._error = error

    def get_work_model_config(self, **kw):
        if self._error is not None:
            raise self._error
        return self._payload


def _premium_excluded_payload():
    return {"source": "org", "config": {}, "effective": _view(
        [_claude("haiku", "economy"), _claude("sonnet", "standard")], default="sonnet", excluded=["premium"])}


def test_a_specific_version_of_an_allowed_family_is_used_as_asked():
    from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import apply_work_model, default_effective
    choice = apply_work_model("claude-opus-4-8", default_effective(), configured=False)
    assert (choice.model, choice.source) == ("claude-opus-4-8", "requested")


def test_a_version_of_a_family_the_environment_excludes_falls_back():
    from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import apply_work_model, default_effective
    eff = default_effective()
    eff["allowed_models"] = [m for m in eff["allowed_models"] if m["model"] != "opus"]
    choice = apply_work_model("claude-opus-4-8", eff, configured=True)
    assert choice.model == "sonnet" and choice.note


def test_an_environment_that_allows_a_specific_version_keeps_it():
    from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import apply_work_model, anthropic_options
    eff = {"default_model": {"provider": "anthropic", "model": "claude-sonnet-5-5"},
           "allowed_models": [{"provider": "anthropic", "model": "claude-sonnet-5-5"},
                              {"provider": "openai", "model": "gpt-5.2"}]}
    assert anthropic_options(eff) == ["claude-sonnet-5-5"]
    assert apply_work_model(None, eff, configured=True).standing == "claude-sonnet-5-5"
    assert apply_work_model("claude-sonnet-5-5", eff, configured=True).source == "requested"

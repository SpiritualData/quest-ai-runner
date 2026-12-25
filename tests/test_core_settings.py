"""Core's tunables come from CoreSettings, resolved by the config layer (structure rule S13)."""
from quest_ai_runner.body.configuration.config_core_settings import core_settings_from_env
from quest_ai_runner.intelligence.critical_thinking.goal_completion.verify_view import verify_context_max_chars
from quest_ai_runner.body.configuration.runtime_settings import CoreSettings, core_settings, install_core_settings, process_environment


def test_defaults_match_the_old_environment_defaults():
    s = core_settings_from_env({})
    assert s == CoreSettings()
    assert (s.read_op_timeout_seconds, s.context_assembly_timeout_seconds, s.verify_context_max_chars) == (60.0, 30.0, 24000)
    assert s.deep_review_interval_seconds == 300.0 and s.deep_timeout_seconds is None


def test_bad_and_non_positive_values_fall_back():
    s = core_settings_from_env({"QAR_READ_OP_TIMEOUT_SECONDS": "oops", "QAR_QUEST_JUDGE_TIMEOUT_SECONDS": "-3",
                                "QAR_VERIFY_CONTEXT_MAX_CHARS": "0", "QAR_DEEP_PROMPT_TOKEN_BUDGET": "x",
                                "QAR_DEEP_REVIEW_INTERVAL_SECONDS": "0", "QAR_NOTE_FLOOR_RELEVANCE_GATED": "off"})
    assert s.read_op_timeout_seconds == 60.0 and s.quest_judge_timeout_seconds == 8.0
    assert s.verify_context_max_chars == 24000 and s.deep_prompt_token_budget is None
    assert s.deep_review_interval_seconds is None and s.note_floor_relevance_gated is False

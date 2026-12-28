"""QAR's settings for the hub's delegated agent sessions, stated once as data.

The runners, the prompt composition and the session lookups are the hub's (``hubofhubs.api``); they read no environment and no QAR module. What QAR
adds is here: the ``QAR_*`` names, the settings built from QAR's own configuration (``goal_settings``: timeouts and launch flags, no escalation marker,
the usage-limit state, the prompt budget, the standing instructions, the requester and autopilot environment), registered with the hub
(``register_deep_settings``, called when ``quest_ai_runner`` is imported) so every runner uses them when none is passed.
"""
from __future__ import annotations

from typing import Any, Callable, Optional

from hubofhubs.api import GoalSettings, run_goal_accepts, set_cli_model_translator, set_default_goal_settings

from quest_ai_runner.body.configuration.runtime_settings import core_settings, process_environment
from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import apply_autopilot_env, apply_changes_ask_env
from hubofhubs.api import prompt_budget
from quest_ai_runner.consciousness.request_intake.requester import apply_requester_env
from quest_ai_runner.self.integrity.prompts import standing_instructions
from hubofhubs.api import usage_limit
from quest_ai_runner.world.model_plumbing.model_tier_chooser.deep_model_selection import sub_agent_environment

QAR_DEEP_REVIEW_INTERVAL_SECONDS_ENV_VAR = "QAR_DEEP_REVIEW_INTERVAL_SECONDS"
QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR = "QAR_DEEP_TIMEOUT_SECONDS"

# The environment name that carries a run's id into the worker's shell, so a tool call that forgets ``--run`` still lands on
# this run's record (its metric result, its tool-call ledger).
RUN_ID_ENV_VAR = "QAR_TOOL_RUN_ID"


def goal_settings() -> GoalSettings:
    """The hub's goal settings, built from the settings in force right now (the environment-backed ``core_settings``)."""
    settings = core_settings()
    return GoalSettings(
        deep_timeout_seconds=settings.deep_timeout_seconds,
        deep_review_interval_seconds=settings.deep_review_interval_seconds,
        deep_launch=settings.deep_launch,
        claude_config_dir=settings.claude_config_dir,
        escalation_marker="",     # no marker line: a worker's ask is found by structure (run_asks.py), never by parsing its text
        run_id_env=RUN_ID_ENV_VAR,
        standing_instructions=lambda: standing_instructions.load_standing_instructions(),
        apply_requester=lambda env, user_id: apply_changes_ask_env(apply_autopilot_env(apply_requester_env(env, user_id))),  # and the autopilot whose run it is (its asks name it), and whether changes wait
        environment=lambda: sub_agent_environment(process_environment()),
        usage_limits=usage_limit,
        prompt_budget=prompt_budget,
    )


def register_deep_settings(model_translator: Optional[Callable[[Optional[str]], Optional[str]]] = None) -> None:
    """Hand the hub QAR's settings (read on every use) and, when given, the translator of model ids the Claude Code CLI accepts."""
    set_default_goal_settings(goal_settings)
    prompt_budget.set_configured_budget(lambda: core_settings().deep_prompt_token_budget)     # QAR_DEEP_PROMPT_TOKEN_BUDGET, read on every resolve
    if model_translator is not None:
        set_cli_model_translator(model_translator)


def run_goal_accepts_context_preamble(runner: Any) -> bool:
    return run_goal_accepts(runner, "context_preamble")

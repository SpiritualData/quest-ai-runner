"""The reference deep runner QAR selects, the hub's one-shot Claude Code runner under the name the hub gives it (``subprocess_goal_runner``).

Nothing is added: QAR's settings are registered with the hub once (``body/configuration/deep_settings.register_deep_settings``), so the hub's runner already
runs with them. The class is declared here only because QAR's record of ``delegate-work-to-agent-sessions`` selects this arm and a selected arm is
declared in the solution's own scope. The other arms (``stream_json_goal_runner``, ``acp_deep_runner``, the loop runners) are the hub's own.
"""
from __future__ import annotations

from esoi import implementation
from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner as HubSubprocessGoalRunner


@implementation("delegate-work-to-agent-sessions", "subprocess_goal_runner")
class SubprocessGoalRunner(HubSubprocessGoalRunner):
    """The hub's one-shot Claude Code runner, selected by QAR."""

    config_class = SubprocessConfig

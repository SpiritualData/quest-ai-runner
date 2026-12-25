"""A finished background task's chat report has a fixed two-part shape.

``synthesize_task_report`` is what the executor posts into the chat that asked for the work. It must
tell the person what was done and give numbered steps they can follow to test it, add "Still open"
only when something is unfinished, forbid em dashes, and still hand the model only the run's real
RESULT to ground on. The interactive after-deep reply keeps its own prompt.
"""
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import SYNTHESIZE_AFTER_DEEP_PROMPT, SYNTHESIZE_TASK_REPORT_PROMPT
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider, StubRetrieval


def test_task_report_prompt_has_both_parts_and_forbids_em_dashes():
    assert "What was done:" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "How to test, step by step:" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "Still open:" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "ONLY when" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "Never use an em dash" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "—" not in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "Numbered steps" in SYNTHESIZE_TASK_REPORT_PROMPT
    # Steps are grounded in the result, never an invented UI path.
    assert "Ground every step in" in SYNTHESIZE_TASK_REPORT_PROMPT
    assert "NEVER invent screens" in SYNTHESIZE_TASK_REPORT_PROMPT

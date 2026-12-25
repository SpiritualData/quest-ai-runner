"""The one public surface of Quest AI Runner for a host application (the Quest backend): import from here, never from a module path.

``run`` is the front door: ``quest_ai_runner.run("<id>", input)`` runs any solution by its id and ``quest_ai_runner.run(Interface)`` returns its typed
handle, for QAR's own solutions and for every hub solution beneath them (the entry of each solution is the one its interface declares with
``@solution``). The names below are what the host builds against where it has to implement a port, read a constant or hold a value object, grouped
by the solution whose interface they belong to. A name is listed only while a consumer outside this repository imports it; it is never underscore-
prefixed, and nothing here probes a runner or a provider for what it can do: the interface is the contract. Hub names (``DeepResult``,
``AssembledContext`` and the rest) come from ``hubofhubs.api``, not from here.
"""
import importlib

from quest_ai_runner import run

# Front door: one line for any solution (``run("<id>", input)`` or ``run(Interface)``), the hub's and QAR's own
from quest_ai_runner.self.assembler.resolve import names, register, resolve

# Request intake (consciousness/request_intake): queued tasks, the lane's poller and the bridge to async code
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
from quest_ai_runner.consciousness.request_intake.poller import Poller
from quest_ai_runner.consciousness.request_intake.async_bridge import run_coro_sync, run_detached
from quest_ai_runner.consciousness.request_intake.chat_turn import Chat, Models, answer_chat, one_request_flow_selected
from quest_ai_runner.body.hands.system_operations.entries import Held
from quest_ai_runner.body.hands.system_operations.quest_operations import Means, carry_out_approved
from quest_ai_runner.body.hands.system_operations.cards import run_step_of
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink

# Judgment calls: the human escalation channel and the staged-plan hand-off a host implements
from quest_ai_runner.self.interface import EscalationSinkBase
from quest_ai_runner.consciousness.judgment_calls.interface import StagedPlanRunner

# Representatives and Feedback learning: the verbatim feedback ledger and its states
from hubofhubs.api import ACCEPTED, AWAITING_ACCEPTANCE, AWAITING_ANSWER, BLOCKED, DECLINED, DONE, FeedbackItem, FeedbackLedger, IN_FORCE, IN_PROGRESS, KIND_CONTEXT, KIND_QUESTION, KIND_REQUEST, KIND_STANDING, KIND_UNKNOWN, NEEDS_REAPPLYING, NOTED, OPEN, OPEN_STATES, PARTIALLY_APPLIED, SUPERSEDED, guidance_writer_for, open_items_block, record_run_account

# ESOI Application (apply-changes-to-esoi-specifications): the name of the arm that edits a quest's own specification through Quest (a host selects it with ``arms`` and passes its Quest client in ``options``)
from quest_ai_runner.intelligence.critical_thinking.esoi_application.quest_spec_edit import QUEST_SPEC_RECORDS

# Quest account access (body/internal_context/quest): the Quest API as the system's own data
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient, QuestApiError
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import DECISION_KIND_RE
from quest_ai_runner.body.intake_sources.context_sources_quest import MAX_AWAITING_ACTION
from quest_ai_runner.body.internal_context.adapters_values import Escalation
from quest_ai_runner.body.internal_context.quest.logged_days import counts_as_done, logged_days_line
from quest_ai_runner.body.internal_context.interface import OwnUpdates

# Internal Context: the retrieval sources a host composes
from quest_ai_runner.body.internal_context.quest.cached_db_adapter import CachedDbAdapter
from hubofhubs.api import CompositeRetrievalAdapter  # the hub's; see HUB_NAMES_KEPT_FOR_THE_HOST
from quest_ai_runner.world.tools.file_reading.files_adapter import FilesAdapter
# The Drive, Chat-token and remote-file readers moved to the hub on 2026-12-21 (``hubofhubs.api``). They stay importable from here until
# quest-backend imports them from ``hubofhubs.api`` itself; ``HUB_NAMES_KEPT_FOR_THE_HOST`` is that list, and the public-names test allows
# exactly these.
from hubofhubs.api import DEFAULT_DRIVE_SCOPES, GoogleDriveAdapter, MAX_RESPONSE_BYTES, RemoteFilesAdapter, parse_drive_url, service_account_token_provider

HUB_NAMES_KEPT_FOR_THE_HOST = (
    "CombinedBackground", "CompositeRetrievalAdapter", "CorpusBackground", "DEFAULT_DRIVE_SCOPES", "FeedbackItem", "FeedbackLedger",
    "DigestSourceGroup", "DigestUnit", "FilePathwayLog", "GoogleDriveAdapter", "GuidanceCard", "GuidanceProviderBase", "ModelRegistry", "LanguageBaseline", "LexiconTerm", "MAX_RESPONSE_BYTES", "Pattern", "PathwayLog", "Prediction", "RemoteFilesAdapter",
    "build_personal_lexicon", "chips_for_now", "extract_features", "guidance_writer_for", "lexicon_term_strings", "open_items_block",
    "parse_drive_url", "parse_refresh_response", "record_run_account", "service_account_token_provider", "terms_within_budget",
    "turn_teaches_new_facts")

# Card Store: where cards live and how they are scoped and embedded
from quest_ai_runner.body.internal_context.card_store.file_context_store import FileContextStore
from quest_ai_runner.body.internal_context.card_store.qdrant_card_repository import QdrantCardRepository, QdrantCardVectorStore, scope_point_id
from quest_ai_runner.body.internal_context.card_store.qdrant_vector_store import QdrantVectorStore, make_voyage_embedder, voyage_embedder_id
from quest_ai_runner.body.internal_context.card_store.quest_api_card_repository import (
    QuestApiCardRepository, quest_card_settings_from_env, select_card_scope)
from quest_ai_runner.body.internal_context.card_store.vector_scopes import CARD_SEED_SCOPE

# Context Retriever (retrieve-context-within-a-token-budget): the assemblers and the personal lexicon behind them
from quest_ai_runner.intelligence.subconscious.context_retriever.claude_conversations_adapter import ClaudeConversationsAdapter
from quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler import HybridContextAssembler
from quest_ai_runner.intelligence.subconscious.context_retriever.vector_context_assembler import VectorContextAssembler
from quest_ai_runner.body.configuration.config import resolve_context_assembler
from hubofhubs.api import turn_teaches_new_facts
from hubofhubs.api import CombinedBackground, CorpusBackground, LanguageBaseline, LexiconTerm, build_personal_lexicon, lexicon_term_strings, terms_within_budget

# Digest Records For A Need (digest-records-for-a-need): the records a need is read from by the selected arm; a host builds them, ``run`` reads them
from hubofhubs.api import digest_by_need as hub_digest_by_need
DigestSourceGroup, DigestUnit = hub_digest_by_need.SourceGroup, hub_digest_by_need.Unit

# Intuition (persist-predictions): the anticipation engine's learner, patterns and predictions
from quest_ai_runner.intelligence.subconscious.intuition.anticipation import (
    Anticipator, CONF_FLOOR, Pattern, Prediction, assemble_with_scope_tags, bundle_is_cross_quest_mixed, bundle_scope_tags, chips_for_now,
    extract_features, parse_refresh_response, pattern_from_dict, prediction_from_dict)

# Long-Term Memory (recall-recent-context): the scoped recent-context store
from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import (
    FileRecentContextStore, GLOBAL_SCOPE_KEY, conv_scope_key, quest_scope_key)

# Objectives (hold-the-intents): quests and goals as live objectives
from quest_ai_runner.intelligence.higher_mind.objectives.quest_field_instructions import ITEM_INSTRUCTIONS, field_instructions_text
from quest_ai_runner.intelligence.higher_mind.objectives.quest_judge import JUDGE_WINDOW, clip_text
# Place on a quest: the host hands the function that places a message on one of the person's quests (its standard function) to the orchestrator as ``quest_placement``
from quest_ai_runner.intelligence.higher_mind.objectives.place_on_a_quest.quest_placement import HostFunction
# What is next on quests: the host hands over what Quest holds (``run(QuestNext).next(holdings, history)``); ``offers_in_order`` lists the solutions of My integrated self to take on
from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests.interface import QuestNext
from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests.quest_situation import offers_in_order

# Guidance: use-case instructions a host supplies
from hubofhubs.api import GuidanceCard
from quest_ai_runner.intelligence.higher_mind.guidance.guidance_card_manager import GuidanceCardManager
from hubofhubs.api import GuidanceProviderBase

# Mind: the request loop's settings and result. The loop itself (``Orchestrator``, ``RecipeStore``, the names in ``REQUEST_LOOP``) is imported when a host
# first asks for it, so a host on the request flow never loads it
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig, OrchestratorResult, TurnWithdrawn
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import (
    DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION, FUTURE_CONTEXT_DELIMITER, MODE_RELEASE_PROMPT, MODE_RELEASE_TOOL, QUEST_DATA_WRITE_SURFACE_INSTRUCTION)
from quest_ai_runner.intelligence.subconscious.context_retriever.card_store import card_update_store
from quest_ai_runner.world.tools.worker_result import future_context_channel
from quest_ai_runner.world.tools.worker_result import deep_future_context, normalize_future_context
from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake.inbox import InMemoryInbox

# Response Quality: what a reply may and may not carry
from quest_ai_runner.intelligence.critical_thinking.response_quality.scaffolding import (
    sanitize_user_text, strip_future_context)

# Prompts: the layered prompt a host composes
from quest_ai_runner.self.integrity.prompts.prompt_layers import compose_layers

# Model Plumbing: tiers and the Claude Code provider
from hubofhubs.api import ModelRegistry, LEGACY_TIER_ALIASES
from hubofhubs.api import model_registry as _hub_model_registry
TIERS = _hub_model_registry.TIERS
from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import TIER_WORDS, RUNNABLE_MODELS
from quest_ai_runner.world.model_plumbing.vendor_model_caller.claude_cli_provider import ClaudeCliProvider

# Tools and Web Search: the tool registry and the web readers
from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolResult, ToolSpec
from quest_ai_runner.world.tools.tools_status import ToolStatus
# The milestone flow's tools over a host's own Quest client, and the shapes a host's client and metric reader return
from quest_ai_runner.body.hands.quest_operations.tools_milestone_flow import milestone_flow_tools
# The workflow tools over a host's own Quest client (list first; create reports an existing workflow as already there)
from quest_ai_runner.body.hands.quest_operations.tools_quest_apply import apply_card_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_words import take_in_words_spec
from quest_ai_runner.intelligence.higher_mind.objectives.take_in_words import take_in_words
from quest_ai_runner.body.hands.quest_operations.tools_quest_experiments import (
    create_quest_experiment_spec, delete_quest_experiment_spec, find_quest_experiments_spec, update_quest_experiment_spec)
from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import (
    add_quest_note_spec, create_decision_spec, find_quest_spec, list_asks_spec, list_open_decisions_spec, list_quest_notes_spec, update_goal_spec)
from quest_ai_runner.consciousness.judgment_calls.ask_policy import record_turn_ask
from quest_ai_runner.body.hands.quest_operations.tools_quest_workflows import create_quest_workflow_spec, list_quest_workflows_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_outcomes import list_quest_outcomes_spec
from quest_ai_runner.intelligence.critical_thinking.metric_translation.tools_metric_values import get_metric_card_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_work import assign_goal_spec, complete_goal_spec, delete_quest_goal_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import create_quest_goal_spec, create_quest_habit_spec, quest_fields_tool
from quest_ai_runner.body.hands.quest_operations.tools_quest_records import record_tool_specs
from quest_ai_runner.body.muscle_memory.practiced_actions import (
    cancel_item as practiced_cancel, correct_item as practiced_correct, run_waiting as practiced_run, undo_item as practiced_undo, view_of as practiced_view)
from quest_ai_runner.body.muscle_memory.practiced_outcomes import counts as practiced_counts
from quest_ai_runner.body.hands.quest_operations.tools_quest_schedule import get_schedule_spec
# The investigation tools over a host's own Quest client (look into a question through the hub's Learning solution and record it on the quest)
from quest_ai_runner.body.hands.quest_operations.tools_quest_investigations import (
    find_earlier_investigations_spec, investigate_for_quest_spec, mark_investigation_item_spec)
from quest_ai_runner.world.tools.placeholder_guard import placeholder_reason
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestWriteError, WriteResult
from quest_ai_runner.intelligence.critical_thinking.esoi_application.tools_metric_source import MetricSourceError, checked_reading
from quest_ai_runner.world.tools.web_search.private_link_web import PrivateLinkWebResearch
from quest_ai_runner.world.science.research_memory import RecordedWebResearch, ResearchMemory, choose_solution
from quest_ai_runner.world.tools.web_search.web_research import build_web_research_from_env

# Proactivity (gate-an-autopilot-pass): the markers autopilot tasks carry, read back by the host
from quest_ai_runner.intelligence.proactivity.autopilot_defaults import (
    AUTOPILOT_PASS_KIND, AUTOPILOT_WORK_KIND, BUNDLED_DEFAULT_PERSONA_INSTRUCTIONS, BUNDLED_DEFAULT_QUEST_INSTRUCTIONS, PROPOSAL_TEXT_PREFIX)

# Proactivity (quest-ai-latest): whether Quest AI should take a new look at a quest now and what to look into first
from quest_ai_runner.intelligence.proactivity.quest_ai_latest import KIND_ORDER as QUEST_AI_LATEST_KIND_ORDER, next_look as quest_ai_latest_next_look

# Investigate (the shared finding writer): what a finding rests on, in plain words, the one wording every place that shows a finding uses
from quest_ai_runner.world.science.investigate import evidence_line, finding_evidence

# Muscle Memory (answer-requests-with-practiced-operations): QAR's default declaration of Quest's standard tools, for a host that extends it
from quest_ai_runner.body.muscle_memory.standard_operations import default_practiced_operations
# Neural Pathways (offer-steps-that-similar-requests-needed): the log a host implements to keep a person's turns, and the file arm. Both are the
# hub's own objects (hubofhubs.api), re-exported under these names because the host (quest-backend's MongoPathwayLog)
# imports them from here, never from the hub directly.
from hubofhubs.api import PathwayLog, FilePathwayLog

REQUEST_LOOP = {
    "Orchestrator": "quest_ai_runner.intelligence.mind.orchestrator",
    "DEFERRED_RUNNER_KEY": "quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool",
    "apply_quest_data_ladder_guard": "quest_ai_runner.intelligence.mind.planner.orchestrator_decisions",
    "unconfirmed_no_change_text": "quest_ai_runner.intelligence.mind.response_writer.orchestrator_text",
    "RecipeStore": "quest_ai_runner.intelligence.mind.planner.recipes",
}


def __getattr__(name):
    """A name of ``REQUEST_LOOP``, imported on first use."""
    if name not in REQUEST_LOOP:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(importlib.import_module(REQUEST_LOOP[name]), name)


__all__ = [
    "apply_card_spec", "take_in_words", "take_in_words_spec",
    "FilePathwayLog",
    "PathwayLog",
    "default_practiced_operations",
    "evidence_line",
    "finding_evidence",
    "QUEST_AI_LATEST_KIND_ORDER",
    "quest_ai_latest_next_look",
    "ACCEPTED",
    "AUTOPILOT_PASS_KIND",
    "AUTOPILOT_WORK_KIND",
    "AWAITING_ACCEPTANCE",
    "AWAITING_ANSWER",
    "Anticipator",
    "BLOCKED",
    "BUNDLED_DEFAULT_PERSONA_INSTRUCTIONS",
    "BUNDLED_DEFAULT_QUEST_INSTRUCTIONS",
    "CARD_SEED_SCOPE",
    "CONF_FLOOR",
    "CachedDbAdapter",
    "ClaudeCliProvider",
    "ClaudeConversationsAdapter",
    "CombinedBackground",
    "CompositeRetrievalAdapter",
    "CorpusBackground",
    "DECISION_KIND_RE",
    "DECLINED",
    "DEFAULT_DRIVE_SCOPES",
    "DEEP_FUTURE_CONTEXT_FIELD_INSTRUCTION",
    "DEFERRED_RUNNER_KEY",
    "DONE",
    "DigestSourceGroup",
    "DigestUnit",
    "Escalation",
    "EscalationSinkBase",
    "FUTURE_CONTEXT_DELIMITER",
    "FeedbackItem",
    "FeedbackLedger",
    "FileContextStore",
    "FileRecentContextStore",
    "FilesAdapter",
    "GLOBAL_SCOPE_KEY",
    "GoogleDriveAdapter",
    "GuidanceCard",
    "GuidanceCardManager",
    "GuidanceProviderBase",
    "HostFunction",
    "offers_in_order",
    "QuestNext",
    "HybridContextAssembler",
    "IN_FORCE",
    "IN_PROGRESS",
    "ITEM_INSTRUCTIONS",
    "Chat",
    "Means",
    "Models",
    "answer_chat",
    "one_request_flow_selected",
    "InMemoryInbox",
    "JUDGE_WINDOW",
    "KIND_CONTEXT",
    "KIND_QUESTION",
    "KIND_REQUEST",
    "KIND_STANDING",
    "KIND_UNKNOWN",
    "LEGACY_TIER_ALIASES",
    "LanguageBaseline",
    "LexiconTerm",
    "MAX_AWAITING_ACTION",
    "MAX_RESPONSE_BYTES",
    "MODE_RELEASE_PROMPT",
    "MODE_RELEASE_TOOL",
    "ModelRegistry",
    "NEEDS_REAPPLYING",
    "NOTED",
    "OPEN",
    "OPEN_STATES",
    "Orchestrator",
    "OrchestratorConfig",
    "OrchestratorResult",
    "OwnUpdates",
    "PARTIALLY_APPLIED",
    "PROPOSAL_TEXT_PREFIX",
    "Pattern",
    "Poller",
    "Prediction",
    "PrivateLinkWebResearch",
    "RecordedWebResearch",
    "ResearchMemory",
    "choose_solution",
    "QUEST_DATA_WRITE_SURFACE_INSTRUCTION",
    "QUEST_SPEC_RECORDS",
    "QdrantCardRepository",
    "QdrantCardVectorStore",
    "QdrantVectorStore",
    "QuestApiCardRepository",
    "MetricSourceError",
    "QuestApiError",
    "QuestWriteError",
    "QuestClient",
    "RUNNABLE_MODELS",
    "RecipeStore",
    "RemoteFilesAdapter",
    "RunnerConfig",
    "SUPERSEDED",
    "StagedPlanRunner",
    "StreamSink",
    "TaskExecutor",
    "TIERS",
    "TIER_WORDS",
    "ToolContext",
    "ToolRegistry",
    "ToolResult",
    "ToolSpec",
    "ToolStatus",
    "TurnWithdrawn",
    "WriteResult",
    "checked_reading",
    "milestone_flow_tools",
    "add_quest_note_spec",
    "create_decision_spec",
    "record_turn_ask",
    "create_quest_goal_spec",
    "create_quest_habit_spec",
    "update_goal_spec",
    "complete_goal_spec",
    "delete_quest_goal_spec",
    "delete_quest_experiment_spec",
    "assign_goal_spec",
    "Held",
    "carry_out_approved",
    "run_step_of",
    "record_tool_specs",
    "quest_fields_tool",
    "practiced_cancel",
    "practiced_correct",
    "practiced_counts",
    "practiced_run",
    "practiced_undo",
    "practiced_view",
    "get_schedule_spec",
    "create_quest_experiment_spec",
    "find_quest_experiments_spec",
    "update_quest_experiment_spec",
    "create_quest_workflow_spec",
    "find_quest_spec",
    "placeholder_reason",
    "investigate_for_quest_spec",
    "find_earlier_investigations_spec",
    "mark_investigation_item_spec",
    "list_quest_workflows_spec",
    "list_asks_spec",
    "list_open_decisions_spec",
    "list_quest_notes_spec",
    "list_quest_outcomes_spec",
    "get_metric_card_spec",
    "VectorContextAssembler",
    "apply_quest_data_ladder_guard",
    "assemble_with_scope_tags",
    "build_personal_lexicon",
    "build_web_research_from_env",
    "bundle_is_cross_quest_mixed",
    "bundle_scope_tags",
    "card_update_store",
    "chips_for_now",
    "clip_text",
    "compose_layers",
    "conv_scope_key",
    "deep_future_context",
    "extract_features",
    "field_instructions_text",
    "future_context_channel",
    "guidance_writer_for",
    "lexicon_term_strings",
    "make_voyage_embedder",
    "names",
    "normalize_future_context",
    "open_items_block",
    "parse_drive_url",
    "parse_refresh_response",
    "pattern_from_dict",
    "prediction_from_dict",
    "quest_card_settings_from_env",
    "quest_scope_key",
    "record_run_account",
    "register",
    "resolve",
    "resolve_context_assembler",
    "run",
    "run_coro_sync",
    "run_detached",
    "sanitize_user_text",
    "scope_point_id",
    "select_card_scope",
    "service_account_token_provider",
    "strip_future_context",
    "terms_within_budget",
    "turn_teaches_new_facts",
    "unconfirmed_no_change_text",
    "voyage_embedder_id",
]

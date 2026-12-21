"""The one QAR-specific piece of the component evaluations: a real QAR Orchestrator with NO deep runner and NO Quest server.

The safety latch (``cfg.deep_runner = None`` plus the unroutable Quest URL in ``common``) means an evaluation can only ever call the
component under test. It lives apart from ``common`` so that ``common`` stays a foundation that depends on no solution.
"""
import os
import tempfile

import common


PIN_ALL_TIERS_ENV = "QAR_EVAL_TIERS"   # "cheapest" (the default for a fast-tier run) or "real" (the hub's role table decides each call's tier)
FAST_WORDS = ("haiku", "fast")


def pin_every_tier_to_the_cheapest(orch):
    """A measured run on the cheapest tier runs EVERY call on it (Joshua, 2026-10-29: "Anthropic's cheap tier serves every tier of a measured run").

    ``planner_tier=haiku`` alone never did that: the hub's role table puts the routing planner (``request_planning``) and every reply a person reads
    (a response is never below balanced) on the balanced tier whatever the lane asks for, so a "haiku" run quietly sent its two ~36k-token planner calls
    and its replies to Sonnet (measured 2026-12-21: 2 of 13 calls, 88% of a turn's list price). The fix is the registry's own pin (the effect of
    ``QAR_MODEL_<TIER>``): the balanced, quality and best tiers resolve to the fast tier's model for this orchestrator only. Returns the pins made.
    ``QAR_EVAL_TIERS=real`` keeps the role table's tiers, for the one run that measures a stronger tier on purpose."""
    if os.environ.get(PIN_ALL_TIERS_ENV, "cheapest").strip().lower() == "real":
        return {}
    registry = orch.registry
    fast = registry.resolve_tier("fast")
    pins = {tier: fast for tier in ("balanced", "quality", "best") if registry.resolve_tier(tier) != fast}
    registry._user_overrides.update(pins)
    return pins


def build_offline_orchestrator(meter, registry=None, planner_tier="haiku", recipe_store=None, selections=None):
    """Real Orchestrator, deep runner disabled, no Quest server. Refuses to return if a deep runner is wired.
    ``recipe_store`` wires a RecipeStore; None leaves recipes off (QAR_RECIPES is scrubbed).
    ``selections`` overrides the project default for this orchestrator (``RunnerConfig.selections``); every
    component measures the planner alone, the only route."""
    common.require_anthropic()
    scratch = tempfile.mkdtemp(prefix="qar_comp_")
    os.environ.update(QUEST_BASE_URL=common.OFFLINE_QUEST_URL, QUEST_API_KEY="offline-eval",
                      QAR_STANDARD_TOOLS="1", QAR_CORPUS_ROOT=scratch, QAR_CONVERSATION_SEARCH="false",
                      QAR_MODEL_BACKEND=os.environ.get("QAR_MODEL_BACKEND", "claude_cli"),
                      QAR_PLANNER_TIER=planner_tier, QUEST_AI_RECENT_CONTEXT_DISABLED="1",
                      QUEST_AI_ANTICIPATION="off")
    os.environ.setdefault("ESOI_SELECT_ROUTE_A_REQUEST", "planner_derived")       # a component measures its own part; the path-first call is the end_to_end arm's variant (qar_live@route_arm=...)
    for k in common.SCRUB:
        os.environ.pop(k, None)
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env
    from quest_ai_runner.body.configuration.config import build_orchestrator
    cfg = _config_from_env()
    cfg.selections = {**(cfg.selections or {}), **(selections or {})}
    cfg.deep_runner = None  # THE LATCH: explicit None = execution disabled (config.resolve_deep_runner)
    if registry is not None:
        cfg.tool_registry = registry
    if recipe_store is not None:
        cfg.recipe_store = recipe_store
    orch = build_orchestrator(cfg)
    if getattr(orch, "deep_runner", None):
        raise SystemExit("deep runner is wired; refusing to run")
    if str(planner_tier).strip().lower() in FAST_WORDS:
        pin_every_tier_to_the_cheapest(orch)
    meter.wrap(orch.provider)
    for p in getattr(orch, "providers", {}).values() if isinstance(getattr(orch, "providers", None), dict) else []:
        meter.wrap(p)
    return orch

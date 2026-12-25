"""The one QAR-specific piece of the component evaluations: a real lane's services with NO deep runner and NO Quest server.

The safety latch (``cfg.deep_runner = None`` plus the unroutable Quest URL in ``common``) means an evaluation can only ever call the
component under test. It lives apart from ``common`` so that ``common`` stays a foundation that depends on no solution.
"""
import os
import tempfile

import common

PIN_ALL_TIERS_ENV = "QAR_EVAL_TIERS"   # "cheapest" (the default for a fast-tier run) or "real" (the hub's role table decides each call's tier)


def pin_every_tier_to_the_cheapest(services):
    """A measured run on the cheapest tier runs EVERY call on it (Joshua, 2026-10-29: "Anthropic's cheap tier serves every tier of a measured run"): the
    balanced, quality and best tiers resolve to the fast tier's model for these services only (the effect of ``QAR_MODEL_<TIER>``). Returns the pins made.
    ``QAR_EVAL_TIERS=real`` keeps the role table's tiers, for the one run that measures a stronger tier on purpose."""
    if os.environ.get(PIN_ALL_TIERS_ENV, "cheapest").strip().lower() == "real":
        return {}
    registry = services.registry
    fast = registry.resolve_tier("fast")
    pins = {tier: fast for tier in ("balanced", "quality", "best") if registry.resolve_tier(tier) != fast}
    registry._user_overrides.update(pins)
    return pins


def build_offline_services(meter):
    """Real services on the Claude subscription at the cheapest tier. Refuses to return if a deep runner is wired."""
    common.require_anthropic()
    scratch = tempfile.mkdtemp(prefix="qar_comp_")
    os.environ.update(QUEST_BASE_URL=common.OFFLINE_QUEST_URL, QUEST_API_KEY="offline-eval",
                      QAR_STANDARD_TOOLS="1", QAR_CORPUS_ROOT=scratch, QAR_CONVERSATION_SEARCH="false",
                      QAR_MODEL_BACKEND=os.environ.get("QAR_MODEL_BACKEND", "claude_cli"),
                      QUEST_AI_RECENT_CONTEXT_DISABLED="1", QUEST_AI_ANTICIPATION="off")
    for k in common.SCRUB:
        os.environ.pop(k, None)
    from quest_ai_runner.consciousness.terminal.cli import _config_from_env
    from quest_ai_runner.body.configuration.services import wire_services
    cfg = _config_from_env()
    cfg.deep_runner = None  # THE LATCH: explicit None = execution disabled (config.resolve_deep_runner)
    services = wire_services(cfg)
    if services.deep_runner:
        raise SystemExit("deep runner is wired; refusing to run")
    pin_every_tier_to_the_cheapest(services)
    meter.wrap(services.provider)
    return services

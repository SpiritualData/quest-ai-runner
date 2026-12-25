"""Which provider serves a model, and what its calls accept.

Role: plumbing between a chosen model and the provider object that is called with it. It makes no model call."""
from __future__ import annotations

import inspect
import logging
from typing import Any

from hubofhubs.api import provider_name_for_model

log = logging.getLogger("quest-ai-runner.provider_call")


def provider_for_model(registry: Any, default: Any, model: str) -> Any:  # standards-waive: logic-in-its-layer reads this runner's model registry providers
    """The registered provider the model's name points to, else ``default``."""
    if not model:
        return default
    providers = getattr(registry, "_providers", {}) or {}
    wanted = provider_name_for_model(model)
    if wanted and wanted in providers:
        log.debug("Routing model %r to the %s provider", model, wanted)
        return providers[wanted]
    if wanted:
        log.debug("Model %r names the %s provider, which is not registered. Available: %s", model, wanted, list(providers))
    log.debug("Model %r falling back to the primary provider (%s)", model, type(default).__name__)
    return default


def provider_call_accepts_layers(fn: Any) -> bool:
    """Whether a provider's ``plan``/``answer`` accepts the ``layers`` cache hint (or ``**kwargs``).

    Decided by signature, not try/except, so a model call with side effects is never issued twice."""
    try:
        sig = inspect.signature(fn)
    except (ValueError, TypeError):
        return False
    return any(p.name == "layers" or p.kind is inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())

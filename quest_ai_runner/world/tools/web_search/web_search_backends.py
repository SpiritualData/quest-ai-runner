"""web_search_backends -- QAR's setting names and selection over the hub's search backends.

The backends are the hub's arms of ``search-the-web`` (serper, brave, tavily, searxng, provider, gemini, claude_login); QAR no longer
re-declares them: ``resolve("search-the-web", name)`` reaches them through the hub. This module keeps what is QAR's: the ``QAR_*``
setting names (``QAR_KEYS``), the process environment as the default, and the file-described search APIs a lane registers.
"""
from __future__ import annotations

import logging
import os
from typing import Any, List, Mapping, Optional

from esoi import implementation, selection
from hubofhubs.api import backends as hub_backends
from hubofhubs.api import ClaudeLoginBackend as HubClaudeLoginBackend
from hubofhubs.api import gemini_api_key_from_env, load_file_specs  # noqa: F401  (gemini_api_key_from_env: web_research imports it from here)

from quest_ai_runner.self.assembler.resolve import SCOPE, resolve

logger = logging.getLogger("quest-ai-runner.web-search-backends")

QAR_KEYS = hub_backends.SelectionKeys(
    enabled="WEB_SEARCH_ENABLED",
    backend="QAR_WEB_SEARCH_BACKEND",
    apis_file="QAR_WEB_SEARCH_APIS_FILE",
    model="QAR_WEB_SEARCH_MODEL",
    provider_model="QAR_WEB_SEARCH_PROVIDER_MODEL",
)


@implementation("search-the-web", "claude_login")
class ClaudeLoginBackend(HubClaudeLoginBackend):
    """The hub's keyless search through the Claude Code login: the one arm QAR declares, because QAR's ``search-the-web`` record
    selects it (the hub's own selection) and a selected arm is declared in the solution's own scope. The other backends are the hub's, not repeated here."""


def register_file_specs(env: Mapping[str, str]) -> List[str]:
    """Register the search APIs a deployment describes in the file named by ``QAR_WEB_SEARCH_APIS_FILE`` under
    ``search-the-web``; returns their names. A bad file registers nothing: web search never fails the turn."""
    classes = load_file_specs(env.get(QAR_KEYS.apis_file) or "")
    for name, backend_class in classes.items():
        selection.register("search-the-web", name, backend_class, scope=SCOPE, replace=True)
    return list(classes)


def select_search_backend(env: Optional[Mapping[str, str]] = None, *, provider: Any = None) -> Optional[Any]:
    """The hub's selector with QAR's setting names (``QAR_WEB_SEARCH_BACKEND`` and friends), the process environment by
    default, and QAR's own resolution of names (``resolve("search-the-web", name)``)."""
    env = env if env is not None else os.environ
    extra = {name: resolve("search-the-web", name) for name in register_file_specs(env)}
    return hub_backends.select_search_backend(env, provider=provider, keys=QAR_KEYS,
                                              resolver=lambda name: resolve("search-the-web", name), extra=extra)

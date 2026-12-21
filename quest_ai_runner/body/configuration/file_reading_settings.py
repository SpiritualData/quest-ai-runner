"""QAR's settings for the hub's file readers and its Google link reader, read from the environment and handed over as data.

The hub's readers (``hubofhubs.api.FilesAdapter``, ``ServedFilesAdapter``, ``build_server``, ``GoogleLinkReader``) read no environment.
This module reads the names QAR owns (``QAR_SKIP_DIRS``, ``QAR_GREP_BUDGET_SECONDS``, ``QAR_GREP_MAX_FILES`` and the ``QAR_FILES_GOOGLE_*``
group) and the Quest key shape (``qsk_``) that served text must never show, and gives the hub the values as ``FileReadingSettings`` and a
settings mapping. Every QAR place that builds one of those readers asks here.
"""
from __future__ import annotations

import os
import re
from typing import Mapping, Optional

from hubofhubs.api import FileReadingSettings, GoogleLinkReader, build_link_reader

from quest_ai_runner.body.configuration.walk_settings import skip_dirs_from_env

#: The key shape of a Quest API key, redacted from every served answer beside the hub's own shapes.
QUEST_KEY_PATTERNS = (re.compile(r"(?<![A-Za-z0-9])qsk_[A-Za-z0-9]{16,}"),)

#: ``QAR_FILES_GOOGLE_*`` environment name -> the hub link reader's setting key.
LINK_READER_ENVIRONMENT = {
    "QAR_FILES_GOOGLE_CREDENTIALS": "credentials", "QAR_FILES_GOOGLE_IMPERSONATE_DOMAINS": "impersonate_domains",
    "QAR_FILES_GOOGLE_IMPERSONATE_SCOPE": "impersonate_scope", "QAR_FILES_GOOGLE_SA_SCOPE": "service_scope",
    "QAR_FILES_GOOGLE_SA_FALLBACK": "service_fallback",
}


def _positive_float(name: str, default: float) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except ValueError:
        return default
    return value if value > 0 else default


def _positive_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        return default
    return value if value > 0 else default


def file_reading_settings() -> FileReadingSettings:
    """The hub's file-reading settings as this environment describes them: skip folders (``QAR_SKIP_DIRS`` and the card store folder), the
    grep budget and file cap, and the Quest key shape. Read when the reader is built."""
    return FileReadingSettings(
        skip_dirs_extra=tuple(sorted(skip_dirs_from_env())),
        grep_budget_seconds=_positive_float("QAR_GREP_BUDGET_SECONDS", 20.0),
        grep_max_files=_positive_int("QAR_GREP_MAX_FILES", 20000),
        secret_patterns=QUEST_KEY_PATTERNS)


def link_reader_settings(env: Optional[Mapping[str, str]] = None) -> dict:
    """The hub link reader's settings from the ``QAR_FILES_GOOGLE_*`` names of ``env`` (the process environment when none is given)."""
    env = os.environ if env is None else env
    return {key: env.get(name) or "" for name, key in LINK_READER_ENVIRONMENT.items()}


def build_link_reader_from_env(env: Optional[Mapping[str, str]] = None) -> Optional[GoogleLinkReader]:
    """The Google link reader the environment configures, or ``None`` when Google links are off."""
    return build_link_reader(link_reader_settings(env), secret_patterns=QUEST_KEY_PATTERNS)

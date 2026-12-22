"""QAR's settings for the hub's card store: the environment variables a deployment sets, read here and handed over as arguments.

The hub's card store code (``hubofhubs.recall.card_*`` and ``context_*``) reads no environment. This module is the one place QAR
reads the variables that tune it, and it supplies QAR's names for the things the hub asks its consumer to name: the folder a
store keeps its cards in and the card limit's setting. Every function reads the environment when it is called, so a test
(or a deployment that sets the variable after import) sees the change.
"""
from __future__ import annotations

import os
from typing import Optional

from hubofhubs.api import parse_max_cards
from hubofhubs.api import bootstrap_workers as hub_bootstrap_workers
from hubofhubs.api import flag_enabled, optional_positive_int
from hubofhubs.api import parse_mount_mode
from hubofhubs.api import MAX_CARDS_PER_FOLDER_DEFAULT, positive_int

from quest_ai_runner.body.configuration.walk_settings import STORE_DIR_NAME, skip_dirs_from_env

__all__ = [
    "ENV_MAX_CARDS", "STORE_DIR_NAME", "max_cards_per_file", "max_single_file_card_share", "card_shape_min_files", "bootstrap_max_cards", "card_mount_mode", "bootstrap_max_files", "bootstrap_workers", "folder_review_enabled",
    "max_cards_from_env", "gate_settings", "index_llm_max_files", "index_llm_max_cards", "index_max_new_files_per_run", "index_max_stale_cards_per_run", "max_cards_per_folder", "prune_dead_cards", "skip_dirs_from_env", "skip_nested_repos",
]

ENV_MAX_CARDS = "QAR_MAX_CARDS"


def gate_settings() -> "GateSettings":
    """The folder gate's choices as data: QAR's store folder, whether the review runs (``QAR_FOLDER_REVIEW``) and the nested-repository rule."""
    from hubofhubs.api import GateSettings
    return GateSettings(store_dir_name=STORE_DIR_NAME, review_enabled=folder_review_enabled(), skip_nested_repos=skip_nested_repos())


def max_cards_from_env(env: Optional[dict] = None) -> int:
    """The configured card limit: ``QAR_MAX_CARDS``, else 1,000. ``0`` means no limit. Never raises."""
    return parse_max_cards((os.environ if env is None else env).get(ENV_MAX_CARDS), ENV_MAX_CARDS)


def card_mount_mode(env: Optional[dict] = None) -> str:
    """``QAR_CARD_MOUNT``: ``mount`` (read allowed stores in place) or ``copy`` (the legacy copy-import; the default)."""
    return parse_mount_mode((os.environ if env is None else env).get("QAR_CARD_MOUNT"))


def bootstrap_workers() -> int:
    """How many bootstrap chunks may hold a model call open at once: ``QAR_BOOTSTRAP_WORKERS``, else the deployment's
    ``QAR_MAX_PARALLEL`` budget (the same one the orchestrator's own fan-out reads), else 8."""
    return hub_bootstrap_workers([(name, os.getenv(name, "")) for name in ("QAR_BOOTSTRAP_WORKERS", "QAR_MAX_PARALLEL")])


def bootstrap_max_files() -> Optional[int]:
    """``QAR_BOOTSTRAP_MAX_FILES``: a ceiling on the files one bootstrap pass walks. None (the default) means no limit."""
    return optional_positive_int("QAR_BOOTSTRAP_MAX_FILES", os.getenv("QAR_BOOTSTRAP_MAX_FILES"))


def bootstrap_max_cards() -> Optional[int]:
    """``QAR_BOOTSTRAP_MAX_CARDS``: a ceiling on the cards one bootstrap pass writes. None (the default) means no limit."""
    return optional_positive_int("QAR_BOOTSTRAP_MAX_CARDS", os.getenv("QAR_BOOTSTRAP_MAX_CARDS"))


def max_cards_per_folder() -> int:
    """``QAR_BOOTSTRAP_MAX_CARDS_PER_FOLDER``: topic cards one folder may hold (default 8, ``0`` means no rule)."""
    return positive_int("QAR_BOOTSTRAP_MAX_CARDS_PER_FOLDER", os.getenv("QAR_BOOTSTRAP_MAX_CARDS_PER_FOLDER"),
                        MAX_CARDS_PER_FOLDER_DEFAULT)


def index_llm_max_files() -> int:
    """``QAR_INDEX_LLM_MAX_FILES``: with more unanalysed files than this in a context index pass, every model stage is skipped (default 3000, ``0`` means no rule)."""
    return positive_int("QAR_INDEX_LLM_MAX_FILES", os.getenv("QAR_INDEX_LLM_MAX_FILES"), 3000)


def index_llm_max_cards() -> int:
    """``QAR_INDEX_LLM_MAX_CARDS``: with more cards than this already in the store, every model stage of a context index pass is skipped (default 3000, ``0`` means no rule)."""
    return positive_int("QAR_INDEX_LLM_MAX_CARDS", os.getenv("QAR_INDEX_LLM_MAX_CARDS"), 3000)


def index_max_new_files_per_run() -> int:
    """``QAR_INDEX_MAX_NEW_FILES_PER_RUN``: new files one pass sends to topic discovery; the rest wait for the next run (default 300, ``0`` means no cap)."""
    return positive_int("QAR_INDEX_MAX_NEW_FILES_PER_RUN", os.getenv("QAR_INDEX_MAX_NEW_FILES_PER_RUN"), 300)


def index_max_stale_cards_per_run() -> int:
    """``QAR_INDEX_MAX_STALE_CARDS_PER_RUN``: stale cards one pass regenerates with the model; the rest wait for the next run (default 100, ``0`` means no cap)."""
    return positive_int("QAR_INDEX_MAX_STALE_CARDS_PER_RUN", os.getenv("QAR_INDEX_MAX_STALE_CARDS_PER_RUN"), 100)


def skip_nested_repos() -> bool:
    """``QAR_SKIP_NESTED_REPOS``: whether a directory with its own VCS metadata is excluded automatically (default yes)."""
    return flag_enabled(os.getenv("QAR_SKIP_NESTED_REPOS"))


def folder_review_enabled() -> bool:
    """``QAR_FOLDER_REVIEW``: whether the folder relevance review runs at all (default yes)."""
    return flag_enabled(os.getenv("QAR_FOLDER_REVIEW"))


def prune_dead_cards() -> bool:
    """``QAR_PRUNE_DEAD_CARDS``: whether a bootstrap or refresh removes cards the corpus no longer indexes (default yes).

    Set it to ``0`` for a deployment that would rather keep a stale index than lose a card."""
    return flag_enabled(os.getenv("QAR_PRUNE_DEAD_CARDS"))


def positive_float(name: str, default: float) -> float:
    """A non-negative number from the environment variable ``name``, else ``default``; ``0`` is kept (it turns the rule off)."""
    raw = (os.getenv(name) or "").strip()
    try:
        value = float(raw) if raw else default
    except ValueError:
        return default
    return value if value >= 0 else default


def max_cards_per_file() -> float:
    """``QAR_MAX_CARDS_PER_FILE``: the most cards a batch to write or upload may hold per distinct file it names (default 0.25, ``0`` = no rule)."""
    return positive_float("QAR_MAX_CARDS_PER_FILE", 0.25)


def max_single_file_card_share() -> float:
    """``QAR_MAX_SINGLE_FILE_CARD_SHARE``: the largest share of a batch's cards that may pin one file only (default 0.6, ``0`` = no rule)."""
    return positive_float("QAR_MAX_SINGLE_FILE_CARD_SHARE", 0.6)


def card_shape_min_files() -> int:
    """``QAR_CARD_SHAPE_MIN_FILES``: a batch naming fewer distinct files than this is not judged by the two rules above (default 50)."""
    return int(positive_float("QAR_CARD_SHAPE_MIN_FILES", 50))

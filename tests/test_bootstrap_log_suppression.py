"""Internal per-stage bootstrap/scan logs (`quest-ai-runner.context`, `bm25_content_store`) must
not land in the chat transcript by default.

Regression: a June fix (commit 6e422ab) raised `quest-ai-runner.context`'s logger to WARNING
inside `InteractiveSession.__init__`, before `build_orchestrator()` spawns the background bootstrap
thread. It was deleted wholesale in August while reworking log routing for the (since-removed) ANSI
terminal, leaving level-based suppression to Textual's own on_mount verbosity handling as the only
defense. Restored as `_suppress_background_bootstrap_logs()`, called from
`InteractiveSession.__init__` before `build_orchestrator()`, so it holds regardless of which entry
point constructs the session.
"""
from __future__ import annotations

import logging

from quest_ai_runner.consciousness.terminal.interactive_session_persona import _BACKGROUND_BOOTSTRAP_LOGGER_NAMES
from quest_ai_runner.consciousness.terminal.interactive_session import _suppress_background_bootstrap_logs


def _reset_loggers():
    for name in _BACKGROUND_BOOTSTRAP_LOGGER_NAMES:
        logging.getLogger(name).setLevel(logging.NOTSET)


def test_default_call_raises_context_logger_to_warning():
    _reset_loggers()
    try:
        logging.getLogger("quest-ai-runner.context").setLevel(logging.NOTSET)
        _suppress_background_bootstrap_logs(verbose=False)
        log = logging.getLogger("quest-ai-runner.context")
        assert log.level == logging.WARNING
        assert not log.isEnabledFor(logging.INFO)
        assert log.isEnabledFor(logging.WARNING)
    finally:
        _reset_loggers()


def test_default_call_also_raises_bm25_content_store_logger():
    _reset_loggers()
    try:
        _suppress_background_bootstrap_logs(verbose=False)
        log = logging.getLogger("quest_ai_runner.intelligence.subconscious.context_retriever.bm25_content_store")
        assert not log.isEnabledFor(logging.INFO)
    finally:
        _reset_loggers()


def test_verbose_true_is_a_noop_leaves_loggers_alone():
    _reset_loggers()
    try:
        _suppress_background_bootstrap_logs(verbose=True)
        for name in _BACKGROUND_BOOTSTRAP_LOGGER_NAMES:
            log = logging.getLogger(name)
            # Untouched: still NOTSET, so INFO is enabled again once root permits it (e.g. -v).
            assert log.level == logging.NOTSET
    finally:
        _reset_loggers()


def test_does_not_lower_an_already_stricter_level():
    """Must only RAISE the level, never fight an explicit DEBUG set some other way."""
    _reset_loggers()
    try:
        log = logging.getLogger("quest-ai-runner.context")
        log.setLevel(logging.ERROR)  # stricter than WARNING
        _suppress_background_bootstrap_logs(verbose=False)
        assert log.level == logging.ERROR  # unchanged, not lowered to WARNING
    finally:
        _reset_loggers()


def test_raises_an_explicit_debug_level_too_matching_original_behavior():
    """DEBUG is also raised to WARNING by a default (non-verbose) call -- only a level STRICTER
    than WARNING (e.g. ERROR, see the test above) survives untouched. This mirrors the original
    June fix's exact condition (`level == NOTSET or level <= INFO`), restored here verbatim."""
    _reset_loggers()
    try:
        log = logging.getLogger("quest-ai-runner.context")
        log.setLevel(logging.DEBUG)
        _suppress_background_bootstrap_logs(verbose=False)
        assert log.level == logging.WARNING
    finally:
        _reset_loggers()


def test_info_records_are_actually_filtered_end_to_end(caplog):
    """Not just the level attribute: an actual INFO call through the real logger is dropped."""
    _reset_loggers()
    try:
        _suppress_background_bootstrap_logs(verbose=False)
        log = logging.getLogger("quest-ai-runner.context")
        with caplog.at_level(logging.DEBUG):
            log.info("context index: stage 2 — analyzing 5 new files for topics")
            log.warning("context index: bootstrap stage 1 returned no areas")
        messages = [r.message for r in caplog.records if r.name == "quest-ai-runner.context"]
        assert not any("stage 2" in m for m in messages)
        assert any("stage 1 returned no areas" in m for m in messages)
    finally:
        _reset_loggers()


def test_the_hub_recall_loggers_are_kept_out_of_the_transcript_too():
    """The hub's bootstrap, card-store and mount logs are named ``hubofhubs.context``, ``hubofhubs.card-mounts`` and by module under ``hubofhubs.body.internal_context.card_store``; a child logger obeys the root's level."""
    _reset_loggers()
    root = logging.getLogger()
    before = root.level
    root.setLevel(logging.INFO)            # the chat transcript's handler sits on the root logger at INFO
    try:
        _suppress_background_bootstrap_logs(verbose=False)
        for name in ("hubofhubs.context", "hubofhubs.card-mounts", "hubofhubs.body.internal_context.card_store.context_bootstrap_support",
                     "hubofhubs.body.internal_context.card_store.card_store_mounts"):
            assert not logging.getLogger(name).isEnabledFor(logging.INFO), name
        assert logging.getLogger("hubofhubs.body.internal_context.card_store.card_limit").isEnabledFor(logging.WARNING)
    finally:
        root.setLevel(before)
        _reset_loggers()

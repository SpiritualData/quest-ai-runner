"""The request loop's kickoffs after a turn: the card updater, the edited-files card hook and anticipation.

A mixin of ``Orchestrator`` (see ``orchestrator.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import threading
from typing import Any, Dict, List, Optional
from datetime import datetime

from quest_ai_runner.body.internal_context.adapters_values import PlanDecision
from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import CardUpdater
from quest_ai_runner.body.configuration.orchestrator_constants import log
from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn import _Emitter
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorResult


class CardsMixin:
    """The loop's card and anticipation kickoffs."""

    def card_updater(self) -> CardUpdater:
        """The card updater on this orchestrator's settings, provider and assembler as they are now."""
        return CardUpdater(self.cfg, self.provider, self.registry, self.context_assembler)

    def _update_context_cards_after_deep(
        self,
        deep_result: OrchestratorResult,
        context_meta: Optional[Dict[str, Any]],
        project_path: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> None:
        """Update context cards with files modified during deep execution.

        Runs in background (non-blocking). Discovers edited files via multiple strategies:
        1. Claude Code: parses ~/.claude/projects/<project>/<session_id>/messages.jsonl
        2. Other runners: extracts from result metadata or parses prompted output format
        Then categorizes them into the context cards used for this task and updates
        card JSON files idempotently.

        Args:
            deep_result: The OrchestratorResult from deep execution
            context_meta: Metadata about context cards used for this task
            project_path: Optional path to project (for Claude Code session parsing)
            session_id: Optional session ID (for Claude Code session parsing)
        """
        if not context_meta or not context_meta.get("cards"):
            return

        def background_update():
            try:
                updater = self.edited_files_card_updater
                if updater is None:
                    return
                updater(
                    deep_result,
                    context_meta,
                    project_path=project_path,
                    session_id=session_id,
                    model_provider=self.provider,
                    registry=self.registry,
                )
            except Exception as e:
                log.debug(f"Background context card update failed (non-blocking): {e}")

        # Launch in background (fire and forget, doesn't block task result)
        thread = threading.Thread(target=background_update, daemon=True)
        thread.start()

    def _kickoff_card_update(self, res: OrchestratorResult, plan: Optional[PlanDecision],
                             user_message: str, ctx_meta: Optional[Dict[str, Any]],
                             emit: Optional[_Emitter],
                             gathered: Optional[List[Dict[str, Any]]] = None) -> None:
        """Give a finished deep result to the card updater. The request is the plan's goal, else the user's words. Never raises."""
        def written(count: int) -> None:
            if emit is not None:
                try:
                    emit.status(f"Updated {count} context card(s) for next time.")
                except Exception:  # noqa: BLE001
                    pass

        request = (getattr(plan, "goal", None) or "").strip() or user_message
        brief = (getattr(plan, "deep_brief", None) or "").strip()
        self.card_updater().after_runs(list(getattr(res, "deep_results", None) or []), request, brief, ctx_meta, gathered, written)

    def _kickoff_anticipation(self, *, user_message: str,
                              ctx_meta: Optional[Dict[str, Any]]) -> None:
        """Turn-end half of the ANTICIPATION engine (see core/anticipation.py): learn this turn's
        ask pattern, then plan + precompute the next predictions, in a BACKGROUND daemon thread
        (as the card updater does) so it never blocks the returned answer.
        The thread is registered like the background context-index threads, so a consumer/test
        joins it via ``config.shutdown_background_index()`` (which asks the Anticipator to stop
        between bundles via ``close()``). SINGLE-FLIGHT per orchestrator: while the previous
        turn's learn/plan thread is still running, this turn's kickoff is skipped entirely (a
        dropped best-effort learning signal, never a queue), so fast turns cannot pile up threads
        racing the assembler and the scope files. Ranking sees only the USER's own words: the
        model's reply text is deliberately NOT fed in (its extra vocabulary dilutes the keyword
        similarity enough to suppress serving; the thing predicted is the user's next ask, so the
        user's asks are the topic signal). Inert when the flag is off or nothing is wired; a
        failure to even start the thread is swallowed. Never raises."""
        if self.anticipator is None or not self.cfg.anticipation_enabled:
            return
        try:
            prev = getattr(self, "_anticipation_thread", None)
            if prev is not None and prev.is_alive():
                log.debug("anticipation kickoff skipped: previous learn/plan still running")
                return
            keys = self._anticipation_scope_keys(ctx_meta)
            if not keys:
                return
            anticipator = self.anticipator
            recent_texts = [user_message] if user_message else []

            def _bg() -> None:
                try:
                    bg_now = datetime.now()
                    anticipator.learn(user_message, keys, now=bg_now)
                    anticipator.plan_next(keys, recent_texts, now=bg_now)
                    # OPTIONAL one-LLM-call refresh (no-op unless a refiner is wired): refine the
                    # just-planned predictions' display text, drop the conversation-obsoleted ones,
                    # and add a few follow-ups. Kept inside this single-flight background thread so
                    # it stays off the response path and never exceeds one model call per turn.
                    anticipator.refresh(keys, recent_texts, now=bg_now)
                except Exception:  # noqa: BLE001 -- background learning must never raise out
                    log.debug("background anticipation learn/plan failed", exc_info=True)

            thread = threading.Thread(target=_bg, daemon=True, name="qar-anticipation")
            self._anticipation_thread = thread
            thread.start()
            try:
                # Register with the owned-background-thread registry (injected by config, since core
                # must not import it). shutdown_background_index() will close() the anticipator and
                # join this thread, the same ownership contract index threads have.
                if self.background_thread_registrar is not None:
                    self.background_thread_registrar(thread, anticipator)
            except Exception:  # noqa: BLE001
                pass
        except Exception:  # noqa: BLE001 -- kicking off anticipation must never break the turn
            log.debug("anticipation kickoff failed", exc_info=True)

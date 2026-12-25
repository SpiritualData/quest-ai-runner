"""What a finished worker run teaches: its notes for later runs, turned into context cards after the result is out.

Role: the owner of the card updater. A host asks ``active`` before it asks a worker for notes, then gives ``after_runs`` the results. One cheap model call plans
the edits, and ``card_edits`` writes them. Nothing here ever affects the run it learns from."""
from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import (
    OBSERVATIONS_HEADING, STEP_SUMMARIZE, answer_with_reasoning, narrow_edits_to_removals, plan_with_step, render_observations_block, turn_observations,
    turn_teaches_new_facts)

from quest_ai_runner.intelligence.subconscious.context_retriever.card_edits import EditBounds, apply_edits, read_edits, render_cards, scoped_card_id
from quest_ai_runner.intelligence.subconscious.context_retriever.card_filter import _extract_json
from quest_ai_runner.intelligence.subconscious.context_retriever.card_store import card_update_store
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import CARD_UPDATE_NOTHING_LEARNABLE, CARD_UPDATE_TOOL
from quest_ai_runner.self.integrity.prompts.prompt_specs import render_prompt
from quest_ai_runner.world.tools.worker_result import deep_future_context

log = logging.getLogger("quest-ai-runner.card_update")


@dataclass(frozen=True)
class Learning:
    """One finished piece of work as the updater reads it. ``observations`` is what the run observed (its write receipts and reads), the only material a new
    fact may come from; ``teaches_new_facts`` False narrows the plan to removals, so a run that verified nothing cannot write a fact."""
    request: str
    executed: str
    future_context: str = ""
    ctx_meta: Optional[Mapping[str, Any]] = None
    observations: Optional[List[str]] = None
    teaches_new_facts: bool = True


def learning_of(results: Sequence[Any], request: str, brief: str = "", ctx_meta: Optional[Mapping[str, Any]] = None,
                gathered: Optional[List[Dict[str, Any]]] = None) -> Learning:
    """What ``results`` may teach, decided from structured facts: the verdicts, the write receipts and the reads."""
    outputs = "\n\n".join(o for o in ((r.output or "").strip() for r in results) if o)
    executed = [f"{label}:\n{text}" for label, text in (("BRIEF", brief), ("RESULT", outputs)) if text]
    notes = "\n".join(n for n in (deep_future_context(r) for r in results) if n)
    return Learning(request, "\n\n".join(executed), notes, ctx_meta, turn_observations(list(results), gathered),
                    turn_teaches_new_facts(list(results), gathered))


@dataclass(frozen=True)
class CardUpdater:
    """The updater on a host's card settings, model provider, registry and context assembler."""
    settings: Any
    provider: Any
    registry: Any
    assembler: Any

    def active(self) -> bool:
        """True when the setting is on, a provider is wired and the assembler can update cards. When False no worker is asked for notes."""
        try:
            return bool(getattr(self.settings, "async_card_update", False) and self.provider is not None
                        and card_update_store(self.assembler) is not None)
        except Exception:  # noqa: BLE001
            return False

    def current_cards(self, query: str, ctx_meta: Optional[Mapping[str, Any]]) -> List[Dict[str, Any]]:
        if self.assembler is None or not (query or "").strip():
            return []
        try:
            return list(getattr(self.assembler.assemble(query, meta=dict(ctx_meta or {}) or None), "card_metadata", None) or [])
        except Exception:  # noqa: BLE001
            return []

    def update(self, learning: Learning) -> int:
        """Plan the edits and write them; the number of cards written, 0 on any failure."""
        try:
            return self.planned_and_written(learning) if self.active() else 0
        except Exception:  # noqa: BLE001 — the updater must never affect the run
            log.debug("card update failed", exc_info=True)
            return 0

    def planned_and_written(self, learning: Learning) -> int:
        meta = learning.ctx_meta or {}
        current = self.current_cards(learning.request, learning.ctx_meta)
        if not learning.teaches_new_facts and not current:
            log.debug("card update skipped: this run teaches nothing and there is no current card to correct")
            return 0
        edits = self.planned(learning, current)
        if not edits:
            return 0
        user_id = meta.get("user_id")
        known = frozenset(scoped_card_id(str(c.get("id")), user_id) for c in current if isinstance(c, dict) and c.get("id"))
        bounds = EditBounds(max(0, self.settings.async_card_update_max_cards), max(0, self.settings.async_card_update_max_edits_per_card),
                            float(self.settings.card_merge_similarity), user_id, known, meta.get("scope_tags"))
        written = apply_edits(card_update_store(self.assembler), edits, bounds)
        log.debug("card update wrote %d card(s)", written)
        return written

    def planned(self, learning: Learning, current: Sequence[Any]) -> List[Dict[str, Any]]:
        """The edits the model proposes. Asked once more on an empty plan where the run may teach something; where it may not, only removals are kept."""
        model = self.registry.resolve_role("feed-context-sources.card-update", self.settings.planner_tier)
        prompt = render_prompt(
            "feed-context-sources.card-update", request=(learning.request or "")[:2000], executed=(learning.executed or "")[:6000],
            future_context=(learning.future_context or "(none)")[:3000], observed_heading=OBSERVATIONS_HEADING,
            observed=render_observations_block(learning.observations),
            learning_limit="" if learning.teaches_new_facts else CARD_UPDATE_NOTHING_LEARNABLE,
            current_cards=render_cards(current) or "(no current cards)")
        edits = self.called(prompt, model)
        if learning.teaches_new_facts:
            return edits or self.called(prompt, model)
        kept = narrow_edits_to_removals(edits)
        if len(kept) != len(edits):
            log.info("Card learning: this turn may teach nothing new, so %d of %d proposed card edit(s) were dropped and only removals kept",
                     len(edits) - len(kept), len(edits))
        return kept

    def called(self, prompt: str, model: str) -> List[Dict[str, Any]]:
        """One updater call: forced tool use where the provider has ``plan``, else the answer's JSON. [] on any miss."""
        raw: Any = None
        try:
            if hasattr(self.provider, "plan"):
                raw = plan_with_step(self.provider, prompt, model=model, tool_schema=CARD_UPDATE_TOOL, step=STEP_SUMMARIZE)
        except Exception:  # noqa: BLE001 — fall through to the text path
            raw = None
        if isinstance(raw, dict) or (isinstance(raw, list) and raw):
            return read_edits(raw)
        try:
            text = answer_with_reasoning(self.provider, [{"role": "user", "content": prompt}], model=model, step=STEP_SUMMARIZE)
            return read_edits(json.loads(_extract_json(text or "") or "null"))
        except Exception:  # noqa: BLE001 — a parse miss does nothing
            return []

    def in_background(self, learning: Learning, written: Callable[[int], None] = lambda count: None) -> None:
        """``update`` on a thread of its own, so it never holds back a result. ``written`` is told how many cards took an edit."""
        def run() -> None:
            try:
                count = self.update(learning)
                if count:
                    written(count)
            except Exception:  # noqa: BLE001 — nothing may come out of the thread
                log.debug("background card update failed", exc_info=True)

        try:
            threading.Thread(target=run, daemon=True, name="qar-card-update").start()
        except Exception:  # noqa: BLE001
            log.debug("card update could not start", exc_info=True)

    def after_runs(self, results: Sequence[Any], request: str, brief: str = "", ctx_meta: Optional[Mapping[str, Any]] = None,
                   gathered: Optional[List[Dict[str, Any]]] = None, written: Callable[[int], None] = lambda count: None) -> None:
        """Learn from finished worker ``results`` in the background; nothing when the updater is inactive or no worker ran."""
        if not (results and self.active()):
            return
        try:
            self.in_background(learning_of(results, request, brief, ctx_meta, gathered), written)
        except Exception:  # noqa: BLE001 — learning must never break the turn
            log.debug("card-update kickoff failed", exc_info=True)

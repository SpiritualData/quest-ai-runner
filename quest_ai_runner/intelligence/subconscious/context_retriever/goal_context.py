"""The context one deep goal is handed: the cards selected for it, what was recently used, the current conversation, and more when a retry says it lacked some.

Role: each goal gets its own selection, bounded in time, and a source that fails is skipped. The request loop is built on it and a queued task's run asks it for
the same block."""
from __future__ import annotations

import logging
from concurrent.futures import TimeoutError as FuturesTimeoutError
from typing import Any, Callable, Dict, List, Optional, Tuple

from quest_ai_runner.intelligence.higher_mind.long_term_memory.recent_context import (
    GLOBAL_SCOPE_KEY, build_item_usage_hint, conv_scope_key, filter_relevant, quest_scope_key, render_recent_cards)
from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import as_tag_list
from quest_ai_runner.intelligence.subconscious.context_retriever.assembly_budget import (
    context_assembly_timeout_seconds, record_context_assembly_timeout, with_assembly_deadline)
from quest_ai_runner.intelligence.subconscious.context_retriever.card_delivery import materialize_deep_context

log = logging.getLogger("quest-ai-runner.orchestrator")
# A ctx_meta key set on a deep-recipe turn: a saved operation grounds itself, so no context is searched for.
RECIPE_SKIP_GOAL_CONTEXT = "recipe_skip_goal_context"   # ctx_meta key set on a deep-recipe turn
# Said when a deep run's own context could not be had in time, so the person is not left thinking
# the worker was given it. The log WARNING carries the detail.
CONTEXT_DROPPED_STATUS = "Going on without that context. The search ran long."


class GoalContext:
    """The context of each deep goal. A class because every read goes to the same settings and stores."""

    def __init__(self, cfg: Any, context_assembler: Any = None, recent_context: Any = None, conversation_store: Any = None, retrieval: Any = None):
        self.cfg, self.context_assembler, self.recent_context = cfg, context_assembler, recent_context
        self.conversation_store, self.retrieval = conversation_store, retrieval

    # --- warm recent-context scoping (shared by the main turn and per-goal deep context) -----

    @staticmethod
    def _meta_quest_ids(meta: Dict[str, Any]) -> List[str]:
        """The deduped quest ids in scope for ``meta``: a single ``quest_id`` plus any list of
        ``quest_ids`` (a conversation scoped to several quests at once). Never raises."""
        ids: List[str] = []
        try:
            single = meta.get("quest_id")
            if single:
                ids.append(single)
            for qid in (meta.get("quest_ids") or []):
                if qid and qid not in ids:
                    ids.append(qid)
        except Exception:  # noqa: BLE001
            return ids
        return ids

    def _recent_scope_keys(self, ctx_meta: Optional[Dict[str, Any]]) -> List[str]:
        """The WARM recent-context scope keys for this run/goal (see core/recent_context.py):
        ``conv:<conv_id>`` when a conversation id is in scope, ``quest:<quest_id>`` for every quest
        id in scope (``quest_id`` and/or the list ``quest_ids``), PLUS always ``"global"``
        (everything recently selected anywhere), unless the consumer turned cross-conversation
        memory off via ``cfg.recent_context_global_enabled``. A turn/goal with no quest id in scope
        still reads/records global (as long as global is enabled). Never raises; [] when
        recent-context is off entirely."""
        keys: List[str] = []
        try:
            meta = ctx_meta or {}
            conv_id = meta.get("conv_id")
            if conv_id:
                keys.append(conv_scope_key(conv_id))
            for quest_id in self._meta_quest_ids(meta):
                keys.append(quest_scope_key(quest_id))
            if self.cfg.recent_context_global_enabled:
                keys.append(GLOBAL_SCOPE_KEY)
        except Exception:  # noqa: BLE001
            return []
        return keys

    def _anticipation_scope_keys(self, ctx_meta: Optional[Dict[str, Any]]) -> List[str]:
        """The ANTICIPATION engine's scope keys for this run (see core/anticipation.py):
        ``conv:<conv_id>`` when a conversation id is in scope, ``quest:<quest_id>`` for every quest
        id in scope (``quest_id`` and/or the list ``quest_ids``), plus always ``"global"`` --
        narrowest first, which is the precedence ``Anticipator.observe`` honors on a score tie. Same
        key vocabulary as the warm recent-context store (``core.recent_context``). Never raises; []
        on any failure."""
        keys: List[str] = []
        try:
            meta = ctx_meta or {}
            conv_id = meta.get("conv_id")
            if conv_id:
                keys.append(conv_scope_key(conv_id))
            for quest_id in self._meta_quest_ids(meta):
                keys.append(quest_scope_key(quest_id))
            keys.append(GLOBAL_SCOPE_KEY)
        except Exception:  # noqa: BLE001
            return []
        return keys

    # --- per-goal context selection (each deep goal gets its OWN context) -----

    def assemble_for_goal(self, goal: str, *,
                           ctx_meta: Optional[Dict[str, Any]]) -> str:
        """Select PER-GOAL context for a single deep goal condition (text only). Thin wrapper over
        ``_assemble_for_goal_with_cards`` for any caller that only needs the rendered block."""
        text, _cards = self._assemble_for_goal_with_cards(goal, ctx_meta=ctx_meta)
        return text

    def bounded_goal_assembly(
        self, goal_text: str, goal_meta: Dict[str, Any], *,
        turn_context: Optional[Any] = None, ctx_meta: Optional[Dict[str, Any]] = None,
        status: Optional[Callable[[str], None]] = None, gathering_text: str = "",
    ) -> Optional[Any]:
        """The context assembler's result for ONE deep goal, or None. Never raises, and never
        waits past ``context_assembly_timeout_seconds()`` -- the same wall-clock budget the
        turn-start assembly gets, with the same soft ``assembly_deadline`` in ``meta`` so a
        deadline-aware assembler hands back a PARTIAL result instead of overrunning it.

        This used to be a bare ``assemble()`` call with no bound at all, run BEFORE the worker
        spawned and after the turn-start assembly had already timed out on the same store: on a
        card store large enough to blow the budget once, the deep run sat silent for minutes
        competing with its own still-running first attempt.

        ``turn_context`` (the run's ``TurnCardCache``) is passed only for a deep run with exactly
        ONE goal, whose request is the one the turn-start assembly already served: that assembly
        is reused if it finished, waited for (bounded) if it is still running, and never run a
        second time. It is ignored when its scope tags differ from ``ctx_meta``'s, so a result
        assembled for one quest can never ground a run scoped to another. A fan-out subgoal has
        its own focus and always assembles for itself.

        ``status`` is told (once, with ``gathering_text``) just before this actually waits on an
        assembly, and again if it gives up, so a slow store is never a silent pause."""
        budget = context_assembly_timeout_seconds()
        said_gathering = False

        def say(text: str) -> None:
            if status is None or not text:
                return
            try:
                status(text)
            except Exception:  # noqa: BLE001 -- a status callback must never break the run
                pass

        def announce_gathering() -> None:
            nonlocal said_gathering
            if not said_gathering:
                said_gathering = True
                say(gathering_text)

        def give_up(reason: str) -> None:
            timeout_count = record_context_assembly_timeout()
            log.warning(
                "Deep-run context assembly timed out after %.1fs %s; the deep run proceeds "
                "without that context (QAR_CONTEXT_ASSEMBLY_TIMEOUT_SECONDS to adjust; total "
                "timeouts this process: %d)", budget, reason, timeout_count)
            say(CONTEXT_DROPPED_STATUS)

        if (turn_context is not None
                and as_tag_list((getattr(turn_context, "meta", None) or {}).get("scope_tags"))
                == as_tag_list((ctx_meta or {}).get("scope_tags"))):
            assembled, origin = turn_context.turn_start_context(budget, on_wait=announce_gathering)
            if origin in ("reused", "joined"):
                log.info("Deep-run context: %s the turn-start assembly instead of assembling "
                         "this goal a second time", origin)
                return assembled
            if origin == "pending":
                give_up("waiting for the turn-start assembly, which is still running")
                return None
        announce_gathering()
        assembler = self.context_assembler
        pool = ThreadPoolExecutor(max_workers=1)
        try:
            future = pool.submit(
                lambda: assembler.assemble(goal_text, meta=with_assembly_deadline(goal_meta)))
            return future.result(timeout=budget)
        except FuturesTimeoutError:
            give_up("with no partial result")
            return None
        except Exception:  # noqa: BLE001 (assembly must never break the run)
            log.debug("per-goal context assembly failed", exc_info=True)
            return None
        finally:
            try:
                pool.shutdown(wait=False)
            except Exception:  # noqa: BLE001
                pass

    def _assemble_for_goal_with_cards(
        self, goal: str, *, ctx_meta: Optional[Dict[str, Any]],
        turn_context: Optional[Any] = None,
        status: Optional[Callable[[str], None]] = None, gathering_text: str = "",
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """Select PER-GOAL context for a single deep goal condition. Renders a block from the
        wired ``context_assembler`` (targeting THIS goal, not the shared run-level message), the
        WARM recent-context store's own scoped warm set (see core/recent_context.py -- the SAME
        completeness guarantee a chat turn gets, so a deep/background task benefits from warm
        context too, not just the interactive turn), plus a relevant CURRENT-conversation slice
        from the wired ``conversation_store``. Returns ``(rendered_text, card_metadata)`` --
        ``card_metadata`` is the merged fresh + surviving-recent card list this goal's context
        actually included (fresh cards first, dedupe-fresh-wins), so the caller can ``record()``
        it back to the warm store after the goal completes (see ``run_one`` in ``_run_deep``), the
        same way the main turn does. Returns ``("", [])`` when nothing is wired or found. Never
        raises: a degraded source is simply skipped.

        The assembler read is BOUNDED (see ``bounded_goal_assembly``, which also explains
        ``turn_context``, ``status`` and ``gathering_text``); the warm-set merge and the
        conversation slice are local reads and unchanged."""
        if (ctx_meta or {}).get(RECIPE_SKIP_GOAL_CONTEXT):
            return "", []           # a saved operation: the runner grounds itself, no context search
        parts: List[str] = []
        fresh_card_ids: set = set()
        fresh_card_meta: List[Dict[str, Any]] = []
        goal_text = (goal or "").strip()

        # Load the scoped warm set ONCE (used both for the recent_item_usage hint below and for
        # the recent-turn merge further down), gated against the GOAL text (not the run-level
        # message -- each subgoal gets memory relevant to ITS own focus).
        recent_records: List[Dict[str, Any]] = []
        recent_hint: Dict[str, List[str]] = {}
        if self.recent_context is not None and self.cfg.recent_context_enabled and goal_text:
            try:
                scope_keys = self._recent_scope_keys(ctx_meta)
                if scope_keys:
                    recent_records = self.recent_context.load(scope_keys)
                    recent_hint = build_item_usage_hint(recent_records, goal_text)
            except Exception:  # noqa: BLE001
                log.debug("per-goal recent-context load failed", exc_info=True)
                recent_records, recent_hint = [], {}

        if self.context_assembler is not None and goal_text:
            try:
                # A fresh dict for THIS goal's hint: never inherit the run-level ``ctx_meta``'s own
                # ``recent_item_usage`` (built for the user's whole message, not this subgoal) when
                # this goal's own scoped load produced no hint.
                goal_meta = dict(ctx_meta or {})
                if recent_hint:
                    goal_meta["recent_item_usage"] = recent_hint
                else:
                    goal_meta.pop("recent_item_usage", None)
                assembled = self.bounded_goal_assembly(
                    goal_text, goal_meta, turn_context=turn_context, ctx_meta=ctx_meta,
                    status=status, gathering_text=gathering_text)
                if assembled is not None:
                    cv = materialize_deep_context(assembled)
                    if cv:
                        parts.append("--- CONTEXT SELECTED FOR THIS GOAL ---\n" + cv)
                    fresh_card_meta = [
                        cm for cm in (getattr(assembled, "card_metadata", None) or [])
                        if isinstance(cm, dict) and cm.get("id")
                    ]
                    fresh_card_ids = {cm.get("id") for cm in fresh_card_meta}
            except Exception:  # noqa: BLE001 — assembly must never break the run
                log.debug("per-goal context assembly failed", exc_info=True)

        recent_entries: List[Dict[str, Any]] = []
        if recent_records:
            try:
                # The turn's time_range (when ``_derive_goal_condition`` parsed one; see run())
                # rides in ctx_meta, so a deep goal's recent-context set honors the same hard
                # time filter as the main turn. Absent key: byte-for-byte today's behavior.
                goal_time_range = (ctx_meta or {}).get("time_range")
                filtered = filter_relevant(
                    recent_records, goal_text, is_followup=False,
                    max_cards=self.cfg.recent_context_max_cards,
                    time_range=goal_time_range)
                survivors = [r for r in filtered if r.get("id") not in fresh_card_ids]
                recent_text, recent_entries = render_recent_cards(
                    survivors, goal_text, time_range=goal_time_range)
                if recent_text:
                    parts.append(recent_text)
            except Exception:  # noqa: BLE001 — recent-context merge must never break the run
                log.debug("per-goal recent-context merge failed", exc_info=True)
                recent_entries = []

        conv_id = (ctx_meta or {}).get("conv_id")
        if self.conversation_store is not None and conv_id and goal_text:
            try:
                slc = self.conversation_store.current_slice(conv_id, goal)
                txt = (getattr(slc, "text", "") or "").strip()
                if txt:
                    parts.append("--- RELEVANT CONVERSATION FOR THIS GOAL ---\n" + txt)
            except Exception:  # noqa: BLE001 — store must never break the run
                log.debug("per-goal conversation slice failed", exc_info=True)
        return "\n\n".join(parts), fresh_card_meta + recent_entries

    def widen_for_goal(self, goal: str, query: str, round_idx: int, *,
                        ctx_meta: Optional[Dict[str, Any]]) -> str:
        """Pull MORE context for a retry that reported it lacked context. Widens by round:
        a fresh assembler read targeting the verifier's ``context_query``, WIDER conversation
        retrieval (the current slice plus related OTHER conversations in scope), and a targeted
        retrieval grep/read of the missing term. ``round_idx`` (1-based) grows the budget so each
        retry can see more than the last. Returns "" when nothing extra is found. Never raises."""
        q = (query or goal or "").strip()
        if not q:
            return ""
        parts: List[str] = []
        # 1) Re-run the assembler against the SPECIFIC missing context the verifier named.
        if self.context_assembler is not None:
            try:
                assembled = self.context_assembler.assemble(q, meta=ctx_meta or None)
                cv = (getattr(assembled, "context_view", "") or "").strip()
                if cv:
                    parts.append("--- ADDITIONAL CONTEXT (" + q[:80] + ") ---\n" + cv)
            except Exception:  # noqa: BLE001
                log.debug("widen assembler read failed", exc_info=True)
        # 2) Widen the conversation: the current slice PLUS related other conversations, allowing
        #    more characters/conversations on each successive round.
        conv_id = (ctx_meta or {}).get("conv_id")
        conv_scope = (ctx_meta or {}).get("conv_scope")
        if self.conversation_store is not None and conv_scope:
            try:
                rel = self.conversation_store.related_slices(
                    q, conv_scope, exclude_conv_id=conv_id or None,
                    max_convs=min(3 + round_idx, 8),
                    max_chars=6000 + 2000 * round_idx)
                txt = (getattr(rel, "text", "") or "").strip()
                if txt:
                    parts.append("--- RELATED CONVERSATIONS ---\n" + txt)
            except Exception:  # noqa: BLE001
                log.debug("widen related slices failed", exc_info=True)
        # 3) Targeted retrieval read: grep the named term across the corpus for the next attempt.
        if self.retrieval is not None:
            try:
                obs = self.retrieval.grep(q, max_hits=min(10 + 5 * round_idx, 40))
                hits = getattr(obs, "hits", None) or []
                if hits:
                    lines = []
                    for h in hits[:min(10 + 5 * round_idx, 40)]:
                        if isinstance(h, dict):
                            lines.append(f"{h.get('rel_path','?')}:{h.get('line_no','?')}: "
                                         f"{str(h.get('line','')).strip()[:200]}")
                    if lines:
                        parts.append("--- RETRIEVAL HITS (" + q[:80] + ") ---\n"
                                     + "\n".join(lines))
            except Exception:  # noqa: BLE001
                log.debug("widen retrieval grep failed", exc_info=True)
        return "\n\n".join(parts)

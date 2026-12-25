"""The edits the card updater plans: read from a model's answer, placed in the person's scope, bounded and written to the card store."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set

log = logging.getLogger("quest-ai-runner.card_edits")


def read_edits(raw: Any) -> List[Dict[str, Any]]:  # standards-waive: logic-in-its-layer reads the edit shape of this runner's own card_edits tool
    """The edit dicts in a card-updater answer, in any shape models return: ``{"edits": [...]}``, a bare list, one ``{"card_id": ...}`` edit, or a list
    holding a wrapper object. [] for anything else."""
    if isinstance(raw, dict):
        if isinstance(raw.get("edits"), list):
            return [e for e in raw["edits"] if isinstance(e, dict)]
        return [raw] if raw.get("card_id") else []
    if not isinstance(raw, list):
        return []
    out: List[Dict[str, Any]] = []
    for element in raw:
        if isinstance(element, dict) and isinstance(element.get("edits"), list):
            out.extend(e for e in element["edits"] if isinstance(e, dict))
        elif isinstance(element, dict) and element.get("card_id"):
            out.append(element)
    return out


def proposed_card_text(edit: Mapping[str, Any]) -> str:
    """The text that stands for a would-be card in the similarity check: name, description, then each added item's ``why`` and note text. "" when the edit
    says nothing to match on."""
    parts = [str(edit.get(key)).strip() for key in ("name", "description") if isinstance(edit.get(key), str) and str(edit.get(key)).strip()]
    for item in edit.get("add") or []:
        if not isinstance(item, dict):
            continue
        locator = item.get("locator")
        note = locator.get("text") if isinstance(locator, dict) else ""
        parts.extend(str(value).strip() for value in (item.get("why"), note) if isinstance(value, str) and value.strip())
    return "\n".join(parts)


def scoped_card_id(card_id: str, user_id: Optional[str]) -> str:
    """``card_id`` under the user's prefix, so cards never cross users. An id already carrying it is unchanged; so is every id when there is no user."""
    cid = (card_id or "").strip()
    if not user_id:
        return cid
    prefix = f"u:{user_id}:"
    return cid if cid.startswith(prefix) else prefix + cid


def render_cards(cards: Sequence[Any]) -> str:
    """The current relevant cards (id, title, a few files) as the updater prompt shows them, so it can correct existing ones."""
    lines: List[str] = []
    for card in list(cards)[:8]:
        if not isinstance(card, dict):
            continue
        line = f"- [{card.get('id', '?')}] {card.get('title') or card.get('summary') or ''}".rstrip()
        files = [str(f) for f in (card.get("files") or [])][:5]
        lines.append(line + ("  (files: " + ", ".join(files) + ")" if files else ""))
    return "\n".join(lines)


@dataclass(frozen=True)
class EditBounds:
    """How much one run may write, and how alike an existing card must be to take a would-be new one (1.0 or more: never)."""
    cards: int
    edits_per_card: int
    merge_similarity: float
    user_id: Optional[str] = None
    known_ids: frozenset = frozenset()                  # the cards the updater was shown, the only ones it can mean to update
    scope_tags: Optional[List[str]] = None


def merged_into(store: Any, edit: Mapping[str, Any], cid: str, bounds: EditBounds) -> str:
    """The card a would-be new one is written to instead, where the store can find a clearly alike card of the same user; else ``cid``."""
    finder = getattr(store, "find_similar_card", None)
    if cid in bounds.known_ids or not callable(finder) or bounds.merge_similarity >= 1.0:
        return cid
    text = proposed_card_text(edit)
    if not text:
        return cid
    try:
        match = finder(text, user_id=bounds.user_id, min_score=bounds.merge_similarity)
    except Exception:  # noqa: BLE001 — merging is best-effort: create instead
        log.debug("card-merge similarity check failed", exc_info=True)
        return cid
    return match.strip() if isinstance(match, str) and match.strip() else cid


def stamped(item: Dict[str, Any], now: float) -> Dict[str, Any]:
    """``item`` with a time. The card content model ranks and trims by ``ts``, and the updater model has no clock."""
    try:
        if float(item.get("ts") or 0.0) > 0.0:
            return item
    except (TypeError, ValueError):
        pass
    item["ts"] = now
    return item


def card_changes(edit: Mapping[str, Any], most: int) -> Dict[str, Any]:
    """The arguments of one ``update_card`` call, at most ``most`` item operations; {} when the edit changes nothing."""
    fields = {key: str(edit[key]).strip() for key in ("name", "description") if isinstance(edit.get(key), str) and edit[key].strip()}
    add = [stamped(it, time.time()) for it in (edit.get("add") or []) if isinstance(it, dict)][:most]
    replace = [(str(r.get("item_id") or "").strip(), r.get("item")) for r in (edit.get("replace") or []) if isinstance(r, dict)][:max(0, most - len(add))]
    replace = [(item_id, item) for item_id, item in replace if item_id and isinstance(item, dict)]
    remove = [str(r) for r in (edit.get("remove") or []) if isinstance(r, (str, int))][:max(0, most - len(add) - len(replace))]
    if not (fields or add or replace or remove):
        return {}
    return {"add": add or None, "replace": replace or None, "remove": remove or None, "fields": fields or None}


def apply_edits(store: Any, edits: Sequence[Mapping[str, Any]], bounds: EditBounds) -> int:
    """Write ``edits`` to the card store and say how many cards took one. Each is on its own: a failing one does not stop the rest.

    ``scope_tags`` are passed on every write so a card this run touches is joined with the quests it is scoped to, never overwritten."""
    written: Set[int] = set()
    for index, edit in enumerate(list(edits)[:bounds.cards]):
        try:
            cid = scoped_card_id(str(edit.get("card_id") or "").strip(), bounds.user_id)
            if not cid:
                continue
            cid = merged_into(store, edit, cid, bounds)
            changes = card_changes(edit, bounds.edits_per_card)
            if changes and store.update_card(cid, scope_tags=bounds.scope_tags or None, **changes):
                written.add(index)
        except Exception:  # noqa: BLE001 — one bad edit must not stop the rest
            log.debug("applying a card edit failed", exc_info=True)
    return len(written)

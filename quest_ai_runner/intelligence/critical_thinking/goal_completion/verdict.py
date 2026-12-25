"""The done-check's answer read into its typed shape.

Role: it reads the structured fields a judging call returned. It calls no model and reads no prose for meaning."""
from __future__ import annotations

from typing import Any, Dict, List, Mapping

MAX_UNREAD_PAGES = 3
BLOCKERS = ("more_work", "evidence_only", "format_only", "needs_person", "tool_failure")
TEXTS = ("reason", "next_action", "progress_gap", "progress_next", "context_query", "question", "member_ref")
FLAGS = ("met", "need_more_context", "asks_person", "states_requested_facts", "claims_unexecuted")


def clean_unread_pages(raw: Any) -> List[str]:  # standards-waive: logic-in-its-layer moved from the old loop unchanged; the hub has no work verifier yet
    """The verdict's structured ``unread_pages`` list, kept to at most three distinct http(s) addresses (shape check on a field, no text scan)."""
    if not isinstance(raw, list):
        return []
    kept: List[str] = []
    for item in raw:
        url = str(item or "").strip()
        if url.lower().startswith(("http://", "https://")) and url not in kept:
            kept.append(url)
    return kept[:MAX_UNREAD_PAGES]


def verdict_of(raw: Mapping[str, Any], check_support: bool) -> Dict[str, Any]:
    blocker = str(raw.get("blocker") or "").strip().lower()
    next_tier = raw.get("next_tier")
    verdict: Dict[str, Any] = {name: str(raw.get(name) or "").strip() for name in TEXTS}
    verdict.update({name: bool(raw.get(name)) for name in FLAGS})
    verdict["next_tier"] = (str(next_tier).strip() or None) if next_tier else None
    verdict["blocker"] = blocker if blocker in BLOCKERS else "more_work"
    verdict["asked_of"] = "member" if str(raw.get("asked_of") or "").strip().lower() == "member" else "asker"
    verdict["unread_pages"] = clean_unread_pages(raw.get("unread_pages"))
    # Support counts only when it is the ONLY failure: a real gap is fixed by the goal loop, and a support rewrite must not spend its retry.
    verdict["claims_unsupported"] = bool(check_support and raw.get("claims_unsupported")
                                         and not raw.get("need_more_context") and not raw.get("claims_unexecuted"))
    return verdict

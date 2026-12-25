"""What a deep worker reads of the assembled cards: each pasted whole, or a file left as a pointer for the worker to open.

Role: it renders the assembled context it is handed and calls no model."""
from __future__ import annotations

from typing import Any, Dict, List


def materialize_deep_context(assembled: Any) -> str:  # standards-waive: logic-in-its-layer moved from the old loop unchanged; it renders this runner's card shape
    """Render the per-goal DEEP context from the assembled ``card_metadata``, choosing PASTE vs
    POINTER per item. Never raises.

    Each card carries its VERBATIM ``rendered_section`` (its whole rendered block: summary + file
    listings + content + conventions) plus its structured items (each ``{type, why, locator,
    text, deliver, pointer_eligible}``). When a card has a ``rendered_section`` we paste it
    VERBATIM, except that each item the consolidator tagged ``deliver=="pointer"`` (only ever a
    file, since the worker can re-read it) has its pasted text fragment SWAPPED for a short
    pointer line, so the file's full body is not duplicated. A card WITHOUT a ``rendered_section``
    (e.g. a stub assembler or a deployment that emits only items) falls back to the prior
    item-only rebuild under a ``### <title>`` header. When the assembled context carries neither
    sections nor items (e.g. a file-only deployment), this falls back to the plain
    ``context_view`` (today's behavior, byte-for-byte), so the change is never worse.
    """
    def _label(it: dict) -> str:
        # WHAT the reference points at (a file's path, a collection's name/id). MUST mirror
        # adapters.card_content_render.locator_label; kept inline so the core brain never imports
        # an adapter. Keep the two in sync.
        itype = it.get("type", "note")
        loc = it.get("locator") if isinstance(it.get("locator"), dict) else {}
        if itype == "file":
            return str(loc.get("path") or "").strip()
        if itype == "collection":
            name = str(loc.get("name") or loc.get("collection") or "").strip()
            cid = str(loc.get("id") or "").strip()
            if name and cid:
                return f"{name} ({cid})"
            return name or cid
        if itype == "conversation":
            return str(loc.get("conv_id") or loc.get("id") or "").strip()
        if itype == "query":
            return str(loc.get("query") or loc.get("text") or "").strip()
        if itype == "note":
            return ""
        return str(loc.get("name") or loc.get("id") or loc.get("path") or "").strip()

    def _frag(it: dict) -> str:
        # The exact fragment a content item contributed to a rendered section (header + indented
        # body). MUST mirror adapters.card_content_render.render_block_lines; kept inline so the
        # core brain never imports an adapter. Keep the two in sync.
        itype = it.get("type", "note")
        why = it.get("why", "")
        text = it.get("text", "") or ""
        label = _label(it)
        head = f"  - ({itype})"
        if label:
            head += f" {label}"
            if why:
                head += f" -- {why}"
        elif why:
            head += f" {why}"
        lines = [head]
        for rl in text.splitlines() or [text]:
            lines.append(f"      {rl}")
        return "\n".join(lines)

    try:
        cms = [cm for cm in (getattr(assembled, "card_metadata", None) or [])
               if isinstance(cm, dict)]
        has_sections = any(cm.get("rendered_section") for cm in cms)
        has_items = any(cm.get("items") for cm in cms)
        if not has_sections and not has_items:
            return (getattr(assembled, "context_view", "") or "").strip()
        blocks: List[str] = []
        for cm in cms:
            items = cm.get("items") or []
            rendered = cm.get("rendered_section") or ""
            if rendered:
                # Paste the VERBATIM section; swap each pointer-delivered file item's fragment for
                # a pointer line (guard: only swap if the fragment is found in the section).
                section = rendered
                for it in items:
                    if not isinstance(it, dict):
                        continue
                    locator = it.get("locator") if isinstance(it.get("locator"), dict) else {}
                    path = locator.get("path")
                    if it.get("deliver") == "pointer" and it.get("pointer_eligible") and path:
                        why = (it.get("why") or "").strip()
                        pointer_line = (
                            f"  - (file) {why} -> read this file fresh if needed: {path}"
                        )
                        frag = _frag(it)
                        if frag and frag in section:
                            section = section.replace(frag, pointer_line, 1)
                        else:
                            raw = it.get("text", "")
                            if raw and raw in section:
                                section = section.replace(raw, pointer_line, 1)
                if section.strip():
                    blocks.append(section)
                continue
            # No rendered_section: prior item-only rebuild.
            if not items:
                continue
            title = cm.get("title") or cm.get("id") or "context"
            lines: List[str] = []
            for it in items:
                if not isinstance(it, dict):
                    continue
                locator = it.get("locator") if isinstance(it.get("locator"), dict) else {}
                path = locator.get("path")
                if it.get("deliver") == "pointer" and it.get("pointer_eligible") and path:
                    why = (it.get("why") or "").strip()
                    # NB: a pointer is ALWAYS a file (the worker can open it itself).
                    lines.append(
                        f"- (file) {why} -> read this file fresh if needed: {path}"
                    )
                else:
                    text = it.get("text") or ""
                    if text:
                        lines.append(text)
            if lines:
                blocks.append(f"### {title}\n" + "\n".join(lines))
        rendered_all = "\n\n---\n\n".join(blocks).strip()
        return rendered_all or (getattr(assembled, "context_view", "") or "").strip()
    except Exception:  # noqa: BLE001 — materialization must never break the run
        return (getattr(assembled, "context_view", "") or "").strip()

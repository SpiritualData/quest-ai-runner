"""Which part of a wired context assembler keeps cards that can be updated.

Role: capability detection by shape. It reads no card and writes none."""
from __future__ import annotations

from typing import Any, Optional

from hubofhubs.api import find_assembler


def card_update_store(assembler: Any) -> Optional[Any]:  # standards-waive: logic-in-its-layer knows this runner's composite assembler shapes
    """Return the underlying card store that exposes the card-update API, or None. Never raises.

    GENERIC capability detection (no hardcoded ``FileContextStore`` type check): an object is
    card-update-capable when it exposes callable ``update_card`` AND ``add_content``. The wired
    ``context_assembler`` may BE such a store, or may be a composite/hybrid that wraps one, so this
    unwraps the known wrapper shapes (a ``CompositeContextAssembler``'s ``_assemblers`` list, a
    ``HybridContextAssembler``'s ``_keyword``/``_vector`` arms) and returns the first capable inner
    store it finds. Returns None when nothing card-update-capable is reachable.
    """
    def _is_capable(obj: Any) -> bool:
        return bool(obj is not None
                    and callable(getattr(obj, "update_card", None))
                    and callable(getattr(obj, "add_content", None)))

    return find_assembler(assembler, _is_capable)

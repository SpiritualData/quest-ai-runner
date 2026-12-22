"""The kept rows of stopped work, in Quest's database: the Quest client calls a runner on any machine goes on from (``/api/kept-outputs``). A mixin of ``QuestClient``: methods only.

Every call raises on failure (``QuestApiError``): a path whose rows cannot be read must stop, because taking them as empty would make a write twice. A server without the route answers 404."""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

KEPT = "/api/kept-outputs"


class KeptMixin:
    def kept_rows(self, path: str) -> Dict[str, Dict[str, Any]]:
        """GET /api/kept-outputs: every row of the path, by slot."""
        return dict((self._request("GET", KEPT, params={"path": path}) or {}).get("rows") or {})

    def put_kept_row(self, path: str, slot: str, row: Mapping[str, Any]) -> None:
        """PUT /api/kept-outputs: keep one row, replacing what the slot held."""
        self._request("PUT", KEPT, body={"path": path, "slot": slot, "row": dict(row)})

    def claim_kept_row(self, path: str, slot: str, row: Mapping[str, Any], held_stamp: Optional[str] = None) -> bool:
        """POST /api/kept-outputs/claim: keep the row only when the slot still holds the row with ``held_stamp`` (None: nothing). False when someone else was first."""
        body: Dict[str, Any] = {"path": path, "slot": slot, "row": dict(row)}
        if held_stamp is not None:
            body["heldStamp"] = held_stamp
        return bool((self._request("POST", f"{KEPT}/claim", body=body) or {}).get("claimed"))


class QuestKept:
    """The store the hub's Continue a path from kept outputs reads and writes through, over a Quest client."""

    def __init__(self, client: Any) -> None:
        self.client = client

    def read(self, path: str) -> Mapping[str, Mapping[str, Any]]:
        return self.client.kept_rows(path)

    def put(self, path: str, slot: str, row: Mapping[str, Any]) -> None:
        self.client.put_kept_row(path, slot, row)

    def claim(self, path: str, slot: str, row: Mapping[str, Any], held: Optional[Mapping[str, Any]] = None) -> bool:
        return self.client.claim_kept_row(path, slot, row, None if held is None else str(held.get("stamp") or ""))

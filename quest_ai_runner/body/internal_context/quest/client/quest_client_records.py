"""The Quest client calls for collection entries and account settings (``tools_quest_records`` runs on these)."""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult

SETTINGS_PATH = "/api/preferences/assistant/settings"


class RecordsMixin:
    def create_entry(self, collection_id: str, field_values: Mapping[str, Any], *, created_at: Optional[str] = None) -> WriteResult:
        """POST /api/data/entries: one entry. A habit keeps one entry per period, so this updates the day's entry when there is one."""
        body: Dict[str, Any] = {"collectionId": collection_id, "fieldValues": dict(field_values)}
        if created_at:
            body["createdAt"] = created_at
        return self._write("POST", "/api/data/entries", body=body, label="Adding the entry")

    def update_entry(self, collection_id: str, entry_id: str, field_values: Mapping[str, Any]) -> WriteResult:
        """PUT /api/data/entries/{id}: the field values given are merged over the stored ones."""
        return self._write("PUT", f"/api/data/entries/{entry_id}", params={"collection_id": collection_id},
                           body={"fieldValues": dict(field_values)}, label="Updating the entry")

    def delete_entry(self, collection_id: str, entry_id: str) -> WriteResult:
        """DELETE /api/data/entries/{id}."""
        return self._write("DELETE", f"/api/data/entries/{entry_id}", params={"collection_id": collection_id}, label="Removing the entry")

    def read_account_settings(self) -> Dict[str, Any]:
        """The settings Quest lets an assistant change (names, values, choices), what is changed only in the app, and the person's day and zone."""
        self._require()
        return self._request("GET", SETTINGS_PATH) or {}

    def change_account_setting(self, key: str, value: Any, devices: Optional[Dict[str, bool]] = None):
        """PATCH /api/preferences/assistant/settings: change one setting. ``devices`` puts each device's own earlier value back (an undo of a device switch)."""
        body: Dict[str, Any] = {"key": key, "value": value}
        if devices:
            body["devices"] = devices
        return self._write("PATCH", "/api/preferences/assistant/settings", body=body, label="Changing the setting")

"""The Quest client calls for collection entries and account settings (``tools_quest_records`` runs on these)."""
from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence

from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult

SETTINGS_PATH = "/api/preferences/assistant/settings"


class RecordsMixin:
    def create_entry(self, collection_id: str, field_values: Mapping[str, Any], *, created_at: Optional[str] = None,
                     tags: Optional[Sequence[str]] = None, linked_quest_ids: Optional[Sequence[str]] = None) -> WriteResult:
        """POST /api/data/entries: one entry. A habit keeps one entry per period, so this updates the day's entry when there is one."""
        body: Dict[str, Any] = {"collectionId": collection_id, "fieldValues": dict(field_values)}
        if created_at:
            body["createdAt"] = created_at
        if tags:
            body["tags"] = list(tags)
        if linked_quest_ids:
            body["linkedQuestIds"] = list(linked_quest_ids)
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

    def remember_preference(self, text: str, *, quest_id: Optional[str] = None, replace: bool = False, about: str = "") -> WriteResult:
        """One stated preference added to the quest's preferences, with no quest to the scheduling instructions, or (``about`` "replies") to how they like to be answered."""
        return self.edit_quest_text(about if about == "replies" else "preferences" if quest_id else "scheduling", text, quest_id=quest_id, add=not replace, user_requested=True)

    def edit_quest_text(self, field: str, value: str, *, quest_id: Optional[str] = None, add: bool = True, user_requested: bool = False,
                        human_statement: str = "") -> WriteResult:
        """POST /api/preferences/assistant/quest-text: add to a text or replace it; the server keeps the earlier text and answers its ``revision_id``."""
        body: Dict[str, Any] = {"field": field, "value": value, "add": add, "userRequested": user_requested, "humanStatement": human_statement,
                                **({"questId": quest_id} if quest_id else {})}
        return self._write("POST", "/api/preferences/assistant/quest-text", body=body, label="Writing the text")

    def restore_quest_text(self, revision_id: str) -> WriteResult:
        """POST /api/preferences/assistant/quest-text/restore: the earlier text put back."""
        return self._write("POST", "/api/preferences/assistant/quest-text/restore", body={"revisionId": revision_id}, label="Putting the earlier text back")

    def list_areas(self):
        """The areas of life a quest can be in: ``[{"id", "name"}]`` (GET /api/categories/explore/planets)."""
        self._require()
        answer = self._request("GET", "/api/categories/explore/planets") or {}
        return [{"id": row.get("id"), "name": row.get("name")} for row in answer.get("items") or []]

    def set_quest_area(self, quest_id: str, category_id: str) -> WriteResult:
        """PUT /api/quests/{quest_id}/area-of-life: the quest's one area of life."""
        return self._write("PUT", f"/api/quests/{quest_id}/area-of-life", body={"categoryId": category_id}, label="Changing the area of life")

    def set_quest_state(self, quest_id: str, state: str) -> WriteResult:
        """POST /api/quests/{quest_id}/archive, /unarchive or /achieve: the quest is ``archived``, ``active`` again or ``completed``."""
        path = {"archived": "archive", "active": "unarchive", "completed": "achieve"}[state]
        return self._write("POST", f"/api/quests/{quest_id}/{path}", body={"outcomes": []} if state == "completed" else {}, label="Changing the state of the quest")

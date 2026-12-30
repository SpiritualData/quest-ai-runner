"""AI reps and guidance: rosters, profile, corrections and guidance cards.

A mixin of ``QuestClient`` (see ``quest_client.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError, QuestNotConfigured, WriteResult, log


class RepsMixin:
    """AI reps and guidance: rosters, profile, corrections and guidance cards."""

    # --- team AI-rep registry (list/create; see get_ai_profile/update_ai_profile for ONE rep) -----

    def list_team_reps(self, *, team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/teams/{team_id}/reps — every AI rep registered on a team.

        A "rep" is a first-class persona in the team's AI-rep registry (see ``create_rep``), keyed
        by ``rep_id`` and (usually) a ``display_name``. Distinct from ``list_open_decisions_for_user``
        and from a plain human team member. Returns [] on any error.
        """
        try:
            self._require()
            tid = team_id or self.team_id
            if not tid:
                raise QuestNotConfigured("team_id is required to list team reps")
            resp = self._request("GET", f"/api/teams/{tid}/reps") or {}
            reps = resp.get("reps") if isinstance(resp, dict) else None
            return reps if isinstance(reps, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_team_reps failed: %s", e)
            return []

    def list_team_chat(self, *, team_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """GET /api/teams/{team_id}/chat — the team chat's recent messages, oldest first.

        Read-only. ``limit`` caps how many of the latest messages come back. Returns [] on any error.
        """
        try:
            self._require()
            tid = team_id or self.team_id
            if not tid:
                raise QuestNotConfigured("team_id is required to read the team chat")
            resp = self._request("GET", f"/api/teams/{tid}/chat", params={"limit": limit}) or {}
            msgs = resp.get("messages") if isinstance(resp, dict) else None
            return msgs if isinstance(msgs, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_team_chat failed: %s", e)
            return []

    def list_quest_ai_conversations(self, *, search: Optional[str] = None, quest_id: Optional[str] = None,
                                    limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """GET /api/quest-ai/conversations: the signed-in person's own Quest AI chats, newest first.

        Read-only. ``search`` matches the title or anything said in the chat. Raises on an API error.
        """
        self._require()
        params: Dict[str, Any] = {"limit": limit, "offset": offset}
        if search:
            params["search"] = search
        if quest_id:
            params["quest_id"] = quest_id
        resp = self._request("GET", "/api/quest-ai/conversations", params=params)
        return resp if isinstance(resp, list) else []

    def get_quest_ai_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """GET /api/quest-ai/conversations/{id}: one Quest AI chat with every message, both sides.

        Read-only. Raises on an API error (404 when the chat is not the signed-in person's).
        """
        self._require()
        return self._request("GET", f"/api/quest-ai/conversations/{conversation_id}") or {}

    def list_shared_chats(self) -> List[Dict[str, Any]]:
        """GET /api/conversations: the direct, group and team chats the signed-in person takes part in, newest first.

        Read-only. Raises on an API error.
        """
        self._require()
        resp = self._request("GET", "/api/conversations")
        rows = resp.get("conversations") if isinstance(resp, dict) else resp
        return rows if isinstance(rows, list) else []

    def list_shared_chat_messages(self, conversation_id: str, *, limit: int = 50,
                                  before: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/conversations/{id}/messages: a direct, group or team chat's messages, oldest first.

        Read-only. ``before`` (a message id) pages to older messages. Raises on an API error.
        """
        self._require()
        params: Dict[str, Any] = {"limit": limit}
        if before:
            params["before"] = before
        resp = self._request("GET", f"/api/conversations/{conversation_id}/messages", params=params) or {}
        return resp.get("messages") or []

    def send_shared_chat_message(self, conversation_id: str, message: str, *, reply_to_id: Optional[str] = None,
                                 mentioned_user_ids: Optional[List[str]] = None,
                                 client_message_id: Optional[str] = None) -> WriteResult:
        """POST /api/conversations/{id}/messages: post to a direct, group or team chat as the signed-in person.

        Everyone in the chat sees it at once, and an AI rep named in ``mentioned_user_ids`` answers. Pass the same
        ``client_message_id`` when retrying, so the message is stored once. Raises ``QuestWriteError`` on failure.
        """
        self._require()
        if not message.strip():
            raise ValueError("message cannot be empty")
        body: Dict[str, Any] = {"message": message, "mentioned_user_ids": mentioned_user_ids or []}
        if reply_to_id:
            body["reply_to_id"] = reply_to_id
        if client_message_id:
            body["client_message_id"] = client_message_id
        return self._write("POST", f"/api/conversations/{conversation_id}/messages", body=body, label="Sending the chat message")

    def create_rep(self, display_name: str, *, team_id: Optional[str] = None,
                   persona: Optional[str] = None, area: Optional[str] = None,
                   owner_user_id: Optional[str] = None) -> WriteResult:
        """POST /api/reps — register a new AI rep on a team.

        Omit ``owner_user_id`` for a PERSON-LESS rep (a character/persona that represents no real
        team member, just a named AI voice); pass it to attach the rep to a real person instead.
        ``persona`` is the rep's seed instructions/voice; ``area`` is a short human label for what
        it's for. Returns a ``WriteResult`` or raises ``QuestWriteError`` on failure rather than swallowing
        it: a caller that stores the returned ``rep_id`` must know it actually exists.
        """
        self._require()
        tid = team_id or self.team_id
        if not tid:
            raise QuestNotConfigured("team_id is required to create a rep")
        body: Dict[str, Any] = {"display_name": display_name, "teams": [tid]}
        if persona is not None:
            body["persona"] = persona
        if area is not None:
            body["area"] = area
        if owner_user_id is not None:
            body["owner_user_id"] = owner_user_id
        return self._write("POST", "/api/reps", body=body, label="Creating the rep")

    def update_rep(self, rep_id: str, fields: Dict[str, Any]) -> WriteResult:
        """PATCH /api/reps/{rep_id} — change a rep's ``display_name``, ``persona``, ``area`` or other
        profile fields. Send only what changes. The name is what recipients see on the rep's mail
        (subject prefix, sender name, signature), so rename a rep here rather than around it.
        Allowed to the rep's owner or creator, or an admin of its team; raises ``QuestWriteError``
        on a refusal.
        """
        self._require()
        return self._write("PATCH", f"/api/reps/{rep_id}", body=dict(fields), label="Updating the rep")

    # --- AI-rep profile (the rep <-> skill-file sync surface) -----------------

    def get_ai_profile(self, user_id: str, *, team_id: Optional[str] = None) -> Dict[str, Any]:
        """GET ALL data for a team member's AI rep.

        Returns ``{user_id, display_name, persona, learned_notes: [{id, text, created_at,
        source, message_id?}], updated_at}``. This is the single source of truth the runner
        renders into the rep's local Claude skill file(s). ``team_id`` defaults to the client's
        configured team.
        """
        try:
            tid = team_id or self.team_id
            if not tid:
                raise QuestNotConfigured("team_id is required to read an AI-rep profile")
            return self._request("GET", f"/api/teams/{tid}/members/{user_id}/ai-profile") or {}
        except QuestNotConfigured:
            raise
        except QuestApiError as e:
            # 404 = this member simply has no per-team AI rep profile (e.g. a registry-rep-only
            # executor). An expected state on every poll, not a warning.
            if getattr(e, "status", None) == 404:
                log.debug("no ai-profile for user %s on team: %s", user_id, e)
            else:
                log.warning("get_ai_profile failed for user %s: %s", user_id, e)
            return {}

    def update_ai_profile(self, user_id: str, *, display_name: Optional[str] = None,
                          persona: Optional[str] = None,
                          learned_notes: Optional[list] = None,
                          team_id: Optional[str] = None) -> WriteResult:
        """PUT edits to a rep's profile (display_name and/or persona).

        NOTE: learned_notes are no longer stored on the rep profile. Feedback/corrections
        are stored as guidance cards (via add_rep_correction) and loaded via list_guidance_cards.

        Only the fields you pass are sent, so a local edit to just the persona pushes up only the
        persona. Returns a ``WriteResult`` holding the updated profile; a failure raises ``QuestWriteError``.
        ``team_id`` defaults to the client's configured team.
        """
        tid = team_id or self.team_id
        if not tid:
            raise QuestNotConfigured("team_id is required to update an AI-rep profile")
        body: Dict[str, Any] = {}
        if display_name is not None:
            body["display_name"] = display_name
        if persona is not None:
            body["persona"] = persona
        if learned_notes is not None:
            body["learned_notes"] = learned_notes
        return self._write("PUT", f"/api/teams/{tid}/members/{user_id}/ai-profile", body=body,
                           label="Updating the rep profile")

    def add_rep_correction(self, user_id: str, correction: str, *,
                           message_id: Optional[str] = None,
                           task_type: Optional[str] = None,
                           team_id: Optional[str] = None) -> WriteResult:
        """POST a rep correction as a guidance card (not as rep.learned_notes).

        Feedback is stored as guidance cards in the Quest guidance collection,
        not as rep-specific notes. This makes feedback available to all reps
        while allowing rep-specific filtering via tags.

        Args:
            user_id: The rep being corrected.
            correction: The feedback/correction text.
            message_id: Optional chat message reference.
            task_type: Optional task type (plan, answer, deep, etc.).
            team_id: Team ID (defaults to client's configured team).

        Returns:
            A ``WriteResult`` holding the created guidance card dict {id, title, body, tags, ...}; a failure raises
            ``QuestWriteError``.
        """
        tid = team_id or self.team_id
        if not tid:
            raise QuestNotConfigured("team_id is required to add a rep correction")
        body: Dict[str, Any] = {"correction": correction}
        if message_id is not None:
            body["message_id"] = message_id
        if task_type is not None:
            body["task_type"] = task_type
        return self._write("POST", f"/api/teams/{tid}/members/{user_id}/corrections", body=body,
                           label="Saving the correction")

    def list_guidance_cards(self, *, rep_id: Optional[str] = None,
                            source: Optional[str] = None,
                            task_type: Optional[str] = None,
                            team_id: Optional[str] = None,
                            limit: int = 100) -> List[Dict[str, Any]]:
        """GET guidance cards for this team, optionally filtered by rep/source/task.

        Returns guidance cards that can be loaded by the dynamic loader for
        UniversalGuidanceProvider. Cards can be filtered by:
        - rep_id: guidance specific to this rep (rep:rep_id tag)
        - source: guidance from this source (source:feedback, source:correction, etc.)
        - task_type: guidance for this task type (task:plan, task:answer, etc.)

        Returns: List of guidance card dicts {id, title, body, tags, description, ...}.
        """
        try:
            tid = team_id or self.team_id
            if not tid:
                raise QuestNotConfigured("team_id is required to list guidance cards")

            params: Dict[str, Any] = {"limit": limit}
            if rep_id:
                params["rep_id"] = rep_id
            if source:
                params["source"] = source
            if task_type:
                params["task_type"] = task_type

            resp = self._request(
                "GET",
                f"/api/teams/{tid}/guidance-cards",
                params=params,
            ) or {}
            return list(resp.get("cards") or resp or []) if isinstance(resp, dict) else (
                list(resp) if isinstance(resp, list) else []
            )
        except QuestApiError as e:
            if e.status == 404:
                log.info("list_guidance_cards: endpoint not available on this backend (404) — skipping")
            else:
                log.warning("list_guidance_cards failed: %s", e)
            return []
        except QuestNotConfigured as e:
            log.warning("list_guidance_cards failed: %s", e)
            return []

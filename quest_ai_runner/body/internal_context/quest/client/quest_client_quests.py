"""Quests: teams, fields, lifecycle, notes, events, habits, experiments and autopilot settings.

A mixin of ``QuestClient`` (see ``quest_client.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import logging

from typing import Any, Dict, List, Optional, Sequence

from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import (
    QuestApiError, QuestNotConfigured, QuestPendingApproval, QuestWriteError, WriteResult, log)
from quest_ai_runner.body.internal_context.quest.client.quest_client_transport import new_idempotency_key

#: Newest notes a pull fetches by default, and the page size it asks the server for (the server
#: caps a page at 100 whatever is asked).
DEFAULT_NOTES_LIMIT = 200
NOTES_PAGE_SIZE = 100


class NotesList(list):
    """A list of notes (oldest -> newest) that also knows how many the quest has in all.

    Behaves exactly like the plain list ``list_quest_notes`` always returned; ``total`` lets a
    renderer say "N older notes not shown, total T" when the list is the newest slice.
    """

    def __init__(self, items=(), total: Optional[int] = None):
        super().__init__(items)
        self.total = len(self) if total is None else total



class QuestsMixin:
    """Quests: teams, fields, lifecycle, notes, events, habits, experiments and autopilot settings."""

    # --- quest and goal browsing (for interactive chat context selection) ------

    def list_org_quests(self, org_id: str) -> List[Dict[str, Any]]:
        """GET /api/orgs/{org_id}/quests — the quests assigned to the whole organization (not the ones co-owned by a single team; those
        come from ``list_quests(team_id=...)``). Raises ``QuestApiError`` on a refusal."""
        self._require()
        resp = self._request("GET", f"/api/orgs/{org_id}/quests")
        if isinstance(resp, dict):
            resp = resp.get("quests") or resp.get("items") or []
        return list(resp or [])

    def list_org_people(self, org_id: str, *, include_archived: bool = False,
                        limit: int = 500) -> List[Dict[str, Any]]:
        """GET /api/orgs/{org_id}/people — the org's people directory (explicit members plus users
        matching the org's domains). Archived people are left out unless ``include_archived``; each
        archived row carries ``archived: True``. Raises ``QuestApiError`` on a refusal, because a
        caller deciding who counts as an active member must not treat a failed read as "nobody".
        """
        self._require()
        resp = self._request("GET", f"/api/orgs/{org_id}/people",
                             params={"limit": limit, "include_archived": str(include_archived).lower()})
        return list(resp.get("people") or resp.get("items") or []) if isinstance(resp, dict) else list(resp or [])

    def list_org_reflection_notes(
        self, org_id: str, *, member_user_ids: Optional[List[str]] = None,
        start_date: Optional[str] = None, end_date: Optional[str] = None,
        levels: Optional[List[str]] = None, summary: bool = False,
        limit: int = 100, offset: int = 0,
    ) -> Dict[str, Any]:
        """GET /api/orgs/{org_id}/reflection-notes: what people wrote in their daily reflections and
        period reviews, on the quests assigned to the org only (never a member's personal quests, never
        AI-written notes). Org owners and admins see every member; anyone else sees only their own.

        ``start_date`` and ``end_date`` are ISO dates (``YYYY-MM-DD``), both inclusive and either
        optional, applied to the period each note is FOR (its ``source_date``, else its creation date),
        so a review written late for an earlier period lands in that period. ``levels`` is a subset of
        daily, weekly, monthly, quarterly, yearly. ``summary=True`` returns counts per member per level
        (``{"members": [...], "total": n}``); otherwise ``{"notes": [...], "total": n, "limit", "offset"}``
        with one row per note (note_id, quest_id, quest_title, author_user_id, author_name, level,
        source_date, created_at, text), sorted by period then creation time; page with ``offset``.
        Raises ``QuestApiError`` on a refusal, so a failed read is never mistaken for "nobody wrote".
        """
        self._require()
        params: Dict[str, Any] = {"summary": str(bool(summary)).lower(), "limit": limit, "offset": offset}
        if member_user_ids:
            params["member_user_id"] = list(member_user_ids)
        if levels:
            params["level"] = list(levels)
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        resp = self._request("GET", f"/api/orgs/{org_id}/reflection-notes", params=params)
        if isinstance(resp, dict) and isinstance(resp.get("data"), dict):
            return resp["data"]
        return resp if isinstance(resp, dict) else {}

    def list_orgs(self) -> List[Dict[str, Any]]:
        """GET /api/orgs — the organizations the authenticated account belongs to (explicit membership or
        email-domain match); each row carries ``org_id``, ``name`` and ``email_domains``. Raises
        ``QuestApiError`` on a refusal.
        """
        self._require()
        resp = self._request("GET", "/api/orgs")
        return list(resp.get("orgs") or []) if isinstance(resp, dict) else list(resp or [])

    def list_org_teams(self, org_id: str) -> List[Dict[str, Any]]:
        """GET /api/orgs/{org_id}/teams — the org's teams, flat (each row carries ``team_id``, ``name`` and
        ``parent_team_id``). Raises ``QuestApiError`` on a refusal.
        """
        self._require()
        resp = self._request("GET", f"/api/orgs/{org_id}/teams")
        return list(resp.get("teams") or []) if isinstance(resp, dict) else list(resp or [])

    def add_org_person(self, org_id: str, email: str, *, display_name: str = "",
                       team_ids: Optional[List[str]] = None, role: str = "member") -> WriteResult:
        """POST /api/orgs/{org_id}/people — org admin: add a person by email, creating a placeholder account
        if none exists yet, and join them to the org and to ``team_ids`` (teams of this org). The email must
        be on one of the org's own email domains. Idempotent for an existing person: memberships are filled
        in, no role is changed and nothing is mailed. Only a newly created account gets ONE invitation email
        (sent by the server to that address); ``data`` carries ``created``, ``inviteSent`` and ``inviteError``.
        Raises ``QuestWriteError`` on a refusal (archived person, address owned by an outside account...).
        """
        self._require()
        body: Dict[str, Any] = {"email": email, "displayName": display_name, "teamIds": list(team_ids or []),
                                "role": role}
        return self._write("POST", f"/api/orgs/{org_id}/people", body=body, label="Adding the person")

    def add_org_member(self, org_id: str, *, user_identifier: Optional[str] = None,
                       user_id: Optional[str] = None, role: str = "member") -> WriteResult:
        """POST /api/orgs/{org_id}/members — org admin: add or PROMOTE/DEMOTE an explicit org member who
        already has an account (``user_identifier`` is an email or username, else ``user_id``). ``role`` is
        ``admin`` or ``member``; an existing member's role is overwritten with it, so pass the current role
        or skip existing members. Sends no email. Raises ``QuestWriteError`` on a refusal (no such account...).
        """
        self._require()
        body: Dict[str, Any] = {"role": role}
        if user_identifier:
            body["user_identifier"] = user_identifier
        if user_id:
            body["user_id"] = user_id
        return self._write("POST", f"/api/orgs/{org_id}/members", body=body, label="Adding the org member")

    def add_team_member(self, team_id: str, *, user_identifier: Optional[str] = None,
                        user_id: Optional[str] = None, role: str = "member") -> WriteResult:
        """POST /api/teams/{team_id}/members — team or org admin: add an existing account to a team directly
        (no invitation to accept). ``role`` is ``admin`` or ``member``. Idempotent: an existing membership is
        left as it is. Sends no email. An archived person is refused until restored. Raises ``QuestWriteError``
        on a refusal.
        """
        self._require()
        body: Dict[str, Any] = {"role": role}
        if user_identifier:
            body["user_identifier"] = user_identifier
        if user_id:
            body["user_id"] = user_id
        return self._write("POST", f"/api/teams/{team_id}/members", body=body, label="Adding the team member")

    def list_team_members(self, team_id: str) -> List[Dict[str, Any]]:
        """GET /api/teams/{team_id}/members — the team's roster, one row per member: ``user_id``, ``role``,
        ``display_name``, ``email``, ``joined_at``. Team members only. Raises ``QuestApiError`` on a refusal.
        """
        self._require()
        resp = self._request("GET", f"/api/teams/{team_id}/members")
        return list(resp.get("members") or []) if isinstance(resp, dict) else list(resp or [])

    def remove_team_member(self, team_id: str, user_id: str) -> WriteResult:
        """DELETE /api/teams/{team_id}/members/{user_id} — team or org admin: remove one membership. The
        account, its org membership and its history stay. The team owner cannot be removed. Side effects:
        the person loses access to the team's quests, and their open goals on those quests go back to
        unassigned (their AI handling on them ends). Quests keep their original owner record; use
        ``offboard_team_member`` to hand their work to someone instead. No email is
        sent. Idempotent: ``data["ok"]`` is False when there was no such membership. Raises ``QuestWriteError``
        on a refusal.
        """
        self._require()
        return self._write("DELETE", f"/api/teams/{team_id}/members/{user_id}", label="Removing the team member")

    def offboard_team_member(self, team_id: str, user_id: str, *, mode: str = "remove",
                             receiver_user_id: Optional[str] = None, dry_run: bool = False,
                             rep_action: str = "disable") -> WriteResult:
        """POST /api/teams/{team_id}/members/{user_id}/offboard: hand a leaving member's work to a receiver,
        then take them off the team. ``mode`` ``remove`` (team admin) leaves this team only; ``archive``
        (organization admin) leaves the organization, and ``rep_action`` (``disable``, ``reassign`` or
        ``delete``) settles their AI representatives. Moved to the receiver: open goals, queued AI tasks,
        open asks, workflow steps, assignment-manager roles and quests the person owns for the team.
        ``receiver_user_id`` defaults to the team manager (the owner, else the earliest-joined admin); it must
        be an active member of the team. ``dry_run=True`` returns exactly what would move and changes nothing;
        a repeat after success changes nothing. ``data`` holds ``receiver``, ``teams`` (per category
        ``{count, ids}``), ``totals`` and ``member_removed``. Sends no email. Raises ``QuestWriteError`` on a
        refusal (not an admin, owner, invalid receiver).
        """
        self._require()
        body: Dict[str, Any] = {"mode": mode, "dry_run": dry_run, "rep_action": rep_action}
        if receiver_user_id:
            body["receiver_user_id"] = receiver_user_id
        return self._write("POST", f"/api/teams/{team_id}/members/{user_id}/offboard", body=body,
                           label="Offboarding the team member")

    def list_teams(self) -> List[Dict[str, Any]]:
        """GET /api/teams — every team the authenticated account is a member of.

        This is the org-level view: a deployment's app account usually sits on all of its
        organization's teams, so walking these and calling ``list_quests(team_id=...)`` on each
        answers "which quests can you act on" without assuming the configured ``team_id`` is the
        whole picture. Returns [] on any failure.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/teams") or []
            if isinstance(resp, dict):
                resp = resp.get("teams") or []
            return resp if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_teams failed: %s", e)
            return []

    def list_quests(self, *, team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/teams/{team_id}/quests — all quests attached to the team.

        Returns a list of dicts with keys: quest_id, outcome, completed, owner_user_ids.
        Requires team_id either here or on the client instance.
        """
        try:
            self._require()
            tid = team_id or self.team_id
            if not tid:
                raise QuestNotConfigured("team_id is required to list quests")
            resp = self._request("GET", f"/api/teams/{tid}/quests") or []
            return resp if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quests failed: %s", e)
            return []

    def edit_quest_field(self, quest_id: str, fields: Dict[str, Any], *,
                         actor: str = "ai", user_requested: bool = False,
                         human_statement: Optional[str] = None) -> WriteResult:
        """PATCH /api/quests/{quest_id}/field — owner-scoped edit of AI-determined quest fields.

        The OTHER write path, and the one to reach for when a field the team route refuses needs
        changing: this one is scoped to the quest's owner (or an active share) rather than to a
        team role, and it covers the fields the AI itself sets -- ``outcome``, ``current_state``,
        ``preferences``, ``strategies``, ``purpose`` (there is no ``purpose`` field on
        ``start_quest`` -- set it here after creating the quest). ``current_state`` in particular
        is writable HERE and nowhere in ``write_quest_fields``' role scopes, which is easy to
        mistake for "nothing can write it".

        The backend route only accepts ONE field per call (a legacy ``{"field_name", "value"}``
        body, not a batch -- an earlier version of this method sent ``{"fields": {...}}``, which
        the handler silently never read, so every call through it wrote nothing). This method
        sends one PATCH per entry in ``fields`` and returns the LAST response (each individual
        PATCH returns the full updated quest) as a ``WriteResult``: ``held`` the moment a field is
        answered with ``applied: false`` or a 202 (the change is an ask for the owner, nothing was
        written), ``applied`` otherwise. Raises ``QuestWriteError`` the moment any field fails to
        write, so a partial failure is never reported as a full success.

        Prefer ``write_quest_fields`` when a team ROLE should govern the write (an AI service
        member must not silently rewrite intent). Use this when the caller is acting as the owner.

        ``actor`` DECLARES WHO DECIDED THE VALUE, and defaults to ``"ai"`` because that is what a
        runner is. These fields are the person's own account of their quest, so a backend that
        supports the declaration may refuse to apply an AI-decided value and answer 202 with a
        ``decision_id`` instead: the change becomes an ask the owner approves, rather than a
        rewrite they find later. ``user_requested=True`` says the user's own message explicitly
        asked for THIS field to change, which is a structured verdict the caller must already
        hold; never derive it by reading words out of model output. Pass ``actor="human"`` only
        when a person literally supplied this value. A backend that does not know the field
        ignores it and behaves exactly as before.

        A quest's autopilot setting never decides whether a ``user_requested=True`` edit applies:
        the person asked, so it applies directly. An edit the person did NOT ask for (the default,
        ``user_requested=False``) is a proposal on every quest. ``human_statement`` is the
        person's VERBATIM words asking for the edit (never invent them): a non-blank statement
        counts as that request on its own and is recorded with the key id in the quest's
        change history.

        HOW EACH FIELD IS WRITTEN: read ``field_guidance()`` (or the ``field_guidance`` key this
        method returns for the last field written, and that a refused write returns beside its
        ``decision_id``) BEFORE you produce a value for ``outcome``, ``acceptance_criteria``,
        ``current_state``, ``preferences``, ``purpose``, ``strategies``, ``measurable_outcomes`` and
        the other AI-determined fields. In short: ``outcome`` is an end state that gets reached at
        some point and then holds, not a permanent quality and not a task; ``acceptance_criteria``
        are high level indicators that the end state is reached (a number, threshold or named
        measurement), never tasks or a restatement of the latest request; ``current_state`` is the problems and the solutions
        already tried, not a task log.
        """
        result = WriteResult({}, ToolStatus.APPLIED)
        for field_name, value in fields.items():
            body: Dict[str, Any] = {"field_name": field_name, "value": value,
                                    "actor": actor, "userRequested": bool(user_requested)}
            if (human_statement or "").strip():
                body["humanStatement"] = human_statement
            result = self._write("PATCH", f"/api/quests/{quest_id}/field", body=body,
                                 label=f"Changing the quest's {field_name}")
            if result.status is ToolStatus.HELD:
                log.info("edit_quest_field: %s on quest %s was not applied (%s); it is an ask for "
                         "the owner to approve (decision %s)",
                         field_name, quest_id, result.detail, result.id)
                return result
        return result

    def field_guidance(self) -> Dict[str, Any]:
        """GET /api/quests/field-guidance: how every AI-determined quest field must be written.

        Returns ``{"version", "universal_rules": [...], "fields": {field: {label, esoi, summary,
        rules, good, bad, does_not_belong}}, "aliases"}``. It is the same text the backend shows its
        own AI whenever it creates or changes one of these fields, kept in one YAML file in the
        backend. Read it before writing a field through ``edit_quest_field`` or ``start_quest``.
        Returns {} when the backend predates the endpoint.
        """
        try:
            return self._request("GET", "/api/quests/field-guidance") or {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("field_guidance failed: %s", e)
            return {}

    def start_quest(self, *, category_id: str,
                    outcome: Optional[str] = None,
                    acceptance_criteria: Optional[str] = None,
                    current_state: Optional[str] = None,
                    subcategory_id: Optional[str] = None,
                    linked_domain_ids: Optional[List[str]] = None,
                    linked_collection_ids: Optional[List[str]] = None,
                    preferences: Optional[str] = None,
                    timeline_days: Optional[int] = None,
                    start_date: Optional[str] = None,
                    category_ids: Optional[List[str]] = None,
                    creation_mode: str = "quick",
                    human_statement: Optional[str] = None) -> WriteResult:
        """POST /api/quests/start — create a brand-new top-level Quest under the caller's account.

        ``category_id`` is required (a string like "cat_career"; no server-side enum enforced at
        time of writing). Passing a non-empty ``outcome`` marks the quest ``is_quick_quest =
        True``, which sets ``setup_complete = True`` immediately and leaves ``strategies``/
        ``plan`` empty -- this is the way to create a quest with just context, no
        strategy-generation or plan-generation phase. ``preferences`` is a single string (becomes
        ``preferences.beliefs[0]`` server-side, NOT the same thing as the quest's ``purpose``
        field -- there is no ``purpose`` field on this endpoint at all; set it afterward with
        ``edit_quest_field(quest_id, {"purpose": ...})``). ``creation_mode`` is "quick" or
        "ai_assisted" (subscription-gated); "quick" is the literal match for "just create it, no
        AI-assisted flow".

        The created quest is account-wide (no team), not yet on any team's board -- pair with
        ``attach_quest_to_team`` to put it on one. Raises ``QuestApiError``/``QuestNotConfigured``
        on failure rather than swallowing it: a caller that reports "quest created" must know it
        was. When Quest holds the creation for a person's approval (an AI account's request),
        ``QuestPendingApproval`` is raised with the ask's ``decision_id``: the quest does not exist yet.

        ``human_statement`` is the person's VERBATIM approving words (for example "yes create a UX
        quest in Application Engineering"). When it is non-blank the quest is created now, once, and
        the words are stored as audit. Pass only what the person actually said, never invented or
        paraphrased words. Omit it to have the request held for their approval.

        HOW EACH FIELD IS WRITTEN: call ``field_guidance()`` first and write ``outcome``,
        ``acceptance_criteria``, ``current_state`` and ``preferences`` to it. The response (and a held
        request's body) echoes ``field_guidance`` for the fields you sent. The outcome is an end
        state that gets reached, not a permanent quality; the acceptance criteria are high level
        indicators of that end state with a number or named measurement, never tasks.
        """
        self._require()
        body: Dict[str, Any] = {"category_id": category_id, "creation_mode": creation_mode}
        if human_statement is not None:
            body["human_statement"] = human_statement
        if outcome is not None:
            body["outcome"] = outcome
        if acceptance_criteria is not None:
            body["acceptance_criteria"] = acceptance_criteria
        if current_state is not None:
            body["current_state"] = current_state
        if subcategory_id is not None:
            body["subcategory_id"] = subcategory_id
        if linked_domain_ids is not None:
            body["linked_domain_ids"] = linked_domain_ids
        if linked_collection_ids is not None:
            body["linked_collection_ids"] = linked_collection_ids
        if preferences is not None:
            body["preferences"] = preferences
        if timeline_days is not None:
            body["timeline_days"] = timeline_days
        if start_date is not None:
            body["start_date"] = start_date
        if category_ids is not None:
            body["category_ids"] = category_ids
        result = self._write("POST", "/api/quests/start", body=body, label="Creating the quest")
        if result.get("pending_approval") or result.status is ToolStatus.HELD:
            decision_id = result.get("decision_id")
            raise QuestPendingApproval(
                f"The quest was NOT created. Quest filed ask {decision_id} and is waiting for a "
                "person to approve it. There is no quest id yet, so nothing can be attached to it. "
                "Tell the person that ask is waiting; do not report a quest as created.",
                decision_id=decision_id)
        return result

    def attach_quest_to_team(self, team_id: str, quest_id: str) -> WriteResult:
        """POST /api/teams/{team_id}/quest — attach an account-wide quest to a team's board.

        Requires the caller be that team's admin. Raises on failure (same contract as
        ``start_quest``): a caller reporting "attached" must know it landed.
        """
        return self._write("POST", f"/api/teams/{team_id}/quest", body={"quest_id": quest_id},
                           label="Attaching the quest to the team")

    def write_quest_fields(self, quest_id: str, fields: Dict[str, Any], *,
                           team_id: Optional[str] = None) -> WriteResult:
        """POST /api/teams/{team_id}/write — role-scoped write of QuestState fields.

        The server decides what the CALLER's role may write and returns
        ``{"ok", "blocked", "held"}`` rather than raising on a partial refusal: ``blocked`` names
        fields this role cannot write, ``held`` explains a sanity guard that stopped an autonomous
        AI write. A caller that ignores those two keys will believe every write landed.

        Field scopes at time of writing: an owner/admin may write intent (``outcome``,
        ``acceptance_criteria``, ``timeline_days``,
        ``start_date``; ``quest_goal`` and ``quest_completion_criteria`` are retired and answer FIELD_RETIRED: completion criteria are the quest's final measurable outcomes), completion (``completed``, ``goal_achieved``, ``setup_complete``),
        strategy (``strategies``) and progress (``plan``, ``progress``, ``confidence``,
        ``achievements``, ...); a plain member only progress; the AI service member progress and
        strategy, never intent or completion. ``current_state`` is in no role scope HERE; it is
        written by the owner through ``edit_quest_field`` instead, not unwritable.

        Returns a ``WriteResult`` (status ``refused`` when the body says ``ok`` is false, with the body still in
        ``data``) or raises ``QuestWriteError``.
        """
        self._require()
        tid = team_id or self.team_id
        if not tid:
            raise QuestNotConfigured("team_id is required to write quest fields")
        result = self._write("POST", f"/api/teams/{tid}/write",
                             body={"quest_id": quest_id, "fields": dict(fields)}, label="Writing the quest fields")
        if isinstance(result.data, dict) and result.data.get("ok") is False:
            return WriteResult(result.data, ToolStatus.REFUSED,
                               detail=str(result.data.get("held") or result.data.get("blocked") or ""))
        return result

    def list_quest_workflows(self, quest_id: str) -> Optional[List[Dict[str, Any]]]:
        """GET /api/quests/{quest_id}/workflows: every workflow touching this quest the caller may
        view, each with its steps (actor, window, derived status) and edges.

        ``[]`` when the read worked and the quest has none; ``None`` when the read FAILED, so a
        caller never reports "no workflows" for an outage.
        """
        try:
            self._require()
            resp = self._request("GET", f"/api/quests/{quest_id}/workflows") or {}
            items = resp.get("items") if isinstance(resp, dict) else None
            return [w for w in items if isinstance(w, dict)] if isinstance(items, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quest_workflows failed for quest %s: %s", quest_id, e)
            self.last_error = str(e)   # a tool reports why, so a repeat of it can be recognised
            return None

    def create_quest_workflow(self, quest_id: str, title: str, steps: List[Dict[str, Any]], *,
                              edges: Optional[List[Dict[str, str]]] = None,
                              status: Optional[str] = None) -> WriteResult:
        """POST /api/quests/{quest_id}/workflows: create a workflow on a quest.

        ``steps`` and ``edges`` are already in the wire shape (camelCase; see the backend's
        ``docs/QUEST_WORKFLOWS.md``). Quest derives the owner from the quest (the owning team's
        workflow, else the quest's own) and refuses anyone who may not edit it, so this raises
        ``QuestWriteError`` with the server's reason instead of returning ``{}``: a caller must be able
        to tell "refused" from "created".
        """
        body: Dict[str, Any] = {"title": title, "steps": steps, "edges": edges or []}
        if status:
            body["status"] = status
        return self._write("POST", f"/api/quests/{quest_id}/workflows", body=body, label="Creating the workflow")

    def get_quest(self, quest_id: str, *, team_id: Optional[str] = None) -> Dict[str, Any]:
        """GET /api/teams/{team_id}/quests/{quest_id} — fetch a single quest by ID.

        Returns quest metadata: quest_id, outcome, completed, owner_user_ids, and other context.
        Requires team_id either here or on the client instance. Returns {} if not found.

        The quest need not be on the CLIENT'S team -- same reason as ``list_quest_goals``: a lane
        can serve several teams, an owner-scoped lane syncs quests across all of its owner's
        teams, and a quest can be moved between teams at any time. So when the caller named no
        team: the quest's known owning team is used first (a cache lookup, never a quest-list
        call, so a single-team lane pays nothing), and if the team that was tried fails, the
        owning team is resolved from the live list and the read retried once there. Before this,
        a quest outside the client's home team returned ``{}`` silently, forever. An explicit
        ``team_id`` is honored as given and never second-guessed.
        """
        try:
            self._require()
            tid = team_id or self._quest_team_cache.get(quest_id) or self.team_id
            if not tid and not team_id:
                tid = self.owning_team_for(quest_id)
            if not tid:
                raise QuestNotConfigured("team_id is required to get a quest")
            try:
                return self._request("GET", f"/api/teams/{tid}/quests/{quest_id}") or {}
            except QuestApiError:
                if team_id:
                    raise  # caller named the team: their call, their error
                # The team that failed may be a stale cache entry (the quest moved) or simply the
                # wrong one (the quest was never ours). Drop it and ask the live list once.
                if self._quest_team_cache.get(quest_id) == tid:
                    self.forget_owning_team(quest_id)
                owner_tid = self.owning_team_for(quest_id)
                if not owner_tid or owner_tid == tid:
                    raise
                log.info("quest %s is not on team %s; using its own team %s",
                         quest_id, tid, owner_tid)
                return self._request(
                    "GET", f"/api/teams/{owner_tid}/quests/{quest_id}") or {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_quest failed for quest %s: %s", quest_id, e)
            return {}

    # --- account-wide quests (single-user "goal is the hub" lane; NOT team-scoped) --
    # A person's own quests (dissertation, career, family, ...) live on their account, not
    # attached to any team — distinct from list_quests()/get_quest() above, which browse a
    # TEAM's initiative quests. Any owner or active-share holder can read/append with their own
    # key; no team_id is needed or accepted by these endpoints.

    def list_my_quests(self) -> List[Dict[str, Any]]:
        """GET /api/quests/me — every quest the authenticated user owns, account-wide.

        Each item is ``{quest_id, state: {...}}`` with the full quest state embedded (outcome,
        current_state, strategies, notes, ...). This is where a person's real goals live —
        distinct from a team's initiative quests (``list_quests``). Returns [] on any failure.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/quests/me") or []
            return resp if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_my_quests failed: %s", e)
            return []

    def add_quest_strategy(self, quest_id: str, title: str, approach: str = "", *,
                           actor: str = "ai", user_requested: bool = False,
                           problem_ids: Optional[List[str]] = None, purpose: str = "",
                           description: str = "") -> WriteResult:
        """POST /api/quests/{quest_id}/strategies/add -- add one strategy to a quest.

        A strategy is a stored Solution record. ``approach`` is the strategy statement (how it solves
        problems, true of every implementation; starts with a verb, names no actor) and is what the
        app shows beside the title. ``purpose`` (the niche of utility it serves) and ``description``
        (its unique value proposition, written apart from the approach) are optional. ``problem_ids``
        links it to the Problems it addresses (a strategy with none addresses nothing). To change a
        strategy's statement later use ``PATCH /api/quests/{quest_id}/strategies/{id}/approach``.

        ``actor``/``user_requested`` mean exactly what they mean on ``edit_quest_field``: a backend
        that gates AI strategy writes answers 202 ``{"applied": False, "reason": ...}`` instead of
        adding it, which comes back as a ``held`` ``WriteResult`` so the caller can report it honestly. A
        failure raises ``QuestWriteError``.
        """
        body: Dict[str, Any] = {"title": title, "approach": approach or "",
                                "actor": actor, "userRequested": bool(user_requested)}
        if purpose:
            body["purpose"] = purpose
        if description:
            body["description"] = description
        if problem_ids:
            body["problem_ids"] = [str(i) for i in problem_ids]
        return self._write("POST", f"/api/quests/{quest_id}/strategies/add", body=body,
                           label="Adding the strategy")

    def create_habit(self, quest_id: str, strategy_id: Optional[str], name: str, *,
                     frequency: str = "daily", start_date: Optional[str] = None,
                     assigned_to_user_ids: Optional[List[str]] = None,
                     **fields: Any) -> WriteResult:
        """POST /api/planning/habits -- create one habit on a quest, under one of its strategies when it has any.

        ``strategy_id`` is optional: pass ``None`` (or ``""``) for a quest with no strategies, or for a habit that serves
        none, and Quest lists the habit as uncategorized. A strategy that is named must exist on the quest (else 404).
        Weekdays: a non-empty ``days`` list of weekdays (``["Tue", "Wed", "Thu", "Fri"]``) always limits the habit to those weekdays, whatever
        ``frequency`` says (Quest stores daily plus weekdays as weekly on them, and daily plus all seven days as plain daily), so say the days you mean.
        ``fields`` passes the endpoint's optional keys through in snake_case (``description``,
        ``days``, ``time``, ``day_times`` (a different time on different weekdays, see ``update_habit``), ``duration``, ``linked_goal_id`` ...); ``start_date`` defaults to today.
        ``assigned_to_user_ids`` is sent as ``assigned_to_user_ids`` only when given: left out (``None``) the backend makes
        the habit the creator's own on a quest with 2 or more people (and everyone's on a solo quest); an empty list means
        everyone on the quest; a list of user ids names exactly those members. Returns a ``WriteResult`` or raises ``QuestWriteError`` like ``create_goal``: a caller that says
        "habit added" must know it was.
        """
        from datetime import date
        body: Dict[str, Any] = {"quest_id": quest_id, "name": name,
                                "frequency": frequency,
                                "start_date": start_date or date.today().isoformat()}
        if (strategy_id or "").strip():
            body["strategy_id"] = strategy_id
        body.update({k: v for k, v in fields.items() if v is not None})
        if assigned_to_user_ids is not None:
            body["assigned_to_user_ids"] = [str(i) for i in assigned_to_user_ids]
        return self._write("POST", "/api/planning/habits", body=body, label="Creating the habit")

    def update_habit(self, habit_id: str, *, assigned_to_user_ids: Optional[List[str]] = None,
                     day_times: Optional[Dict[str, List[str]]] = None, **changes: Any) -> WriteResult:
        """PUT /api/planning/habits/{habit_id}: change only the keys given (``name``, ``description``, ``time``, ``times``, ``duration``, ``frequency``, ``days``, ``enabled``, ``quest_id`` ...); ``days`` naming weekdays always limits the habit to those weekdays whatever ``frequency`` says (Quest stores daily plus weekdays as weekly on them); ``time`` alone replaces an older ``times`` list; ``assigned_to_user_ids`` is sent only when given (``None`` leaves who the habit is for unchanged, an empty list makes it everyone's, a list names exactly those members; ``assign_habit`` only does this). ``day_times`` gives ONE habit a different time on different weekdays, ``{"Mon": ["07:30"], "Tue": ["05:00"]}`` (keys Mon to Sun, times HH:MM): those weekdays use their own times and every other weekday keeps ``time``/``times``; the whole map is replaced, an empty ``{}`` clears it and ``None`` leaves it unchanged (``create_habit`` takes ``day_times=`` too). Raises like ``create_habit``."""
        body: Dict[str, Any] = dict(changes)
        if day_times is not None:
            body["day_times"] = {str(day): list(times) for day, times in day_times.items()}
        if assigned_to_user_ids is not None:
            body["assigned_to_user_ids"] = [str(i) for i in assigned_to_user_ids]
        return self._write("PUT", f"/api/planning/habits/{habit_id}", body=body, label="Changing the habit")

    def resume_habit(self, habit_id: str) -> WriteResult:
        """POST /api/planning/habits/{habit_id}/resume: turn a paused or disabled habit back on (its pause record is cleared). Raises like ``create_habit``."""
        return self._write("POST", f"/api/planning/habits/{habit_id}/resume", label="Turning the habit on")

    def disable_habit(self, habit_id: str) -> WriteResult:
        """PUT /api/planning/habits/{habit_id} with ``enabled`` false: turn a habit off without deleting it (``resume_habit`` turns it on again). Raises like ``create_habit``."""
        return self._write("PUT", f"/api/planning/habits/{habit_id}", body={"enabled": False}, label="Turning the habit off")

    # --- the strategy map of the quest creation flow (/api/quests/{quest_id}/strategy-map) ---

    def get_strategy_map(self, quest_id: str) -> Dict[str, Any]:
        """GET /api/quests/{quest_id}/strategy-map: the quest's solutions with their ideals, application questions, answers, the person's own strategies and the coverage. Raises ``QuestApiError`` (never an empty map for a failed read)."""
        return self._request("GET", f"/api/quests/{quest_id}/strategy-map") or {}

    def set_solution_answer(self, quest_id: str, solution_id: str, text: str, certainty: str, *, drafted_by: str = "person") -> WriteResult:
        """PUT .../strategy-map/solutions/{solution_id}/answer: save the answer to a solution's application question (``certainty``: decided | comparing | unsure; ``drafted_by`` "ai" only for an AI draft accepted unchanged). Raises like ``create_habit``."""
        return self._write("PUT", f"/api/quests/{quest_id}/strategy-map/solutions/{solution_id}/answer",
                           body={"text": text, "certainty": certainty, "draftedBy": drafted_by}, label="Saving the answer")

    def set_solution_picks(self, quest_id: str, solution_id: str, names: List[str]) -> WriteResult:
        """PUT .../strategy-map/solutions/{solution_id}/picks: keep the names of the suggested implementations picked so far (an empty list clears them). Raises like ``create_habit``."""
        return self._write("PUT", f"/api/quests/{quest_id}/strategy-map/solutions/{solution_id}/picks", body={"names": list(names)},
                           label="Keeping the picks")

    def set_solution_reviewed(self, quest_id: str, solution_id: str, reviewed: bool = True) -> WriteResult:
        """PUT .../strategy-map/solutions/{solution_id}/reviewed: store whether this solution is finished in the walkthrough. Raises like ``create_habit``."""
        return self._write("PUT", f"/api/quests/{quest_id}/strategy-map/solutions/{solution_id}/reviewed", body={"reviewed": bool(reviewed)},
                           label="Marking the solution reviewed")

    def create_map_strategy(self, quest_id: str, solution_id: str, name: str, *, description: str = "",
                            ideal_ids: Optional[List[str]] = None, uses_solution_ids: Optional[List[str]] = None) -> WriteResult:
        """POST .../strategy-map/strategies: add one of the person's own strategies (an implementation) under a solution, serving the ideals given. Raises like ``create_habit``."""
        body: Dict[str, Any] = {"solutionId": solution_id, "name": name, "description": description, "idealIds": list(ideal_ids or []),
                                "usesSolutionIds": list(uses_solution_ids or [])}
        return self._write("POST", f"/api/quests/{quest_id}/strategy-map/strategies", body=body, label="Adding the strategy to the map")

    def update_map_strategy(self, quest_id: str, strategy_id: str, **changes: Any) -> WriteResult:
        """PATCH .../strategy-map/strategies/{strategy_id}: change only the keys given (``name``, ``description``, ``advantages``, ``disadvantages``, ``ideal_ids``, ``solution_id`` to move it). Raises like ``create_habit``."""
        return self._write("PATCH", f"/api/quests/{quest_id}/strategy-map/strategies/{strategy_id}", body=changes, label="Changing the map strategy")

    def delete_map_strategy(self, quest_id: str, strategy_id: str) -> WriteResult:
        """DELETE .../strategy-map/strategies/{strategy_id}: archive one of the person's own map strategies (never a spec example). Raises like ``create_habit``."""
        return self._write("DELETE", f"/api/quests/{quest_id}/strategy-map/strategies/{strategy_id}", label="Removing the map strategy")

    def list_experiments(self, quest_id: str) -> List[Dict[str, Any]]:
        """GET /api/quests/{quest_id}/research-questions: the quest's experiments.

        The default question (the one the quest's creation inquiry asked) comes first. Raises
        ``QuestApiError``/``QuestNotConfigured``: an empty list must mean "none", never "failed".
        """
        resp = self._request("GET", f"/api/quests/{quest_id}/research-questions") or {}
        rows = resp.get("research_questions") if isinstance(resp, dict) else resp
        return [r for r in (rows or []) if isinstance(r, dict)]

    def create_experiment(self, quest_id: str, question: str, **fields: Any) -> WriteResult:
        """POST /api/quests/{quest_id}/research-questions: create one experiment.

        ``fields`` are the endpoint's optional keys: ``context`` (short background, 4000 characters), ``protocol`` (the written procedure,
        long free text with its own cap), ``hypotheses`` (``[{statement, sub_question_id?}]``),
        ``purpose``, ``sub_questions`` (``[{question, answer_method?}]``), ``assumptions`` (list of str),
        ``linked_goal_ids``, ``linked_collection_ids``, ``start_date``, ``end_date``,
        ``conditions``, and the focused-attention keys ``research_question``, ``owner_user_ids``, ``reevaluate_time``, ``reevaluate_condition``,
        ``held_fixed``, ``in_scope``, ``outside_scope`` and ``phase``. Raises like ``create_habit``.
        """
        body: Dict[str, Any] = {"question": question}
        body.update({k: v for k, v in fields.items() if v is not None})
        return self._write("POST", f"/api/quests/{quest_id}/research-questions", body=body,
                           label="Creating the experiment")

    def update_experiment(self, quest_id: str, research_question_id: str,
                          **changes: Any) -> WriteResult:
        """PATCH /api/quests/{quest_id}/research-questions/{id}: change only the keys given.

        Keys: ``question``, ``context``, ``protocol``, ``hypotheses`` (``[{statement, sub_question_id?}]``), ``purpose``, ``sub_questions`` and
        ``assumptions`` (each replaces the whole list), ``phase`` (planned | running | reevaluating | ended: the one vocabulary, the words
        Quest shows; ``status`` takes the same words, and the older open | experimenting | concluded are read as planned, running, ended), ``conclusion``,
        ``linked_goal_ids``, ``linked_collection_ids`` (each must already be linked to this quest; Quest's refusal names the request
        that links one), ``start_date``, ``end_date`` (``""`` clears a date), ``conditions``. Raises like ``create_habit``.
        """
        return self._write("PATCH", f"/api/quests/{quest_id}/research-questions/{research_question_id}",
                           body=changes, label="Changing the experiment")

    def reevaluate_experiment(self, quest_id: str, research_question_id: str, **record: Any) -> WriteResult:
        """POST /api/quests/{quest_id}/research-questions/{id}/reevaluate: record what the trial period taught and the decision.

        ``record``: ``learned`` (required), ``changed``, ``decision`` (``continue`` | ``change`` | ``end``), ``next_experiment``,
        ``next_reevaluate_time`` (a date, YYYY-MM-DD, or a date and minute) and, for ``change``, ``changes`` (the field names to replace). Raises like ``create_habit``.
        """
        return self._write("POST", f"/api/quests/{quest_id}/research-questions/{research_question_id}/reevaluate", body=record,
                           label="Recording the reevaluation")

    def add_experiment_note(self, quest_id: str, research_question_id: str, text: str) -> WriteResult:
        """POST .../research-questions/{id}/reevaluation-notes: set a thought aside to weigh at the experiment's reevaluation. Raises like ``create_habit``."""
        return self._write("POST", f"/api/quests/{quest_id}/research-questions/{research_question_id}/reevaluation-notes", body={"text": text},
                           label="Setting the thought aside for the reevaluation")

    def delete_experiment(self, quest_id: str, research_question_id: str) -> WriteResult:
        """DELETE /api/quests/{quest_id}/research-questions/{id}: permanently remove one experiment.

        Irreversible, and the backend refuses the quest's default question. A caller acting for a
        person needs their explicit confirmation first. Raises like ``create_habit``.
        """
        return self._write("DELETE", f"/api/quests/{quest_id}/research-questions/{research_question_id}",
                           label="Deleting the experiment")

    def list_investigations(self, quest_id: str, **filters: Any) -> List[Dict[str, Any]]:
        """GET /api/quests/{quest_id}/investigations: what was looked into on the quest, newest first. ``filters``: ``research_question_id``,
        ``goal_id``, ``solution_id`` (a strategy id, or the quest's own id for the whole quest). Raises ``QuestApiError``/``QuestNotConfigured``."""
        params = {k: v for k, v in filters.items() if v}
        resp = self._request("GET", f"/api/quests/{quest_id}/investigations", params=params or None) or {}
        return [r for r in (resp.get("investigations") if isinstance(resp, dict) else resp) or [] if isinstance(r, dict)]

    def earlier_investigations(self, quest_id: str, solution_ids: Sequence[str] = (), research_question_id: str = "") -> List[Dict[str, Any]]:
        """GET .../investigations/earlier: the earlier investigations that bear on a new one about these strategies (those on each, on every strategy
        above it up to the whole quest, and on the experiment), each with ``reuse`` (``fresh``, ``partial`` or ``stale``) and ``on``."""
        params = {"solution_ids": ",".join(solution_ids), "research_question_id": research_question_id}
        resp = self._request("GET", f"/api/quests/{quest_id}/investigations/earlier", params={k: v for k, v in params.items() if v}) or {}
        return [r for r in resp.get("investigations") or [] if isinstance(r, dict)]

    def investigation_solutions(self, quest_id: str) -> List[Dict[str, Any]]:
        """GET .../investigations/solutions: the strategies an investigation can bear on, ``{id, name, parent_id}``; the quest's own id is the whole quest."""
        resp = self._request("GET", f"/api/quests/{quest_id}/investigations/solutions") or {}
        return [r for r in resp.get("solutions") or [] if isinstance(r, dict)]

    def record_investigation(self, quest_id: str, question: str, **fields: Any) -> WriteResult:
        """POST /api/quests/{quest_id}/investigations: record one investigation. ``fields`` are the endpoint's keys: ``solution_ids`` (at least one),
        ``decision``, ``research_question_id``, ``goal_id``, ``extends_investigation_id``, ``asked_by_kind`` and ``carried_out_by`` (``person`` | ``quest_ai``),
        ``origin``, ``kind``, ``size``, ``method``, ``criteria``, ``sources``, ``queries``, ``found``, ``screened_out``, ``items``, ``synthesis``,
        ``limitations``, ``decisions``, ``refresh_on``. Raises like ``create_habit``."""
        body: Dict[str, Any] = {"question": question}
        body.update({k: v for k, v in fields.items() if v is not None})
        return self._write("POST", f"/api/quests/{quest_id}/investigations", body=body, label="Recording the investigation")

    def mark_investigation_item(self, quest_id: str, investigation_id: str, item_id: str, applied: bool, **fields: Any) -> WriteResult:
        """POST .../investigations/{id}/items/{item}/applied: say what a finding changed (``what``) or why it changed nothing (``reason``); ``kind`` and
        ``record_id`` name the changed record. Raises like ``create_habit``."""
        body: Dict[str, Any] = {"applied": bool(applied), "by_kind": "quest_ai"}
        body.update({k: v for k, v in fields.items() if v is not None})
        return self._write("POST", f"/api/quests/{quest_id}/investigations/{investigation_id}/items/{item_id}/applied", body=body,
                           label="Recording what the finding changed")

    def get_my_quest(self, quest_id: str) -> Dict[str, Any]:
        """GET /api/quests/{quest_id}/state — fetch one account-wide quest's full state.

        Unlike ``get_quest`` (team-scoped), this needs no team_id. Returns {} if not found or the
        caller lacks access (owner or active share).
        """
        try:
            self._require()
            resp = self._request("GET", f"/api/quests/{quest_id}/state") or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            # A 403 or 404 is Quest's answer that the quest is gone or not this account's to see, which this method
            # documents as {}. It goes to the log file only; a person in the terminal has nothing to act on.
            expected = getattr(e, "status", None) in (403, 404)
            # Expected answers are DEBUG (not a warning; shown only by -vv) and logged once per quest per process: a stale folder is probed at every start.
            seen = self.__dict__.setdefault("_refused_quests", set())
            if expected and quest_id in seen:
                return {}
            seen.add(quest_id)
            log.log(logging.DEBUG if expected else logging.WARNING, "get_my_quest failed for quest %s: %s", quest_id, e,
                    extra={"in_transcript": not expected})
            return {}

    def archive_quest(self, quest_id: str) -> WriteResult:
        """POST /api/quests/{quest_id}/archive — archive one of the caller's own quests.

        Owner-only (the endpoint enforces it server-side): makes the quest inactive without
        deleting it, freeing a slot within the account's quest limit. ``unarchive_quest`` reverses
        it. Returns a ``WriteResult`` when the archive succeeded; raises ``QuestWriteError`` otherwise.
        """
        return self._write("POST", f"/api/quests/{quest_id}/archive", label="Archiving the quest")

    def unarchive_quest(self, quest_id: str) -> WriteResult:
        """POST /api/quests/{quest_id}/unarchive — restore an archived quest to active.

        Owner-only; fails if the account has no room left within its quest limit. Returns a
        ``WriteResult`` when the unarchive succeeded; raises ``QuestWriteError`` otherwise.
        """
        return self._write("POST", f"/api/quests/{quest_id}/unarchive", label="Restoring the quest")

    def list_quest_outcomes(self, quest_id: str) -> Optional[List[Dict[str, Any]]]:
        """The quest's measurable outcomes with their progress (``measurable_outcomes`` of ``GET /api/quests/{id}/state``), or None when the quest could not be read."""
        state = self.get_my_quest(quest_id)
        quest = (state.get("state") if isinstance(state.get("state"), dict) else state) or {}
        if not quest:
            return None
        found = quest.get("measurable_outcomes") or quest.get("measurableOutcomes") or []
        return [o for o in found if isinstance(o, dict)]

    def list_quest_notes(self, quest_id: str, limit: int = DEFAULT_NOTES_LIMIT) -> List[Dict[str, Any]]:
        """GET /api/quests/{quest_id}/notes — the goal's freeform notes, oldest -> newest.

        Returns at most the NEWEST ``limit`` notes (default 200), fetched a page at a time with
        the paging contract (``limit``/``before``, newest first), so a pull never downloads or
        renders an unbounded list: one prod quest once held 34,616 notes. The result is a
        :class:`NotesList` (a plain ``list``) whose ``.total`` is how many notes the quest has in
        all, so a caller can say "N older notes not shown". Against a backend that predates paging
        the bare list it answers is kept as-is (newest ``limit`` of it) and ``.total`` is its length.

        The "goal is the hub" surface: any owner or active-share holder can read them. Returns []
        if not found or inaccessible.
        """
        try:
            self._require()
            collected: List[Dict[str, Any]] = []  # newest first
            total: Optional[int] = None
            cursor: Optional[str] = None
            while len(collected) < limit:
                resp = self._request("GET", f"/api/quests/{quest_id}/notes", params={
                    "limit": min(NOTES_PAGE_SIZE, limit - len(collected)), "before": cursor})
                if isinstance(resp, list):  # a backend without paging answers the whole list
                    legacy = [n for n in resp if isinstance(n, dict)]
                    return NotesList(legacy[-limit:], total=len(legacy))
                if not isinstance(resp, dict):
                    break
                page = [n for n in (resp.get("notes") or []) if isinstance(n, dict)]
                collected.extend(page)
                total = resp.get("unfiltered_total", resp.get("total", total))
                cursor = resp.get("next_cursor")
                if not cursor or not page:
                    break
            collected.reverse()
            return NotesList(collected, total=total if total is not None else len(collected))
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quest_notes failed for quest %s: %s", quest_id, e)
            return NotesList([], total=0)

    def get_quest_sync_tokens(self, quest_ids: List[str]) -> Optional[Dict[str, str]]:
        """POST /api/quests/sync-tokens -- one opaque change token per readable quest.

        A token is identical while the quest's state, notes, goals (completion included) and goal
        check-ins are unchanged, and differs after any add, edit, complete or delete, so a caller
        that keeps the last token can skip a full re-download when it still matches. Quests the
        caller cannot read are omitted from the result. Asked in chunks of 100 ids.

        Returns None (never ``{}``) when the route is unavailable (an older backend answers 404 or
        405) or any chunk fails, so a caller can tell "unsupported, fall back" from "no tokens"."""
        ids = [str(q) for q in quest_ids if q]
        tokens: Dict[str, str] = {}
        try:
            self._require()
            for i in range(0, len(ids), 100):
                resp = self._request("POST", "/api/quests/sync-tokens",
                                     body={"quest_ids": ids[i:i + 100]})
                got = resp.get("tokens") if isinstance(resp, dict) else None
                if not isinstance(got, dict):
                    return None
                tokens.update({str(k): str(v) for k, v in got.items() if v})
        except (QuestApiError, QuestNotConfigured) as e:
            log.info("get_quest_sync_tokens unavailable (%s)", e)
            return None
        return tokens

    def report_human_context_news(self, newest_by_quest: Dict[str, float]) -> Optional[List[str]]:
        """POST /api/quests/human-context-news -- tell the backend WHEN the person's own files under each quest folder's ``human_context/``
        last changed, for the autopilots' ``only_when_new`` gate. ``newest_by_quest`` maps quest id to epoch seconds; only these numbers
        are sent (never a file name or content). The backend keeps the newest report per quest, so a repeat or an older report is harmless.
        Asked in chunks of 100. Returns the quest ids the backend took (it leaves out a quest the caller cannot edit), or None (never
        ``[]`` for a failure) when the route is unavailable (an older backend answers 404 or 405) or any chunk fails, so nothing is
        recorded as reported and the next pass tries again."""
        from datetime import datetime, timezone
        items = [(str(q), float(t)) for q, t in newest_by_quest.items() if q]
        taken: List[str] = []
        try:
            self._require()
            for i in range(0, len(items), 100):
                chunk = {q: datetime.fromtimestamp(t, tz=timezone.utc).isoformat() for q, t in items[i:i + 100]}
                resp = self._request("POST", "/api/quests/human-context-news", body={"quests": chunk})
                got = resp.get("recorded") if isinstance(resp, dict) else None
                if not isinstance(got, list):
                    return None
                taken.extend(str(q) for q in got)
        except (QuestApiError, QuestNotConfigured) as e:
            log.info("report_human_context_news unavailable (%s)", e)
            return None
        return taken

    def get_autopilot_schedules(self, quest_ids: List[str]) -> Optional[Dict[str, Dict[str, Any]]]:
        """POST /api/quests/autopilot-schedules -- each readable quest's ``{autopilot, archived}``, nothing else.

        The schedule refresh used to read every quest's whole state (about 80 KB each) to see these two fields. The
        ``autopilot`` block comes back without its instruction text (``has_instructions`` says whether any exists). Quests the
        caller cannot read are omitted. Asked in chunks of 100. Returns None (never ``{}``) when the route is unavailable (an
        older backend answers 404 or 405) or any chunk fails, so the caller falls back to per-quest reads."""
        ids = [str(q) for q in quest_ids if q]
        out: Dict[str, Dict[str, Any]] = {}
        try:
            self._require()
            for i in range(0, len(ids), 100):
                resp = self._request("POST", "/api/quests/autopilot-schedules", body={"quest_ids": ids[i:i + 100]})
                got = resp.get("quests") if isinstance(resp, dict) else None
                if not isinstance(got, dict):
                    return None
                out.update({str(k): v for k, v in got.items() if isinstance(v, dict)})
        except (QuestApiError, QuestNotConfigured) as e:
            log.info("get_autopilot_schedules unavailable (%s)", e)
            return None
        return out

    def update_outcome_progress(self, quest_id: str, outcome_id: str, progress_pct: Any,
                                note: str, current_value: Any = None) -> WriteResult:
        """POST /api/quests/{quest_id}/measurable-outcomes/{outcome_id}/ai-progress

        Record how far one measurable outcome has come, as the AI. The backend applies the evidence
        rules (a generic, thin or repeated note is refused; a rise over 25 points or any drop needs
        a longer note saying what changed) and logs the writer as ``ai:<user id>``. Returns a ``WriteResult``
        holding the stored outcome. Only progress fields change; the outcome's text and done flag never do.
        When the user's permission for this is "ask first" the backend answers 202 and the result is ``held``
        with data ``{"pending_approval": True, "decision_id", "message"}``: nothing was written yet.

        ``progress_pct`` and ``current_value`` may arrive as strings (the shell CLI passes
        positionals as text); they are converted here. A refused write RAISES ``QuestWriteError``
        whose message is ``Not done: <the backend's reason, verbatim>``, so the caller (a model,
        through ``quest-ai-runner quest update_outcome_progress ... --write``) reads exactly why and
        can rewrite the note with new specifics instead of resending it.
        """
        try:
            body: Dict[str, Any] = {"progress_pct": float(progress_pct), "note": note}
            if current_value is not None:
                body["current_value"] = float(current_value)
        except (TypeError, ValueError):
            raise QuestWriteError("Not done: progress_pct and current_value must be numbers "
                                  "(progress_pct is 0 to 100)", write_status=ToolStatus.REFUSED)
        try:
            result = self.post_outcome_progress(quest_id, outcome_id, body)
        except QuestWriteError as e:
            if e.status == 404:
                # The AI usually holds an outcome's WORDS, not its id. Resolve them against the
                # quest's own outcomes once, so the call that named the outcome in words works;
                # when nothing (or several things) match, say which outcomes there are.
                resolved, why = self.resolve_outcome_id(quest_id, outcome_id)
                if resolved and resolved != outcome_id:
                    return self.progress_result(self.post_outcome_progress(quest_id, resolved, body))
                if why:
                    raise QuestWriteError(f"Not done: {why}", write_status=ToolStatus.REFUSED,
                                          status=e.status, detail=why) from e
            raise
        return self.progress_result(result)

    def get_metric_card(self, collection_id: str) -> Dict[str, Any]:
        """GET /api/metric-values/{collection_id}/card

        The metric card: what one metric is, its questions with their scales, its recent values, the period's entries of the quest's other
        habits and collections, the quest's notes since the last update, the linked outcome, and whether the quest gained new context. Built by
        Quest from stored data, with no model call. Read only.
        """
        try:
            return self._request("GET", f"/api/metric-values/{collection_id}/card") or {}
        except QuestApiError as e:
            raise QuestApiError(f"Not done: {self.error_detail(e)}", status=e.status) from e

    def propose_metric_value(self, collection_id: str, values: Dict[str, Any], evidence: List[Dict[str, Any]], confidence: str = "medium",
                             confidence_reason: str = "", could_not_see: str = "", period_start: Optional[str] = None, note: str = "") -> WriteResult:
        """POST /api/metric-values/proposals

        Draft a value for a metric's period. It becomes an Ask for the person, who confirms or corrects it; nothing is written into their
        collection. The backend checks the values against the questions' scales and refuses thin evidence (``Not done: <reason>``), and refuses
        a metric whose owner has not allowed the Quest AI Runner to propose. A proposal for a period the same caller already proposed for replaces
        it, and the old one is kept as history.
        """
        body: Dict[str, Any] = {"collectionId": collection_id, "values": values, "evidence": evidence, "confidence": confidence,
                                "confidenceReason": confidence_reason, "couldNotSee": could_not_see, "note": note}
        if period_start:
            body["periodStart"] = period_start
        return self._write("POST", "/api/metric-values/proposals", body=body, label="Proposing the value",
                           not_done=True)

    def post_outcome_progress(self, quest_id: str, outcome_id: str, body: Dict[str, Any]) -> WriteResult:
        return self._write(
            "POST", f"/api/quests/{quest_id}/measurable-outcomes/{outcome_id}/ai-progress",
            body=body, label="Recording the progress", not_done=True)

    def resolve_outcome_id(self, quest_id: str, outcome: str):
        """``(outcome_id, problem)`` for an outcome named by id OR by (part of) its text.

        An id of this quest's outcomes resolves to itself. Otherwise a case-insensitive match on the
        outcome text (the whole text, or a fragment unique to one outcome) or a 1-based position
        resolves to that outcome's id. ``problem`` is a plain sentence listing the quest's outcomes
        with their ids when nothing or several match, so the next call can be right. ``(None, None)``
        when the quest's outcomes could not be read at all.
        """
        state = self.get_my_quest(quest_id)
        quest = (state.get("state") if isinstance(state.get("state"), dict) else state) or {}
        outcomes = [o for o in (quest.get("measurable_outcomes") or quest.get("measurableOutcomes")
                                or []) if isinstance(o, dict) and o.get("id")]
        if not outcomes:
            return None, None
        wanted = str(outcome or "").strip().lower()
        for o in outcomes:
            if str(o["id"]).lower() == wanted:
                return str(o["id"]), None
        if wanted.isdigit() and 1 <= int(wanted) <= len(outcomes):
            return str(outcomes[int(wanted) - 1]["id"]), None
        hits = [o for o in outcomes if wanted and wanted in str(o.get("text") or "").strip().lower()]
        if len(hits) == 1:
            return str(hits[0]["id"]), None
        listing = "; ".join(f"{o['id']} = {str(o.get('text') or '')[:70]!r}" for o in outcomes)
        what = ("matches several of this quest's outcomes" if hits
                else "is not an id or the words of any of this quest's outcomes")
        return None, f"{outcome!r} {what}. Use one of these ids: {listing}"

    @staticmethod
    def progress_result(result: Any) -> WriteResult:
        payload = result.data if isinstance(result, WriteResult) else result
        if (payload or {}).get("pending_approval") or (isinstance(result, WriteResult) and result.status is ToolStatus.HELD):
            # The user's permission for this is "ask first": the write is parked on a decision and has
            # NOT happened. Say so; never hand back an empty outcome that reads like a silent success.
            message = (payload or {}).get("message") or "Waiting for a person to approve this change."
            decision_id = (payload or {}).get("decision_id")
            # Held only when an ask exists for a person to resolve; with none, nothing is waiting, so it is refused.
            return WriteResult({"pending_approval": True, "decision_id": decision_id, "message": message},
                               ToolStatus.HELD if decision_id else ToolStatus.REFUSED, id=str(decision_id or ""), detail=str(message))
        outcome = (payload or {}).get("outcome") or {}
        return WriteResult(outcome, ToolStatus.APPLIED, id=str(outcome.get("id") or ""))

    def add_quest_note(self, quest_id: str, text: str,
                       *, author_label: Optional[str] = None,
                       relayed_author_email: Optional[str] = None,
                       source: Optional[str] = None,
                       source_date: Optional[str] = None,
                       source_excerpt: Optional[str] = None,
                       idempotency_key: Optional[str] = None) -> WriteResult:
        """POST /api/quests/{quest_id}/notes: append a note; returns a ``WriteResult`` whose data is the
        updated notes list (oldest to newest) when Quest sends one.

        Attribution is derived server-side from the caller: an API-key caller (this client) is
        recorded ``author_kind: "ai"``. A failure raises ``QuestWriteError`` (it used to return ``[]``, which a 2xx
        with an unexpected body also produced, so a note that landed could read as "not saved"). Each call sends an
        ``Idempotency-Key`` (``idempotency_key``, default a fresh one) so a retry cannot post the note twice.

        ``author_label`` names the PERSONA that wrote it ("Bailey"), for a quest several personas
        work. The backend honors it only for API-key callers and falls back to a plain "AI
        assistant", so it can never be used to post as the person: the one name an AI note must not
        carry is the account owner's, since that is what made a run's own summaries indistinguishable
        from the person's replies.

        ``relayed_author_email`` says this note carries a REAL PERSON's own words rather than the
        AI's own summary -- someone who wrote in to a mailbox this account reads, say, and this
        call is passing their message onto the quest it concerns (see
        ``runner.context_updates.InboundMailSource``). ``author_kind`` still records ``"ai"`` (an
        API key did post it), but the backend stores ``author_name`` as ``"<email> (relayed)"`` and,
        critically, enters the note in the account's own asks record under this address -- an
        ordinary API-key note is deliberately never tracked as an ask, and this is the one field
        that says "track this one, and whose it is." Must be a real-looking address
        (``local@domain.tld``); a non-blank value that fails that shape is rejected by the backend
        (HTTP 400) with NOTHING saved, so pass a clean address or leave this None.
        """
        body: Dict[str, Any] = {"text": text}
        for key, value in (("source", source), ("source_date", source_date), ("source_excerpt", source_excerpt)):
            if value:       # where the note came from; ``save_daily_reflection_note`` is the usual caller
                body[key] = str(value)
        if author_label and str(author_label).strip():
            body["author_label"] = str(author_label).strip()[:60]
        if relayed_author_email and str(relayed_author_email).strip():
            body["relayed_author_email"] = str(relayed_author_email).strip().lower()[:320]
        return self._write("POST", f"/api/quests/{quest_id}/notes", body=body, label="Saving the note",
                           idempotency_key=idempotency_key or new_idempotency_key())

    def list_quest_events(self, quest_id: str, *, since: Optional[str] = None,
                          limit: int = 20, actor: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/quests/{quest_id}/events?since=&limit=&actor= — this quest's lifecycle
        analytics events (quest_created, quest_updated, quest_completed, quest_deleted,
        quest_milestone_completed, quest_duration_updated, quest_archived), newest first.

        Each row is ``{event_type, event_data, timestamp, user_id, actor}``. ``since`` is an
        ISO-8601 timestamp; only events strictly after it come back, the same watermark
        semantics ``runner.context_updates.QuestEventsSource`` needs from every source it reads.
        ``actor`` narrows to one value -- the source always passes ``"app"``, because an API-key
        write (an AI task, autopilot, this very runner) authenticates AS the quest owner and
        would otherwise be indistinguishable from one the person made themselves; see that
        class's docstring for why that filter, not the endpoint, is where the honesty lives.

        Returns [] on any failure: unconfigured client, network, or a backend old enough not to
        have this route yet. That last case is not hypothetical -- this endpoint and the
        ``actor`` field it depends on both landed the same day this method did, so a lane still
        pointed at an older deployment must degrade to "no events" rather than raise.
        """
        try:
            self._require()
            params: Dict[str, Any] = {"limit": limit}
            if since:
                params["since"] = since
            if actor:
                params["actor"] = actor
            resp = self._request("GET", f"/api/quests/{quest_id}/events", params=params) or []
            return resp if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quest_events failed for quest %s: %s", quest_id, e)
            return []

    def list_habits(self) -> List[Dict[str, Any]]:
        """GET /api/planning/habits/all — every habit on the caller's account. Returns [] on error."""
        try:
            self._require()
            resp = self._request("GET", "/api/planning/habits/all")
            if isinstance(resp, list):
                return resp
            items = (resp.get("habits") or resp.get("items")) if isinstance(resp, dict) else None
            return items if isinstance(items, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_habits failed: %s", e)
            return []

    # --- quest autopilot config -----------------------------------------------

    def get_quest_autopilot(self, quest_id: str) -> Dict[str, Any]:
        """Read ONE quest's full state, for its ``autopilot`` settings + ``outcome``.

        WHY THIS EXISTS (and why the team quest LIST is not enough): the team's quest listing
        (``list_quests`` -> ``GET /api/teams/{team_id}/quests``) returns only
        ``{quest_id, outcome, completed, owner_user_ids}``. It does NOT carry ``autopilot``. A
        scanner that read the opt-in mode off those rows would see every quest as mode "off" and
        do nothing, forever, without a single error -- precisely the silent-failure class this
        codebase bans. The ``autopilot`` block is serialized on the full QuestState, which is what
        ``GET /api/quests/{quest_id}/state`` returns.

        Returns the quest STATE dict (``{outcome, completed, autopilot: {...}, ...}``), or ``{}``
        when the quest is missing/inaccessible or the read fails. Never raises.
        """
        try:
            resp = self.get_my_quest(quest_id) or {}
            state = resp.get("state") if isinstance(resp, dict) else None
            return state if isinstance(state, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_quest_autopilot failed for quest %s: %s", quest_id, e)
            return {}

    def list_autopilots(self, quest_id: str) -> Dict[str, Any]:
        """GET /api/quests/{quest_id}/autopilots -- ``{autopilots: [...], limits, shared}``: the quest's named autopilots (each stores every setting it
        uses, in list order, with a read-only ``status``) and the quest-level fields they share. ``{}`` when the read fails."""
        try:
            return self._request("GET", f"/api/quests/{quest_id}/autopilots") or {}
        except Exception as e:  # noqa: BLE001 -- the caller treats an unreadable list as no autopilot to run
            log.warning("list_autopilots failed for quest %s: %s", quest_id, e)
            return {}

    def get_autopilot_kpis(self, quest_id: str, autopilot_id: str) -> Dict[str, Any]:
        """GET /api/quests/{quest_id}/autopilots/{autopilot_id}/kpis -- ``{kpis, feedback}``: the KPI definitions and what people said for the next run
        (the verdict on the last run, the newest KPI comments). ``{}`` when the read fails."""
        try:
            return dict(self._request("GET", f"/api/quests/{quest_id}/autopilots/{autopilot_id}/kpis") or {})
        except Exception as e:  # noqa: BLE001 -- the brief then asks the run to define its own
            log.warning("get_autopilot_kpis failed for quest %s autopilot %s: %s", quest_id, autopilot_id, e)
            return {}

    def post_autopilot_kpi_report(self, quest_id: str, autopilot_id: str, run_task_id: str, values: List[Dict[str, Any]],
                                  new_kpis: Optional[List[Dict[str, Any]]] = None) -> WriteResult:
        """POST /api/quests/{quest_id}/autopilots/{autopilot_id}/kpi-report -- what the run reported for each KPI (count: this run only; percent: current),
        each with its one-sentence blocker. ``new_kpis`` are the AI's own definitions, stored only when the autopilot has none."""
        body: Dict[str, Any] = {"run_task_id": run_task_id, "values": list(values)}
        if new_kpis:
            body["new_kpis"] = list(new_kpis)
        return self._write("POST", f"/api/quests/{quest_id}/autopilots/{autopilot_id}/kpi-report", body=body, label="Recording the run's KPIs")

    def get_autopilot_routing(self, quest_id: str, day: str) -> Dict[str, Any]:
        """GET /api/quests/{quest_id}/autopilots/routing/{day} -- the day's record of which autopilot works which goal and why (``{routes: [...]}``,
        empty when none was written). ``day`` is the quest-zone date, YYYY-MM-DD. ``{}`` when the read fails."""
        try:
            return self._request("GET", f"/api/quests/{quest_id}/autopilots/routing/{day}") or {}
        except Exception as e:  # noqa: BLE001 -- an unreadable record means the day is judged again
            log.warning("get_autopilot_routing failed for quest %s: %s", quest_id, e)
            return {}

    def put_autopilot_routing(self, quest_id: str, day: str, routes: List[Dict[str, Any]]) -> WriteResult:
        """PUT /api/quests/{quest_id}/autopilots/routing/{day} -- replace the day's routing record. Each route is ``{goal_id, goal_title, autopilot_id
        or None, reason}``; each goal appears once and every autopilot id must be one of the quest's (else 400)."""
        return self._write("PUT", f"/api/quests/{quest_id}/autopilots/routing/{day}", body={"routes": list(routes)}, label="Recording today's goal routing")

    def request_autopilot_run(self, quest_id: str) -> WriteResult:
        """POST /api/quests/{quest_id}/autopilot/run — "Run now": ask the quest's autopilot to make its next pass at once.

        Stamps a pending request; the runner picks it up on its next poll and executes the same pass the schedule would, so the
        pass is not run by this call. Refused (409) when the autopilot mode is off. Raises ``QuestWriteError`` on a refusal."""
        self._require()
        return self._write("POST", f"/api/quests/{quest_id}/autopilot/run", body={}, label="Requesting the autopilot run")

    def run_autopilot_now(self, quest_id: str, autopilot_id: str) -> WriteResult:
        """POST /api/quests/{quest_id}/autopilots/{autopilot_id}/run -- "Run now" for one named autopilot: queue its run at once.

        Returns the queued task id. Refused (409) while the quest is archived or paused, the autopilot is paused, or the plan does not let it
        run. Raises ``QuestWriteError`` on a refusal."""
        self._require()
        return self._write("POST", f"/api/quests/{quest_id}/autopilots/{autopilot_id}/run", body={}, label="Requesting the autopilot run")

    def create_autopilot(self, quest_id: str, fields: Dict[str, Any]) -> WriteResult:
        """POST /api/quests/{quest_id}/autopilots: add one named autopilot. ``fields`` needs ``name``; no ``id`` (the server mints it, returned as
        ``{autopilot, limits}``). Refused above the plan's cap (402) and on an archived quest (409)."""
        return self._write("POST", f"/api/quests/{quest_id}/autopilots", body=dict(fields), label="Adding the autopilot")

    def update_autopilot(self, quest_id: str, autopilot_id: str, fields: Dict[str, Any]) -> WriteResult:
        """PATCH /api/quests/{quest_id}/autopilots/{autopilot_id}: merge ``fields`` into one named autopilot. Its ``instructions`` are written to the same two standards as a quest's (see ``update_quest_autopilot``). A file-sourced caller goes through ``seed_autopilot``, never here."""
        return self._write("PATCH", f"/api/quests/{quest_id}/autopilots/{autopilot_id}", body=dict(fields), label="Updating the autopilot")

    def update_quest_autopilot(self, quest_id: str,
                              fields: Dict[str, Any]) -> WriteResult:
        """PATCH a quest's autopilot settings -- ``PATCH /api/quests/{quest_id}/autopilot``.

        The route is QUEST-scoped (no team id) and its body is FLAT (``{"mode": ..., "cadence":
        ...}``), NOT nested under an ``autopilot`` key. It MERGES server-side: the handler reads
        the quest's current AutopilotSettings and overwrites only the fields present in the
        request, so a partial update cannot wipe sibling fields.

        The backend request model (``UpdateAutopilotRequest``, ``extra="forbid"``) accepts ``mode``
        (one of ``off`` / ``suggest`` / ``act`` / ``reactive``), ``planning``, ``cadence``,
        ``run_time``, ``run_timezone``, ``personas``, ``env_id``, ``model``, ``adopt_recurring``,
        ``instructions``, ``last_pass_at``, ``miss_streak``, ``helpful``, ``unhelpful``, and a
        nested ``email`` object (``UpdateAutopilotEmailRequest``): ``enabled`` (bool),
        ``recipients`` (list of real addresses, max 5 -- an empty list falls back to the owner's
        own account address), ``reply_label`` (auto-derived from the quest's outcome text when
        omitted), ``regenerate_reply_token`` (bool). There is no client-settable ``reply_token``
        field -- toggling ``email.enabled`` from off to on mints one server-side and builds the
        quest's ``reply_address`` from it, returned in THIS call's own response body under
        ``autopilot.email.reply_address``; it cannot be predicted in advance, only read back from
        here. ``extra="forbid"`` means an unrecognized key now returns a 422, not a silent no-op --
        the caller must still VERIFY the echoed settings for anything it cares landed (see
        the runner no longer writes bookkeeping). The quest's NAMED autopilots are read with ``list_autopilots`` and written
        through the backend's per-autopilot routes, never this one.

        ``instructions`` and each persona's ``instructions`` are standing instructions for work that
        repeats with nobody present, so write them to the hub's two standards: the standing work
        standard (what the run does) and the standing instructions standard (what the text holds,
        with the person's intent first). Print them with
        ``python -c "from hubofhubs.api import STANDING_WORK_STANDARD as S, STANDING_INSTRUCTIONS_STANDARD as T; print(S); print(T)"``.

        Returns a ``WriteResult`` holding the endpoint's response (``{"quest_id": ..., "autopilot": {...}}``) or
        raises ``QuestWriteError``. The bookkeeping caller catches it: a bookkeeping write failing must not break
        the pass that produced the work.
        """
        return self._write("PATCH", f"/api/quests/{quest_id}/autopilot", body=dict(fields),
                           label="Updating the autopilot settings")

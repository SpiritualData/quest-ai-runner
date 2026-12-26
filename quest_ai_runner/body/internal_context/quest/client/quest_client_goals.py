"""Goals and plans: listing, editing, notes, updates, day plans and the owning-team lookup.

A mixin of ``QuestClient`` (see ``quest_client.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import (
    GOAL_UPDATE_FANOUT_CAP, QuestApiError, QuestNotConfigured, QuestWriteError, WriteResult, _PERIOD_RE, SCHEDULE_DAY_RE, SCHEDULE_TIME_RE, log)
from quest_ai_runner.body.internal_context.quest.client.quest_client_transport import new_idempotency_key


class GoalsMixin:
    """Goals and plans: listing, editing, notes, updates, day plans and the owning-team lookup."""

    def owning_team_for(self, quest_id: str) -> str:
        """The team that actually owns ``quest_id``, per the owner-scoped quest list.

        A lane's configured ``team_id`` is not always the quest's team: an owner-scoped lane
        legitimately syncs quests across every team its owner belongs to, and a quest can be moved
        between teams at any time. Cached per quest, and only ever consulted after a team-scoped
        call has already failed, so the ordinary path costs nothing. Returns "" when unknown.

        Only a FOUND team is cached. A miss (the quest is not in the owner's list, or the list
        itself failed) is answered fresh next time: caching "" would turn one transient listing
        failure into a quest that never resolves for the life of the process. Callers that learn
        the cached team is wrong call ``forget_owning_team`` and ask again.
        """
        cached = self._quest_team_cache.get(quest_id)
        if cached is not None:
            return cached
        found = self.team_from_quest_state(quest_id)
        for q in ([] if found else self.list_my_quests()):
            qid = str(q.get("quest_id") or q.get("id") or "")
            if qid == quest_id:
                found = str(q.get("team_id") or "")
                break
        if found:
            self._quest_team_cache[quest_id] = found
        return found

    def team_from_quest_state(self, quest_id: str) -> str:
        """The quest's primary team from ``GET /api/quests/{id}/state`` (``state.team_id``): one quest, about 17 KB on the wire,
        where the owner-scoped list is every quest of the account (0.79 MB). "" when the quest is not readable that way."""
        try:
            payload = self._request("GET", f"/api/quests/{quest_id}/state") or {}
        except (QuestApiError, QuestNotConfigured):
            return ""
        state = payload.get("state") if isinstance(payload, dict) else None
        return str((state or {}).get("team_id") or "") if isinstance(state, dict) else ""

    def forget_owning_team(self, quest_id: str) -> bool:
        """Drop the cached owning team for ``quest_id``; True if there was one.

        The cache has no TTL and nothing tells the runner when a quest changes team, so the only
        signal that an entry is stale is the cached team failing to serve the quest. The caller
        that sees that failure forgets the entry and resolves once more.
        """
        return self._quest_team_cache.pop(quest_id, None) is not None

    def goals_from_owning_team(self, quest_id: str, failed_team: str,
                                err: QuestApiError, *, resolved_now: bool, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Retry a failed team-scoped goals read on the team that actually owns the quest.

        Two rounds at most. The first uses the cached resolution (or resolves fresh when nothing
        is cached). If that team also fails, or is the team that already failed, the cache is
        stale: the quest moved again since it was filled. Forget it and resolve ONCE more against
        the live quest list. ``resolved_now`` says the cache was filled during this very call, in
        which case a second listing would only repeat the first and is skipped. Re-raises the last
        failure when no team serves the quest.
        """
        tried = {failed_team}
        have_cached = quest_id in self._quest_team_cache and not resolved_now
        for round_ in ("cached", "fresh"):
            if round_ == "fresh":
                if not have_cached:
                    break  # the previous round already looked at the live list
                self.forget_owning_team(quest_id)
                log.info("quest %s is no longer served by its cached team; re-resolving", quest_id)
            owner_tid = self.owning_team_for(quest_id)
            if not owner_tid or owner_tid in tried:
                continue
            log.info("quest %s is not on team %s; using its own team %s",
                     quest_id, failed_team, owner_tid)
            try:
                return self._request(
                    "GET", f"/api/teams/{owner_tid}/quests/{quest_id}/goals", params=params) or {}
            except QuestApiError as e:
                tried.add(owner_tid)
                err = e
        raise err

    def list_quest_goals(self, quest_id: str, *,
                         team_id: Optional[str] = None, spec_solution_id: Optional[str] = None,
                         open_only: bool = False) -> Dict[str, Any]:
        """GET /api/teams/{team_id}/quests/{quest_id}/goals — goals grouped by time period.

        ``spec_solution_id`` asks the server for only the goals linked to that strategy or milestone record, ``open_only`` for only the goals neither
        completed nor abandoned: a caller that needs a few goals of a quest with hundreds asks for those. A server too old to know the filters
        answers with every goal, so a caller that relies on them filters the answer too.

        Returns {quest_id, outcome, period_groups: [{time_scope, period, period_label, goals: [{id,
        name, time_scope, period, period_label, deadline, completed, parent_goal_id}]}]}.
        Groups are ordered year → quarter → month → week → day → custom, then chronologically.

        The endpoint is team-scoped but the quest need not be on the CLIENT'S team: an owner-scoped
        lane syncs quests across all of its owner's teams, and a quest can be moved to another team
        at any time, after which the configured team 404s that quest forever. So when the caller
        did not name a team and the configured one does not own the quest, resolve the quest's own
        team (cached) and retry there; if the cached team has ALSO stopped serving the quest, it
        moved again, so the stale entry is dropped and resolved once more from the live quest
        list. An explicit ``team_id`` is honored as given and never second-guessed.

        CACHE-FIRST (a lane serving SEVERAL teams): when the caller named no team and this quest's
        owning team is already known, that team is used straight away rather than after the
        configured team has failed. On a single-team lane the cache is empty for every quest it
        reads, so this costs nothing and changes nothing. The cache is consulted, never FILLED,
        here: filling it means a quest-list call, and paying for one on every uncached quest --
        including on lanes where the configured team was always going to serve it -- would turn a
        multi-team convenience into a per-quest tax on everybody. The failure path below fills it.
        """
        try:
            self._require()
            tid = team_id or self._quest_team_cache.get(quest_id) or self.team_id
            resolved_now = False
            if not tid and not team_id:
                resolved_now = quest_id not in self._quest_team_cache
                tid = self.owning_team_for(quest_id)
            if not tid:
                raise QuestNotConfigured("team_id is required to list quest goals")
            params: Dict[str, Any] = {}
            if spec_solution_id:
                params["spec_solution_id"] = spec_solution_id
            if open_only:
                params["open_only"] = "true"
            try:
                return self._request("GET", f"/api/teams/{tid}/quests/{quest_id}/goals", params=params or None) or {}
            except QuestApiError as e:
                if team_id:
                    raise  # caller named the team: their call, their error
                return self.goals_from_owning_team(
                    quest_id, tid, e, resolved_now=resolved_now, params=params or None)
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quest_goals failed for quest %s: %s", quest_id, e)
            self.last_error = str(e)   # a tool reports why, so a repeat of it can be recognised
            return {}

    def update_goal(self, goal_id: str, fields: Dict[str, Any]) -> WriteResult:
        """PUT /api/planning/goals/{goal_id} — edit one goal's own fields.

        The endpoint accepts ``title``/``name``, ``description``, ``criteria``, ``period``,
        ``timeScope``, ``deadline``-adjacent scheduling fields and the assignee/aiHelp pair. Send
        only what changed; anything omitted keeps its value.

        Returns a ``WriteResult`` or raises ``QuestWriteError`` (never ``{}``). A sync with other goals to
        finish catches the error per goal, so one rejected rename does not abort the rest.
        """
        return self._write("PUT", f"/api/planning/goals/{goal_id}", body=dict(fields), label="Updating the goal")

    def schedule_goal(self, goal_id: str, *, date: str, time: str) -> WriteResult:
        """Set a goal's day AND time of day: PUT /api/planning/goals/{goal_id} with ``scheduledStart``.

        ``update_goal(goal_id, {"scheduled_time": ...})`` is accepted and changes nothing: the
        time lives in the goal's ``scheduled_start``, an ISO datetime in the person's own local
        time (no zone suffix). The daily plan shows it as ``scheduled_time`` ("6:35 PM").

        ``date`` is "YYYY-MM-DD" and ``time`` is 24-hour "HH:MM" (for example "18:35"); both are
        required and validated client-side, so a typo fails fast with a clear message. Sent as
        ``scheduled_start="<date>T<time>:00"`` plus ``scheduled_date``; the backend also moves a
        day-scoped goal's period and deadline to that date, so this one call both moves the goal
        to the day and times it.

        Returns a ``WriteResult`` holding the updated Goal dict. Raises ``QuestWriteError`` on failure: a caller
        that reports the goal as scheduled must know it was.
        """
        if not SCHEDULE_DAY_RE.match(date or ""):
            raise QuestWriteError(f"Invalid date {date!r}: must be YYYY-MM-DD, e.g. '2026-10-26'.",
                                  write_status=ToolStatus.REFUSED)
        if not SCHEDULE_TIME_RE.match(time or ""):
            raise QuestWriteError(f"Invalid time {time!r}: must be 24-hour HH:MM, e.g. '18:35'.",
                                  write_status=ToolStatus.REFUSED)
        body = {"scheduled_start": f"{date}T{time}:00", "scheduled_date": date}
        return self._write("PUT", f"/api/planning/goals/{goal_id}", body=body, label="Scheduling the goal")

    def assign_goal(self, goal_id: str, assigned_to_user_id: Optional[str], *,
                    reason: Optional[str] = None, next_step: Optional[str] = None) -> WriteResult:
        """PUT /api/planning/goals/{goal_id}/assign: hand a goal to a quest member (``None`` clears
        it back to shared).

        The backend authorizes it exactly as it does for the app (anyone who can edit the quest),
        requires the assignee to be a member of it, notifies the assignee, writes a hand-over
        update on the goal from ``reason`` and ``next_step`` (the new owner's AI reads it as the
        goal's latest update), and moves the goal's not-yet-started AI tasks into the new owner's
        lane. RAISES on refusal: a hand-over that did not happen must never read as done.
        """
        body: Dict[str, Any] = {"assigned_to_user_id": assigned_to_user_id}
        if reason:
            body["reason"] = reason
        if next_step:
            body["next_step"] = next_step
        return self._write("PUT", f"/api/planning/goals/{goal_id}/assign", body=body, label="Handing over the goal")

    def assign_habit(self, habit_id: str, assigned_to_user_ids: List[str]) -> WriteResult:
        """PUT /api/planning/habits/{habit_id}/assign: set who a habit is assigned to.

        ``assigned_to_user_ids`` is the full list of quest members (sent as ``assignedToUserIds``);
        an empty list clears the assignment. Raises ``QuestWriteError`` on refusal, like
        ``assign_goal``: a caller that says "assigned" must know it was.
        """
        body: Dict[str, Any] = {"assignedToUserIds": [str(i) for i in (assigned_to_user_ids or [])]}
        return self._write("PUT", f"/api/planning/habits/{habit_id}/assign", body=body,
                           label="Assigning the habit")

    def set_goal_completed(self, goal_id: str, *, completed: bool = True) -> WriteResult:
        """POST /api/planning/goals/{goal_id}/complete — tick or untick one goal.

        Separate from ``update_goal`` because completion is its own endpoint server-side, and
        because it is the one goal edit that changes what the plan MEANS rather than how it reads.
        """
        return self._write("POST", f"/api/planning/goals/{goal_id}/complete",
                           body={"goalId": goal_id, "completed": bool(completed)},
                           label="Marking the goal done" if completed else "Marking the goal not done")

    def complete_goal(self, goal_id: str, *, completed: bool = True) -> WriteResult:
        """Tick or untick a goal: the name the registry's ``complete_goal`` operation wraps."""
        return self.set_goal_completed(goal_id, completed=completed)

    # --- goal creation (a REAL typed Goal, distinct from create_task's AI work item) ----------

    def create_goal(self, title: str, *,
                    period: str,
                    quest_id: Optional[str] = None,
                    description: Optional[str] = None,
                    criteria: Optional[str] = None,
                    goal_type: Optional[str] = None,
                    parent_goal_id: Optional[str] = None,
                    outcome_id: Optional[str] = None,
                    target_value: Optional[float] = None,
                    target_unit: Optional[str] = None,
                    ai_help: Optional[bool] = None,
                    assignee_rep_id: Optional[str] = None,
                    assigned_to_user_id: Optional[str] = None,
                    spec_solution_id: Optional[str] = None,
                    spec_metric_id: Optional[str] = None,
                    metric_target_value: Optional[float] = None,
                    scheduled_date: Optional[str] = None,
                    scheduled_start: Optional[str] = None,
                    scheduled_duration: Optional[int] = None,
                    idempotency_key: Optional[str] = None) -> WriteResult:
        """POST a new Goal to /api/planning/goals.

        This is the REAL, typed Goal object shown on a quest's plan (period-scoped, with a
        deadline) -- NOT an assistant task (see ``create_task``, which enqueues AI work and has
        no create_goal equivalent server-side until now). ``quest_id`` is optional: omit it for a
        standalone goal on the caller's own account; a quest-linked goal shows up on that quest's
        plan for every team member regardless of who created it, since the underlying endpoint
        only checks the quest exists, not who owns it.

        ``period`` is REQUIRED and must match one of five formats (validated client-side so a
        typo fails fast with a clear message instead of a 400 from the API):
          day     "YYYY-MM-DD"   e.g. "2026-08-18"
          week    "YYYY_W##"     e.g. "2026_W34"
          month   "YYYY_MM"      e.g. "2026_08"
          quarter "YYYY_Q#"      e.g. "2026_Q3"
          year    "YYYY"         e.g. "2026"
        The deadline is auto-calculated server-side from the period (end of day/week/month/etc).

        ``outcome_id`` links the goal to one of ``quest_id``'s measurable outcomes (the id from the
        quest's ``measurable_outcomes``), so finishing the goal reads as movement on that outcome.

        ``assigned_to_user_id`` assigns the goal, at creation, to a specific HUMAN member of
        ``quest_id`` (a Quest user_id, not an AI persona -- see ``assignee_rep_id`` for that).
        The backend authorizes this the same way as its separate assign-after-creation endpoint:
        the caller must be able to edit the quest, and the assignee must already be a member of
        it, or the request is refused with no goal created. Requires ``quest_id`` -- a standalone
        goal has no quest membership to check the assignee against.

        ``spec_solution_id`` points the goal at the quest strategy (specification solution record) it serves,
        ``spec_metric_id`` at the metric of that strategy a milestone moves, and ``metric_target_value`` is that
        metric's target by the goal's date. Quest validates them against the quest's own specification and refuses
        an id that is not on it, so a wrong link is reported, never saved.

        Returns a ``WriteResult`` whose data is the created Goal dict (camelCase fields: id, questId, title,
        period, deadline, ...); its status is ``noop`` when Quest says the goal already existed and ``held`` when
        Quest is waiting for a person. Raises ``QuestWriteError`` on failure rather than swallowing it: a caller that
        tells the user "goal added" must know it actually was.

        Every call sends an ``Idempotency-Key`` (``idempotency_key``, default a fresh one per call), so a retry of
        the same logical write cannot create a second goal on a backend that honours it.
        """
        if not _PERIOD_RE.match(period):
            raise QuestWriteError(
                f"Invalid period {period!r}: must be YYYY-MM-DD (day), YYYY_W## (week), "
                f"YYYY_MM (month), YYYY_Q# (quarter), or YYYY (year).",
                write_status=ToolStatus.REFUSED)
        body: Dict[str, Any] = {"title": title, "period": period}
        if quest_id is not None:
            body["quest_id"] = quest_id
        if description is not None:
            body["description"] = description
        if criteria is not None:
            body["criteria"] = criteria
        if goal_type is not None:
            body["goal_type"] = goal_type
        if parent_goal_id is not None:
            body["parent_goal_id"] = parent_goal_id
        if outcome_id is not None:
            # The measurable outcome (of ``quest_id``) this goal moves; Quest refuses an id that is
            # not one of that quest's outcomes, and the refusal names it.
            body["outcome_id"] = outcome_id
        if target_value is not None:
            body["target_value"] = target_value
        if target_unit is not None:
            body["target_unit"] = target_unit
        if ai_help is not None:
            body["ai_help"] = ai_help
        if assignee_rep_id is not None:
            body["assignee_rep_id"] = assignee_rep_id
        if assigned_to_user_id is not None:
            body["assigned_to_user_id"] = assigned_to_user_id
        if spec_solution_id is not None:
            body["spec_solution_id"] = spec_solution_id
        if spec_metric_id is not None:
            body["spec_metric_id"] = spec_metric_id
        if metric_target_value is not None:
            body["metric_target_value"] = metric_target_value
        if scheduled_date is not None:
            body["scheduled_date"] = scheduled_date      # the day it is due, inside the period
        if scheduled_start is not None:
            body["scheduled_start"] = scheduled_start    # "YYYY-MM-DDTHH:MM:00" in the person's local time, no zone: how the app stores it
        if scheduled_duration is not None:
            body["scheduled_duration"] = scheduled_duration      # minutes
        return self._write("POST", "/api/planning/goals", body=body, label="Creating the goal",
                           idempotency_key=idempotency_key or new_idempotency_key())

    def get_schedule(self, day: str = "today") -> Optional[Dict[str, Any]]:
        """GET /api/planning/schedule?day=<day>: the signed-in person's schedule for one day across every quest (``day`` is today, tomorrow, yesterday or
        YYYY-MM-DD, in their own time zone). Returns the JSON dict (``success``, ``day``, ``scheduled``, ``unscheduled``, ``gaps``, ``text``), or ``None`` on failure
        (``last_error`` says why). Read-only."""
        try:
            resp = self._request("GET", "/api/planning/schedule", params={"day": day or "today"})
            return resp if isinstance(resp, dict) else None
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_schedule failed for %s: %s", day, e)
            self.last_error = str(e)
            return None

    def get_days(self, zone: str = "") -> Optional[Dict[str, Any]]:
        """GET /api/planning/days: what stands around the signed-in person's days across every quest (``success``, ``text``), or ``None`` on failure (``last_error`` says why). Read-only."""
        try:
            resp = self._request("GET", "/api/planning/days", params={"zone": zone} if zone else {})
            return resp if isinstance(resp, dict) else None
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_days failed: %s", e)
            self.last_error = str(e)
            return None

    def get_told(self, zone: str = "") -> Optional[Dict[str, Any]]:
        """GET /api/planning/told: everything the signed-in person ever wrote in their chats, notes and logs (``success``, ``told``, oldest first), or ``None`` on failure (``last_error`` says why). Read-only."""
        try:
            resp = self._request("GET", "/api/planning/told", params={"zone": zone} if zone else {})
            return resp if isinstance(resp, dict) else None
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_told failed: %s", e)
            self.last_error = str(e)
            return None

    def list_assignable_members(self, quest_id: str) -> List[Dict[str, Any]]:
        """GET /api/planning/quests/{quest_id}/assignable-members: the humans a goal on this quest
        can be assigned to (``[{user_id, name, email, is_owner}]``). ``[]`` on any failure."""
        try:
            resp = self._request(
                "GET", f"/api/planning/quests/{quest_id}/assignable-members") or {}
            members = resp.get("members") if isinstance(resp, dict) else None
            return members if isinstance(members, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_assignable_members failed for quest %s: %s", quest_id, e)
            return []

    def set_goal_ai_handling(self, goal_id: str, handling: str, *,
                             rep_id: Optional[str] = None,
                             decided_by: str = "rep") -> WriteResult:
        """PUT /api/planning/goals/{goal_id}/ai-handling: hand a human-assigned goal to the
        assignee's AI rep (``handling="rep"``) or keep it with the person (``"me"``). The backend
        applies the assignee's own preference (auto, ask, never) and may answer ``proposed``."""
        body: Dict[str, Any] = {"handling": handling, "decided_by": decided_by}
        if rep_id is not None:
            body["rep_id"] = rep_id
        return self._write("PUT", f"/api/planning/goals/{goal_id}/ai-handling", body=body,
                           label="Setting who handles the goal")

    def get_goal(self, goal_id: str, *, quest_id: Optional[str] = None,
                 team_id: Optional[str] = None) -> Dict[str, Any]:
        """Fetch one goal's metadata: id, name, description, criteria, deadline, completed, ...

        Attempts ``GET /api/teams/{team_id}/quests/{quest_id}/goals/{goal_id}`` first, in case
        some deployment serves it -- but THE REFERENCE BACKEND HAS NO SINGLE-GOAL ROUTE (verified
        live: this call 404s on every call today). The real path, and the one that actually runs
        in practice, is scanning ``list_quest_goals(quest_id)`` (the team's goals grouped by
        period) for the matching id. That scan is where ``description`` (the goal's brief) comes
        from, along with ``criteria``/``deadline``/``completed``/``parent_goal_id``.

        Requires ``quest_id`` -- there is nothing to scan without it -- either as a parameter or
        implied by ``list_quest_goals``' own team resolution; ``team_id`` is optional (only used
        for the direct attempt, which the scan does not need). Returns {} when ``quest_id`` is
        omitted, when the goal is genuinely not on that quest, or on any failure.
        """
        try:
            self._require()
            if not quest_id:
                return {}
            tid = team_id or self.team_id
            if tid:
                try:
                    direct = self._request(
                        "GET", f"/api/teams/{tid}/quests/{quest_id}/goals/{goal_id}")
                    if direct:
                        return direct
                except QuestApiError as e:
                    log.info("get_goal direct route unavailable for goal %s (%s); scanning "
                             "list_quest_goals instead", goal_id, e)
            for group in (self.list_quest_goals(quest_id, team_id=team_id).get("period_groups") or []):
                for goal in (group.get("goals") or []):
                    if str(goal.get("id")) == str(goal_id):
                        return goal
            return {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_goal failed for goal %s: %s", goal_id, e)
            return {}

    def list_goal_notes(self, goal_id: str, *, quest_id: Optional[str] = None,
                        team_id: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """GET /api/teams/{team_id}/quests/{quest_id}/goals/{goal_id}/notes — fetch recent notes.

        LEGACY ROUTE: the reference backend has no ``.../goals/{goal_id}/notes`` endpoint either
        (verified live, same situation as ``get_goal``'s single-goal route). The per-goal thread
        it actually serves is ``goal_updates`` (see ``list_goal_updates``) -- new code should call
        that directly instead of this method. This method still attempts the legacy route first
        (in case some deployment serves it), and on failure falls back to ``list_goal_updates``,
        mapping each update to the note-ish shape callers here expect: ``{"id": updateId, "text":
        note, "author_name": userName, "created_at": createdAt}``. A goal update carries no
        ``author_kind`` field, so none is invented on the mapped dict.

        Returns [] if not found, no notes/updates, or on any failure.
        """
        tid = team_id or self.team_id
        if tid and quest_id:
            try:
                self._require()
                resp = self._request(
                    "GET",
                    f"/api/teams/{tid}/quests/{quest_id}/goals/{goal_id}/notes",
                    params={"limit": limit}
                )
                return (list(resp.get("notes") or resp or []) if isinstance(resp, dict)
                        else (list(resp) if isinstance(resp, list) else []))
            except (QuestApiError, QuestNotConfigured) as e:
                log.info("list_goal_notes legacy route unavailable for goal %s (%s); falling "
                         "back to list_goal_updates", goal_id, e)
        updates = self.list_goal_updates(goal_id, limit=limit)
        return [
            {
                "id": u.get("updateId"),
                "text": u.get("note"),
                "author_name": u.get("userName"),
                "created_at": u.get("createdAt"),
            }
            for u in updates
        ]

    # --- goal updates (the per-goal check-in thread) --------------------------
    # A "goal update" is the per-goal check-in thread in the Quest product: the place a person
    # (or this runner) writes what they did / found on ONE goal. See list_goal_notes above for
    # why these, not "notes", are the real per-goal thread on the reference backend.

    def list_goal_updates(self, goal_id: str, *, limit: int = 20,
                          before: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/planning/goals/{goal_id}/updates?limit=&before= — a goal's check-in thread.

        Newest first. ``before`` pages backwards with an ISO timestamp (a prior update's
        ``createdAt``); the server defaults to limit 20, caps at 100. Each item is ``{updateId,
        goalId, userId, userName, note, shared, shareTarget, shareRefId, createdAt}``.

        Accepts both the ``{"updates": [...]}`` envelope and a bare list (same tolerance as
        ``discover_due``), so this keeps working against a mock or a future shape change. Returns
        [] on any failure (unconfigured client, network, backend without the route).
        """
        try:
            self._require()
            params: Dict[str, Any] = {"limit": limit}
            if before:
                params["before"] = before
            resp = self._request(
                "GET", f"/api/planning/goals/{goal_id}/updates", params=params)
            if isinstance(resp, dict):
                return list(resp.get("updates") or [])
            return list(resp) if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_goal_updates failed for goal %s: %s", goal_id, e)
            return []

    def add_goal_update(self, goal_id: str, note: str, *, shared: bool = False) -> WriteResult:
        """POST /api/planning/goals/{goal_id}/updates {"note", "shared"} — write a check-in.

        ``note`` must be 1..2000 non-blank characters; the server rejects a blank note (422/400)
        or one over 2000 chars, not validated client-side here so the caller sees the real
        backend error. ``shared`` marks the update visible beyond the goal owner (``shareTarget``/
        ``shareRefId`` are server-set, not settable here). Returns the created update dict (same
        wire shape as ``list_goal_updates``) in a ``WriteResult``; a failure raises ``QuestWriteError``.
        """
        return self._write("POST", f"/api/planning/goals/{goal_id}/updates",
                           body={"note": note, "shared": bool(shared)}, label="Posting the goal update")

    def delete_goal_update(self, goal_id: str, update_id: str) -> WriteResult:
        """DELETE /api/planning/goals/{goal_id}/updates/{update_id} — soft-delete one check-in.

        Allowed for the update's own author or an admin of the goal's quest (server-enforced).
        Returns a ``WriteResult`` on success; raises ``QuestWriteError`` otherwise (network, not
        permitted, already deleted).
        """
        return self._write("DELETE", f"/api/planning/goals/{goal_id}/updates/{update_id}",
                           label="Deleting the goal update")

    def list_quest_goal_updates(self, quest_id: str, *, limit_per_goal: int = 20,
                                limit: int = 200,
                                goal_ids: Optional[List[str]] = None
                                ) -> Dict[str, List[Dict[str, Any]]]:
        """Every goal update on a quest, grouped ``{goal_id: [update, ...]}``.

        Saves a caller that wants a whole quest's check-ins from writing the fan-out itself. Two
        paths, tried in order:

        1. THE BULK PATH: one call to ``GET /api/planning/quests/{quest_id}/goal-updates?
           limit_per_goal=<n>`` -- a route being added to the reference backend in parallel with
           this client. It answers ``{"updates": [...]}`` with the SAME wire shape as
           ``list_goal_updates``, each row carrying its own ``goalId``; this method groups them
           by that field.
        2. THE FALLBACK: the bulk route fails for ANY reason (a backend that does not have it yet
           answers 404). Resolve the quest's goal ids -- via ``list_quest_goals(quest_id)`` (all
           period groups flattened), or the caller's own ``goal_ids`` when given -- and call
           ``list_goal_updates`` once per goal. A goal with no updates (or that itself fails) is
           skipped rather than included as an empty list, so the result only ever names goals
           that actually have something.

        ``limit`` bounds the BULK path's total rows, and is sent explicitly because the two caps
        compose: the server applies its overall limit FIRST and trims per goal afterwards, so
        leaving it at the server default (50) would silently drop the oldest goals' check-ins on a
        quest with many goals, whatever ``limit_per_goal`` said. 200 is the server's own maximum.
        The fan-out path asks each goal for ``limit_per_goal`` directly, over at most
        ``GOAL_UPDATE_FANOUT_CAP`` goals, and stops early if the backend rate-limits it.

        Returns {} when both paths come up empty (no goals, or every call failed).
        """
        try:
            resp = self._request(
                "GET", f"/api/planning/quests/{quest_id}/goal-updates",
                params={"limit_per_goal": limit_per_goal, "limit": limit})
            rows = resp.get("updates") if isinstance(resp, dict) else resp
            grouped: Dict[str, List[Dict[str, Any]]] = {}
            for row in (rows or []):
                gid = str(row.get("goalId") or "")
                if gid:
                    grouped.setdefault(gid, []).append(row)
            return grouped
        except (QuestApiError, QuestNotConfigured) as e:
            log.info("list_quest_goal_updates bulk route unavailable for quest %s (%s); "
                     "falling back to per-goal fan-out", quest_id, e)

        ids = list(goal_ids) if goal_ids else [
            str(goal.get("id") or "")
            for group in (self.list_quest_goals(quest_id).get("period_groups") or [])
            for goal in (group.get("goals") or [])
        ]
        ids = [gid for gid in ids if gid]
        if len(ids) > GOAL_UPDATE_FANOUT_CAP:
            log.warning(
                "list_quest_goal_updates: quest %s has %d goals and this backend has no bulk "
                "goal-updates route, so the per-goal fan-out is capped at %d; %d goal(s) go "
                "unread this pass rather than spending the whole rate-limit budget here",
                quest_id, len(ids), GOAL_UPDATE_FANOUT_CAP, len(ids) - GOAL_UPDATE_FANOUT_CAP)
            ids = ids[:GOAL_UPDATE_FANOUT_CAP]
        grouped = {}
        for gid in ids:
            # Called through ``_request`` rather than ``list_goal_updates`` ON PURPOSE: that
            # method swallows every failure into ``[]``, so a rate-limited fan-out kept firing
            # the remaining calls and kept being refused. Here a 429 STOPS the fan-out, which is
            # what a backend saying "slow down" is asking for.
            try:
                resp = self._request(
                    "GET", f"/api/planning/goals/{gid}/updates",
                    params={"limit": limit_per_goal})
            except (QuestApiError, QuestNotConfigured) as e:
                if getattr(e, "status", None) == 429:
                    log.warning(
                        "list_quest_goal_updates: rate limited partway through quest %s's "
                        "per-goal fan-out (%d of %d goals read); stopping here so the rest of "
                        "this run keeps its API budget", quest_id, len(grouped), len(ids))
                    break
                log.warning("list_quest_goal_updates: goal %s failed: %s", gid, e)
                continue
            updates = (list(resp.get("updates") or []) if isinstance(resp, dict)
                       else list(resp) if isinstance(resp, list) else [])
            if updates:
                grouped[gid] = updates
        return grouped

    # --- planning: goals/day-plan/habits (generic Quest planning surface) ------------------------

    def list_current_goals(self) -> Dict[str, Any]:
        """GET /api/planning/goals/current/all — every quest's CURRENT-period goals, grouped by quest.

        Returns ``{"quests": [{"quest_id", "goals": [...], "current_periods": {...}}]}``. Each goal
        carries ``id, name, completed, deadline, timeScope (day|week|month|quarter|year), period,
        periodLabel, slipCount, aiHelp, assigneeRepId, description, criteria``. Contains NO day-scope
        goals -- use ``get_day_plan`` for "what's on today". Returns {} on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/planning/goals/current/all") or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_current_goals failed: %s", e)
            return {}

    def get_day_plan(self, *, date: Optional[str] = None) -> Dict[str, Any]:
        """GET /api/daily-plan/yesterday-goals[?for_date=] — one day's actual goal/habit plan.

        Despite the route's name, ``for_date`` returns THAT date's plan; omitting it returns
        YESTERDAY's, not today's -- pass today's own date explicitly for "what's on today". This is
        a different, richer surface than ``get_daily_reflection`` (which reads the written daily-plan
        REFLECTION, not the goal list): returns ``{date, total, completed_count, goals: [...],
        habit_stats: {...}}``, each goal carrying ``id, name, completed, quest_id, quest_name,
        scheduled_time, is_carried_over``. Returns {} on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/daily-plan/yesterday-goals",
                                 params={"for_date": date} if date else None) or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_day_plan failed (date=%s): %s", date, e)
            return {}

    def list_all_plans(self) -> List[Dict[str, Any]]:
        """GET /api/planning/plans/all — every goal across every quest and period (a full sweep).

        For a full-portfolio review, not a daily/weekly question (use ``list_current_goals`` or
        ``get_day_plan`` for those). Each item carries ``title`` and ``abandoned`` in addition to the
        fields ``list_current_goals`` returns. Returns [] on any error or unexpected shape.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/planning/plans/all")
            if isinstance(resp, list):
                return resp
            items = (resp.get("plans") or resp.get("items")) if isinstance(resp, dict) else None
            return items if isinstance(items, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_all_plans failed: %s", e)
            return []

    def carry_over_day_plan(self) -> WriteResult:
        """POST /api/daily-plan/carry-over — roll yesterday's unfinished goals into today's plan.

        Returns a ``WriteResult`` holding the response dict; a failure raises ``QuestWriteError``.
        """
        return self._write("POST", "/api/daily-plan/carry-over", label="Carrying over the day plan")

    def delete_goal(self, goal_id: str) -> WriteResult:
        """DELETE /api/planning/goals/{goal_id} — permanently remove one goal.

        Returns a ``WriteResult`` when the delete succeeded and raises ``QuestWriteError`` otherwise. Irreversible:
        a caller acting on a person's behalf must have their explicit go-ahead before calling this.
        """
        return self._write("DELETE", f"/api/planning/goals/{goal_id}", label="Deleting the goal")

    # --- off the plan: the undated backlog, abandoning, and a member's own Today ------------------

    def move_goal_to_backlog(self, goal_id: str) -> WriteResult:
        """PATCH /api/planning/goals/{goal_id}/backlog: park a goal with no date and no period.

        The goal leaves every day, week, month, review and reminder and waits in the backlog until
        ``schedule_goal_for_period`` (or a dated edit, such as ``schedule_goal``) brings it back.
        Nothing is deleted. A completed goal is refused. Raises ``QuestWriteError`` on failure.
        """
        return self._write("PATCH", f"/api/planning/goals/{goal_id}/backlog", label="Moving the goal to the backlog")

    def list_backlog_goals(self, *, quest_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/planning/goals/backlog: the goals the caller parked with no date, newest first.

        ``quest_id`` narrows it to one quest. Each item carries ``id, name, description, questId,
        questName, timeScope, backloggedAt, assignedToUserId``. Returns [] on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/planning/goals/backlog",
                                 params={"quest_id": quest_id} if quest_id else None) or {}
            goals = resp.get("goals") if isinstance(resp, dict) else None
            return goals if isinstance(goals, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_backlog_goals failed (quest=%s): %s", quest_id, e)
            return []

    def schedule_goal_for_period(self, goal_id: str, *, level: str, period_start: str) -> WriteResult:
        """POST /api/planning/goals/{goal_id}/schedule: give a goal a period, with or without a quest.

        ``level`` is day, week, month, quarter or year and ``period_start`` is the first day of that
        period ("YYYY-MM-DD"; for a day, the day itself). This is how a goal leaves the backlog. To
        set a day and a time of day, use ``schedule_goal``. Raises ``QuestWriteError`` on failure.
        """
        if level not in ("day", "week", "month", "quarter", "year"):
            raise QuestWriteError(f"Invalid level {level!r}: must be day, week, month, quarter or year.",
                                  write_status=ToolStatus.REFUSED)
        if not SCHEDULE_DAY_RE.match(period_start or ""):
            raise QuestWriteError(f"Invalid period_start {period_start!r}: must be YYYY-MM-DD, e.g. '2026-10-26'.",
                                  write_status=ToolStatus.REFUSED)
        return self._write("POST", f"/api/planning/goals/{goal_id}/schedule",
                           body={"level": level, "period_start": period_start}, label="Scheduling the goal")

    def abandon_goal(self, goal_id: str) -> WriteResult:
        """PATCH /api/planning/goals/{goal_id}/abandon: drop a goal the person decided not to do.

        It leaves every current list and the quest's completion figure, and is kept for history.
        To set a goal aside for later, use ``move_goal_to_backlog``. Raises ``QuestWriteError`` on failure.
        """
        return self._write("PATCH", f"/api/planning/goals/{goal_id}/abandon", label="Abandoning the goal")

    def show_habit_on_my_today(self, habit_id: str, *, show: bool) -> WriteResult:
        """PUT /api/planning/habits/{habit_id}/my-today: take a habit off the caller's own Today
        and Schedule (``show=False``) or put it back.

        For any member the habit is for, not only its owner, and it changes nothing for anyone
        else: the way to stop seeing a shared habit without pausing or reassigning it. Raises
        ``QuestWriteError`` on failure.
        """
        return self._write("PUT", f"/api/planning/habits/{habit_id}/my-today", body={"show": bool(show)},
                           label="Showing the habit on Today" if show else "Hiding the habit from Today")

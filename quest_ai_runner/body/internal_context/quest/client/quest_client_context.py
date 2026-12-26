"""Email, context entries, reflections and insight collections.

A mixin of ``QuestClient`` (see ``quest_client.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from datetime import timezone

from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import (
    QuestApiError, QuestNotConfigured, QuestWriteError, WriteResult, log)


class ContextEntriesMixin:
    """Email, context entries, reflections and insight collections."""

    def documentation(self, question: str) -> List[Dict[str, str]]:
        """GET /api/quest-ai/guide: the sections of Quest's documentation that answer a question, each with its ``locator`` (the page's address) and ``text``. The search is
        Quest's own, the one its chat uses. Raises ``QuestApiError`` when it could not be read; a server without the route answers 404."""
        found = self._request("GET", "/api/quest-ai/guide", params={"question": question[:500]}) or {}
        return [dict(section) for section in found.get("sections") or ()]

    def send_quest_email(self, quest_id: str, *, subject: str, body: str,
                         rep_id: Optional[str] = None,
                         task_id: Optional[str] = None,
                         recipients: Optional[List[str]] = None) -> WriteResult:
        """POST /api/quests/{quest_id}/email — mail this quest's people, as the persona that wrote it.

        THE way a run sends mail. Not a local mail script: going through Quest is what gives the
        message the quest's own Reply-To (so an answer comes back as a note on the quest rather
        than into a void), the account's unsubscribe handling, a record, and a signature naming the
        persona instead of a generic assistant.

        The audience defaults to the quest's own settings, so a run decides what to say and when,
        not who a standing quest's mail reaches, by default. ``recipients`` is an explicit
        override for the genuine one-off case: someone who is not, and should not become, a
        standing participant on the quest (a donor, an applicant, a specific person not yet
        sharing it) who still needs this quest's Reply-To rather than a mailer with none. It
        replaces the quest's own list for this one send rather than adding to it; the backend caps
        how many addresses one call may name. Requires the person to have enabled email on the
        quest (which is also what mints the reply address); without it the backend answers 400 and
        nothing is sent.

        Returns a ``WriteResult`` or RAISES ``QuestWriteError`` (``unknown`` when the request was sent and not
        answered: the mail may have gone, so never send it again blind): a run that believes it has told someone
        something, when it has not, will go on to act as though the message landed. A send carries no idempotency
        key and is never retried by the client.
        """
        self._require()
        body_payload: Dict[str, Any] = {"subject": subject, "body": body}
        if rep_id:
            body_payload["rep_id"] = rep_id
        if task_id:
            body_payload["task_id"] = task_id
        if recipients:
            body_payload["recipients"] = recipients
        return self._write("POST", f"/api/quests/{quest_id}/email", body=body_payload, label="Sending the email")

    def create_email_draft(self, *, recipient: str, subject: str, body: str,
                           cc: Optional[List[str]] = None,
                           task_id: Optional[str] = None) -> WriteResult:
        """POST /api/email-drafts - file an email draft into the key owner's Approval Queue.

        NOTHING is sent. The draft waits in the Quest app's Approval Queue (status
        ``pending_review``) until a person approves it, and only that approval sends it, through
        Quest's one send path (suppression check, unsubscribe footer, CC screening). The draft
        belongs to the account the API key authenticates as; the backend never takes the owner
        from the body. The account's standing Always CC is added by the backend, so callers do
        not add it. ``task_id`` is recorded as the draft's ``source_task_id`` for tracing.

        Returns a ``WriteResult`` or RAISES ``QuestWriteError``, so a run never believes a draft is waiting when it
        is not.
        """
        self._require()
        payload: Dict[str, Any] = {"recipient": recipient, "subject": subject, "body": body}
        if cc:
            payload["cc"] = cc
        if task_id:
            payload["sourceTaskId"] = task_id
        return self._write("POST", "/api/email-drafts", body=payload, label="Filing the email draft")

    # --- quest context entries (the quest's own documents; UPDATABLE, unlike notes) ------------

    def list_context_entries(self, quest_id: str) -> List[Dict[str, Any]]:
        """GET /api/quests/{quest_id}/context-entries — this quest's context documents.

        Each item is a preview dict (``id``, ``name``, ``char_count``, ``tags``, ``created_at``).
        These are the quest's own attached documents, distinct from its notes in the one way that
        matters for a refreshing artifact: an entry can be REPLACED in place (see
        ``update_context_entry``), while a note can only ever be appended. Returns [] on failure.
        """
        try:
            self._require()
            resp = self._request("GET", f"/api/quests/{quest_id}/context-entries") or []
            return resp if isinstance(resp, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_context_entries failed for quest %s: %s", quest_id, e)
            return []

    def create_context_entry(self, quest_id: str, name: str, content: str) -> WriteResult:
        """POST /api/quests/{quest_id}/context-entries — add one named context document.

        The server creates the quest's context collection on first use, so no setup call is needed.
        Empty ``content`` is rejected server-side (422). Returns a ``WriteResult``; a failure raises
        ``QuestWriteError``.
        """
        return self._write("POST", f"/api/quests/{quest_id}/context-entries",
                           body={"name": name, "content": content}, label="Saving the context entry")

    def update_context_entry(self, quest_id: str, entry_id: str, *,
                             name: Optional[str] = None,
                             content: Optional[str] = None) -> WriteResult:
        """PUT /api/quests/{quest_id}/context-entries/{entry_id} — replace an entry's name/content.

        This is what makes an upsert possible: re-publishing a document that refreshes (a quest's
        current next steps, say) replaces the one entry instead of piling up a new object per
        refresh. Only the fields given are changed. Returns a ``WriteResult``; a failure raises
        ``QuestWriteError``.
        """
        body: Dict[str, Any] = {}
        if name is not None:
            body["name"] = name
        if content is not None:
            body["content"] = content
        return self._write("PUT", f"/api/quests/{quest_id}/context-entries/{entry_id}", body=body,
                           label="Updating the context entry")

    # --- the person's own reflections (USER-scoped; no team_id, no quest_id) -------------------
    # Quest asks a person two standing questions and keeps their answers verbatim: the daily plan's
    # "how did yesterday go" review, and each period review's "how did this period go" / "what to
    # focus on next". Both endpoints are authenticated as the CALLER and scoped to that user, so
    # neither takes (nor accepts) a team or quest id. Reading them is how anything here can answer
    # "what should I work on" from what the person actually wrote instead of guessing from task
    # rows. See ``runner.reflections`` for the helper that composes both into one context block.

    PERIOD_REVIEW_PERIODS = ("week", "month", "quarter", "year")

    def get_daily_reflection(self, *, date: Optional[str] = None) -> Dict[str, Any]:
        """GET /api/daily-plan/today[?date=YYYY-MM-DD] — one day's daily-plan entry.

        Returns ``{has_plan, plan_id, date, yesterday_review, today_plan, goals_created}``.
        ``yesterday_review`` is the person's reflection on how the day BEFORE ``date`` went (they
        write it while planning ``date``); ``today_plan`` is what they said they would do on
        ``date`` itself.

        Omitting ``date`` means today in the USER's own timezone, resolved server-side — which is
        why the no-date call is the right default and an explicit date is only for walking back to
        an earlier day. ``has_plan: False`` with both texts ``None`` simply means they have not
        filled that day in; it is an ordinary state, not a failure. Returns {} on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/daily-plan/today",
                                 params={"date": date} if date else None) or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_daily_reflection failed (date=%s): %s", date, e)
            return {}

    def list_daily_reflection_notes(self, date: str) -> List[Dict[str, Any]]:
        """GET /api/daily-plan/reflection-notes?date=YYYY-MM-DD: the quest notes already saved for one
        daily reflection, across all of the person's quests.

        These are the notes the Daily Reflection screen shows as already saved when the person
        reopens that day (they are quest notes tagged ``source: daily_reflection`` with
        ``source_date`` = the reflection's date, the date of the entry the reflection belongs to).
        Each item is ``{note_id, quest_id, quest_name, quote, source_excerpt}``. Returns [] on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/daily-plan/reflection-notes", params={"date": date}) or {}
            return [n for n in (resp.get("notes") or []) if isinstance(n, dict)] if isinstance(resp, dict) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_daily_reflection_notes failed (date=%s): %s", date, e)
            return []

    def save_daily_reflection_note(self, quest_id: str, text: str, *, date: str,
                                   author_label: Optional[str] = None,
                                   idempotency_key: Optional[str] = None) -> WriteResult:
        """Save one note as part of the daily reflection for ``date`` (POST /api/quests/{quest_id}/notes
        with ``source="daily_reflection"`` and ``source_date=date``), so it appears in the Daily
        Reflection for that day as already saved, on the quest it concerns.

        ``date`` is the entry date (the day the entry plans), the same one the screen passes. The
        returned ``WriteResult.id`` is the saved note's id (empty when Quest did not echo it); a
        failure raises ``QuestWriteError``. An API-key caller's identical text inside 24 hours is
        returned, not added again, and ``idempotency_key`` makes a retry safe.
        """
        result = self.add_quest_note(quest_id, text, author_label=author_label, source="daily_reflection",
                                     source_date=date, idempotency_key=idempotency_key)
        mine = [n for n in (result.data if isinstance(result.data, list) else [])
                if isinstance(n, dict) and n.get("text") == text and n.get("source_date") == date]
        if mine:
            result.id = str(mine[-1].get("note_id") or "")
        return result

    def edit_daily_reflection_note(self, quest_id: str, note_id: str, text: str) -> WriteResult:
        """PATCH /api/quests/{quest_id}/notes/{note_id}: rewrite one note's text (only that; author, source and
        date stay). For a note this caller saved itself; a person's note is never rewritten. Raises
        ``QuestWriteError`` on failure."""
        return self._write("PATCH", f"/api/quests/{quest_id}/notes/{note_id}", body={"text": text},
                           label="Editing the reflection note")

    def get_period_reflection(self, period: str = "week", *, use_previous: bool = False,
                              tz: Optional[str] = None) -> Dict[str, Any]:
        """GET /api/period-review/{period}/current — one period review's REVIEW block.

        ``period`` is one of ``PERIOD_REVIEW_PERIODS`` (week/month/quarter/year). There is no
        "day" here: the daily equivalent is ``get_daily_reflection`` above, a different endpoint
        with a different shape. An unknown period is rejected client-side (returns {}) rather than
        spent on a 422. ``use_previous=True`` asks for the period BEFORE the current one, which is
        what you want early in a period, before this one has been reviewed. ``tz`` is an IANA zone
        name deciding where the period boundaries fall; the server defaults to UTC.

        Returns the response's ``review`` block: ``{has_review, review_id, status,
        reflection_past, reflection_future, ai_suggestions, suggestions_accepted}``.
        ``has_review: False`` means the person has not submitted that review yet — expected, not an
        error, and the reflection fields are ``None``. The response's ``stats`` block (completions
        and time distribution) is deliberately dropped: this method exists to read what the PERSON
        wrote, and the stats are a separate, much larger concern. Returns {} on any error.
        """
        period = str(period or "").strip().lower()
        if period not in self.PERIOD_REVIEW_PERIODS:
            log.warning("get_period_reflection: unknown period %r (expected one of %s)",
                        period, ", ".join(self.PERIOD_REVIEW_PERIODS))
            return {}
        try:
            self._require()
            params: Dict[str, Any] = {}
            if use_previous:
                params["use_previous"] = "true"
            if tz:
                params["timezone"] = tz
            resp = self._request("GET", f"/api/period-review/{period}/current",
                                 params=params or None) or {}
            review = resp.get("review") if isinstance(resp, dict) else None
            return review if isinstance(review, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_period_reflection failed for period %s: %s", period, e)
            return {}

    # --- the person's captured insights (USER-scoped; no team_id, no quest_id) ------------------
    # Quest auto-creates one "Insights" collection per person: quick capture for the idea that
    # arrives away from any goal, with the free-text category tags they chose, an ``acted_on``
    # checkbox, and a description of what was done. It is the one place in Quest holding something
    # the person recorded that has NOT been turned into a goal or task yet. See ``runner.insights``
    # for the helper that composes recent unacted captures into one context block.

    def get_insights_collection(self) -> Dict[str, Any]:
        """GET /api/data/insights/collection — the caller's Insights collection.

        Returns the collection dict (``id``, ``name``, ``customFields``, …), the same shape as
        ``GET /api/data/collections/{id}``. The route CREATES the collection when the person does
        not have one yet, so an empty result means a failed read rather than "no insights feature"
        — but the ``id`` is all a reader needs, and the entries live behind
        ``list_collection_entries``. Returns {} on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/data/insights/collection") or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_insights_collection failed: %s", e)
            return {}

    def list_quest_insights(self, quest_id: str, limit: int = 10,
                            include_acted: bool = False) -> Dict[str, Any]:
        """GET /api/data/insights/by-quest -- the latest insights ASSIGNED to one quest.

        An insight carries the quest ids it was assigned to when it was captured, so this is the
        only insights read context assembly makes: the quest in front of the run, never the
        person's whole backlog. Returns ``{"collection_id", "has_quests_field", "items": [...]}``,
        newest first, already filtered to that quest and (unless ``include_acted``) to unacted
        ones. Items are entry dicts shaped like ``list_collection_entries`` items (camelCase or
        snake_case). An older backend without the route answers 404 and a person whose collection
        has no quests field gets an empty list; both read as "no insights". Returns {} on any
        error, including a blank ``quest_id``.
        """
        if not str(quest_id or "").strip():
            return {}
        try:
            self._require()
            resp = self._request("GET", "/api/data/insights/by-quest",
                                 params={"quest_id": quest_id, "limit": int(limit),
                                         "include_acted": "true" if include_acted else "false"}) or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_quest_insights failed for quest %s: %s", quest_id, e)
            return {}

    def add_context_pref(self, user_id: str, pref: str, *,
                         team_id: Optional[str] = None, source: str = "auto") -> WriteResult:
        """POST /api/teams/{team_id}/members/{user_id}/context-prefs -- teach a rep where it works.

        One short sentence naming what a run actually consulted ("Consults the funding spreadsheet
        and donor list for this kind of task."), so the rep's next run starts where its last one
        ended up. ``source: "auto"`` marks it as learned rather than typed by a person.

        Returns a ``WriteResult`` when it landed and raises ``QuestWriteError`` otherwise; a caller that treats
        learning as never worth failing a run over catches it.
        """
        self._require()
        tid = team_id or self.team_id
        if not (tid and user_id and str(pref or "").strip()):
            raise QuestWriteError("No context preference was saved: it needs a team, a member and a sentence.",
                                  write_status=ToolStatus.REFUSED)
        return self._write("POST", f"/api/teams/{tid}/members/{user_id}/context-prefs",
                           body={"pref": str(pref).strip(), "source": source}, label="Saving the context preference")

    def list_collections(self) -> List[Dict[str, Any]]:
        """GET /api/data/collections -- EVERY collection the caller owns, all pages.

        Needed to resolve a collection by NAME, and to discover which collections belong to a quest.
        The route returns one page (20 by default, 122 on a real account), so this asks for the
        largest page and follows ``pagination.has_next`` until the list is complete. A page that
        errors after the first returns what was read so far. Returns [] on any error.
        """
        collected: List[Dict[str, Any]] = []
        page = 0
        try:
            self._require()
            while page < 50:
                resp = self._request("GET", "/api/data/collections",
                                     params={"limit": 500, "page": page}) or {}
                rows, pagination = self._collection_rows(resp)
                collected.extend(r for r in rows if isinstance(r, dict))
                if not (isinstance(pagination, dict) and pagination.get("has_next")) or not rows:
                    break
                page += 1
            return collected
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_collections failed: %s", e)
            return collected

    @staticmethod
    def _collection_rows(resp: Any) -> tuple:
        """``(rows, pagination)`` from any of the shapes the collections route has answered with."""
        if isinstance(resp, list):
            return resp, None
        if not isinstance(resp, dict):
            return [], None
        data = resp.get("data")
        if isinstance(data, list):
            return data, resp.get("pagination")
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return data["items"], data.get("pagination") or resp.get("pagination")
        items = resp.get("items")
        return (items if isinstance(items, list) else []), resp.get("pagination")

    def list_collection_entries(self, collection_id: str, *, page: int = 0,
                                limit: int = 50) -> Dict[str, Any]:
        """GET /api/data/collections/{collection_id}/entries — one page of a collection's entries.

        Generic across every collection type, not insights-specific. Returns
        ``{"items": [...], "pagination": {total, page, limit, total_pages, has_next, has_prev}}``,
        newest first (the route sorts by ``created_at`` descending). Each item carries
        ``fieldValues`` keyed by the collection's own field ids, plus ``createdAt``.

        There is NO server-side filter on this route — not by date, not by field value — so any
        "recent" or "unacted" selection is the caller's to apply client-side. Returns {} on any
        error.
        """
        try:
            self._require()
            resp = self._request("GET", f"/api/data/collections/{collection_id}/entries",
                                 params={"page": page, "limit": limit}) or {}
            return resp if isinstance(resp, dict) else {}
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_collection_entries failed for collection %s (page %s): %s",
                        collection_id, page, e)
            return {}

    def create_collection(self, name: str, custom_fields: List[Dict[str, Any]], **options: Any) -> WriteResult:
        """POST /api/data/collections: create one plain collection (not a habit) for the caller.

        ``custom_fields`` are field definitions (``id``, ``name``, ``type`` such as ``multiline`` or
        ``image_upload``, optional ``required``); ``options`` may carry ``description``, ``icon``,
        ``quickEntryEnabled``, ``tags``, ``linkedQuestIds``. Check ``list_collections`` for an existing one first.
        """
        body = {"name": name, "customFields": list(custom_fields), **options}
        return self._write("POST", "/api/data/collections", body=body, label="Creating the collection")

    def update_collection(self, collection_id: str, **fields: Any) -> WriteResult:
        """PUT /api/data/collections/{id}: change only the keys given on one of the caller's collections (``name``, ``description``, ``icon``, ``linkedQuestIds``, ...).

        Linking a quest (``linkedQuestIds``) gives that quest's members access to the collection.
        """
        return self._write("PUT", f"/api/data/collections/{collection_id}", body=dict(fields), label="Updating the collection")

    def convert_collection_to_habit(self, collection_id: str, **schedule: Any) -> WriteResult:
        """POST /api/data/collections/{id}/make-habit: make one of the caller's collections a habit, keeping every field and entry.
        Optional ``schedule`` keys, sent as given: habitType, frequency, days, time, times, startDate, questId, markExistingDone (default true)."""
        return self._write("POST", f"/api/data/collections/{collection_id}/make-habit", body=dict(schedule), label="Making the collection a habit")

    def convert_habit_to_collection(self, collection_id: str) -> WriteResult:
        """POST /api/data/collections/{id}/stop-habit: stop treating a habit as a habit; its entries stay and its completion field is archived."""
        return self._write("POST", f"/api/data/collections/{collection_id}/stop-habit", body={}, label="Turning the habit back into a collection")

    def rename_collection_option(self, collection_id: str, field_id: str, old: str, new: str) -> WriteResult:
        """POST /api/data/collections/{id}/rename-tag: rename one option value of a tags / radio / dropdown / multiple-choice field everywhere it is stored (options, default, every entry incl. extra fields, formulas quoting it); habits work too. Renaming onto an existing option merges."""
        return self._write("POST", f"/api/data/collections/{collection_id}/rename-tag", body={"fieldId": field_id, "oldTag": old, "newTag": new}, label="Renaming the option")

    def mark_insight_acted_on(self, entry_id: str, collection_id: str,
                              action_taken_description: str = "") -> WriteResult:
        """PATCH /api/data/insights/mark-acted-on — tick one insight's ``acted_on`` box.

        ``action_taken_description`` fills the entry's "Action Taken" field, and is what the person
        sees next to the tick when they review their captures. Write it as a statement of what
        actually exists now ("created the goal 'Draft chapter two'"), not what was intended.

        Returns a ``WriteResult`` only when the write succeeded (``QuestWriteError`` otherwise). This is a WRITE on the person's own data with a
        visible consequence — a ticked insight drops out of every unacted list, including the one
        their weekly review is built from — so a failure is logged and reported rather than
        swallowed, and a caller must not treat "I asked" as "it is done". By the same token, do not
        call this for work that was merely QUEUED: an insight marked acted on because a task was
        created, where that task is then never approved or fails, has been silently removed from
        the person's list without anything having happened.
        """
        if not (entry_id and collection_id):
            raise QuestWriteError("The insight was not marked: it needs both entry_id and collection_id.",
                                  write_status=ToolStatus.REFUSED)
        return self._write("PATCH", "/api/data/insights/mark-acted-on",
                           body={"entry_id": entry_id, "collection_id": collection_id,
                                 "action_taken_description": action_taken_description or ""},
                           label="Marking the insight acted on")

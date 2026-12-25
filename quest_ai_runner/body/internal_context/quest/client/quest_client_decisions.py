"""Decisions and asks: propose, create, resolve and list.

A mixin of ``QuestClient`` (see ``quest_client.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from datetime import datetime

from quest_ai_runner.intelligence.higher_mind.objectives.quest_experiments import EXPERIMENT_PROPOSAL_KIND
from quest_ai_runner.world.tools.tools_status import ToolStatus
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import (
    ASK_STAKES,
    DECISION_KIND_RE, QuestApiError, QuestNotConfigured, QuestWriteError, WriteResult, log)

#: Quest's 422 wording when an ask names an autopilot the quest no longer has.
AUTOPILOT_GONE_PHRASE = "is not an autopilot of quest"
from quest_ai_runner.body.internal_context.quest.client.quest_client_transport import new_idempotency_key
from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import current_autopilot_id


class DecisionsMixin:
    """Decisions and asks: propose, create, resolve and list."""

    # --- escalation (team decision-requests; the confirm-before-act surface) --

    def propose_field_change(self, target_type: str, target_id: str,
                             changes: List[Dict[str, Any]], *,
                             why: str = "",
                             quest_id: Optional[str] = None,
                             assignee_user_id: Optional[str] = None,
                             team_id: Optional[str] = None) -> Dict[str, Any]:
        """Propose an edit the person approves, seeing the exact text, and which then APPLIES.

        For the case where a run reads someone's plan and finds a field that no longer describes
        reality -- a stale ``current_state``, a goal whose period has slipped, a habit scheduled on
        days they stopped using. The run has the better value; it must not simply write it, because
        a field like ``current_state`` is the person's own account of where they are.

        ``changes`` is a list of ``{"field", "current", "proposed"}``. The summary is built to be
        READ: what is changing, in human words, with the current and proposed values in full, so
        the approval card shows the actual text rather than a description of it. Approving applies
        it directly, with no second AI run.

        Which fields are allowed, and what each is called, is the SERVER's registry
        (``decision_field_edit.FIELD_SPECS``) -- a payload naming an unregistered field is rejected
        at creation, here, rather than at approval time.
        """
        lines = [f"Proposed change to your {target_type}."]
        if why:
            lines.append("")
            lines.append(why)
        for change in changes:
            field = str(change.get("field") or "")
            lines.append("")
            lines.append(f"--- {field} ---")
            lines.append("CURRENT:")
            lines.append(str(change.get("current") or "(empty)"))
            lines.append("")
            lines.append("PROPOSED:")
            lines.append(str(change.get("proposed") or ""))
        return self.create_decision(
            "\n".join(lines), kind="approve", quest_id=quest_id,
            assignee_user_id=assignee_user_id, team_id=team_id,
            executable={"kind": "field_edit",
                        "target": {"type": target_type, "id": target_id},
                        "changes": list(changes)})

    def assignee_id(self, assignee: Optional[str] = None) -> str:
        """Resolve a configured ROLE NAME (``"owner"``, ``"operator"``, ...) to a user id.

        Names come from ``decision_assignees`` (RunnerConfig / ``QAR_DECISION_ASSIGNEES``).
        ``None`` yields ``default_assignee_user_id``. An unknown name raises rather than silently
        routing an approval to the default person — sending a payment approval to the wrong human
        because a role was misspelled is exactly the failure this lookup exists to prevent.
        """
        if assignee is None:
            return self.default_assignee_user_id
        key = str(assignee).strip()
        if key in self.decision_assignees:
            return self.decision_assignees[key]
        known = ", ".join(sorted(self.decision_assignees)) or "(none configured)"
        raise QuestNotConfigured(
            f"unknown decision assignee {key!r}; configured roles: {known}. Add it to "
            f"decision_assignees in your config file (or QAR_DECISION_ASSIGNEES).")

    def create_decision(self, summary: str, *, kind: str = "approve",
                        quest_id: Optional[str] = None, assignee_user_id: Optional[str] = None,
                        assignee: Optional[str] = None,
                        default_on_silence: str = "hold",
                        team_id: Optional[str] = None,
                        deadline: Optional[datetime] = None,
                        executable: Optional[Dict[str, Any]] = None,
                        review_url: Optional[str] = None,
                        idempotency_key: Optional[str] = None,
                        dedupe_key: Optional[str] = None,
                        conv_id: Optional[str] = None,
                        notify_user_id: Optional[str] = None,
                        options: Optional[List[str]] = None,
                        buttons: Optional[List[Dict[str, str]]] = None,
                        why_only_you: Optional[str] = None,
                        stakes: Optional[str] = None,
                        stakes_reason: Optional[str] = None,
                        saves_to: Optional[Dict[str, Any]] = None,
                        takes: Optional[str] = None,
                        screen: Optional[List[Dict[str, Any]]] = None,
                        act: Optional[Dict[str, str]] = None) -> WriteResult:
        """POST /api/teams/{team}/decisions: raise one ask for a person. A ``WriteResult`` (applied, with the ask's id; noop
        when an equal open experiment proposal already stood) or a raised ``QuestWriteError`` (refused: the person
        already answered this question, or Quest said no; failed; unknown: sent but not answered, so look at the
        quest's open asks before raising it again). ``idempotency_key`` (default: a fresh one per call) is sent as the
        ``Idempotency-Key`` header so a retry cannot raise the ask twice. ``saves_to``: where the answer belongs, when the ask is about a value a solution
        needs (``{"origin", "input"}`` for a solution the quest applies, ``{"solution_id"}`` for one of its own), so the answer is kept there and not asked for again.
        ``takes="words"``: only its owner answers it, in their own words; ``screen`` is what they are shown (the hub's entries, stored as given) and ``act``
        (``{kind, intent, applied_id, id}``) what it is about. Such an ask is filed with no default and no deadline."""
        # ``assignee`` names a ROLE from config; ``assignee_user_id`` is the raw id. An explicit id
        # wins, so an existing caller is unaffected. Resolution happens OUTSIDE the try/except
        # below on purpose: a misspelled role must raise, not degrade into an unassigned decision.
        if assignee is not None and not assignee_user_id:
            assignee_user_id = self.assignee_id(assignee)
        elif assignee_user_id is None and self.default_assignee_user_id:
            assignee_user_id = self.default_assignee_user_id
        if kind == EXPERIMENT_PROPOSAL_KIND and quest_id:
            # At most ONE open experiment proposal per quest, enforced here where it is created so
            # it holds for every caller (several characters on one quest, a retry, a race). The
            # existing row is returned as-is; the person already has the question in front of them.
            # A failed read of the open decisions lets the create through: a duplicate is the lesser
            # harm next to a proposal that can never be raised.
            for open_decision in self.list_open_decisions_for_quest(quest_id):
                if str(open_decision.get("kind") or "") == EXPERIMENT_PROPOSAL_KIND:
                    log.info("create_decision: quest %s already has an open experiment proposal; "
                             "not raising another", quest_id)
                    return WriteResult(open_decision, ToolStatus.NOOP,
                                       id=str(open_decision.get("decision_id") or open_decision.get("id") or ""))
        tid = team_id or self.team_id
        if not tid:
            raise QuestNotConfigured("team_id is required to raise a decision-request")
        # Quest stores a decision's summary as a goal CONDITION, capped at 4000 chars server-side.
        # A verbose planner question/clarification (or any caller) can exceed that and the POST is
        # rejected with "Goal condition is limited to 4000 characters". Cap here at the single
        # boundary to Quest so an over-long summary is truncated (never dropped or errored),
        # regardless of which caller built it.
        if isinstance(summary, str) and len(summary) > 4000:
            summary = summary[:3900].rstrip() + "\n\n[...truncated]"
        # ``kind`` must satisfy Quest's ``^[a-z0-9_:-]{1,64}$`` or the POST 422s. A caller that
        # built one from free-form planner output (or a hallucinated value) degrades to the
        # generic "approve" here rather than losing the whole escalation to a rejected request.
        if not isinstance(kind, str) or not DECISION_KIND_RE.match(kind):
            log.warning("create_decision: kind %r does not match Quest's ^[a-z0-9_:-]+$ "
                       "(max 64 chars); using 'approve' instead", kind)
            kind = "approve"
        body: Dict[str, Any] = {"kind": kind, "summary": summary}
        if takes == "words":
            body.update({"takes": takes, "screen": list(screen or []), "act": dict(act or {})})
            deadline = None
        else:
            body["default_on_silence"] = default_on_silence
        if quest_id:
            body["quest_id"] = quest_id
            # An ask raised during a named autopilot's run says which autopilot sent it (see autopilot_ask_context).
            sent_by_autopilot = current_autopilot_id()
            if sent_by_autopilot:
                body["autopilot_id"] = sent_by_autopilot
        if assignee_user_id:
            body["assigned_to_user_id"] = assignee_user_id
        if deadline is not None:
            # Accept either a real datetime (the normal case) or an already-ISO string, so a
            # caller that pre-formatted one for some other reason is not rejected here.
            body["deadline"] = deadline.isoformat() if hasattr(deadline, "isoformat") else str(deadline)
        if review_url and re.match(r"^https?://\S+$", str(review_url)):
            # The page the person should open to decide (draft / preview / doc / PR); Quest
            # renders it as a prominent link on the ask. Dropped, not rejected, if malformed.
            body["review_url"] = str(review_url)
        # Ask-on-block fields (all optional): one open ask per ``dedupe_key``, tied to a chat, told to one person.
        for field_name, value in (("dedupe_key", dedupe_key), ("conv_id", conv_id), ("notify_user_id", notify_user_id),
                                  ("why_only_you", why_only_you), ("stakes_reason", (stakes_reason or "")[:200])):
            if value:
                body[field_name] = str(value)
        if stakes in ASK_STAKES:
            body["stakes"] = stakes      # an unknown word is dropped, so Quest's own judge names it instead of a 422
        if saves_to and quest_id:
            body["saves_to"] = dict(saves_to)
        if options:
            body["options"] = [str(o) for o in options][:8]
        if buttons:
            body["buttons"] = [{k: str(b[k]) for k in ("label", "choice_id", "act_id") if b.get(k)} for b in buttons][:12]
        if executable:
            # An action to APPLY on approval. The server accepts only structured, data-shaped
            # kinds here (see propose_field_change) and validates the payload at creation, so a
            # proposal that could never apply is rejected now rather than becoming an ask the
            # person answers into nothing.
            body["executable"] = dict(executable)
        # A 409 is Quest refusing because the person already passed on, or declined, this same question
        # recently: it comes back as a refusal carrying Quest's own explanation (what they decided and what to
        # do instead), never as an empty value that would invite another try.
        key = idempotency_key or new_idempotency_key()
        try:
            return self._write("POST", f"/api/teams/{tid}/decisions", body=body, label="Raising the ask",
                               idempotency_key=key)
        except QuestWriteError as refused:
            # The run's autopilot was deleted or renamed mid-run: Quest answers 422 "autopilot_id X is not an autopilot of
            # quest Y". The ask itself is still wanted, so raise it once more without the tag rather than lose it.
            if "autopilot_id" in body and refused.status == 422 and AUTOPILOT_GONE_PHRASE in (refused.detail or ""):
                log.warning("create_decision: autopilot %s is no longer an autopilot of quest %s; raising the ask untagged",
                            body["autopilot_id"], quest_id)
                body.pop("autopilot_id")
                return self._write("POST", f"/api/teams/{tid}/decisions", body=body, label="Raising the ask",
                                   idempotency_key=key)
            raise

    def own_user_id(self) -> str:
        """The account this client's key acts as (``GET /api/teams/whoami``), resolved once. "" when it cannot be read."""
        cached = self.__dict__.get("own_user_id_cache")
        if cached is None:
            try:
                cached = str((self._request("GET", "/api/teams/whoami") or {}).get("user_id") or "")
            except (QuestApiError, QuestNotConfigured):
                return ""
            self.__dict__["own_user_id_cache"] = cached
        return cached

    BLOCK_TYPES = ("needs_human_step", "needs_access", "needs_decision", "needs_information")
    BLOCK_REASON_MAX = 300

    def block_team_for(self, quest_id: str, goal_id: str) -> Dict[str, str]:
        """The team a block on ``goal_id`` is reported under, and the goal's owner: ``{team_id, owner_id}``.

        A quest can belong to several teams (``team_id`` plus ``team_ids`` on its state). The block reads its owner's standing
        profile on the team it is reported under, and an owner has a profile only on a team they belong to, so the first of the
        quest's teams the goal's owner is a member of wins (the quest's primary team first). The owner is the goal's assignee,
        else nobody known here (the server then uses the goal's creator); the primary team is used when no team can be matched.
        Raises ``QuestNotConfigured`` when the quest has no team at all.
        """
        answer = self._request("GET", f"/api/quests/{quest_id}/state") or {}
        state = answer.get("state") if isinstance(answer.get("state"), dict) else answer   # the quest's own fields are under "state"
        teams = [str(t) for t in [state.get("team_id"), *(state.get("team_ids") or [])] if t]
        teams = list(dict.fromkeys(teams))
        if not teams:
            raise QuestNotConfigured(f"quest {quest_id} has no team, so a block cannot be reported on it")
        goal = self.get_goal(goal_id, quest_id=quest_id, team_id=teams[0])
        if not goal:
            raise QuestNotConfigured(f"goal {goal_id} was not found on quest {quest_id}")
        owner = str(goal.get("assigned_to_user_id") or "")
        if owner and len(teams) > 1:
            for team in teams:
                members = self._request("GET", f"/api/teams/{team}/members") or []
                members = members.get("members", []) if isinstance(members, dict) else members
                if any(str(m.get("user_id") or "") == owner for m in members if isinstance(m, dict)):
                    return {"team_id": team, "owner_id": owner}
        return {"team_id": teams[0], "owner_id": owner}

    BLOCK_QUESTION_MAX = 4000

    def report_block(self, quest_id: str, goal_id: str, block_type: str, reason: str, *, expected_owner: str = "",
                     placed: Optional[Dict[str, str]] = None, question: Optional[str] = None, conv_id: Optional[str] = None,
                     notify_user_id: Optional[str] = None, dedupe_key: Optional[str] = None,
                     deadline: Optional[datetime] = None) -> Dict[str, Any]:
        """POST /api/teams/{team}/process/blocks: report a block on a goal so its owner gets an ask with a three-day clock
        and the escalation hand-off applies (the quest team's personal process). Returns ``{block, created, team_id}``;
        ``created`` is False when the same block was already open. Raises ``QuestNotConfigured`` (no team, unknown goal or
        bad type, or an owner other than ``expected_owner`` when one is given: the block would go to someone the ask is not for) or a
        ``QuestWriteError`` (Quest refused it); the caller falls back to a plain ask.

        ``placed`` is a ``block_team_for`` answer the caller already holds (it is 2 to 4 requests, so an ask that resolved its
        assignee from it does not read it again). The rest carry an ask filed as a block onto the decision the block raises, as a
        plain ask would carry them: ``question`` the full question (``reason`` stays the block's one line, cut to
        ``BLOCK_REASON_MAX``), ``conv_id``, ``notify_user_id``, ``dedupe_key`` and ``deadline`` (Quest takes it only when it is
        sooner than the three-day rule). A Quest that predates these fields ignores them."""
        if block_type not in self.BLOCK_TYPES:
            raise QuestNotConfigured(f"block type must be one of: {', '.join(self.BLOCK_TYPES)}")
        text = " ".join(str(reason or "").split())
        if len(text) > self.BLOCK_REASON_MAX:
            text = text[:self.BLOCK_REASON_MAX - 3].rstrip() + "..."
        if not text:
            raise QuestNotConfigured("a block needs a one-line reason")
        placed = placed if placed and placed.get("team_id") else self.block_team_for(quest_id, goal_id)
        if expected_owner and placed["owner_id"] != str(expected_owner):
            raise QuestNotConfigured(f"goal {goal_id} is owned by someone else than the person this ask is for")
        body: Dict[str, Any] = {"goal_id": goal_id, "type": block_type, "reason": text}
        full = str(question or "").strip()
        if full and full != text:
            body["question"] = full if len(full) <= self.BLOCK_QUESTION_MAX else full[:self.BLOCK_QUESTION_MAX - 100].rstrip() + "\n\n[...truncated]"
        for field_name, value in (("conv_id", conv_id), ("notify_user_id", notify_user_id), ("dedupe_key", dedupe_key)):
            if value:
                body[field_name] = str(value)
        if deadline is not None:
            body["deadline"] = deadline.isoformat() if hasattr(deadline, "isoformat") else str(deadline)
        written = self._write("POST", f"/api/teams/{placed['team_id']}/process/blocks", label="Reporting the block",
                              body=body, idempotency_key=new_idempotency_key())
        data = written.data if isinstance(written.data, dict) else {}
        return {"block": data.get("block") or {}, "created": bool(data.get("created")), "team_id": placed["team_id"]}

    def list_open_decisions_for_user(self, user_id: str) -> List[Dict[str, Any]]:
        try:
            return self._request("GET", "/api/teams/decisions/for-user",
                                 params={"user_id": user_id}) or []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_open_decisions_for_user failed for user %s: %s", user_id, e)
            return []

    def get_decision(self, decision_id: str) -> Optional[Dict[str, Any]]:
        """GET /api/teams/decisions/{id}: one ask the calling account raised, was asked, or was told the answer
        to. ``None`` when it cannot be read (missing, not this account's, or the request failed). Never raises."""
        if not decision_id:
            return None
        try:
            self._require()
            row = self._request("GET", f"/api/teams/decisions/{decision_id}")
            return row if isinstance(row, dict) else None
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("get_decision failed for %s: %s", decision_id, e)
            return None

    def decision_exists(self, decision_id: str) -> Optional[bool]:
        """Whether Quest has this ask: False only when it answers 404 (no such ask), True when it returns it, None when that cannot be told
        (not configured, a timeout, a 5xx, or a 403 for an ask that is not this account's). Never raises."""
        if not decision_id:
            return False
        try:
            self._require()
            row = self._request("GET", f"/api/teams/decisions/{decision_id}")
            return True if isinstance(row, dict) else None
        except QuestApiError as e:
            return False if e.status == 404 else None
        except QuestNotConfigured:
            return None

    def resolve_decision(self, decision_id: str, resolution: str,
                         human_statement: Optional[str] = None, response_text: Optional[str] = None) -> WriteResult:
        """``human_statement``: the person's verbatim approving words, required to approve an AI
        account's quest-creation ask through a key (never invent them). ``response_text`` is the person's own
        answer to a question (the app sends it the same way). A ``WriteResult`` or a raised
        ``QuestWriteError``."""
        body: Dict[str, Any] = {"resolution": resolution}
        if human_statement is not None:
            body["human_statement"] = human_statement
        if response_text:
            body["response_text"] = response_text
        return self._write("POST", f"/api/teams/decisions/{decision_id}/resolve", body=body,
                           label="Resolving the ask")

    def mark_decisions_acted(self, decision_ids: List[str], task_id: Optional[str] = None) -> WriteResult:
        """POST /api/teams/decisions/mark-acted: say you acted on (or that nothing more is needed
        for) answered asks waiting in the person's "waiting for your AI" queue, so they leave it.

        Safe to repeat. An approved ask whose prepared action Quest has not run yet is skipped
        (only the person's button runs that). The result's data is
        ``{"acted": [ids], "skipped": [{"decision_id", "reason"}]}``."""
        body: Dict[str, Any] = {"decision_ids": list(decision_ids)}
        if task_id:
            body["task_id"] = task_id
        return self._write("POST", "/api/teams/decisions/mark-acted", body=body,
                           label="Marking answered asks as acted on")

    def withdraw_decision(self, decision_id: str) -> WriteResult:
        """POST /api/teams/decisions/{id}/withdraw: take back an OPEN ask (the creator or the assignee may). Kept as history by Quest."""
        return self._write("POST", f"/api/teams/decisions/{decision_id}/withdraw", label="Withdrawing the ask")

    def list_pending_answers(self) -> List[Dict[str, Any]]:
        """GET /api/teams/decisions?ai_action_status=pending: the caller's asks answered with "don't have my AI act on it yet".

        Read this BEFORE ``run_pending_answers``: that call acts on all of them at once. Best-effort: ``[]`` on any failure."""
        try:
            resp = self._request("GET", "/api/teams/decisions",
                                 params={"ai_action_status": "pending", "status": "resolved", "limit": 200})
            return list((resp or {}).get("items") or [])
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_pending_answers failed: %s", e)
            return []

    def run_pending_answers(self, quest_id: Optional[str] = None) -> WriteResult:
        """POST /api/teams/decisions/run-pending: the app's "have my AI act on these" button.

        Acts on EVERY pending answered ask of the caller (one run per quest), or only one quest's when ``quest_id`` is given.
        An approved ask's prepared action runs directly (no AI); only declined asks or asks answered with a note start an AI
        task, one per ask. Call ``list_pending_answers`` first and only press this when every row in it is meant to run."""
        body: Dict[str, Any] = {"quest_id": quest_id} if quest_id else {}
        return self._write("POST", "/api/teams/decisions/run-pending", body=body,
                           label="Running the answered asks waiting for the AI")

    def list_decisions_for_quest(self, quest_id: str) -> List[Dict[str, Any]]:
        """GET every decision (open AND resolved) that references a specific quest.

        The backend route is ``GET /api/teams/decisions/for-quest?quest_id=`` (NOT a team-scoped
        path: it is quest-scoped and derives access from the quest). It returns a BARE LIST with
        no status filter available server-side -- narrowing by ``status`` is left to the caller
        (``list_open_decisions_for_quest`` below does the open-only case; a context builder wants
        both open and resolved). Each item may carry ``resolution``, ``response_text``,
        ``resolved_by_name``, ``auto_resolved``, ``overdue`` when resolved -- treat all of these as
        optional, since not every deployment's backend fills every field.

        Best-effort: returns ``[]`` on any failure (unconfigured client, network, a backend
        without the route) so a caller can never be aborted by this lookup.
        """
        try:
            resp = self._request("GET", "/api/teams/decisions/for-quest",
                                 params={"quest_id": quest_id})
            return resp if isinstance(resp, list) else list((resp or {}).get("decisions") or [])
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_decisions_for_quest failed for quest %s: %s", quest_id, e)
            return []

    def list_open_decisions_for_quest(self, quest_id: str) -> List[Dict[str, Any]]:
        """The OPEN (unresolved) subset of ``list_decisions_for_quest``.

        Used by Autopilot's HOLD gate (see ``runner.autopilot``): a quest with an open human
        decision already pending should not have more autonomous work piled onto it. Filtered on
        ``status == "open"`` (``TeamDecisionStatus.OPEN``; the other values are ``resolved`` /
        ``expired``). Best-effort: ``[]`` on any failure, same as the call it wraps. The CALLER
        logs the skip reason either way, so a quest is never silently passed over.
        """
        return [d for d in self.list_decisions_for_quest(quest_id)
                if str(d.get("status") or "").strip().lower() == "open"]

    def list_decisions_for_quest(self, quest_id: str, *,
                                 status: Optional[str] = None) -> List[Dict[str, Any]]:
        """GET /api/teams/decisions/for-quest?quest_id=... — ALL of a quest's decisions.

        Unlike ``list_open_decisions_for_quest`` (which the autopilot HOLD gate uses and which
        filters to open only), this returns open AND resolved rows by default -- the quest's full
        decision history. Pass ``status`` to filter client-side (the backend has none) to one value
        (e.g. "resolved"). Returns [] on any error.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/teams/decisions/for-quest",
                                 params={"quest_id": quest_id})
            rows = resp if isinstance(resp, list) else list((resp or {}).get("decisions") or [])
            if status:
                rows = [d for d in rows
                        if str(d.get("status") or "").strip().lower() == status.lower()]
            return rows
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_decisions_for_quest failed for quest %s: %s", quest_id, e)
            return []

    def open_decisions_or_none(self, quest_id: str) -> Optional[List[Dict[str, Any]]]:
        """The OPEN decision-requests on a quest (the asks waiting on a person), or ``None`` when the read failed.

        ``[]`` means the read succeeded and nothing is open; ``None`` means it could not be read, so a caller never reads a failure as "nothing is waiting"
        (the same split as ``list_asks``). Never raises."""
        try:
            self._require()
            resp = self._request("GET", "/api/teams/decisions/for-quest", params={"quest_id": quest_id})
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("open_decisions_or_none failed for quest %s: %s", quest_id, e)
            return None
        rows = resp if isinstance(resp, list) else (resp or {}).get("decisions") if isinstance(resp, dict) else None
        if not isinstance(rows, list):
            return None
        return [d for d in rows if isinstance(d, dict) and str(d.get("status") or "").strip().lower() == "open"]

    def list_asks(self, *, quest_id: str, limit: int = 50) -> Optional[List[Dict[str, Any]]]:
        """GET /api/asks?quest_id=... -- every tracked ask on this quest, for Autopilot's
        REACTIVE-mode gate (see ``quest_schedule.new_ask_since``): a quest in that mode makes its
        scheduled pass only when something has actually been asked of it since the last one.

        ``mine_only=false`` on purpose: the gate needs to see EVERY ask on the quest, not only
        ones the calling account itself filed, since a request usually comes from the quest's
        owner or a teammate, not from Autopilot's own account.

        Returns ``[]`` when the read succeeded and there is genuinely nothing there (including a
        malformed/empty response body -- the backend answered, so there is nothing to fail open
        over). Returns ``None`` on ``QuestApiError``/``QuestNotConfigured`` -- a failed READ, kept
        distinguishable from a successful read of nothing so the REACTIVE gate can fail OPEN
        (run the pass) instead of reading the failure as "no new ask since the last pass". Never
        raises, matching ``list_tasks``/``list_quests``.
        """
        try:
            self._require()
            resp = self._request("GET", "/api/asks",
                                 params={"quest_id": quest_id, "mine_only": "false",
                                         "limit": limit}) or {}
            items = resp.get("items") if isinstance(resp, dict) else None
            return items if isinstance(items, list) else []
        except (QuestApiError, QuestNotConfigured) as e:
            log.warning("list_asks failed for quest %s: %s", quest_id, e)
            return None

    def patch_ask(self, item_key: str, fields: Dict[str, Any]) -> WriteResult:
        """PATCH /api/asks/{item_key} with ``kind`` and/or ``assignee_id`` (an empty string clears
        the assignee). Raises ``QuestWriteError`` on refusal; the caller decides whether to retry."""
        return self._write("PATCH", f"/api/asks/{item_key}", body=fields, label="Changing the ask")

    def record_ask(self, quest_id: str, text: str, *, author_id: Optional[str] = None,
                   kind: Optional[str] = None, source: str = "ai_recorded",
                   item_id: Optional[str] = None) -> WriteResult:
        """POST /api/asks: file a request a person made of the AI on this quest (What You Asked).

        ``text`` is the person's exact words; ``author_id`` the person who asked (their email,
        default: the account this client runs as); ``kind`` is ``request`` (the server's default),
        ``standing``, ``context`` or ``question``. Recording the same words twice is the same ask
        (the server derives the id from them unless ``item_id`` is given), so a retry is safe.
        Returns a ``WriteResult`` whose data is the ask row (its ``key`` is what ``update_ask`` takes); a
        failure raises ``QuestWriteError``, so a caller can tell the person was not heard rather than assume
        they were.
        """
        body: Dict[str, Any] = {"quest_id": quest_id, "text": text, "source": source}
        if author_id:
            body["author_id"] = author_id
        if kind:
            body["kind"] = kind
        if item_id:
            body["item_id"] = item_id
        return self._write("POST", "/api/asks", body=body, label="Recording the ask")

    def update_ask(self, item_key: str, state: Optional[str] = None, note: str = "", *,
                   kind: Optional[str] = None, question: str = "") -> WriteResult:
        """PATCH /api/asks/{item_key} as a RUN's claim (``by_run``), never a person's decision.

        ``state`` is one of in progress, done, blocked, declined, noted, awaiting answer
        (underscores are accepted): ``done`` lands as "awaiting acceptance" until a person accepts
        it, and ``accepted`` is refused. ``kind`` (request, standing, context, question) sorts an
        ask without changing its state, and never overrides a kind a person set. Pass a state, a
        kind, or both. Returns a ``WriteResult`` holding the updated ask row; a failure raises ``QuestWriteError``.

        ``awaiting answer`` needs ``question``: Quest raises it to the person as a decision-request
        (Asks for You) and sets the state in the same step; the returned row carries that
        ``decision_id``. Without a question Quest refuses (a ``QuestWriteError``).
        """
        body: Dict[str, Any] = {"by_run": True}
        if state:
            body["state"] = state
        if kind:
            body["kind"] = kind
        if note:
            body["note"] = note
        if question:
            body["question"] = question
        return self._write("PATCH", f"/api/asks/{item_key}", body=body, label="Updating the ask")

"""Executor — run ONE claimed Quest task through the brain + goal-runner, report the result.

Given a single claimed assistant-task, the executor:
  1. Builds the request (the task text) + a small context view.
  2. Runs it through ``core.Orchestrator`` with the configured adapters.
  3. Maps the OrchestratorResult onto the Quest task callback:
       - answer            -> PATCH done   + result (the answer text)
       - deep (met)        -> PATCH done   + result (the run output / summary)
       - deep (not met)    -> PATCH incomplete | failed | needs_you  (ran and did work but fell
                              short of the goal -> incomplete; produced nothing because it
                              errored -> failed; raised a decision -> needs_you with the
                              decision_id)
       - confirm           -> a decision-request was raised -> PATCH needs_you + decision_id
       - cancelled         -> NO PATCH (the backend already set status=cancelled and appends its
                              own terminal chat message; a PATCH here would just 409) -- a
                              best-effort progress note only.
  4. Never raises to the poller: any error becomes a PATCH failed with the message, unless the
     task was cancelled meanwhile (see above).

It does NOT claim or discover (the poller owns that) — it is the unit of work for one task, so
it can be unit-tested against a mock Quest client + stub brain with no network.
"""
from __future__ import annotations

import inspect
import os
import time
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional

from hubofhubs.api import login_failure, outage as provider_outage

from quest_ai_runner.consciousness.judgment_calls.ask_policy import run_for_of
from hubofhubs.api import usage_limit
from hubofhubs.api import Mode
from quest_ai_runner.intelligence.critical_thinking.goal_completion.attempt_briefs import drained_block
from quest_ai_runner.consciousness.request_intake.requester import requester_from_task
from quest_ai_runner.consciousness.request_intake.resume_request import is_resume_request, resume_note
from quest_ai_runner.consciousness.request_intake.chat_turn import one_request_flow_selected
from quest_ai_runner.body.internal_context.run_store.task_result import with_text
from hubofhubs.api import ControlMessage, RunControl
from quest_ai_runner.world.model_plumbing.model_tier_chooser.work_model import DeepModelAsk, WorkModelUnavailable, deep_model_ask, is_tier_word

from quest_ai_runner.consciousness.request_intake.executor_contracts import (
    AUTOMATIC_DELIVERY_NOTE, CANCEL_CHECK_INTERVAL_SECONDS, RESULT_IS_THE_WORK_CONTRACT, earlier_run_block, log)
from quest_ai_runner.intelligence.proactivity.autopilot_result import RUN_BRIEF_HEADER
from quest_ai_runner.consciousness.request_intake.executor_support import (
    ExecutionOutcome, MESSAGE_CLAIM_INTERVAL_SECONDS, RUN_CONTROL_POLL_SECONDS, RUN_CONTROL_CLAIM_SECONDS, _TaskProgressSink, _autopilot_composed_text, _is_autopilot_pass, _is_autopilot_run,
    _run_accepts, across_pass_resume, task_scope_tags, terminal_session_id)
from quest_ai_runner.consciousness.request_intake.executor_context import ContextViewMixin
from quest_ai_runner.intelligence.mind.delegation.executor_followup import FollowUpMixin
from quest_ai_runner.consciousness.judgment_calls.executor_pauses import PausesMixin
from quest_ai_runner.body.internal_context.quest.client.quest_client_kept import QuestKept
from quest_ai_runner.body.internal_context.run_store.executor_reporting import ReportingMixin
from quest_ai_runner.intelligence.critical_thinking.metric_translation.metric_draft import MetricDraft, is_metric_draft
from quest_ai_runner.body.hands.quest_operations.run_operations import pinned_operations

if TYPE_CHECKING:
    from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorResult




def polling_check(check: Callable[[], bool], on_poll: Optional[Callable[[], None]]) -> Callable[[], bool]:
    """``check`` that first runs ``on_poll`` (best-effort, never raises): the run polls its stop check often, which is the
    cadence the progress sink uses to post a held-back step once its throttle window has passed."""
    if on_poll is None:
        return check

    def _check() -> bool:
        try:
            on_poll()
        except Exception:  # noqa: BLE001 -- a progress post must never affect the run
            pass
        return check()

    return _check


def wire_quest_ports(client: Any, orchestrator: Any) -> None:
    """The two ports a lane fills from its own Quest client when its consumer gave none: the person's local solutions, and the database rows stopped work goes on from."""
    cfg = getattr(orchestrator, "cfg", None)
    if cfg is None:
        return
    if getattr(cfg, "local_solutions", None) is None and callable(getattr(client, "local_solutions", None)):
        cfg.local_solutions = client.local_solutions
    if getattr(cfg, "kept_outputs", None) is None and callable(getattr(client, "claim_kept_row", None)):
        cfg.kept_outputs = QuestKept(client)


class TaskExecutor(ContextViewMixin, FollowUpMixin, PausesMixin, ReportingMixin):
    def __init__(self, client, orchestrator: Orchestrator, *,
                quest_folder_map: Optional[Dict[str, str]] = None,
                autopilot_pass: Optional[Any] = None,
                quest_folder_zones: bool = True,
                update_engine: Optional[Any] = None,
                guidance_manager: Optional[Any] = None):
        self._client = client
        self._orch = orchestrator
        wire_quest_ports(client, orchestrator)
        # Where a STANDING instruction goes so that future runs retrieve it (a
        # ``GuidanceCardManager``-shaped object, or None). The ledger tracks whether a rule is
        # being followed; guidance is what puts it in front of tomorrow's run. Neither does the
        # other's job, and with no manager wired a standing item is still tracked, just not carded.
        self._guidance_manager = guidance_manager
        # The consumer's ``UpdateEngine`` (runner/context_updates.py), wired by the poller. With
        # one, a task's context view carries what changed on the quest's channels since a run last
        # looked (notes, captures judged for this card, document comments, a watched collection),
        # ref-tagged so the result can carry a receipt. None -> the context view reads the notes
        # and captures itself, exactly as before the engine existed.
        self._update_engine = update_engine
        # The bundle this task was handed, kept so the run's result can carry its receipt and so
        # the watermark can move once the run really had it. One executor serves one task.
        self._context_bundle: Optional[Any] = None
        # Cache the retrieval adapter from the orchestrator so _build_context_view can fetch
        # conversation history when conv_id is present
        self._retrieval = getattr(orchestrator, "retrieval", None)
        # {goal_or_quest_id: folder} -- see _resolve_working_dir. Same map the poller consults for
        # QUEST_SYNC.md sync (RunnerConfig.quest_folder_map); None/empty = every task uses the
        # deep-runner's configured global working_dir, exactly as before this feature existed.
        self._quest_folder_map = quest_folder_map or {}
        # Whether a run on a foldered quest is told the three-zone provenance convention
        # (RunnerConfig.quest_folder_zones). Off = the folder is organised some other way and the
        # contract would be describing directories that do not exist.
        self._quest_folder_zones = bool(quest_folder_zones)
        # The consumer's AutopilotPass (see runner/autopilot.py), wired by the poller. A task whose
        # ``handler == "autopilot"`` is routed to it instead of a normal deep run (see execute()).
        # None (no consumer wiring, or a runner that never sees such a task) -> untouched behavior.
        self._autopilot = autopilot_pass

    @staticmethod
    def _task_text(task: Dict[str, Any]) -> str:
        return (task.get("text") or task.get("title") or task.get("description") or "").strip()

    def _build_cancel_check(self, task_id: str,
                            interval: float = CANCEL_CHECK_INTERVAL_SECONDS) -> Callable[[], bool]:
        """Build a THROTTLED ``cancel_check`` callable to pass into ``Orchestrator.run()``.

        The orchestrator may poll this at every internal loop boundary (plan/gather/replan step,
        each deep-goal retry attempt) -- far more often than a cancellation could plausibly happen
        (a human hitting "stop" is rare and not latency-sensitive). Calling ``is_task_cancelled``
        on every poll would hammer the Quest API for no benefit, so this calls it AT MOST once per
        ``interval`` seconds of real time and returns the last known answer in between. Falls back
        to an always-False check when there's no task id or the client lacks the method (older
        clients / mocks), so the run behaves exactly as before.
        """
        if not task_id:
            return lambda: False
        is_cancelled = getattr(self._client, "is_task_cancelled", None)
        if not callable(is_cancelled):
            return lambda: False
        state = {"checked_at": 0.0, "cancelled": False}

        def _check() -> bool:
            now = time.monotonic()
            if now - state["checked_at"] >= interval:
                state["checked_at"] = now
                try:
                    state["cancelled"] = bool(is_cancelled(task_id))
                except Exception:  # noqa: BLE001 -- a check must never crash a run
                    pass
            return state["cancelled"]

        return _check

    # --- mid-run steering messages (human sends a message while this task runs) --------------

    def _claim_task_messages(self, task_id: str) -> List[Dict[str, Any]]:
        """Best-effort: claim any pending mid-task messages for ``task_id`` via the Quest client.

        No-ops (returns ``[]``) when there's no task id or the client lacks
        ``claim_task_messages`` (older clients / mocks), and never raises -- the client's own
        method is already best-effort by contract, but this call site guards too so a claim
        failure can never affect the run.
        """
        if not task_id:
            return []
        claim = getattr(self._client, "claim_task_messages", None)
        if not callable(claim):
            return []
        try:
            return claim(task_id) or []
        except Exception:  # noqa: BLE001
            return []

    def _mark_messages_seen(self, task_id: str, claimed: List[Dict[str, Any]], where: str) -> None:
        """Tell the backend these claimed messages have now reached a model turn.

        Claiming only means the runner holds a message; ``seen`` is what the person is shown, so it
        is reported at the point the text is handed on to the model (``where`` names which). No-ops
        for a client without ``mark_task_messages_seen`` and never raises."""
        ids = [str(m.get("message_id")) for m in (claimed or []) if m.get("message_id")]
        mark = getattr(self._client, "mark_task_messages_seen", None)
        if not task_id or not ids or not callable(mark):
            return
        try:
            mark(task_id, ids, where)
        except Exception:  # noqa: BLE001 -- a status stamp must never affect the run
            pass

    @staticmethod
    def _message_texts(claimed: List[Dict[str, Any]]) -> List[str]:
        """Extract non-empty ``text`` fields from a list of claimed message dicts, in order."""
        texts = [str(m.get("text") or "").strip() for m in (claimed or [])]
        return [t for t in texts if t]

    def _build_pending_inputs(self, task_id: str,
                              interval: float = MESSAGE_CLAIM_INTERVAL_SECONDS
                              ) -> Callable[[], List[str]]:
        """Build a THROTTLED ``pending_inputs`` callable to pass EXPLICITLY into
        ``Orchestrator.run()``.

        Passing it explicitly (rather than leaving ``pending_inputs`` as ``None`` and letting the
        orchestrator auto-wire from a wired ``input_inbox``) is deliberate: that auto-wiring's
        ``_conv_key`` resolution (``orchestrator.py`` around lines 6839-6844) only resolves a key
        via ``quest_id`` / ``conversation_id`` / ``session_id`` / ``user_id`` in the context meta --
        a goal-only personal task (no quest_id, no chat identity in scope) would never resolve a
        key there and so would never see a mid-run message at all. Claiming straight from this
        task's own id sidesteps that: every claimed task has a task id, quest-linked or not.

        Mirrors ``_build_cancel_check``'s throttle: the orchestrator may poll this at every
        internal loop boundary (plan/gather/replan step, each deep-goal retry attempt, each
        answer-improve attempt) -- far more often than a human is plausibly sending a new message,
        so this only actually calls ``claim_task_messages`` at most once per ``interval`` seconds
        of real time and returns ``[]`` in between. A message sent inside that window is never
        lost, only picked up on the next allowed claim.

        Posts a ``status`` progress tick whenever it actually hands messages over, so the human
        sees the pickup in the task's live feed. Returns ``List[str]`` of message texts (the
        orchestrator's own ``drained_block`` renders these into the fold-in block). Never raises.
        """
        state = {"checked_at": 0.0}

        def _poll() -> List[str]:
            now = time.monotonic()
            if now - state["checked_at"] < interval:
                return []
            state["checked_at"] = now
            try:
                claimed = self._claim_task_messages(task_id)
                texts = self._message_texts(claimed)
            except Exception:  # noqa: BLE001 -- polling must never break the run
                return []
            # No "Picked up your message." tick here: the backend's claim already writes that line
            # to the task feed (the ``message_ack`` tick), and posting it again showed it twice.
            # What this side adds is the SEEN stamp: the texts go to the model's next step now.
            if texts:
                self._mark_messages_seen(task_id, claimed, "next_step")
            return texts

        return _poll

    def _build_run_control(self, task_id: str, on_poll: Optional[Callable[[], None]] = None) -> RunControl:
        """The ``RunControl`` of THIS task's run, for a deep worker that holds a live session.

        Bound to one task id, so a message claimed through it belongs to this task and no other.
        ``claim_inputs`` claims straight from the task (atomic on the backend: each message is
        handed over once); the worker calls it only when it is about to write the result to its
        model. ``cancel_requested`` and ``pause_requested`` are read at the control poll cadence.
        Every callable is best-effort and never raises.
        """
        claim_state = {"at": None}

        def claim_inputs() -> List[ControlMessage]:
            out: List[ControlMessage] = []
            now = time.monotonic()
            if claim_state["at"] is not None and now - claim_state["at"] < RUN_CONTROL_CLAIM_SECONDS:
                return out          # a message waits for the next window, never lost (the claim is atomic)
            claim_state["at"] = now
            for m in self._claim_task_messages(task_id):
                text = str(m.get("text") or "").strip()
                if text:
                    out.append(ControlMessage(id=str(m.get("message_id") or ""), text=text))
            return out

        def mark_seen(ids: List[str], where: str) -> None:
            mark = getattr(self._client, "mark_task_messages_seen", None)
            ids = [i for i in ids if i]
            if not callable(mark) or not ids:
                return
            try:
                mark(task_id, ids, where)
            except Exception:  # noqa: BLE001 -- a status stamp must never affect the run
                pass

        def pause_requested() -> bool:
            asked = getattr(self._client, "is_task_pause_requested", None)
            if not callable(asked):
                return False
            try:
                return bool(asked(task_id))
            except Exception:  # noqa: BLE001
                return False

        return RunControl(
            claim_inputs=claim_inputs, mark_seen=mark_seen,
            cancel_requested=polling_check(self._build_cancel_check(task_id, RUN_CONTROL_POLL_SECONDS), on_poll),
            pause_requested=pause_requested, poll_seconds=RUN_CONTROL_POLL_SECONDS,
            label=task_id)

    def _is_task_cancelled(self, task_id: str) -> bool:
        """Best-effort, UNTHROTTLED cancellation check for the final reporting path.

        Used right before a terminal PATCH (done/failed) and after an orchestrator error, so a run
        that dies or finishes BECAUSE it was interrupted is not mistakenly reported once more (which
        would also just 409 against a task the backend already marked cancelled). Never raises:
        ``is_task_cancelled`` is fail-open by contract, and this also tolerates a client that lacks
        the method entirely (older clients / mocks).
        """
        if not task_id:
            return False
        is_cancelled = getattr(self._client, "is_task_cancelled", None)
        if not callable(is_cancelled):
            return False
        try:
            return bool(is_cancelled(task_id))
        except Exception:  # noqa: BLE001
            return False

    def _quiet_cancelled(self, task_id: str,
                         result: Optional[OrchestratorResult] = None) -> ExecutionOutcome:
        """The quiet-cancelled path: the task was stopped mid-run (cooperatively, by the
        orchestrator's own ``cancel_check``, or detected here right before reporting).

        Do NOT PATCH the task (the backend already set ``status=cancelled``; a PATCH would just
        409) and do NOT post a done/failed message into the conversation (the backend appends its
        own terminal "cancelled" chat message) -- just a best-effort status note on the task's own
        progress stream, a log line, and a "cancelled" outcome for the poller.
        """
        self._report_progress(task_id, "status", text="Stopped: this task was cancelled.")
        log.info("task %s stopped: cancelled mid-run", task_id)
        rationale = (getattr(result, "rationale", "") or "").strip() if result else ""
        return ExecutionOutcome(task_id, "cancelled", rationale or "task was cancelled")

    def execute(self, task: Dict[str, Any], *,
                rep_preamble: Optional[str] = None) -> ExecutionOutcome:
        """Run ONE claimed task and report its outcome. An autopilot run sets the autopilot it belongs to for its asks (see
        ``autopilot_ask_context``) and clears it when it ends, so no later task inherits it."""
        if not _is_autopilot_run(task):
            return self._execute_task(task, rep_preamble=rep_preamble)
        from quest_ai_runner.body.internal_context.quest.client.autopilot_ask_context import ASK_AUTOPILOT_ID
        token = ASK_AUTOPILOT_ID.set(str(task.get("autopilot_id") or "") or None)
        try:
            return self._execute_task(task, rep_preamble=rep_preamble)
        finally:
            ASK_AUTOPILOT_ID.reset(token)

    def _execute_task(self, task: Dict[str, Any], *,
                      rep_preamble: Optional[str] = None) -> ExecutionOutcome:
        """Run ONE claimed task: the body of ``execute``, which only adds the autopilot its asks belong to.

        ``rep_preamble`` (optional) is a per-task context preamble forwarded to the deep run so the
        task executes AS a specific AI rep (its persona + learned corrections). When the poller has
        resolved a rep and pulled its profile, it builds this preamble and passes it here; failing
        that, it passes the task document's own optional ``rep_preamble`` field (see
        ``Poller._task_rep_preamble``). The executor threads it straight into
        ``Orchestrator.run(rep_preamble=...)``, which forwards it to a deep runner that accepts a
        per-call ``context_preamble``, and reuses it as the voice of the fold-back done report (see
        ``_compose_done_report``). When ``None`` (any existing caller, or no rep resolved and no
        field on the task), behaviour is exactly as before.
        """
        task_id = str(task.get("id") or task.get("task_id") or "")
        # An Autopilot pass task REPLACES the normal deep-run path entirely: the pass itself is the
        # work for this task (it scans opted-in quests and creates/suggests other tasks as a side
        # effect), so it is routed BEFORE any of the context/orchestrator machinery below runs.
        if _is_autopilot_pass(task):
            return self._execute_retired_pass(task, task_id)
        if _is_autopilot_run(task) and not str(task.get("text") or "").lstrip().startswith(RUN_BRIEF_HEADER):
            # A run as the backend queued it: plan it. Skipped closes it, suggested parks it with its brief (a person's approval runs it as
            # composed, which is the branch below), and act continues into the ordinary deep run with the composed brief as its text.
            plan = self._plan_autopilot_run(task, task_id)
            if plan is None:
                return ExecutionOutcome(task_id, "failed", "the autopilot run could not be planned")
            if plan.status != "act":
                return ExecutionOutcome(task_id, "done", plan.reason or plan.status)
            task = {**task, "text": plan.text}
        # A metric draft is ONE light turn over assembled data, never a deep run (see ``runner/metric_draft.py``).
        if is_metric_draft(task):
            return self._execute_metric_draft(task, task_id)
        text = self._task_text(task)
        goal_id = task.get("goal_id")
        quest_id = task.get("quest_id")
        # If only goal_id is set, we'll need quest_id to fetch the goal. Try to infer it from
        # task metadata or fetch it separately if the backend provides it.
        if goal_id and not quest_id:
            quest_id = task.get("_inferred_quest_id")
        # related_goal_id (optional, additive): a SPECIFIC goal inside a quest, distinct from
        # goal_id (which holds the QUEST's id on a quest-scoped task -- see _build_context_view's
        # docstring). Read defensively: not every backend/task sends it, and its absence must not
        # change anything below.
        related_goal_id = task.get("related_goal_id")
        # conv_id links this task back to the Quest AI conversation it was delegated from. When
        # present, the chat hears the task START and its verified CLOSING message (done / failed /
        # needs_you / decision), so the conversation doesn't go silent after the hand-off. Interim
        # milestones stay on the task's own progress feed (see ``_on_milestone``).
        conv_id = task.get("conv_id") or None
        # card_id (reserved, no behavior yet): forwarded on every conversation progress post so
        # a future backend can thread this task's posts under a per-idea thread.
        card_id = task.get("card_id") or None
        # model_hint: an optional per-task model/tier string stored by the consumer on the task
        # document (e.g. "opus", or any string the consumer's ModelRegistry understands).
        # Threaded into the orchestrator so the registry can honor it. None = default behavior.
        #
        # TWO field names, in priority order, because a consumer may separate the two things this
        # string used to conflate: "deep_run_model" pins the literal model for THIS deep run, while
        # "model" may carry only the consumer's own tier for its lightweight assistant calls. When a
        # consumer sets both, the deep-run field is the one that is about this execution, so it
        # wins; when it sets only "model" (every task written before the split, and every consumer
        # that never made it), behaviour is exactly as before. This mirrors the same precedence on
        # the in-process path, so a task runs on the same model whichever lane picks it up.
        #
        # What the fields MEAN (``split_requested``): a specific model (``deep_run_model``, a family word or
        # a versioned id) is a PIN, and starts that model alone; a TIER (``model``, or a tier word in
        # ``deep_run_model``) is the person's requested START tier: it beats the environment's default and
        # standing guidance, reaches the deep run, and may still escalate one rung on a recorded shortfall.
        # The environment's work-model configuration applies to both (``deep_model_ask``): its allowed list
        # to a pin and to every rung of a tier run, its default as standing guidance. A refused run fails
        # here, before any work starts.
        try:
            ask = self._deep_model_ask(task)
            model_hint: Optional[str] = ask.hint or (str(task.get("model") or "").strip() if is_tier_word(task.get("model")) else None) or None
        except WorkModelUnavailable as e:
            self._report_progress(task_id, "error", text=str(e))
            self._safe_report_failed(task_id, str(e))
            return ExecutionOutcome(task_id, "failed", str(e))
        # resume_session_id (optional, additive): the Claude session a PREVIOUS run on this same
        # thread left behind, handed back by the backend so this run opens holding what that run
        # read and decided instead of rediscovering it. Absent on a first run, on a backend that
        # does not track sessions, and on any older task document -- all of which mean a cold start,
        # exactly as every run behaved before this existed. Resume is best effort throughout: a
        # session Claude Code no longer holds degrades to a cold start inside the deep runner and
        # the run still completes (see ``SubprocessGoalRunner.run_goal``).
        resume_session_id: Optional[str] = str(task.get("resume_session_id") or "").strip() or None
        resume_session_id = across_pass_resume(task, resume_session_id)
        # Which task a receipt recorded at the end of this run belongs to (``_record_dispositions``).
        self._receipt_task_id = str(task.get("task_id") or task.get("id") or "")
        if not text:
            self._report_progress(task_id, "error", text="task had no instruction text to run")
            self._safe_report_failed(task_id, "task had no text/description to run")
            self._post_conv(conv_id, "I couldn't run this: the task had no instruction text.",
                            kind="failed", task_id=task_id, card_id=card_id)
            return ExecutionOutcome(task_id, "failed", "task had no text/description")

        # Announce the start: a live progress event on the task (the task-detail stream) AND, when a
        # conv_id links this task to a chat, a started message into that chat.
        self._report_progress(task_id, "started", text=f"Started working on this: {text}")
        self._post_conv(conv_id, f"Started working on this: {text}", kind="started",
                        task_id=task_id, card_id=card_id)
        # A card store at its limit says so in the lane's log; nobody watches a lane's log, so the first
        # task to start afterwards carries the same two lines on its live feed (once per notice).
        from hubofhubs.api import take_task_notes
        for store_note in take_task_notes():
            self._report_progress(task_id, "status", text=store_note)

        # ONE initial drain: claim any messages the human sent while this task sat queued (e.g. a
        # steer sent right after delegating, before a background lane picked it up) and fold them
        # into the FIRST prompt the orchestrator sees, so they land on this run's opening attempt
        # instead of waiting for a later drain point. The backend's claim endpoint already posts
        # its own ``message_ack`` progress tick when it hands these over; this status tick is
        # separate -- it names that the FOLD happened, for the live feed.
        _initial_claimed = self._claim_task_messages(task_id)
        _initial_texts = self._message_texts(_initial_claimed)
        if _initial_texts:
            self._mark_messages_seen(task_id, _initial_claimed, "planner")
            # Reuse the orchestrator's own rendering (a one-shot callable over the already-claimed
            # texts) so this fold-in reads IDENTICAL to one folded in mid-run by the orchestrator's
            # ``_drain_pending`` (deep retry loop, answer-improve loop, planner loop) -- one voice
            # for "here is what the user said since you started", regardless of which drain point
            # picked it up.
            _folded_block = drained_block(lambda: _initial_texts)
            if _folded_block:
                text = f"{text}\n\n{_folded_block}"
            _n = len(_initial_texts)
            self._report_progress(
                task_id, "status",
                text=("Picked up your message that arrived before this started."
                      if _n == 1 else
                      f"Picked up your {_n} messages that arrived before this started."))

        # A RESUME the person asked for (the short message Quest's Resume sends, on the thread or already claimed above): the run that ended at a limit
        # left a session, so THAT session is continued with a note of what was left, and the run does not start over. The handle is the one Quest hands
        # back (``resume_session_id``) or, failing that, the one the earlier report carried in its ``result_data``. With no handle nothing is claimed
        # and the run is told how the earlier run ended, as any follow-up is. See ``resume_request``.
        if any(is_resume_request(t) for t in [self._task_text(task), *_initial_texts]):
            earlier = task.get("result_data") if isinstance(task.get("result_data"), dict) else {}
            handle = resume_session_id or str(earlier.get("resume_handle") or "").strip() or None
            if handle:
                resume_session_id = handle
                text = f"{text}\n\n{resume_note(str(earlier.get('left') or ''), str(earlier.get('end_reason') or ''))}"
                self._report_progress(task_id, "status", text="Resuming the earlier session where it stopped.")

        # Fetch goal + quest context + conversation history from Quest API if available, and build
        # a context_view for the orchestrator so the deep agent knows what goal/quest it's working on
        # and the prior conversation that led to the task.
        # A batch the autopilot pass composed already carries its own context-updates block, with
        # its own refs; collecting again here would hand the run the same notes twice under two
        # numberings. Keyed on the task's routing metadata (task_kind), not on whether the text
        # happens to contain the block's marker string: a task whose text merely QUOTES a prior
        # brief (someone pasting a previous run's output into chat, which the backend files as its
        # own task) is not autopilot-composed and must still get fresh context collected.
        _earlier = earlier_run_block(task, resume_session_id)
        if _earlier:
            text = f"{text}\n\n{_earlier}"
        # The rep's written role on this task's quest, rendered by the backend when the task was
        # created (rep_role_context); the rep reads it as context, it is not a task.
        _role = (task.get("rep_role_context") or "").strip()
        if _role:
            text = f"{text}\n\n{_role}"
        composed_by_autopilot = _autopilot_composed_text(task)
        autopilot_id = str(task.get("autopilot_id") or "")
        if (goal_id or quest_id) and self._mailing_quest_id(goal_id, quest_id, autopilot_id):
            text = f"{text}\n\n{AUTOMATIC_DELIVERY_NOTE}"
        context_view = self._build_context_view(
            goal_id, quest_id, conv_id, rep_id=task.get("assignee_rep_id"),
            related_goal_id=related_goal_id,
            with_updates=not composed_by_autopilot, autopilot_id=autopilot_id)

        # Route all orchestrator events (except raw streaming partials) to the task's live progress
        # stream so the task-detail SSE shows step-by-step what the AI is doing (plan, read, replan,
        # tokens). Milestones stay on that stream only; the chat gets start and close.
        sink = _TaskProgressSink(
            task_id,
            self._report_progress,
            on_milestone=lambda ev: self._on_milestone(task_id, conv_id, ev,
                                                       card_id=card_id),
            goal=str(task.get("text") or ""),
        )

        # Build a scope for finding RELATED past conversations (the orchestrator's Step 1, User
        # Input Understanding) from whatever identity the task carries. Omit missing keys so a
        # store's best-effort scope filter only constrains on fields actually present.
        conv_scope: Dict[str, Any] = {}
        for _src, _dst in (("user_id", "user_id"), ("team_id", "team_id"),
                           ("team_ids", "team_ids"), ("participant_id", "participant_id")):
            _val = task.get(_src)
            if _val is not None:
                conv_scope[_dst] = _val

        # Thread the task's goal identity into the orchestrator's context meta. quest_id already
        # travels as its own run() param, but a personal "goal is the hub" task carries its id in
        # goal_id (often with NO quest_id), and context assemblers that scope by goal — e.g.
        # FileContextStore's quest_folder_map boost — would otherwise never see it.
        #
        # The task id travels the same way: a direct tool's ToolContext is built from this meta,
        # and docs/how-to/tools.md promises every command tool QAR_TOOL_TASK_ID. Without it here a tool
        # that needs to know which task it serves (who asked, what they replied) got nothing.
        context_meta: Optional[Dict[str, Any]] = {"goal_id": goal_id} if goal_id else None
        if task_id:
            context_meta = {**(context_meta or {}), "task_id": task_id, "task_request": self._task_text(task)}      # the request itself, without what a later run adds to its brief
        # The specific goal a task serves: a block on a person is filed against it, not against the quest.
        if related_goal_id:
            context_meta = {**(context_meta or {}), "related_goal_id": str(related_goal_id)}
            if goal_id and not quest_id:
                # a quest-scoped task carries the QUEST's id in goal_id: the ask path needs the quest to place a block on the goal
                context_meta["quest_id"] = str(goal_id)
        # Who the work is for (the task's creator), so every process this run spawns carries it
        # as QAR_REQUESTER_USER_ID (see core/requester.py).
        if ask.meta():
            # The environment's default (standing guidance) and allowed models, read by the deep run's start choice.
            context_meta = {**(context_meta or {}), **ask.meta()}
        requester = requester_from_task(task)
        if requester:
            context_meta = {**(context_meta or {}), "requester_user_id": requester}
        if task.get("user_id"):
            # the task's owner: a person an ask is routed to when the requester is this runner's own account (an autopilot-created task)
            context_meta = {**(context_meta or {}), "task_owner_user_id": str(task["user_id"])}
        # The AI rep that runs this task: the human it works for is the last person an unaddressed ask goes to (``Escalation.rep_id``).
        run_rep = str(task.get("assignee_rep_id") or task.get("rep_id") or "").strip()
        if run_rep:
            context_meta = {**(context_meta or {}), "rep_id": run_rep}
        # The quest the run works on, so an ask it raises is filed against it (an autopilot run, or a task on a goal inside a quest, carries the QUEST's id in goal_id).
        ask_quest = quest_id or (goal_id if (related_goal_id or _is_autopilot_run(task)) else None)
        if ask_quest and not (context_meta or {}).get("quest_id"):
            context_meta = {**(context_meta or {}), "quest_id": str(ask_quest)}
        if composed_by_autopilot:
            # Standing work (the autopilot composed this task; nobody is waiting on a reply): the deep worker raises its own ask
            # and keeps working, instead of stopping for the runner to raise it (``orchestrator_deep_run.ask_ownership_note``).
            context_meta = {**(context_meta or {}), "standing_work": True}
        # Operations this kind of run owes on every pass (see ``run_operations``): their how-to is
        # shown first in the brief, whatever the brief's wording.
        run_pins = pinned_operations(task)
        if run_pins:
            context_meta = {**(context_meta or {}), "tool_pins": list(run_pins)}
        # The quest fence for every scoped context arm (see ``task_scope_tags``).
        run_scope_tags = task_scope_tags(task)
        if run_scope_tags:
            context_meta = {**(context_meta or {}), "scope_tags": run_scope_tags}
        # The Topics the person attached to the task (``card_ids``, the AI task form's Topics picker) are context they
        # chose: selected first by every context assembly of this run (``priority_card_ids``, past the confidence gate
        # and the card filter, still inside the quest fence above), the same way a chat matched to a quest gets its card.
        attached_cards = [str(c) for c in (task.get("card_ids") or []) if str(c or "").strip()]
        if attached_cards:
            context_meta = {**(context_meta or {}), "priority_card_ids": attached_cards}
        # A milestone deliverable's work (its brief carries the code-written work record) is a deep run the caller decided on: the skill it names is loaded
        # from this lane's skills root, and its kind starts it on the tier the harness cascade measured best for that kind of work.
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_completion
        work_record = milestone_completion.work_record_of(text)
        if work_record is not None:
            text = milestone_completion.with_work_skill(text, work_record, os.environ.get("QAR_SKILLS_ROOT", ""))
            if work_record.get("kind"):
                context_meta = {**(context_meta or {}), "deep_difficulty": str(work_record["kind"])}

        # Cooperative mid-run cancellation: a THROTTLED check (see _build_cancel_check) threaded
        # into the orchestrator so a human hitting "stop" while this task is in_progress can abort
        # the run cleanly at its next loop boundary instead of running to completion regardless.
        cancel_check = polling_check(self._build_cancel_check(task_id), sink.flush_due)

        # Explicit mid-run steering channel: a THROTTLED callable (see _build_pending_inputs) that
        # claims any NEW messages the human sends while this task is in_progress, so the deep retry
        # loop / answer-improve loop / outer planner loop can fold them in at their next drain
        # point. Passed EXPLICITLY rather than left as None -- see _build_pending_inputs' docstring
        # for why relying on Orchestrator.run's own input_inbox auto-wiring would silently miss a
        # goal-only personal task (its _conv_key resolution only resolves via quest_id today).
        pending_inputs = self._build_pending_inputs(task_id)

        # Per-task working directory: when this task's goal/quest resolves through the configured
        # quest_folder_map, the deep run starts in THAT folder (its synced quest folder) for this
        # run only, instead of the deep-runner's configured global working_dir. Applies to every
        # task, not just autopilot-created ones (see quest_autopilot_design.md's execution-
        # environment section).
        working_dir_override = self._resolve_working_dir(goal_id, quest_id)

        # When this run began, so a usage limit recorded DURING it can be told apart from one some
        # other concurrent run hit (see ``_usage_limit_behind``).
        run_started = time.time()
        # THE RUN'S CONTROL CHANNEL, bound to this task: a deep worker with a live session takes
        # steering messages and stop/pause requests through it. Only passed to a brain whose
        # ``run`` accepts it (an older brain, or a test double, is called exactly as before).
        control_kwargs: Dict[str, Any] = {}
        try:
            if "run_control" in inspect.signature(self._orch.run).parameters:
                control_kwargs["run_control"] = self._build_run_control(task_id, on_poll=sink.flush_due)
        except (TypeError, ValueError):
            pass
        flow = one_request_flow_selected()      # off by default: the request loop runs the task as before
        def run_once(brief: str, resume: Optional[str],
                     extra: Optional[Dict[str, Any]] = None) -> OrchestratorResult:
            try:
                if flow:
                    from quest_ai_runner.consciousness.request_intake.task_edge import TaskRun, run_queued_task
                    return run_queued_task(self._orch, TaskRun(
                        brief, self._client, sink, cancel_check, pending_inputs, about=context_view or "",
                        quest_id=str((context_meta or {}).get("quest_id") or quest_id or ""), meta=context_meta or {}, voice=rep_preamble or "",
                        model_hint=model_hint or "", working_dir=working_dir_override or "", control=control_kwargs.get("run_control"),
                        resume_session_id=resume or "", goal=str((extra or {}).get("deep_goal") or "")))
                return self._orch.run(
                    brief, quest_id=quest_id, context_view=context_view, mode=Mode.BACKGROUND,
                    sink=sink, model_hint=model_hint, rep_preamble=rep_preamble,
                    context_meta=context_meta, working_dir_override=working_dir_override,
                    conv_id=conv_id, conv_scope=conv_scope or None, cancel_check=cancel_check,
                    pending_inputs=pending_inputs,
                    # ACROSS-RUN CONTINUITY: the thread's previous session, if the backend sent one.
                    # It rides the SAME plumbing as the within-run turn-budget continuation (the deep
                    # loop's ``resume_session``, forwarded to a runner that accepts it), so there is one
                    # resume path, not two. None = today's cold start, byte-for-byte.
                    resume_session_id=resume,
                    # This text is a QUEUED TASK's brief, not something the human typed at us this
                    # turn, so the user-veto gate must not read it. See the no-action gate in
                    # Orchestrator.run: a work brief full of legitimate instructions ("stop asking",
                    # "do not silently drop them") otherwise degrades the run to an answer with no
                    # tools, and it reports as though it had looked.
                    message_is_user_turn=False, **control_kwargs, **(extra or {}))
            finally:
                sink.flush()   # the throttle's held-back last event, posted before the terminal report

        decisions_before = self._open_decision_ids(quest_id)
        try:
            first_extra = (({"deep_goal": "Complete this task: " + " ".join(str(work_record.get("item") or "the milestone deliverable").split())}
                            if _run_accepts(self._orch.run, "deep_goal") else None) if work_record is not None else
                           self._direct_deep_extra(self._task_text(task) or text, _run_accepts(self._orch.run, "deep_goal"), task))
            result: OrchestratorResult = run_once(text, resume_session_id, first_extra)
            # AUTOMATIC FOLLOW-UP RUNS: while the ask is clearly unfinished and nothing waits on a
            # person, run again for the remaining items (see ``runner/auto_followup.py``).
            result = result if flow else self._follow_up_while_incomplete(      # the flow goes on inside its worker operation
                result, task, task_id, run_once, ask=self._task_text(task) or text,
                quest_id=quest_id, run_started=run_started, resume_session_id=resume_session_id,
                supports_deep_goal=_run_accepts(self._orch.run, "deep_goal"),
                decisions_before=decisions_before)
        except Exception as e:  # noqa: BLE001 — brain failure -> failed report, never crash poller
            # A run that raises BECAUSE it was interrupted must not be reported as failed: check
            # (unthrottled, this is the terminal path) whether the task was cancelled meanwhile.
            if self._is_task_cancelled(task_id):
                return self._quiet_cancelled(task_id)
            # Claude Code refused on its usage limit (a planner or answer call raised it, or a
            # concurrent run recorded it while this one was failing): a wait, not a failure.
            limit = usage_limit.from_exception(e) or usage_limit.seen_since(run_started)
            if limit is not None:
                return self._pause_for_usage_limit(task, task_id, limit, conv_id=conv_id,
                                                   card_id=card_id, session_id=resume_session_id)
            # The Claude login is not valid: it needs a person, so the task is held, never failed.
            if login_failure(e) is not None:
                return self._pause_for_login(task, task_id, e, conv_id=conv_id, card_id=card_id,
                                             session_id=resume_session_id)
            # The model provider is overloaded or down: the same kind of wait, not a failure.
            outage = provider_outage.from_exception(e)
            if outage is not None:
                return self._pause_for_provider_outage(task, task_id, outage, conv_id=conv_id,
                                                       card_id=card_id, session_id=resume_session_id)
            msg = f"orchestrator error: {type(e).__name__}: {e}"
            self._report_progress(task_id, "error", text=msg)
            self._safe_report_failed(task_id, msg)
            self._post_conv(conv_id, f"I hit an error working on this: {msg}", kind="failed",
                            task_id=task_id, card_id=card_id)
            return ExecutionOutcome(task_id, "failed", msg)

        # A person PAUSED the run (the worker reports ``paused`` with its session): the task goes
        # back to the queue holding that session, to be resumed by a person. Checked before the
        # usage-limit and outage reads, which treat a stopped run as theirs, and before ``report``,
        # which would read the stopped run as a cancel and leave the task in_progress.
        paused_results = self.paused_deep_results(result)
        if paused_results:
            paused_session = ((paused_results[-1].session_id or "").strip()
                              or terminal_session_id(result) or resume_session_id)
            return self.hand_back_paused_task(task, task_id, result, session_id=paused_session)
        # The run had the person's material in front of it, so the next look starts after it.
        # After the run and not before: an orchestrator that raised before doing anything has not
        # delivered it (see ``ContextUpdates.mark_seen``).
        # A run that did not finish because Claude Code hit its usage limit goes back in the queue
        # to resume at the reset, holding its session, instead of being reported done or failed.
        limit = self._usage_limit_behind(result, run_started)
        if limit is not None:
            return self._pause_for_usage_limit(
                task, task_id, limit, conv_id=conv_id, card_id=card_id,
                session_id=terminal_session_id(result) or resume_session_id)
        outage = self._provider_outage_behind(result, run_started)
        if outage is not None:
            return self._pause_for_provider_outage(
                task, task_id, outage, conv_id=conv_id, card_id=card_id,
                session_id=terminal_session_id(result) or resume_session_id)
        login = self._login_behind(result)
        if login is not None:
            return self._pause_for_login(
                task, task_id, login, conv_id=conv_id, card_id=card_id,
                session_id=terminal_session_id(result) or resume_session_id)
        if self._context_bundle is not None:
            self._safe(self._context_bundle.mark_seen)
        result = self.measure_milestone_work(text, result)
        # The raw output the run's KPI REPORT block is read from, taken before the block is stripped from what the person reads.
        kpi_source = status_source = ""
        if _is_autopilot_run(task) and hasattr(result, "text"):
            # The run's KPIs read as plain lines in its output, never as the raw JSON block it ends with.
            from quest_ai_runner.intelligence.proactivity import autopilot_kpi_report
            deep_output = "\n\n".join(str(getattr(d, "output", "") or "") for d in (getattr(result, "deep_results", None) or []))
            kpi_source = deep_output if autopilot_kpi_report.parse_report(deep_output) is not None else str(result.text or "")
            # A finished run that only forgot its KPI REPORT block gets it from ONE fast-tier call over its own output: never a deep run or a new session.
            if autopilot_kpi_report.parse_report(kpi_source) is None and autopilot_kpi_report.START in text and (deep_output or kpi_source).strip():
                fixer = getattr(self._orch, "fix_result_form", None)
                fixed = None
                if callable(fixer):
                    try:
                        fixed = fixer(deep_output or kpi_source, gap="the KPI REPORT block the brief asks for is missing", brief=text)
                    except Exception:  # noqa: BLE001 -- the run's own report stands without the block
                        log.info("KPI block repair failed", exc_info=True)
                if fixed and autopilot_kpi_report.parse_report(fixed) is not None:
                    deep_output = kpi_source = fixed
            status_source = f"{str(result.text or '')}\n\n{deep_output}"   # the last SUGGESTION STATUS block wins, so the deep run's own comes last
            result = with_text(result, autopilot_kpi_report.with_readable_kpis(str(result.text or ""), deep_output))
        outcome = self.report(task_id, result, conv_id, request_text=text,
                              rep_preamble=rep_preamble,
                              card_id=(task.get("card_id") or None),
                              autopilot_composed=composed_by_autopilot,
                              ask_scope={"quest_id": (context_meta or {}).get("quest_id") or "", "rep_id": run_rep,
                                         "run_for_user_ids": run_for_of(context_meta or {})})
        # A run that finished done had the person's answered asks in front of it and was told to
        # act on them: they are acted on, so they leave the "waiting for your AI" queue.
        if outcome.status == "done" and self._context_bundle is not None:
            run_text = "\n\n".join([str(getattr(result, "text", "") or "")] + [
                str(getattr(d, "output", "") or "") for d in (getattr(result, "deep_results", None) or [])])
            self._safe(lambda: self._context_bundle.settle_answered_asks(task_id, run_text))
        # What the run said it applied is recorded on each item in Quest only now, once the run is known to have ended done.
        self._safe(lambda: self.flush_write_back(task_id, outcome.status))
        # The news an autopilot run was handed advances its watermarks only now, once the run is known to have succeeded.
        if self._autopilot is not None:
            self._safe(lambda: self._autopilot.settle_run_context(task_id, outcome.status))
            # The run's KPI values and blockers go to the Autopilots sheet once the run has ended, blocked or incomplete runs included (their blocker is
            # what the sheet most needs to show). Only a cancelled or paused run reports nothing.
            if outcome.status in ("done", "needs_you", "incomplete", "failed") and _is_autopilot_run(task):
                self._safe(lambda: self._autopilot.report_run_kpis(task, kpi_source))
                # Improvement ideas the run applied or could not (the quest_improvements source's SUGGESTION STATUS block): status and suggester mail.
                self._safe(lambda: self._autopilot.report_suggestion_statuses(status_source))
        return outcome

    def measure_milestone_work(self, text: str, result: OrchestratorResult) -> OrchestratorResult:
        """A task that is a milestone deliverable's background work (its brief carries the code-written work record) is measured and kept by code when
        its run finishes: the deliverable against its rubric by the same separate scorer the turn uses, before and after on the milestone's keyed goal
        (``milestone_completion``). The increment line is added to the run's result, so the done report says it. Never raises."""
        from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_completion
        record = milestone_completion.work_record_of(text)
        if record is None:
            return result
        output = "\n\n".join(str(getattr(d, "output", "") or "") for d in (getattr(result, "deep_results", None) or [])) or str(getattr(result, "text", "") or "")
        try:
            # The scorer checks the deliverable against what the worker was given and what it read (its output names and quotes its sources).
            measured = milestone_completion.measure_on_completion(record, output, getattr(self._orch, "tools", None), self._orch.cheap_decision,
                                                                  reference=text + "\n\n" + output)
        except Exception as error:  # noqa: BLE001  the run's own report stands; the measurement failure is said in it
            log.warning("milestone completion: measuring the finished work failed: %s: %s", type(error).__name__, error)
            measured = {"line": f"The finished deliverable could not be measured ({type(error).__name__})."}
        self.milestone_measured = measured          # what was measured and kept (a replay of the task reads it)
        line = str(measured.get("line") or "").strip()
        if line and hasattr(result, "text"):
            result = with_text(result, (str(result.text or "").rstrip() + "\n\n" + line).strip())
        return result

    # --- per-task working directory (quest_folder_map) ------------------------

    def _deep_model_ask(self, task: Dict[str, Any]) -> DeepModelAsk:
        """What this run asks of its deep model after the environment's work-model configuration is applied.

        Reads the effective view for the task's environment (``env_id`` on the task, else this runner's
        own). The task's fields are split into a pin (a specific model) or a requested start tier (see
        ``split_requested``). A pin the environment does not allow falls back to its default; a tier run's
        rungs are limited to the allowed models by the deep run (``allowed``). The environment's configured
        default is standing guidance (``standing``), never a pin. If the read fails, nothing is restricted,
        exactly as before this existed, and the failure is logged. Raises ``WorkModelUnavailable`` when the
        environment allows no Claude model this runner can run.
        """
        fetch = getattr(self._client, "get_work_model_config", None)
        effective = None
        configured = False
        if fetch is not None:
            try:
                payload = fetch(team_id=task.get("team_id") or None,
                                env_id=task.get("env_id") or None) or {}
                effective = payload.get("effective")
                configured = (payload.get("source") or "default") != "default"
            except Exception as e:  # noqa: BLE001 (a config read must never break a run)
                log.warning("work-model config unavailable for task %s, using the Claude default: %s",
                            task.get("id") or task.get("task_id"), e)
        ask = deep_model_ask(task.get("deep_run_model"), task.get("model"), effective, configured=configured)
        if ask.note:
            log.info("task %s: %s", task.get("id") or task.get("task_id"), ask.note)
        return ask

    def _resolve_working_dir(self, goal_id: Optional[str],
                             quest_id: Optional[str]) -> Optional[str]:
        """Resolve this task's deep-run working-directory override from ``quest_folder_map``.

        Mirrors the poller's own ``_quest_folder_for`` precedence (goal_id first, then quest_id) so
        a task tied to a synced quest folder starts the deep agent THERE instead of the deep-
        runner's configured global working_dir. Returns None (fallback = the global default)
        when unconfigured or the task's ids aren't in the map."""
        if not self._quest_folder_map:
            return None
        qid = goal_id or quest_id
        if not qid:
            return None
        return self._quest_folder_map.get(str(qid)) or None

    # --- metric draft routing (source == "metric_values") ----------------------

    def _execute_metric_draft(self, task: Dict[str, Any], task_id: str) -> ExecutionOutcome:
        """Draft a metric value in one bounded model call over the card and the quest's context view. No deep runner, no subprocess, no shell
        or file access; a proposal is an Ask for the person, and thin evidence proposes nothing (the task is still done)."""
        self._report_progress(task_id, "started", text="Started drafting a metric value.")
        quest_id = task.get("quest_id") or task.get("goal_id")
        try:
            registry = self._orch.registry
            hint = str(task.get("model") or "")
            model = registry.resolve_role("draft-a-metric.value", hint if registry.is_tier_name(hint) else None)
            context_view = self._build_context_view(task.get("goal_id"), task.get("quest_id"), None, rep_id=task.get("assignee_rep_id"),
                                                    related_goal_id=task.get("related_goal_id"), with_updates=True)
            drafted = MetricDraft(self._client, self._orch.provider, model).run(task, task_id, quest_id, context_view)
        except Exception as e:  # noqa: BLE001 -- a draft must never crash the poller
            limit = usage_limit.from_exception(e)
            if limit is not None:
                return self._pause_for_usage_limit(task, task_id, limit, conv_id=None, card_id=None, session_id=None)
            if login_failure(e) is not None:
                return self._pause_for_login(task, task_id, e, conv_id=None, card_id=None, session_id=None)
            outage = provider_outage.from_exception(e)
            if outage is not None:
                return self._pause_for_provider_outage(task, task_id, outage, conv_id=None, card_id=None, session_id=None)
            msg = f"metric draft error: {type(e).__name__}: {e}"
            self._report_progress(task_id, "error", text=msg)
            self._safe_report_failed(task_id, msg)
            return ExecutionOutcome(task_id, "failed", msg)
        if drafted["status"] == "failed":
            self._report_progress(task_id, "error", text=drafted["text"])
            self._safe_report_failed(task_id, drafted["text"])
            return ExecutionOutcome(task_id, "failed", drafted["text"])
        if self._context_bundle is not None:
            self._safe(self._context_bundle.mark_seen)
        self._report_progress(task_id, "done", text="Done.", output=drafted["text"])
        self._safe(lambda: self._client.report_done(task_id, drafted["text"]))
        return ExecutionOutcome(task_id, "done", drafted["text"], decision_id=drafted.get("decision_id"))

    # --- autopilot runs (task_kind == "autopilot_run") ------------------------

    def _plan_autopilot_run(self, task: Dict[str, Any], task_id: str):
        """Plan the run with the wired ``AutopilotPass`` and apply what is not a deep run: a skipped run is closed with its reason, a suggested one is
        parked as ``suggested`` with its composed brief. Returns the plan (``None`` when the pass could not plan at all, which fails the task)."""
        self._report_progress(task_id, "started", text="Started an autopilot run.")
        if self._autopilot is None:
            msg = "autopilot is not configured on this runner (no AutopilotPass wired)"
            self._report_progress(task_id, "error", text=msg)
            self._safe_report_failed(task_id, msg)
            return None
        try:
            plan = self._autopilot.run(task)
            if plan.dry_run and plan.status != "skipped":
                self._report_progress(task_id, "done", text="Dry run.", output=plan.text)
                self._safe(lambda: self._client.report_done(task_id, f"Dry run: this run would work on the brief below.\n\n{plan.text}"))
                plan.status = "dry"
            elif plan.status == "skipped":
                self._report_progress(task_id, "done", text=f"Skipped. {plan.reason}")
                self._close_skipped(task_id, plan.reason)
            elif plan.status == "suggested":
                self._safe(lambda: self._client.update_task(task_id, {"status": "suggested", "text": plan.text}))
                self._report_progress(task_id, "done", text="Waiting for your approval.")
            return plan
        except Exception as e:  # noqa: BLE001 -- planning must never crash the poller
            msg = f"autopilot run error: {type(e).__name__}: {e}"
            self._report_progress(task_id, "error", text=msg)
            self._safe_report_failed(task_id, msg)
            return None

    def _close_skipped(self, task_id: str, reason: str) -> None:
        """Close a run as ``skipped`` with its reason; a backend that does not know the status yet gets a plain done with the reason as the result."""
        try:
            self._client.update_task(task_id, {"status": "skipped", "skip_reason": reason[:300]})
        except Exception:  # noqa: BLE001 -- the reason must still reach the person
            self._safe(lambda: self._client.report_done(task_id, f"Skipped. {reason}"))

    def _execute_retired_pass(self, task: Dict[str, Any], task_id: str) -> ExecutionOutcome:
        """A pass task from before named autopilots: the backend schedules runs now, so it is closed with that said and nothing else happens."""
        text = "Skipped. This pass is retired, and autopilots run on their own schedules now."
        self._report_progress(task_id, "done", text=text)
        self._safe(lambda: self._client.report_done(task_id, text))
        return ExecutionOutcome(task_id, "done", text)

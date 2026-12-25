"""Runner: discover -> claim -> run -> report, against a MOCK Quest client (no network)."""
import logging
from datetime import datetime, timedelta, timezone

from hubofhubs.api import session as hub_session, subprocess_runner as hub_runner
from hubofhubs.api import DeepResult
from hubofhubs.api import ModelRegistry
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor
from quest_ai_runner.consciousness.request_intake.poller import Poller, _task_signature

from .conftest import StubDeepRunner, StubEscalation, StubProvider, StubRetrieval


def _parse_iso(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


class MockQuestClient:
    """An in-memory stand-in for QuestClient. Records every call; no HTTP.

    ``discover_due`` honors each task's ``due_at`` against ``now`` so scheduling can be tested:
    a future-due task is simply not returned (not claimable) until its due time. Tasks with no
    ``due_at`` count as due now (the poll-mode 'run now' = due now reduction). It also honors
    ``team_id`` the way the backend does: a non-empty filter narrows to that team's tasks (matched
    on each task's ``team_id``), while an empty/None filter is owner-scoped and returns all.
    """

    def __init__(self, due_tasks):
        self._due = list(due_tasks)
        self.configured = True
        self.claimed = []
        self.claim_handlers = []   # list of (task_id, handler) — what each claim stamped
        self.reports = []          # list of (task_id, status, result, decision_id)
        self.posts = []            # list of (conv_id, content, kind) — live chat progress posts
        self.post_task_ids = []    # parallel to ``posts``: the task_id (or None) each post carried
        self.post_card_ids = []    # parallel to ``posts``: the reserved card_id (or None) each carried
        self.progress = []         # list of (task_id, kind, text, output) — live task-detail stream
        self.heartbeats = []       # list of (team_id, capabilities, runner_label)
        self.discover_team_ids = []  # records the team_id PARAM each discovery scoped to
        self.wait_calls = []       # records the team_id param of each wait_for_interactive call
        self.discover_env_ids = []   # records the env_id each discovery scoped to
        self.result_data_reports = []  # list of (task_id, result, result_data) -- report_done_with_data calls

    @staticmethod
    def team_param(team_id=None, team_ids=None):
        """The same collapse the real client does: a team SET becomes one comma-joined value, and
        an empty/absent set leaves the single ``team_id`` exactly as it was. Mirrored here so the
        mock records the string that would actually go on the wire."""
        if team_ids:
            return ",".join(team_ids)
        return team_id

    def discover_due(self, *, now=None, status="queued", team_id=None, team_ids=None,
                     env_id=None):
        now = now or datetime.now(timezone.utc)
        team_id = self.team_param(team_id, team_ids)
        # What the request would carry: a single id, "" / None for owner-scoped, or the joined
        # set. ``discover_team_ids`` is the name it has always had (it records the team_id PARAM
        # per discovery call), so a single-team lane's recorded value is unchanged.
        self.discover_team_ids.append(team_id)
        self.discover_env_ids.append(env_id)
        # The backend accepts a comma-separated list as "any of these teams"; match that here so
        # a multi-team lane's discovery can be tested for what it actually returns.
        wanted = set(str(team_id).split(",")) if team_id else set()
        out = []
        for t in self._due:
            due_at = t.get("due_at")
            if due_at and _parse_iso(due_at) > now:
                continue
            if wanted and t.get("team_id") not in wanted:
                continue
            if env_id and t.get("env_id") not in (env_id, None):
                continue
            out.append(t)
        return out

    def list_interactive_due(self, *, team_id=None, team_ids=None, env_id=None):
        return [t for t in self.discover_due(team_id=team_id, team_ids=team_ids, env_id=env_id)
                if t.get("real_time")]

    def wait_for_interactive(self, *, team_id=None, team_ids=None, env_id=None, timeout=25.0):
        self.wait_calls.append(self.team_param(team_id, team_ids))
        tasks = self.list_interactive_due(team_id=team_id, team_ids=team_ids, env_id=env_id)
        return tasks[0] if tasks else None

    def claim(self, task_id, handler=None):
        self.claimed.append(task_id)
        self.claim_handlers.append((task_id, handler))
        return {"id": task_id, "status": "in_progress", "handler": handler}

    def report_done_with_data(self, task_id, result, result_data=None):
        self.result_data_reports.append((task_id, result, result_data))
        self.reports.append((task_id, "done", result, None))
        return {"id": task_id, "status": "done", "result": result, "result_data": result_data}

    def report_progress(self, task_id, kind, *, text=None, output=None, data=None):
        self.progress.append((task_id, kind, text, output))
        return {"ok": True}

    def report_done(self, task_id, result):
        self.reports.append((task_id, "done", result, None))

    def report_needs_you(self, task_id, result, decision_id):
        self.reports.append((task_id, "needs_you", result, decision_id))

    def report_failed(self, task_id, result):
        self.reports.append((task_id, "failed", result, None))

    def report_incomplete(self, task_id, result):
        self.reports.append((task_id, "incomplete", result, None))

    def post_conversation_message(self, conv_id, content, *, kind="progress", task_id=None,
                                  card_id=None):
        self.posts.append((conv_id, content, kind))
        self.post_task_ids.append(task_id)
        self.post_card_ids.append(card_id)
        return {"role": "assistant", "kind": kind, "content": content}

    def post_environment_heartbeat(self, capabilities, *, runner_label=None, env_id=None,
                                    team_id=None, org_id=None):
        self.heartbeats.append((team_id, dict(capabilities), runner_label))
        self.last_env_id = env_id
        self.last_org_id = org_id
        return {"team_id": team_id, "enabled": True, "reported_capabilities": dict(capabilities)}

    def whoami(self):
        return {"executor": "mock"}


# --- executor unit tests --------------------------------------------------------


# --- done-post fold-back synthesis + claim check + UNVERIFIED disclosure ---------


class _ReportBrain:
    """A stub brain exposing ONLY the report-composition surface ``_report`` consults, so these
    tests drive the executor's fold-back policy directly (via the public ``report`` API) without
    a full orchestrator run."""

    retrieval = None

    def __init__(self, synthesized="Polished: here is what I finished.", claims=False):
        self._synthesized = synthesized
        self._claims = claims          # what report_claims_unbacked returns (True/False/None)
        self.synth_calls = []
        self.checked = []

    def synthesize_task_report(self, request, deep_output, **kw):
        self.synth_calls.append((request, deep_output))
        return self._synthesized

    def report_claims_unbacked(self, request, report_text, exec_record):
        self.checked.append(report_text)
        return self._claims


def test_quest_client_report_incomplete_patches_incomplete_status():
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
    calls = []
    qc = QuestClient.__new__(QuestClient)
    qc._request = lambda method, path, body=None, **kw: calls.append((method, path, body)) or {}
    qc.report_incomplete("t11", "partial", session_id="s1")
    assert calls[0][0] == "PATCH" and calls[0][1].endswith("/t11")
    assert calls[0][2]["status"] == "incomplete" and calls[0][2]["result"] == "partial"


class _RaisingBrain:
    """A stub brain whose ``run`` raises, so the executor's OWN try/except around
    ``self._orch.run(...)`` is exercised (not a brain-internal error the orchestrator itself
    swallows, as ``test_executor_never_raises_on_brain_error`` above covers)."""

    retrieval = None
    conversation_store = None

    def run(self, *a, **k):
        raise RuntimeError("orchestrator exploded")


def test_executor_orchestrator_exception_posts_failed_kind_not_done():
    """A crash inside the orchestrator run must post the chat message with kind='failed', not
    kind='done'. The backend's fold-back check (TASK_CHAT_TERMINAL_KINDS) treats any kind='done'
    message for a task_id as 'terminal reply already posted' and would otherwise suppress the
    honest failed message for a run that actually crashed."""
    client = MockQuestClient([])
    ex = TaskExecutor(client, _RaisingBrain())
    out = ex.execute({"id": "t9", "text": "do X", "conv_id": "qaconv_crash"})
    assert out.status == "failed"
    assert client.reports[0][1] == "failed"
    assert not any(k == "done" for (_c, _t, k) in client.posts)
    assert any(k == "failed" for (_c, _t, k) in client.posts)


# --- live-progress-into-chat tests (conv_id linkage) ----------------------------


def test_quest_client_progress_url_keeps_colon_for_team_conv_id(monkeypatch):
    """QuestClient.post_conversation_message must POST to
    ``/api/quest-ai/conversations/{conv_id}/progress`` with the conv id placed in the path
    VERBATIM — including a literal ``:`` for a ``team:{team_id}`` id (the Quest route accepts a
    bare colon in a path segment). Prove the built URL keeps the colon and the body is unchanged,
    by mocking the HTTP layer (no network)."""
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"role": "assistant"}'

    def _fake_urlopen(req, timeout=None):
        captured["url"] = req.full_url
        captured["method"] = req.get_method()
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    out = client.post_conversation_message("team:abc123", "Started working on this", kind="started")

    assert out == {"role": "assistant"}
    # The colon survives in the path segment, exactly once, before /progress.
    assert captured["url"] == "http://quest.example/api/quest-ai/conversations/team:abc123/progress"
    assert "%3A" not in captured["url"]   # the colon is NOT percent-encoded
    assert captured["method"] == "POST"
    # Body shape is unchanged: {content, kind}.
    assert json.loads(captured["body"]) == {"content": "Started working on this", "kind": "started"}


def test_quest_client_progress_url_same_shape_for_qaconv_id(monkeypatch):
    """Regression guard: the SAME method builds the SAME URL shape for a ``qaconv_`` id, so the
    team-id path isn't a special case — both ids are simply interpolated verbatim."""
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b''

    def _fake_urlopen(req, timeout=None):
        captured["url"] = req.full_url
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    client.post_conversation_message("qaconv_xyz", "progress", kind="progress")
    assert captured["url"] == "http://quest.example/api/quest-ai/conversations/qaconv_xyz/progress"


# --- poller integration tests ---------------------------------------------------

def _poller_with(client, provider, *, team_id="team1", **kw):
    from quest_ai_runner.body.configuration.config import RunnerConfig
    cfg = RunnerConfig(
        quest_base_url="http://x", quest_api_key="qsk_test", team_id=team_id,
        retrieval=StubRetrieval({"README.md": "fact"}), model_provider=provider, **kw,
    )
    p = Poller(cfg, state_path=None, client=client)
    return p


def test_poller_discover_claim_run_report_happy_path():
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([{"id": "task-1", "text": "summarize the README", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider)
    handled = poller.run_once()
    assert handled == ["task-1"]
    assert client.claimed == ["task-1"]            # it claimed before running
    assert client.reports[0][:2] == ("task-1", "done")


def test_poller_needs_you_decision_path():
    provider = StubProvider(decisions=[
        {"action": "confirm", "confirm_question": "approve?", "rationale": "human-only"},
    ])
    client = MockQuestClient([{"id": "task-2", "text": "buy something", "status": "queued", "team_id": "team1"}])
    # No explicit escalation -> the poller defaults to a QuestDecisionSink over the client.
    # Our mock client doesn't implement create_decision, so wire an explicit stub sink instead.
    poller = _poller_with(client, provider, escalation=StubEscalation(decision_id="dec_1"))
    handled = poller.run_once()
    assert handled == ["task-2"]
    assert client.reports[0] == ("task-2", "needs_you", "approve?", "dec_1")


def test_poller_dedup_skips_already_handled():
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"},
                                       {"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([{"id": "task-3", "text": "x", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider)
    assert poller.run_once() == ["task-3"]
    # Same task still 'due' on the next scan, but the signature store dedups it.
    assert poller.run_once() == []
    assert client.claimed == ["task-3"]            # claimed exactly once


def test_poller_skips_execution_when_claim_fails_and_reoffers_later():
    """claim() returning None (already claimed elsewhere / transient API error) must not execute
    the task, and must NOT permanently mark it handled — so it is re-offered on a later scan."""
    class _ClaimFailsClient(MockQuestClient):
        def claim(self, task_id, handler=None):
            self.claimed.append(task_id)
            return None

    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = _ClaimFailsClient([{"id": "task-4", "text": "x", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider)

    handled = poller.run_once()
    assert handled == []                    # not executed
    assert client.reports == []             # no report was filed
    assert provider.plan_calls == 0         # the brain never ran

    # The signature was NOT marked, so the same due task is re-offered on the next scan.
    assert poller.run_once() == []          # still fails to claim, still not executed
    assert client.claimed == ["task-4", "task-4"]   # attempted to claim on each scan


def test_poller_unconfigured_degrades_to_empty():
    provider = StubProvider(decisions=[])
    client = MockQuestClient([])
    client.configured = False
    poller = _poller_with(client, provider)
    assert poller.run_once() == []                 # logs + returns, never crashes


def test_poller_handles_futures_in_completion_order_not_submission_order():
    """run_once() must drive per-task handling via as_completed(), so a FAST task is handled/
    logged as soon as it finishes rather than waiting behind a SLOW task submitted earlier."""
    import time

    provider = StubProvider(decisions=[])
    client = MockQuestClient([
        {"id": "slow-task", "text": "x", "status": "queued", "team_id": "team1"},
        {"id": "fast-task", "text": "x", "status": "queued", "team_id": "team1"},
    ])
    poller = _poller_with(client, provider)

    completion_order = []
    real_handle_one = poller._handle_one

    def _fake_handle_one(task):
        task_id = task.get("id")
        if task_id == "slow-task":
            time.sleep(0.2)
        else:
            time.sleep(0.01)
        completion_order.append(task_id)
        return task_id

    poller._handle_one = _fake_handle_one
    handled = poller.run_once()

    # Both ran, but the FAST one (submitted second) completed and was recorded first.
    assert completion_order == ["fast-task", "slow-task"]
    assert handled == ["fast-task", "slow-task"]  # run_once's return order follows completion too


def test_task_signature_is_stable_and_status_sensitive():
    t = {"id": "a", "status": "queued"}
    assert _task_signature(t) == _task_signature(dict(t))
    assert _task_signature(t) != _task_signature({"id": "a", "status": "in_progress"})


# --- scheduling: a future due-time is simply not-yet-claimed until due ------------

def test_scheduled_future_task_is_not_claimed_until_due():
    """Quest scheduling = the due time; the runner is timing-agnostic ('what's due?').
    A task stamped due in the future is not discovered/claimed until then."""
    iso = lambda dt: dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    future = datetime.now(timezone.utc) + timedelta(hours=2)
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"},
                                       {"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([
        {"id": "now-task", "text": "do now", "status": "queued", "team_id": "team1"},  # no due_at => due now
        {"id": "later-task", "text": "do later", "status": "queued", "team_id": "team1", "due_at": iso(future)},
    ])
    poller = _poller_with(client, provider)

    handled = poller.run_once()
    assert handled == ["now-task"]                  # only the due-now task ran
    assert "later-task" not in client.claimed       # the future task was never claimed


def test_scheduled_task_runs_once_its_due_time_passes():
    iso = lambda dt: dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([
        {"id": "due-task", "text": "do it", "status": "queued", "team_id": "team1", "due_at": iso(past)},
    ])
    poller = _poller_with(client, provider)
    assert poller.run_once() == ["due-task"]         # past-due => claimed and run
    assert client.claimed == ["due-task"]


# --- environment heartbeat: the runner advertises liveness + capabilities each scan ----------

def test_subprocess_config_web_enabled_derivation():
    """web_enabled() honestly tracks the worker's tool gating: default = web on (Claude Code ships
    WebSearch/WebFetch), pinning without web = off, allowing a web tool = on, disallowing = off."""
    from hubofhubs.api import SubprocessConfig

    assert SubprocessConfig(working_dir="/w").web_enabled() is True
    assert SubprocessConfig(working_dir="/w", allowed_tools=["Read", "Bash"]).web_enabled() is False
    assert SubprocessConfig(working_dir="/w", allowed_tools=["WebSearch"]).web_enabled() is True
    assert SubprocessConfig(working_dir="/w", disallowed_tools=["WebFetch", "WebSearch"]).web_enabled() is False


def test_subprocess_runner_passes_tool_flags_and_runs_web_goal(monkeypatch):
    """When tools are pinned the runner passes --allowed-tools/--disallowed-tools to Claude Code, so
    what the env ADVERTISES (web_enabled) matches what the worker is actually allowed to do. We
    intercept subprocess.Popen to capture the command (no real spawn)."""
    import subprocess as _sp
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner

    captured = {}

    class _MockPopen:
        returncode = 0
        stdin = None
        def communicate(self, input=None, timeout=None):
            captured["cmd_from_popen"] = captured.get("cmd")
            return (b"did web research", b"")

    def _fake_popen(cmd, **kw):
        captured["cmd"] = cmd
        return _MockPopen()

    monkeypatch.setattr(_sp, "Popen", _fake_popen)
    runner = SubprocessGoalRunner(SubprocessConfig(
        working_dir="/w", claude_path="/usr/bin/claude",
        allowed_tools=["WebSearch", "WebFetch"], disallowed_tools=["Bash"]))
    res = runner.run_goal(goal="find sources", brief="research", max_turns=3)
    assert res.met is True
    cmd = captured["cmd"]
    # -p/--print is MANDATORY: without it Claude Code runs interactively and exits doing nothing.
    assert "-p" in cmd
    assert "--allowed-tools" in cmd and "WebSearch,WebFetch" in cmd
    assert "--disallowed-tools" in cmd and "Bash" in cmd
    assert "--max-turns" in cmd


def test_subprocess_runner_drops_non_claude_model(monkeypatch):
    """The Claude Code worker only runs Claude models. A non-Claude tier model (e.g. a Gemini id
    from the consumer's config) must NOT be passed as --model, or Claude Code errors and does
    nothing. A Claude model IS passed, translated through the CLI translator the shallow
    plan/answer path already uses (``cli_model``), so a family id becomes the CLI's family alias
    (latest of family) and a bucket LABEL can never reach the binary raw. See
    tests/test_deep_failure_session_diagnostics.py for the label case."""
    import subprocess as _sp
    from hubofhubs.api import BALANCED_CLI_MODEL, SubprocessConfig, SubprocessGoalRunner

    captured = {}

    class _MockPopen:
        returncode = 0
        stdin = None
        def communicate(self, input=None, timeout=None):
            return (b"did it", b"")

    def _fake_popen(cmd, **kw):
        captured["cmd"] = cmd
        return _MockPopen()

    monkeypatch.setattr(_sp, "Popen", _fake_popen)
    runner = SubprocessGoalRunner(SubprocessConfig(working_dir="/w", claude_path="/usr/bin/claude"))

    runner.run_goal(goal="g", brief="b", model="gemini-3.5-flash", max_turns=2)
    cmd = captured["cmd"]
    # The foreign id never reaches Claude Code; the run takes the balanced tier instead.
    assert "gemini-3.5-flash" not in cmd, "non-Claude model must not reach Claude Code"
    assert cmd[cmd.index("--model") + 1] == BALANCED_CLI_MODEL

    captured.clear()
    runner.run_goal(goal="g", brief="b", model="claude-opus-4-8", max_turns=2)
    cmd = captured["cmd"]
    assert "--model" in cmd and "opus" in cmd[cmd.index("--model") + 1]


def test_subprocess_runner_treats_empty_output_as_not_met(monkeypatch):
    """Exit 0 with NO output is a silent no-op (the worker never ran the goal), not a success.
    The runner must report met=False with a clear message rather than a hollow 'Completed'."""
    import subprocess as _sp
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner

    class _MockPopen:
        returncode = 0
        stdin = None
        def communicate(self, input=None, timeout=None):
            return (b"   \n", b"")

    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: _MockPopen())
    runner = SubprocessGoalRunner(SubprocessConfig(working_dir="/w", claude_path="/usr/bin/claude"))
    res = runner.run_goal(goal="fix the date bug", brief="do it", max_turns=3)
    assert res.met is False
    assert "no output" in (res.error or "").lower()


# --- WS1 reliability floor: wall-clock timeout, deterministic session binding, heartbeat ------

def test_resolve_deep_timeout_seconds_env_var_and_config_precedence(monkeypatch):
    """The hard cap is OPT-IN. Explicit SubprocessConfig.timeout_seconds wins, then
    QAR_DEEP_TIMEOUT_SECONDS; unset, zero or garbage means no fixed cap (None)."""
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR
    from hubofhubs.api import resolve_deep_timeout_seconds

    monkeypatch.delenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, raising=False)
    assert resolve_deep_timeout_seconds(None) is None      # no arbitrary default kill
    assert resolve_deep_timeout_seconds(120.0) == 120.0

    monkeypatch.setenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, "90")
    assert resolve_deep_timeout_seconds(None) == 90.0
    assert resolve_deep_timeout_seconds(5.0) == 5.0       # config still wins over env

    monkeypatch.setenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, "not-a-number")
    assert resolve_deep_timeout_seconds(None) is None
    monkeypatch.setenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, "0")
    assert resolve_deep_timeout_seconds(None) is None


def _hung_popen(pids, finish_after=None):
    """A Popen double whose communicate() times out until ``finish_after`` slices have passed."""
    import subprocess as _sp

    class _MockPopen:
        returncode = 0
        stdin = None
        pid = 4242

        def __init__(self):
            self.calls = 0
            self.timeouts = []

        def communicate(self, input=None, timeout=None):
            self.calls += 1
            self.timeouts.append(timeout)
            if finish_after is not None and self.calls > finish_after:
                return (b"did it", b"")
            if pids.get("killed") and self.calls > 1:
                return (b"", b"")  # the post-kill drain
            raise _sp.TimeoutExpired(cmd=["claude"], timeout=timeout)

    return _MockPopen()


def test_deep_run_has_no_fixed_kill_and_reviews_on_an_interval(monkeypatch):
    """With no hard cap configured the wait is sliced by the review interval, and a reviewer that
    says keep going leaves the run alone (it then finishes normally, nothing killed)."""
    import subprocess as _sp
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    monkeypatch.delenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, raising=False)
    killed = {}
    monkeypatch.setattr(hub_runner, "kill_process_group", lambda proc: killed.setdefault("k", True))
    procs = []
    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: procs.append(_hung_popen(killed, finish_after=2)) or procs[-1])
    prompts = []
    events = []

    def reviewer(prompt):
        prompts.append(prompt)
        return '{"stop": false, "reason": "It is monitoring a build, which is slow by nature."}'

    runner = gr.SubprocessGoalRunner(gr.SubprocessConfig(
        working_dir="/w", claude_path="/usr/bin/claude", review_interval_seconds=300.0,
        reviewer=reviewer))
    res = runner.run_goal(goal="g", brief="b", max_turns=2, emit=events.append)

    assert res.met is True and not killed
    assert procs[0].timeouts[0] == 300.0
    assert len(prompts) == 2
    assert any("Not stopping the work: It is monitoring a build" in getattr(e, "text", "")
               for e in events)


def test_deep_run_stopped_only_when_reviewer_says_so_and_reason_is_in_output(monkeypatch):
    import subprocess as _sp
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    monkeypatch.delenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, raising=False)
    killed = {}

    def fake_kill(proc):
        killed["pid"] = proc.pid

    monkeypatch.setattr(hub_runner, "kill_process_group", fake_kill)
    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: _hung_popen(killed))
    runner = gr.SubprocessGoalRunner(gr.SubprocessConfig(
        working_dir="/w", claude_path="/usr/bin/claude", review_interval_seconds=300.0,
        reviewer=lambda p: '{"stop": true, "reason": "Nothing has been written to the log for 12 minutes."}'))
    res = runner.run_goal(goal="g", brief="b", max_turns=2)

    assert res.met is False
    assert killed["pid"] == 4242
    assert "Nothing has been written to the log for 12 minutes." in res.error
    assert "—" not in res.error


def test_deep_run_review_failure_fails_open(monkeypatch):
    """A broken or garbled reviewer must never kill a run."""
    import subprocess as _sp
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    monkeypatch.delenv(QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR, raising=False)
    killed = {}
    monkeypatch.setattr(hub_runner, "kill_process_group", lambda proc: killed.setdefault("k", True))
    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: _hung_popen(killed, finish_after=2))

    calls = []

    def flaky(prompt):
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("boom")
        return "not json"

    runner = gr.SubprocessGoalRunner(gr.SubprocessConfig(
        working_dir="/w", claude_path="/usr/bin/claude", review_interval_seconds=300.0, reviewer=flaky))
    res = runner.run_goal(goal="g", brief="b", max_turns=2)
    assert res.met is True and not killed


def test_parse_deep_review():
    from hubofhubs.api import parse_deep_review
    assert parse_deep_review('ok {"stop": true, "reason": "Out of tokens."}') == (True, "Out of tokens.")
    assert parse_deep_review('{"stop": "yes"}') is None
    assert parse_deep_review("nothing") is None


def test_subprocess_runner_optional_hard_timeout_kills_process_group_and_fails_clearly(monkeypatch):
    """An explicitly configured hard cap still works: it kills the WHOLE process group and fails
    clearly, naming how long it ran and the limit, with no em dash."""
    import subprocess as _sp
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    killed = {}
    monkeypatch.setattr(hub_runner, "kill_process_group", lambda proc: killed.setdefault("pid", proc.pid))
    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: _hung_popen(killed))
    runner = gr.SubprocessGoalRunner(gr.SubprocessConfig(
        working_dir="/w", claude_path="/usr/bin/claude", timeout_seconds=5.0,
        review_interval_seconds=0.0))
    res = runner.run_goal(goal="do a long thing", brief="work", max_turns=3)

    assert res.met is False
    assert killed["pid"] == 4242
    assert "5s" in res.error and "timeout" in res.error.lower()
    assert "—" not in res.error


def test_subprocess_runner_passes_explicit_session_id(monkeypatch):
    """Each run is bound to an explicit --session-id (a fresh uuid per call), so the progress
    monitor can watch the deterministic session file instead of guessing from 'any new jsonl'."""
    import subprocess as _sp
    import uuid as _uuid
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    captured = []

    class _MockPopen:
        returncode = 0
        stdin = None
        pid = 1

        def communicate(self, input=None, timeout=None):
            return (b"did it", b"")

    def fake_popen(cmd, **kw):
        captured.append(cmd)
        return _MockPopen()

    monkeypatch.setattr(_sp, "Popen", fake_popen)
    runner = gr.SubprocessGoalRunner(gr.SubprocessConfig(working_dir="/w", claude_path="/usr/bin/claude"))
    runner.run_goal(goal="g", brief="b", max_turns=2)
    runner.run_goal(goal="g2", brief="b2", max_turns=2)

    session_ids = []
    for cmd in captured:
        assert "--session-id" in cmd
        sid = cmd[cmd.index("--session-id") + 1]
        _uuid.UUID(sid)  # must parse as a valid uuid
        session_ids.append(sid)

    assert session_ids[0] != session_ids[1]  # each attempt gets its own fresh session id


def test_monitor_binds_to_explicit_session_id_ignores_other_sessions(tmp_path, monkeypatch):
    """When launched with an explicit session_id (the id passed to the worker via --session-id),
    the monitor watches EXACTLY that session's file. A concurrent/unrelated session file appearing
    in the same project dir (e.g. the parent conversation, or another deep run) must never be
    cross-attached — this is the fix for the old 'any new jsonl' mis-detection."""
    import json as _json
    import threading as _threading
    import time as _time
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR

    project_dir = tmp_path / ".claude" / "projects" / "proj"
    project_dir.mkdir(parents=True)
    # Isolate project-dir DISCOVERY from this test (real hosts may already have a real
    # ~/.claude/projects with jsonl files, which _find_claude_project_dir would otherwise prefer)
    # so this test exercises only the session-binding behavior under test.
    monkeypatch.setattr(hub_session, "find_claude_project_dir", lambda working_dir, config_dir=None: project_dir)

    bound_session_id = "11111111-1111-1111-1111-111111111111"
    other_session_file = project_dir / "22222222-2222-2222-2222-222222222222.jsonl"
    bound_session_file = project_dir / f"{bound_session_id}.jsonl"

    def write_msg(path, text):
        with open(path, "a") as f:
            f.write(_json.dumps({"type": "assistant", "message": {"content": text}}) + "\n")

    events = []
    stop_event = _threading.Event()
    thread = _threading.Thread(
        target=gr.monitor_claude_session,
        args=(str(tmp_path), events.append, stop_event),
        kwargs={
            "poll_interval": 0.02,
            "session_id": bound_session_id,
            "forced_run_id": "run1",
            "heartbeat_interval": 100.0,
        },
        daemon=True,
    )
    thread.start()
    _time.sleep(0.05)
    write_msg(other_session_file, "message from an unrelated concurrent session")
    write_msg(bound_session_file, "message from the bound deep run")
    _time.sleep(0.3)
    stop_event.set()
    thread.join(timeout=2)

    exec_texts = [e.text for e in events if e.type == gr.EVENT_EXEC and "message from" in (e.text or "")]
    assert any("bound deep run" in t for t in exec_texts)
    assert not any("unrelated concurrent" in t for t in exec_texts)


def test_monitor_heartbeats_and_never_gives_up_early_while_waiting(monkeypatch):
    """Previously the monitor gave up 15s after no session file appeared, leaving a hung
    subprocess looking identical to a working one. It must now keep running (and emitting a
    periodic liveness beat) for as long as the caller lets it, however long that is. Simulate many
    virtual seconds elapsing via a fast fake clock so the test itself stays fast."""
    import threading as _threading
    import time as _time
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR
    import hubofhubs.api as gr_session

    monkeypatch.setattr(hub_session, "find_claude_project_dir", lambda working_dir, config_dir=None: None)

    real_time = _time.time
    state = {"t": real_time()}

    def fake_time():
        state["t"] += 1.0  # each call advances the virtual clock by a full second
        return state["t"]

    monkeypatch.setattr(_time, "time", fake_time)

    events = []
    stop_event = _threading.Event()
    thread = _threading.Thread(
        target=gr.monitor_claude_session,
        args=("/nonexistent-working-dir", events.append, stop_event),
        kwargs={"poll_interval": 0.001, "heartbeat_interval": 3.0, "max_wait_seconds": 5.0},
        daemon=True,
    )
    thread.start()
    _time.sleep(0.3)  # real wall-clock time; virtual clock races far past the old 15s cutoff
    assert thread.is_alive(), "monitor must keep running past 15s virtual elapsed, not give up early"
    stop_event.set()
    thread.join(timeout=2)
    assert not thread.is_alive()

    beats = [e for e in events if e.type == gr.EVENT_EXEC and (e.data or {}).get("phase") == "heartbeat"]
    assert beats, "a liveness heartbeat must fire while waiting for the session file"
    assert all("waiting for session output" in (e.text or "") for e in beats)


# --- no marker contract: a worker's ask is found by the run's own record, not its words -----

def test_subprocess_runner_ignores_a_marker_line(monkeypatch):
    """The worker's text is never parsed for an escalation: a marker line leaves decision_id unset (the runner finds asks through run_asks)."""
    import subprocess as _sp
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner

    class _MockPopen:
        returncode = 0
        stdin = None
        def communicate(self, input=None, timeout=None):
            return (b"Drafted the email; sending needs approval.\nQAR-ESCALATED: dec_99\n", b"")

    monkeypatch.setattr(_sp, "Popen", lambda cmd, **kw: _MockPopen())
    runner = SubprocessGoalRunner(SubprocessConfig(working_dir="/w", claude_path="/usr/bin/claude"))
    res = runner.run_goal(goal="send the email", brief="draft + send", max_turns=3)
    assert res.decision_id is None
    assert "Drafted the email" in res.output


def test_goal_runner_normalizes_decision_to_not_met():
    """GoalRunner never lets a runner report met=True alongside a decision_id — a paused-on-human
    run must reach the executor as not-met so it reports needs_you, not done."""
    from hubofhubs.api import GoalRunner

    gr = GoalRunner(StubDeepRunner(met=True, output="staged", decision_id="dec_7"))
    res = gr.run(goal="g", brief="b")
    assert res.met is False
    assert res.decision_id == "dec_7"


def test_poller_discovery_is_team_scoped_to_the_lanes_team():
    """The lane passes its configured team_id into discovery so two teams under the SAME owner are
    isolated: the team-A lane discovers ONLY team-A tasks, never team-B's. (Backend enforces the
    actual filter; here we prove the runner SCOPES the call and acts only on its team's tasks.)"""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([
        {"id": "task-A", "text": "A work", "status": "queued", "team_id": "team1"},
        {"id": "task-B", "text": "B work", "status": "queued", "team_id": "team_other"},
    ])
    # _poller_with configures team_id="team1" — the team-A lane.
    poller = _poller_with(client, provider)
    handled = poller.run_once()
    assert handled == ["task-A"]                       # only team-A's task ran
    assert "task-B" not in client.claimed              # team-B's task was never claimed
    assert client.discover_team_ids == ["team1"]       # discovery was scoped to the lane's team


def test_poller_teamless_lane_discovers_owner_scoped():
    """A lane with no team_id (the personal lane) passes an empty team filter, preserving the
    existing owner-scoped discovery contract — it still sees all the owner's tasks."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([
        {"id": "p1", "text": "personal task", "status": "queued"},  # no team_id
    ])
    poller = _poller_with(client, provider)
    poller.cfg.team_id = ""                             # personal/teamless lane
    handled = poller.run_once()
    assert handled == ["p1"]
    assert client.discover_team_ids == [""]            # owner-scoped (no team narrowing)


def test_poller_emits_heartbeat_each_scan_with_derived_capabilities():
    """Every poll cycle the runner heartbeats the backend with the capabilities derived from its
    wired adapters. Here: a deep_runner (=> code) and a corpus_root (=> corpus). The stub deep-runner
    exposes no SubprocessConfig tooling, so web is reported FALSE — derivation reads the actual
    runner's tool gating (web_enabled), never a hardcode, and a runner that can't prove web is web:false."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])  # no due tasks: heartbeat must still fire
    poller = _poller_with(
        client, provider,
        deep_runner=StubDeepRunner(met=True, output="x"), corpus_root="/some/corpus",
    )
    poller.cfg.runner_label = "test-runner"

    handled = poller.run_once()
    assert handled == []                       # nothing to run
    assert len(client.heartbeats) == 1         # but the env heartbeat still fired
    team_id, caps, label = client.heartbeats[0]
    assert team_id == "team1"
    assert label == "test-runner"
    assert caps == {"web": False, "corpus": True, "code": True}


def test_poller_heartbeat_reports_web_via_subprocess_runner_default():
    """The reference deep-runner spawns Claude Code, which ships WebSearch/WebFetch. With the
    DEFAULT SubprocessConfig (skip_permissions, no tool restrictions) the worker CAN browse, so the
    env honestly advertises web:true. Proves web is derived from the SubprocessConfig's real tool
    gating, not a hardcode."""
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner

    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    deep = SubprocessGoalRunner(SubprocessConfig(working_dir="/tmp/work"))
    poller = _poller_with(client, provider, deep_runner=deep, corpus_root="/some/corpus")
    poller.run_once()
    assert client.heartbeats
    _team, caps, _label = client.heartbeats[0]
    assert caps == {"web": True, "corpus": True, "code": True}


def test_poller_heartbeat_reports_web_false_when_subprocess_tools_pinned_without_web():
    """If a consumer PINS the subprocess to a tool set without the web tools (or disallows them),
    the env reports web:false honestly — the derivation tracks the actual gating both ways."""
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner

    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    deep = SubprocessGoalRunner(SubprocessConfig(
        working_dir="/tmp/work", allowed_tools=["Read", "Grep", "Bash"]))
    poller = _poller_with(client, provider, deep_runner=deep)
    poller.run_once()
    assert client.heartbeats
    _team, caps, _label = client.heartbeats[0]
    assert caps["web"] is False and caps["code"] is True


def test_poller_heartbeat_reports_web_false_via_files_adapter_no_deep_runner():
    """A real FilesAdapter satisfies corpus; with deep execution explicitly DISABLED there's
    nothing that can browse, so code AND web are False. Proves derivation reads the actual wiring,
    not a hardcoded claim."""
    import tempfile
    from quest_ai_runner.world.tools.file_reading.files_adapter import FilesAdapter

    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    with tempfile.TemporaryDirectory() as d:
        from quest_ai_runner.body.configuration.config import RunnerConfig
        cfg = RunnerConfig(
            quest_base_url="http://x", quest_api_key="qsk_test", team_id="team1",
            retrieval=FilesAdapter(d), model_provider=provider,
            # deep_runner=None is the EXPLICIT disable of the tri-state. Leaving the field unset
            # would mean "auto-build the default SubprocessGoalRunner", which on a machine with
            # Claude Code installed reports code=True and web=True, honestly.
            deep_runner=None,
        )
        poller = Poller(cfg, state_path=None, client=client)
        poller.run_once()
    assert client.heartbeats
    _team, caps, _label = client.heartbeats[0]
    assert caps == {"web": False, "corpus": True, "code": False}


def test_poller_heartbeat_failure_never_breaks_task_execution():
    """If the heartbeat POST raises (endpoint down, network), the scan still discovers, claims,
    runs, and reports the due task. Best-effort, exactly like progress-posting."""
    class BoomHeartbeatClient(MockQuestClient):
        def post_environment_heartbeat(self, capabilities, *, runner_label=None, env_id=None,
                                        team_id=None, org_id=None):
            raise RuntimeError("heartbeat endpoint unavailable")

    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = BoomHeartbeatClient([{"id": "task-h", "text": "do it", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider)
    handled = poller.run_once()
    assert handled == ["task-h"]                # the task still ran despite the heartbeat error
    assert client.reports[0][:2] == ("task-h", "done")


def test_poller_no_team_id_skips_heartbeat_cleanly():
    """With no team_id configured there's nothing to attach an env to — the heartbeat is skipped
    (not an error) and the poll proceeds normally."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    from quest_ai_runner.body.configuration.config import RunnerConfig
    cfg = RunnerConfig(
        quest_base_url="http://x", quest_api_key="qsk_test", team_id="",
        retrieval=StubRetrieval({"README.md": "fact"}), model_provider=provider,
    )
    poller = Poller(cfg, state_path=None, client=client)
    assert poller.run_once() == []
    assert client.heartbeats == []             # nothing heartbeated, no crash


def test_poller_passes_org_id_through_to_heartbeat_when_configured():
    """When cfg.org_id is set ALONGSIDE an existing team_id, _emit_heartbeat sends TWO
    independent heartbeats — team scope (unchanged, back-compat) plus org scope (new) — since
    post_environment_heartbeat treats org_id as scope-exclusive per call and can't register both
    in one POST. This is what lets a runner opt into org-wide availability without regressing any
    team-scoped consumer."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    poller = _poller_with(
        client, provider,
        deep_runner=StubDeepRunner(met=True, output="x"), corpus_root="/some/corpus",
    )
    poller.cfg.org_id = "org_example"

    poller.run_once()
    assert len(client.heartbeats) == 2          # one team-scope call, one org-scope call
    team_id, _, _ = client.heartbeats[0]
    assert team_id == "team1"                    # the team-scope call still fired, unchanged
    assert client.last_org_id == "org_example"   # the org-scope call also fired


def test_poller_org_only_still_heartbeats_with_no_team_id():
    """org_id alone (no team_id) is enough to heartbeat -- org-scope registration doesn't need a
    team_id, even though team_id is still required separately for task claiming/escalation."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([])
    from quest_ai_runner.body.configuration.config import RunnerConfig
    cfg = RunnerConfig(
        quest_base_url="http://x", quest_api_key="qsk_test", team_id="", org_id="org_example",
        retrieval=StubRetrieval({"README.md": "fact"}), model_provider=provider,
    )
    poller = Poller(cfg, state_path=None, client=client)
    poller.run_once()
    assert len(client.heartbeats) == 1
    assert client.last_org_id == "org_example"


# --- handler stamping + live task-detail progress stream ------------------------

def test_claim_includes_handler_in_patch_body(monkeypatch):
    """QuestClient.claim(handler=...) must PATCH /api/assistant-tasks/{id} with the handler in the
    body (alongside status), so the task records WHO ran it. Mock the HTTP layer (no network)."""
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"id": "t1", "status": "in_progress"}'

    def _fake_urlopen(req, timeout=None):
        captured["url"] = req.full_url
        captured["method"] = req.get_method()
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    client.claim("t1", handler="alex")

    assert captured["url"] == "http://quest.example/api/assistant-tasks/t1?slim=true"   # every task PATCH asks for the slim reply
    assert captured["method"] == "PATCH"
    assert json.loads(captured["body"]) == {"status": "in_progress", "handler": "alex"}


def test_claim_without_handler_omits_it(monkeypatch):
    """Backward compatibility: claim() with no handler sends only {status} — body unchanged."""
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b''

    def _fake_urlopen(req, timeout=None):
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    client.claim("t1")
    assert json.loads(captured["body"]) == {"status": "in_progress"}


def test_report_progress_posts_to_right_path_and_body(monkeypatch):
    """report_progress POSTs to /api/assistant-tasks/{id}/progress with only the non-None
    fields ({kind, text?, output?, data?}), mirroring post_conversation_message's body build."""
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"ok": true}'

    def _fake_urlopen(req, timeout=None):
        captured["url"] = req.full_url
        captured["method"] = req.get_method()
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    out = client.report_progress("t1", "exec", text="ran step 2", output="raw")

    assert out == {"ok": True}
    assert captured["url"] == "http://quest.example/api/assistant-tasks/t1/progress?slim=true"  # slim: the reply is never read
    assert captured["method"] == "POST"
    # Only the supplied non-None fields are sent; no data key when omitted.
    assert json.loads(captured["body"]) == {"kind": "exec", "text": "ran step 2", "output": "raw"}


def test_report_progress_swallows_http_errors(monkeypatch):
    """A progress-post failure must NEVER raise (it can't be allowed to fail the task): an HTTP
    error is logged and an empty dict returned."""
    import urllib.error
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    def _boom_urlopen(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 500, "boom", hdrs=None, fp=None)

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _boom_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    # Must not raise, and returns {} on failure.
    assert client.report_progress("t1", "started", text="hi") == {}


def test_poller_stamps_handler_from_rep_skill_dir():
    """When a rep_sync_resolver maps a task to (user_id, skill_dir), the poller claims with the
    handler = basename(skill_dir) (the rep slug)."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([{"id": "task-r", "text": "do it", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(
        client, provider,
        rep_sync_resolver=lambda task: ("user-123", "/somewhere/skills/subham"))
    handled = poller.run_once()
    assert handled == ["task-r"]
    assert client.claim_handlers == [("task-r", "subham")]


def test_poller_handler_falls_back_to_runner_label():
    """With no rep_sync_resolver, the handler falls back to the configured runner_label."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([{"id": "task-l", "text": "do it", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider, runner_label="sd-team-runner")
    poller.run_once()
    assert client.claim_handlers == [("task-l", "sd-team-runner")]


def test_poller_handler_none_when_no_resolver_no_label():
    """No resolver and no runner_label -> handler is None (claim body omits it; backward compat)."""
    provider = StubProvider(decisions=[{"action": "answer", "rationale": "ok"}])
    client = MockQuestClient([{"id": "task-n", "text": "do it", "status": "queued", "team_id": "team1"}])
    poller = _poller_with(client, provider)
    poller.run_once()
    assert client.claim_handlers == [("task-n", None)]


# ---------------------------------------------------------------------------
# Per-task model hint (task["model"] -> model_hint -> provider).
# ---------------------------------------------------------------------------

class _ModelCapturingProvider(StubProvider):
    """StubProvider that records the model id passed to answer() and plan()."""
    def __init__(self, decisions):
        super().__init__(decisions)
        self.answer_models: list = []

    def answer(self, messages, *, model, system=None):
        self.answer_models.append(model)
        return super().answer(messages, model=model, system=system)


# ---------------------------------------------------------------------------
# Mid-run cancellation (POST /api/assistant-tasks/{id}/undo sets status=cancelled +
# cancel_requested=true; the runner must notice it and stop cooperatively).
# ---------------------------------------------------------------------------


# --- QuestClient.is_task_cancelled ------------------------------------------------

def test_is_task_cancelled_true_for_status_cancelled():
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    class _FakeGetTaskClient(QuestClient):
        def get_task(self, task_id, **_kw):
            return {"id": task_id, "status": "cancelled"}

    client = _FakeGetTaskClient("http://quest.example", "qsk_test")
    assert client.is_task_cancelled("t1") is True


def test_is_task_cancelled_true_for_cancel_requested_flag():
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    class _FakeGetTaskClient(QuestClient):
        def get_task(self, task_id, **_kw):
            return {"id": task_id, "status": "in_progress", "cancel_requested": True}

    client = _FakeGetTaskClient("http://quest.example", "qsk_test")
    assert client.is_task_cancelled("t1") is True


def test_is_task_cancelled_false_when_neither_signal_set():
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    class _FakeGetTaskClient(QuestClient):
        def get_task(self, task_id, **_kw):
            return {"id": task_id, "status": "in_progress", "cancel_requested": False}

    client = _FakeGetTaskClient("http://quest.example", "qsk_test")
    assert client.is_task_cancelled("t1") is False


def test_is_task_cancelled_false_on_api_error():
    """FAIL-OPEN by contract: a transient error must never be mistaken for a cancellation and kill
    a legitimate run."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    class _BoomGetTaskClient(QuestClient):
        def get_task(self, task_id, **_kw):
            raise RuntimeError("network boom")

    client = _BoomGetTaskClient("http://quest.example", "qsk_test")
    assert client.is_task_cancelled("t1") is False


def test_is_task_cancelled_false_when_task_not_found():
    """``get_task`` already degrades to {} on a 404/API error (see its own docstring); an empty
    task has neither signal, so this must be False, not raise."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    class _MissingTaskClient(QuestClient):
        def get_task(self, task_id, **_kw):
            return {}

    client = _MissingTaskClient("http://quest.example", "qsk_test")
    assert client.is_task_cancelled("missing") is False


# --- QuestClient.post_conversation_message(task_id=...) ---------------------------

def test_post_conversation_message_includes_task_id_when_given(monkeypatch):
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"role": "assistant"}'

    def _fake_urlopen(req, timeout=None):
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    client.post_conversation_message("qaconv_1", "hello", kind="progress", task_id="task-99")
    assert json.loads(captured["body"]) == {
        "content": "hello", "kind": "progress", "task_id": "task-99",
    }


def test_post_conversation_message_omits_task_id_when_absent(monkeypatch):
    """Backward compatibility: no ``task_id`` -> the body is exactly {content, kind}, unchanged."""
    import json
    import urllib.request
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    captured = {}

    class _Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"role": "assistant"}'

    def _fake_urlopen(req, timeout=None):
        captured["body"] = req.data
        return _Resp()

    monkeypatch.setattr("quest_ai_runner.body.internal_context.quest.client.quest_client_transport.open_url", _fake_urlopen)

    client = QuestClient("http://quest.example", "qsk_test")
    client.post_conversation_message("qaconv_1", "hello", kind="progress")
    assert json.loads(captured["body"]) == {"content": "hello", "kind": "progress"}


# --- closing-message ordering ---------------------------------------------------
#
# A consumer backend may run a guaranteed-delivery net on the terminal-status update: if the
# runner never closed the loop in chat itself, post the task's result there. That net can only
# see what is already stored, so the runner has to post its closing chat message BEFORE it
# reports the terminal status. It used to do the opposite, which made the net's check run too
# early every time: the net posted the result, then the runner posted the identical text again,
# and the person read the same answer twice in one chat.

class OrderRecordingClient(MockQuestClient):
    """MockQuestClient that records chat posts and terminal reports on ONE ordered timeline."""

    def __init__(self, due_tasks):
        super().__init__(due_tasks)
        self.timeline = []   # list of ("post", kind) / ("report", status)

    def post_conversation_message(self, conv_id, content, *, kind="progress", task_id=None,
                                  card_id=None):
        if kind != "progress":
            self.timeline.append(("post", kind))
        return super().post_conversation_message(conv_id, content, kind=kind, task_id=task_id,
                                                 card_id=card_id)

    def report_done(self, task_id, result):
        self.timeline.append(("report", "done"))
        return super().report_done(task_id, result)

    def report_needs_you(self, task_id, result, decision_id):
        self.timeline.append(("report", "needs_you"))
        return super().report_needs_you(task_id, result, decision_id)

    def report_failed(self, task_id, result):
        self.timeline.append(("report", "failed"))
        return super().report_failed(task_id, result)


def _closing_order(timeline):
    """The timeline with the leading 'started' post dropped: just the closing pair."""
    return [e for e in timeline if e != ("post", "started")]


def test_monitor_says_which_model_the_worker_runs_on_once_while_it_runs(tmp_path, monkeypatch):
    """The exact model id is in the worker's first message; the person is told then, not only after the run."""
    import json as _json
    import threading as _threading
    import time as _time
    import hubofhubs.api as gr
    from quest_ai_runner.body.configuration.deep_settings import QAR_DEEP_TIMEOUT_SECONDS_ENV_VAR
    from hubofhubs.api import EVENT_STATUS

    project_dir = tmp_path / ".claude" / "projects" / "proj"
    project_dir.mkdir(parents=True)
    monkeypatch.setattr(hub_session, "find_claude_project_dir", lambda working_dir, config_dir=None: project_dir)
    session_id = "33333333-3333-3333-3333-333333333333"
    events = []
    stop_event = _threading.Event()
    thread = _threading.Thread(
        target=gr.monitor_claude_session, args=(str(tmp_path), events.append, stop_event),
        kwargs={"poll_interval": 0.02, "session_id": session_id, "forced_run_id": "run1",
                "heartbeat_interval": 100.0}, daemon=True)
    thread.start()
    with open(project_dir / f"{session_id}.jsonl", "a") as f:
        for text in ("first step", "second step"):
            f.write(_json.dumps({"type": "assistant",
                                 "message": {"model": "claude-opus-5-5", "content": text}}) + "\n")
    _time.sleep(0.3)
    stop_event.set()
    thread.join(timeout=2)
    said = [e for e in events if e.type == EVENT_STATUS and "deep_run_model_live" in (e.data or {})]
    assert [e.text for e in said] == ["Running on claude-opus-5-5"]


def test_cancel_and_pause_checks_ask_for_the_slim_task():
    """A run checks cancel/pause many times; each must ask for the control fields only, because a long
    run's progress log is megabytes (~1 GB in an hour on 2026-11-14)."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    seen = []

    class _C(QuestClient):
        def get_task(self, task_id, **kw):
            seen.append(kw)
            return {"id": task_id, "status": "in_progress", "pause_requested": True}

    c = _C("http://quest.example", "qsk_test")
    assert c.is_task_cancelled("t1") is False
    assert c.is_task_pause_requested("t1") is True
    assert seen == [{"slim": True}]   # one slim read serves both checks within the window


def test_get_task_is_slim_by_default_and_full_only_when_asked(monkeypatch):
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    urls = []
    c = QuestClient("http://quest.example", "qsk_test")
    monkeypatch.setattr(c, "_request", lambda method, path, **kw: urls.append((path, kw.get("params"))) or {})
    c.get_task("t1")
    c.get_task("t1", slim=False)
    assert urls == [("/api/assistant-tasks/t1", {"slim": "true"}), ("/api/assistant-tasks/t1", None)]

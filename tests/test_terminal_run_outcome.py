"""A turn's ending is said once, truthfully, in plain words, and a failed start is not retried.

An independent review of the terminal chat found a turn that printed a green "Deep task complete" for
every outcome that was not an error (a usage-limit pause, a question waiting for an answer), retried
by itself after the worker could not even start, printed three separate "done" lines for one goal and
the goal itself five times, showed a question with no speaker as a mid-transcript line under later
"done" lines, and showed a raw provider error with no way forward.

These tests drive the real app headless (``run_test``) with stand-in results. Every decision they pin
reads a structured field of the result (``met``, ``launch_failed``, ``usage_limited``, ``decision_id``,
``kind``, an event's ``phase``), never the words of an output: a result whose TEXT talks about a limit or
a failed start, with those fields unset, must read as the plain "stopped before finishing".
"""
from __future__ import annotations

import ast
import asyncio
import glob
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from quest_ai_runner.world.tools import launch_failure
from hubofhubs.api import usage_limit
from hubofhubs.api import DeepResult, LAUNCH_MISSING_PROGRAM, LAUNCH_PERMISSION_DENIED
from hubofhubs.api import EVENT_DECISION, EVENT_EXEC, EVENT_MILESTONE
from quest_ai_runner.consciousness.terminal import textual_ui_outcome as outcome
from quest_ai_runner.consciousness.terminal import textual_ui_turn
from quest_ai_runner.consciousness.terminal.textual_ui import QuestAITerminal
from quest_ai_runner.consciousness.terminal.textual_ui_widgets import _AWAITING_DECISION_PLACEHOLDER

REPO = Path(__file__).resolve().parent.parent
GOAL = "Add the opportunities to the spreadsheet"
LIMIT_REFUSAL = "You've hit your weekly limit · resets 1pm (America/Los_Angeles)"
NOW = datetime(2026, 10, 21, 14, 3, tzinfo=timezone.utc)


@pytest.fixture
def utc(monkeypatch):
    """The host's clock is UTC, so a reset time reads the same on every machine."""
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


class Log:
    """Everything written to the transcript, as plain lines."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def write(self, x) -> None:  # noqa: ANN001 - mirrors RichLog.write
        self.lines.append(x.plain if hasattr(x, "plain") else getattr(x, "markup", str(x)))

    def follow_now(self) -> None:
        pass

    def stripped(self) -> list[str]:
        return [ln.strip() for ln in self.lines]


class Console:
    def __init__(self, log: Log) -> None:
        self.log = log

    def markdown(self, text: str) -> None:
        self.log.lines.append(text)

    def dim(self, text: str) -> None:
        self.log.lines.append(text)

    def rule(self) -> None:
        self.log.lines.append("-----")


class Session:
    """The part of a session ``_finish_turn`` touches; a deep runner is wired."""
    _rep_name = "Tester"
    _goal_id = None
    _model_hint = None

    def __init__(self, deep_runner=object()) -> None:
        self._cfg = SimpleNamespace(corpus_root=None, deep_runner=deep_runner)
        self._last_user = ""
        self._last_assistant = ""
        self._session_history: list = []
        self._turn_count = 0
        self._turns: list = []
        self._brain = SimpleNamespace(context_assembler=None, input_inbox=None)

    def _write_session_file(self) -> None:
        pass

    def _maybe_refresh_next_steps(self, final) -> None:
        pass


MET = dict(met=True, output="Added 14 rows.", model="sonnet", resolved_model="claude-sonnet-5-5", tokens=18200)


def run_turn(final, *, error=None, elapsed=89.0, verbosity=0, session=None, pass_number=1, before=None):
    """Finish one turn on a mounted app and return (log, begun, app state): ``begun`` is every
    ``_begin_turn`` it started (an automatic second pass shows up there)."""
    async def go():
        app = QuestAITerminal(session or Session(), verbosity)
        app._build_session_worker = lambda: None
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            log = Log()
            app._tlog = log
            app._console = Console(log)
            begun = []
            app._begin_turn = lambda *a, **k: begun.append((a, k))
            app._auto_pass = pass_number
            app._turn_active = True
            if before is not None:
                before(app)
            app._finish_turn("add the rows", final, elapsed, cancelled=False, error=error)
            await pilot.pause()
            state = SimpleNamespace(placeholder=app.query_one("#prompt").placeholder,
                                    prompt_text=app.query_one("#prompt").text,
                                    awaiting=app._awaiting_decision)
            return log, begun, state

    return asyncio.run(go())


# --- how a turn ended: structured fields only ----------------------------------------------


def test_the_closing_text_per_outcome():
    assert outcome.closing_text(outcome.OUTCOME_FINISHED) == ("✓ Done", "green")
    assert outcome.closing_text(outcome.OUTCOME_STOPPED)[0] == "~ Stopped before finishing"
    assert outcome.closing_text(outcome.OUTCOME_NOT_STARTED)[0] == "✗ Nothing ran"
    assert outcome.closing_text(outcome.OUTCOME_NOT_RUN)[0] == "~ Nothing was run"
    assert outcome.closing_text(outcome.OUTCOME_WAITING)[0] == "Waiting for your answer"
    assert outcome.closing_text(outcome.OUTCOME_LIMIT)[0] == "~ Stopped at the limit", \
        "an item of the closing line, never a sentence: nothing stacks a full stop and a dot, and it promises no resume"


def test_the_usage_limit_block_says_why_and_the_way_forward_and_promises_nothing_automatic():
    assert outcome.limit_lines("at 15:40 UTC") == [
        "Claude Code's usage limit is reached, so the work stopped. It resets at 15:40 UTC.",
        "Send your request again after that."]
    assert outcome.limit_lines("") == [
        "Claude Code's usage limit is reached, so the work stopped. It has not said when it resets.",
        "Send your request again once it has."]
    text = " ".join(outcome.limit_lines("at 15:40 UTC") + outcome.limit_lines(""))
    assert "/resume" not in text and "automatically" not in text and "paused" not in text.lower(), \
        "in this terminal a limit stop is not resumed by itself or by /resume"


# --- the one closing line --------------------------------------------------------------------

def closing_line(log: Log) -> str:
    return next(ln for ln in log.stripped() if ln.startswith(("✓", "~", "✗", "Waiting", "Answered")))


# --- a run that never started -----------------------------------------------------------------

STARTFAIL = DeepResult(met=False, launch_failed=True, launch_problem=LAUNCH_MISSING_PROGRAM,
                       error="The deep worker could not start: binary not found (claude).")


def test_the_launch_failure_wording_matches_what_the_runners_write(tmp_path):
    """The cause is the runner's sentence minus its stock opening, so the opening must be the one the
    runners write (the quest mailer keys on the same words)."""
    from hubofhubs.api import SubprocessGoalRunner, SubprocessConfig
    runner = SubprocessGoalRunner(SubprocessConfig(working_dir=str(tmp_path), claude_path=str(tmp_path / "no-such-claude")))
    res = runner.run_goal(goal="g", brief="g")
    assert res.launch_failed and res.error.startswith(launch_failure.LAUNCH_FAILED_PREFIX)
    assert launch_failure.cause(res.error) == res.error[len(launch_failure.LAUNCH_FAILED_PREFIX):].lstrip(": ")
    assert launch_failure.cause("") == "no reason was given"
    assert launch_failure.cause("Something else broke.") == "Something else broke."


# --- the automatic second pass ------------------------------------------------------------------


# --- a question that waits for the person ----------------------------------------------------------

QUESTION = "14 of the opportunities are on the exclusion list. Add them anyway, or skip them?"


def test_a_decision_event_mid_run_writes_nothing_until_the_turn_ends():
    async def go():
        app = QuestAITerminal(Session())
        app._build_session_worker = lambda: None
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            log = Log()
            app._tlog = log
            app._handle_event({"type": EVENT_DECISION, "text": QUESTION, "decision_id": "dec_1"})
            await pilot.pause()
            return log.lines, app.pending_question, app._activity._text

    lines, pending, status = asyncio.run(go())
    assert lines == [] and pending == QUESTION
    assert status == "Working… I'll have a question for you when this step ends.", \
        "the question is not on screen yet, so the status must not say the AI waits for an answer"


# --- a heartbeat is a sign of life, never part of the record --------------------------------------

def test_a_heartbeat_event_shows_live_and_never_reaches_the_record():
    async def go():
        app = QuestAITerminal(Session())
        app._build_session_worker = lambda: None
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            log = Log()
            app._tlog = log
            app._console = Console(log)
            ev = {"run_id": "r1", "goal": GOAL}
            app._handle_event({"type": EVENT_EXEC, "text": "Read: /a.md", "data": ev})
            app._handle_event({"type": EVENT_EXEC, "text": "Deep run active, 90s elapsed, 12 actions so far",
                               "data": {"run_id": "r1", "phase": "heartbeat", "elapsed_seconds": 90.0}})
            app._handle_event({"type": EVENT_EXEC, "text": "Wrote 14 rows.", "data": ev})
            live = app._deep.get_dashboard()
            app._flush_pending_deep_runs()
            return live, "\n".join(log.lines), app._deep_archive["r1"]["exec_lines"]

    live, record, archived = asyncio.run(go())
    assert "Deep run active" in live
    assert "Deep run active" not in record and "Deep run active" not in "".join(archived)
    assert "Wrote 14 rows." in record


# --- the milestone echo and the repeated goal --------------------------------------------------------

def test_a_milestone_is_not_echoed_as_a_green_tick_before_the_work():
    async def go():
        app = QuestAITerminal(Session())
        app._build_session_worker = lambda: None
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            log = Log()
            app._tlog = log
            for text, data in ((f"Completed: {GOAL}", {"goal": GOAL, "run_id": "r1", "deep_output": "Done."}),
                               ("Worker output:\nHalf of it.", {"attempt": 1}),
                               ("Clarification needed: which sheet?", {})):
                app._handle_event({"type": EVENT_MILESTONE, "text": text, "data": data})
            return log.lines

    assert asyncio.run(go()) == []


# --- a failed model call --------------------------------------------------------------------------

def test_an_overloaded_provider_reads_in_plain_words_with_the_way_forward():
    err = RuntimeError("529 overloaded_error: The AI provider is temporarily overloaded. Please try again shortly.")
    assert outcome.provider_error_lines(err, message_restored=True) == [
        "The AI service is busy right now, so I couldn't answer.",
        "Your message is back in the box: press Enter to try again in a minute."]
    assert outcome.provider_error_lines(err, message_restored=False)[1] == "Send your message again to try again in a minute."


def test_a_rate_limit_is_busy_not_a_model_switch_suggestion():
    lines = outcome.provider_error_lines(RuntimeError("429 quota exceeded for this project"), message_restored=True)
    assert lines[0].startswith("The AI service is busy") and "switch" not in " ".join(lines).lower()


def test_a_usage_limit_error_names_the_limit_and_when_it_resets(utc):
    err = usage_limit.UsageLimitError(usage_limit.detect_usage_limit(LIMIT_REFUSAL, NOW))
    lines = outcome.provider_error_lines(err, message_restored=True, now=NOW)
    assert lines[0] == "Claude Code's usage limit is reached, so I couldn't answer. It resets at 20:00 UTC."
    assert lines[1] == "Your message is back in the box: press Enter to try again after it resets."


def test_an_unknown_error_keeps_its_first_words_and_no_code_dump():
    lines = outcome.provider_error_lines(ValueError("the key was rejected\n  File x line 3\n  more"), message_restored=False)
    assert lines[0].startswith("I couldn't answer: the key was rejected") and "\n" not in lines[0]


def test_a_failed_turn_puts_the_message_back_and_says_so():
    err = RuntimeError("529 overloaded_error: busy")

    def before(app):
        app.retry_text = "add the rows"

    log, begun, state = run_turn(None, error=err, before=before)
    assert state.prompt_text == "add the rows"
    assert log.stripped()[-6:-3] == ["Tester (AI):", "The AI service is busy right now, so I couldn't answer.",
                                     "Your message is back in the box: press Enter to try again in a minute."]
    assert not any("Error" in ln for ln in log.lines)
    assert begun == []


def test_a_failed_turn_leaves_text_the_person_already_typed_alone():
    err = RuntimeError("529 overloaded_error: busy")

    def before(app):
        app.retry_text = "add the rows"
        app.query_one("#prompt").text = "something else I was typing"

    log, _, state = run_turn(None, error=err, before=before)
    assert state.prompt_text == "something else I was typing"
    assert "Send your message again to try again in a minute." in log.stripped()


# --- who is speaking ---------------------------------------------------------------------------------

@pytest.mark.parametrize("name, label", [("Quest AI", "Quest AI:"), ("My AI", "My AI:"), ("Zee", "Zee (AI):"),
                                         ("Assistant", "Assistant (AI):"), ("", "Assistant (AI):")])
def test_the_speaker_label_adds_the_ai_marker_only_when_the_name_lacks_one(name, label):
    assert outcome.speaker_label(name) == label


# --- no em dash on any screen ---------------------------------------------------------------------------

EM = "—"
EN = "–"


def string_literals(path: Path, skip_docstrings: bool = True):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings = set()
    if skip_docstrings:
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = getattr(node, "body", [])
                if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
                    docstrings.add(id(body[0].value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            yield node.lineno, node.value


def test_no_string_the_terminal_can_print_contains_a_long_dash():
    files = sorted(glob.glob(str(REPO / "quest_ai_runner" / "consciousness" / "terminal" / "textual_ui*.py"))) + [
        str(REPO / "quest_ai_runner" / "consciousness" / "terminal" / "textual_session.py"),
        str(REPO / "quest_ai_runner" / "consciousness" / "terminal" / "interactive_session_commands.py"),
        str(REPO / "quest_ai_runner" / "consciousness" / "terminal" / "interactive_session_text.py")]
    found = [f"{Path(f).name}:{line}: {text[:60]!r}" for f in files for line, text in string_literals(Path(f))
             if EM in text or EN in text]
    assert not found, found


STATUS_CALLS = {"status", "ProgressEvent"}


def test_no_status_the_core_emits_contains_a_long_dash():
    found = []
    for f in sorted(glob.glob(str(REPO / "quest_ai_runner" / "intelligence" / "**" / "*.py"), recursive=True)):
        tree = ast.parse(Path(f).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = node.func
                name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
                if name in STATUS_CALLS:
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and (EM in sub.value or EN in sub.value):
                            found.append(f"{Path(f).name}:{sub.lineno}: {sub.value[:60]!r}")
    assert not found, found


def test_the_runners_set_the_structured_launch_problem_from_the_process_outcome(tmp_path):
    from hubofhubs.api import SubprocessConfig, SubprocessGoalRunner
    missing = SubprocessGoalRunner(SubprocessConfig(working_dir=str(tmp_path), claude_path=str(tmp_path / "no-such")))
    assert missing.run_goal(goal="g", brief="g").launch_problem == LAUNCH_MISSING_PROGRAM
    not_executable = tmp_path / "claude"
    not_executable.write_text("#!/bin/sh\n")
    denied = SubprocessGoalRunner(SubprocessConfig(working_dir=str(tmp_path), claude_path=str(not_executable)))
    assert denied.run_goal(goal="g", brief="g").launch_problem == LAUNCH_PERMISSION_DENIED
    # The live-session runner reports the same two causes the same way.
    from hubofhubs.api import StreamJsonGoalRunner
    stream_missing = StreamJsonGoalRunner(SubprocessConfig(working_dir=str(tmp_path), claude_path=str(tmp_path / "no-such")))
    assert stream_missing.run_goal(goal="g", brief="g").launch_problem == LAUNCH_MISSING_PROGRAM
    stream_denied = StreamJsonGoalRunner(SubprocessConfig(working_dir=str(tmp_path), claude_path=str(not_executable)))
    assert stream_denied.run_goal(goal="g", brief="g").launch_problem == LAUNCH_PERMISSION_DENIED

"""Shared stub adapters for the tests — no network, no API key, no real model.

These are the minimal implementations of the four core interfaces that let us drive the brain
and the runner deterministically.
"""
import os
import time
from typing import Any, Dict, List

import pytest

from quest_ai_runner.body.configuration.config import shutdown_background_index
from hubofhubs.api import DeepResult
from quest_ai_runner.body.internal_context.adapters_values import Escalation, Observation


@pytest.fixture(autouse=True)
def names_are_searched_in_an_empty_folder(monkeypatch, tmp_path_factory):
    """A name in a request is searched for in the working folder's files (bounded, but each turn pays it): in a test the working folder is this repository, so every
    turn read its files for nothing (a test of ten turns took minutes). A test that is about the search names its own folder."""
    from quest_ai_runner.self.role_understanding import terms
    empty = str(tmp_path_factory.mktemp("no-files"))
    monkeypatch.setattr(terms, "default_roots", lambda: [empty])
    # The search also reads the folders above the working folder; above a test's temporary folder is /tmp with every other session's files, so a folder
    # under the test base stands alone (a search of /tmp was cut by its budget and left names "incomplete").
    from hubofhubs.self.role_understanding import term_grounding
    from pathlib import Path
    base = str(tmp_path_factory.getbasetemp().resolve())
    real_roots = term_grounding.search_roots
    def roots_within_the_test_base(folder, levels_up=term_grounding.LEVELS_UP):
        inside = [r for r in real_roots(folder, levels_up) if str(r).startswith(base)]
        return inside or [Path(folder)]
    monkeypatch.setattr(term_grounding, "search_roots", roots_within_the_test_base)


@pytest.fixture(autouse=True)
def hermetic_qar_environment(monkeypatch):
    """No test inherits a QAR_* setting from the host shell or a lane's service environment.

    A deployed lane exports dozens of QAR_* variables (cards scope, model tiers, state paths).
    Any test that reads one without setting it itself would pass or fail depending on whose
    machine runs the suite. Tests that need a value set it with ``monkeypatch.setenv``.
    """
    for name in [n for n in os.environ if n.startswith("QAR_")]:
        monkeypatch.delenv(name, raising=False)
    # The Quest connection pair is read by the store-and-find-cards resolution: with both set, the context
    # assembler wires the live Quest card backend instead of the test's files (the
    # seed_source_wired test failed for 22s on any lane or dev shell that exports them).
    for name in ("QUEST_BASE_URL", "QUEST_API_URL", "QUEST_API_KEY"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def route_a_request_is_the_planner(monkeypatch):
    """A stand-in model sees only the calls a test scripts, so Route a Request is pinned to the arm that adds none (``planner_derived``) through ESOI's selection environment variable,
    the same cascade a deployment's choice goes through. A test of the path-first turn selects its own arm with ``esoi.override``."""
    monkeypatch.setenv("ESOI_SELECT_ROUTE_A_REQUEST", "planner_derived")


@pytest.fixture(autouse=True)
def quest_capability_cache_starts_empty():
    """The Quest client remembers what a backend said about itself for the whole process; no test inherits another's answer."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client_transport import PROBE_CACHE
    PROBE_CACHE.clear()
    yield
    PROBE_CACHE.clear()


@pytest.fixture(autouse=True)
def quest_read_cache_starts_empty():
    """The per-process Quest read cache (and its shared task-list etags) never carries one test's answers into another."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client_read_cache import READ_CACHE
    READ_CACHE.clear()
    yield
    READ_CACHE.clear()


@pytest.fixture(autouse=True)
def tool_download_log_stays_in_a_temp_file(monkeypatch, tmp_path, hermetic_qar_environment):
    """A test that runs ``tools call`` never appends to the real per-user ``tool_downloads.log`` (a fake 5 MB line landed there once)."""
    monkeypatch.setenv("QAR_TOOL_DOWNLOAD_LOG", str(tmp_path / "tool_downloads.log"))


@pytest.fixture(autouse=True)
def chat_log_stays_in_a_temp_file(monkeypatch, tmp_path, hermetic_qar_environment):
    """A test that mounts the terminal app never writes the real per-user chat log."""
    monkeypatch.setenv("QAR_CHAT_LOG_FILE", str(tmp_path / "chat.log"))


@pytest.fixture(autouse=True)
def deep_runner_default_is_inert_in_tests(monkeypatch, hermetic_qar_environment):
    """The auto-built default deep runner must never resolve to a REAL worker during the suite.

    ``RunnerConfig.deep_runner`` left unset means "build the default SubprocessGoalRunner pointed
    at ``claude`` on PATH" (see ``config.resolve_deep_runner``). That is the right product default
    and the wrong test default twice over: the suite must be offline and hermetic (a turn routed to
    deep would otherwise SPAWN Claude Code for real), and its results must not depend on whether
    the developer's machine happens to have Claude Code installed.

    Pointing ``QAR_CLAUDE_PATH`` at a binary that cannot exist makes the resolution take its
    documented graceful-degradation branch (warn, no runner) uniformly everywhere. Tests that care
    about the resolution itself override this with their own ``monkeypatch.setenv`` /
    ``shutil.which`` patching (see ``tests/test_deep_runner_default.py``), which is applied after
    this fixture and therefore wins.
    """
    monkeypatch.setenv("QAR_CLAUDE_PATH", "qar-test-no-such-claude-binary")


@pytest.fixture(autouse=True)
def claude_live_model_lookup_is_off_in_tests(monkeypatch, hermetic_qar_environment):
    """No test reads the developer's Claude login or hits the network for the live model list."""
    monkeypatch.setenv("QAR_CLAUDE_LIVE_MODELS", "0")


@pytest.fixture(autouse=True)
def tool_catalog_is_empty_unless_a_test_says_otherwise(monkeypatch, hermetic_qar_environment):
    """No test inherits the developer's tool catalog.

    ``build_orchestrator`` adds the standard tools whenever Quest credentials are in the env (a
    team shell exports them) and custom ones from ``QAR_TOOLS_FILE``. Either would change the
    planner schema and prompt under every test that builds through config, depending on whose
    machine runs the suite. Tests of the tool path set their own env or pass a registry.
    """
    monkeypatch.setenv("QAR_STANDARD_TOOLS", "0")
    monkeypatch.delenv("QAR_TOOLS_FILE", raising=False)


#: Every env var ``select_search_backend``/``build_web_research_from_env``
#: (``science/web_research.py``) reads to decide a live-web backend is available.
_WEB_BACKEND_ENV_VARS = (
    "QAR_WEB_SEARCH_BACKEND", "QAR_WEB_SEARCH_PROVIDER_MODEL", "QAR_WEB_SEARCH_MODEL",
    "SERPER_API_KEY", "BRAVE_SEARCH_API_KEY", "BRAVE_API_KEY",
    "TAVILY_API_KEY", "WEB_SEARCH_API_KEY", "SEARXNG_URL",
    "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_AI_API_KEY",
)


@pytest.fixture(autouse=True)
def no_web_research_backend_unless_a_test_says_otherwise(monkeypatch, hermetic_qar_environment):
    """No test inherits the developer's/host's live-web backend keys.

    ``build_orchestrator`` auto-wires ``cfg.web_research`` from the environment whenever ANY
    backend's key/config is present (including this org's own ``GOOGLE_API_KEY``/
    ``GOOGLE_AI_API_KEY``, routinely set in a dev shell for the Gemini model backend). Without
    this, a test that builds through ``config.build_orchestrator`` picks up a REAL, live
    WebResearchAdapter depending on whose machine runs the suite -- a host-environment leak, not a
    real behavior difference. Tests of the web-research wiring itself set their own env (and
    should still explicitly clear the vars they are not testing) or pass ``web_research=``/stub
    the builder directly.
    """
    for name in _WEB_BACKEND_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def no_background_index_survives_a_test():
    """No context-index thread may outlive the test that started it.

    ``config._bootstrap_if_needed`` indexes the corpus on a background thread, and that pass shells
    out to ``git hash-object`` per file. A thread that outlived its test used to land those
    subprocess calls inside a LATER test that had patched ``subprocess`` or the environment, which
    failed a different test on each run (test_runner.py's explicit-session-id test and
    test_vector_context.py's backend-env switch were the usual victims). Non-determinism like that
    is where real regressions hide.

    The library owns those threads now (``shutdown_background_index`` closes the store and joins
    them), so this fixture is simply that call at teardown: the guarantee is enforced in the library,
    and asserted here for every test at once.
    """
    yield
    shutdown_background_index(timeout=10.0)


class StubProvider:
    """A ModelProvider whose plan() replays a scripted list of decisions and whose answer()
    echoes the gathered grounding so tests can assert it answered from real content."""

    def __init__(self, decisions: List[Dict[str, Any]], answer_text: str = "STUB ANSWER",
                 models: List[str] | None = None):
        self._decisions = list(decisions)
        self._answer_text = answer_text
        self._models = models or ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]
        self.plan_calls = 0
        self.answer_calls = 0
        self.last_answer_messages: List[Dict[str, str]] = []
        # EVERY answer() call's messages, in order (the last one alone is not enough when a turn
        # answers, then re-synthesizes: a test asserting what a turn did or did not claim has to
        # see all of them).
        self.all_answer_messages: List[List[Dict[str, str]]] = []
        # Every system prompt an answer() call was given, in order, so a test can assert the
        # reply-voice contract actually reaches the model (None = no system prompt was passed).
        self.answer_systems: List[Any] = []
        self.last_plan_prompt: str = ""
        self.plan_prompts: List[str] = []
        # Every tool schema a plan() call was given, in order, so a test can assert which fields
        # the planner was actually allowed to fill (e.g. the opt-in `mode_signal` field).
        self.plan_tool_schemas: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        self.plan_calls += 1
        self.last_plan_prompt = prompt
        self.plan_prompts.append(prompt)
        self.plan_tool_schemas.append(tool_schema)
        if self._decisions:
            return self._decisions.pop(0)
        return {"action": "answer", "rationale": "fallback", "model_tier": "sonnet"}

    def answer(self, messages, *, model, system=None) -> str:
        said = "\n".join(str(m.get("content", "")) for m in messages)
        if "WHAT THE REQUEST ASKS FOR" in said:      # the critical data check's judgement of the reply: the stub says yes, and it is not one of the turn's answers
            return '{"answers_request": true, "missing": ""}'
        if "These sources are available" in said:                      # its declaration of what the request depends on: nothing
            return '{"needed": [], "about": []}'
        self.answer_calls += 1
        self.last_answer_messages = messages
        self.all_answer_messages.append(list(messages))
        self.answer_systems.append(system)
        joined = "\n".join(m["content"] for m in messages)
        return f"{self._answer_text} [grounded_on:{'README' in joined or 'GROUNDING' in joined}]"

    def list_models(self) -> List[str]:
        return self._models


class StubRetrieval:
    """A RetrievalAdapter backed by an in-memory file map."""

    def __init__(self, files: Dict[str, str] | None = None):
        self.files = files or {}
        self.read_calls: List[str] = []
        self.grep_calls: List[str] = []

    def read_section(self, rel_path, *, start_line=None, end_line=None, heading=None, max_bytes=None):
        self.read_calls.append(rel_path)
        if rel_path not in self.files:
            return Observation(kind="error", rel_path=rel_path, error="not found")
        return Observation(kind="read", rel_path=rel_path, locator="head", text=self.files[rel_path])

    def grep(self, pattern, *, scope=None, max_hits=None):
        self.grep_calls.append(pattern)
        hits = []
        for rp, content in self.files.items():
            for i, line in enumerate(content.splitlines(), start=1):
                if pattern.lower() in line.lower():
                    hits.append({"rel_path": rp, "line_no": i, "line": line})
        return Observation(kind="grep", pattern=pattern, scope=scope, hits=hits)

    def query(self, spec):
        return Observation(kind="error", error="query unsupported in stub")


class StubDeepRunner:
    def __init__(self, met: bool = True, output: str = "deep done", error: str | None = None,
                 decision_id: str | None = None, deferred: bool = False):
        self._met = met
        self._output = output
        self._error = error
        self._decision_id = decision_id
        self._deferred = deferred
        self.calls: List[Dict[str, Any]] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None) -> DeepResult:
        self.calls.append({"goal": goal, "brief": brief, "model": model, "max_turns": max_turns})
        return DeepResult(met=self._met, output=self._output, error=self._error,
                          decision_id=self._decision_id, deferred=self._deferred)


class StubEscalation:
    def __init__(self, decision_id: str = "dec_123"):
        self._id = decision_id
        self.raised: List[Escalation] = []

    def escalate(self, escalation: Escalation) -> str:
        self.raised.append(escalation)
        return self._id


@pytest.fixture(autouse=True)
def runner_clock_is_utc_unless_a_test_says_otherwise(monkeypatch, hermetic_qar_environment):
    """Pin the RUNNER'S OWN local clock to UTC for the suite.

    ``local_time`` degrades to the runner's local clock (never UTC) whenever a zone is missing or
    unresolvable, and the hub's Proactivity compares calendar days. Both therefore read the host's
    timezone, which would make a batch of date-boundary assertions pass in California and fail in
    Tokyo. Pinning ``TZ`` here makes the fallback deterministic and, more usefully, makes it
    VISIBLE: a test about the fallback sets its own ``TZ`` (see
    ``test_cadence_due_without_tz_uses_the_runner_clock_not_utc``) instead of silently inheriting one.
    """
    monkeypatch.setenv("TZ", "UTC")
    time.tzset()
    yield
    # monkeypatch restores the env var; tzset must be re-run for it to take effect.
    time.tzset()

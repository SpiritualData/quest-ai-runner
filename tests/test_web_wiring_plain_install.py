"""A plain install (the Claude Code login and no search key) still gets the live web, and a private Google link is read with the credential
this machine holds. Offline: no search runs and no Google call is made."""
from types import SimpleNamespace

import pytest

from quest_ai_runner.body.configuration import config_orchestrator as wiring
from quest_ai_runner.world.tools.web_search.private_link_web import PrivateLinkWebResearch

KEYS = ("QAR_WEB_SEARCH_BACKEND", "SERPER_API_KEY", "BRAVE_SEARCH_API_KEY", "BRAVE_API_KEY", "TAVILY_API_KEY", "WEB_SEARCH_API_KEY", "SEARXNG_URL",
        "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_AI_API_KEY", "WEB_SEARCH_ENABLED", "QAR_FILES_GOOGLE_CREDENTIALS", "QAR_FILES_GOOGLE_SA_FALLBACK")


@pytest.fixture
def plain(monkeypatch):
    for name in KEYS:
        monkeypatch.delenv(name, raising=False)
    return SimpleNamespace(web_research=None, model_provider=None, retrieval=None, model_fallback=None)


def test_no_key_and_a_claude_login_gives_the_keyless_web(plain, monkeypatch):
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: True)
    wiring.wire_web_research(plain)
    assert plain.web_research is not None and "claude" in plain.web_research.describe().lower()


def test_no_key_and_no_claude_leaves_the_web_unwired(plain, monkeypatch):
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: False)
    monkeypatch.setenv("PATH", "")      # the hub's own keyless default looks for the program on the PATH too
    wiring.wire_web_research(plain)
    assert plain.web_research is None


def test_web_search_disabled_stays_disabled(plain, monkeypatch):
    monkeypatch.setenv("WEB_SEARCH_ENABLED", "false")
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: True)
    wiring.wire_web_research(plain)
    assert plain.web_research is None


def test_a_configured_backend_is_never_replaced_by_the_keyless_one(plain, monkeypatch):
    monkeypatch.setenv("SERPER_API_KEY", "k")
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: True)
    wiring.wire_web_research(plain)
    assert plain.web_research is not None and "claude" not in plain.web_research.describe().lower()


def test_a_google_credential_wraps_the_web_so_a_private_link_is_read(plain, monkeypatch):
    from quest_ai_runner.body.configuration import file_reading_settings as glr
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: True)
    calls = []

    class Reader:
        def read(self, url, **kwargs):
            calls.append((url, kwargs))
            return {"ok": True, "title": "Tab", "text": "a,b", "mode": "full", "part": 1, "parts": 1}
    monkeypatch.setattr(glr, "build_link_reader_from_env", lambda env=None: Reader())
    wiring.wire_web_research(plain)
    assert isinstance(plain.web_research, PrivateLinkWebResearch)
    assert plain.web_research.describe()                      # the wrapper hands everything else to the web adapter
    plain.web_research.web.fetch = lambda *a, **k: SimpleNamespace(kind="error")     # the public read fails: the private reader answers
    observed = plain.web_research.fetch("https://docs.google.com/spreadsheets/d/abc123456789/edit#gid=5", full=True)
    assert observed.kind == "read" and "a,b" in observed.text and calls and calls[0][1]["full"] is True


def test_without_a_google_credential_the_web_is_not_wrapped(plain, monkeypatch):
    monkeypatch.setattr(wiring, "_claude_cli_present", lambda: True)
    wiring.wire_web_research(plain)
    assert not isinstance(plain.web_research, PrivateLinkWebResearch)

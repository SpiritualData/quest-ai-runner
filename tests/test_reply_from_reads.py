"""A turn whose caller read for it and gave the reply's rules is written in one call, with no planner."""
from hubofhubs.api import Mode, ModelRegistry
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator


class NoRetrieval:
    pass


class Provider:
    def list_models(self):
        return []

    def __init__(self):
        self.systems = []

    def plan(self, *a, **kw):
        raise AssertionError("no planner call on a turn written from its reads")

    def answer(self, messages, model=None, system=None, **kw):
        self.systems.append(system)
        self.last = messages[-1]["content"]
        return "A quest is one goal."


def test_the_reply_is_one_call_under_the_callers_rules():
    provider = Provider()
    result = Orchestrator(retrieval=NoRetrieval(), provider=provider, registry=ModelRegistry(provider)).run(
        "What is a quest?", mode=Mode.LIVE, transcript="user: hi", context_meta={"reply_rules": "RULES", "pre_reads": [{"locator": "core.md", "text": "A quest is a goal you hold."}]})
    assert result.kind == "answer" and result.text == "A quest is one goal." and result.exit_reason == "from_reads"
    assert provider.systems == ["RULES"] and "A quest is a goal you hold." in provider.last and provider.last.endswith("What is a quest?")

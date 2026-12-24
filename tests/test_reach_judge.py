"""The REACH JUDGE: one small question, answered by a stronger tier, before planning.

Pinned here:

  * normalize_verdict's fail-open shape: a bad response is None, never a guess, and covered_by's
    null-like spellings collapse to None;
  * parse_judge_text handles a bare JSON string and a markdown-fenced one, and gives up cleanly on
    prose or malformed JSON;
  * verdict_block adds EXACTLY nothing for the common "inside" case (and for no verdict at all),
    and names the right instruction for "outside" (covered and uncovered) and "world";
  * judge_prompt carries the reach summary and the message, truncating an over-long message;
  * Orchestrator.reach_verdict: off by default, inert without a read_reach_summary, caches its
    answer for the turn, fails open on a raised exception or a garbage answer, and passes a `tier`
    kwarg only to a provider whose plan() accepts one;
  * Orchestrator._plan appends the verdict text to the prompt it actually sends for "outside", and
    sends no verdict heading at all for "inside".

Fully offline: every provider here is a fake that returns a scripted value. No network call and no
real LLM call is made anywhere in this file.
"""
from __future__ import annotations

import threading
import time
from typing import Any, Dict, List, Optional

from hubofhubs.api import AssembledContext
from hubofhubs.api import ModelRegistry
from quest_ai_runner.self.integrity.prompts.prompt_specs import NO_EM_DASH_RULE, US_SPELLING_RULE
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import provider_call_accepts_tier
from quest_ai_runner.intelligence.mind.planner.reach_judge import (
    RECORDS_LINE, OUTSIDE_UNCOVERED_LINE, OUTSIDE_UNCOVERED_LINE_WEB, REACH_JUDGE_TOOL, REACH_VERDICTS, VERDICT_HEADING, WEB_REACH_NOTE,
    judge_prompt, normalize_verdict, parse_judge_text, verdict_block)

from .conftest import StubRetrieval
from quest_ai_runner.body.internal_context.adapters_values import Observation


# ---------------------------------------------------------------------------
# Fakes
# ---------------------------------------------------------------------------

class RecordingProvider:
    """A ModelProvider whose plan() records every call and replays one scripted response.

    Accepts an explicit ``tier`` kwarg, matching a current adapter's shape.
    """

    def __init__(self, response: Any = None, raises: Optional[BaseException] = None):
        self.response = response
        self.raises = raises
        self.calls: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any],
             tier: Optional[str] = None) -> Any:
        self.calls.append({"prompt": prompt, "model": model, "tool_schema": tool_schema,
                           "tier": tier})
        if self.raises is not None:
            raise self.raises
        return self.response

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class NoTierProvider:
    """A ModelProvider whose plan() has no ``tier`` parameter, matching an older adapter."""

    def __init__(self, response: Any = None):
        self.response = response
        self.calls: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Any:
        self.calls.append({"prompt": prompt, "model": model, "tool_schema": tool_schema})
        return self.response

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class DispatchingProvider:
    """Answers the reach judge's call one way and the main planner's call another.

    Distinguishes the two calls by the tool schema's name ("reach" versus everything else), the
    same way the orchestrator itself distinguishes them.
    """

    def __init__(self, reach_response: Any, decide_response: Any):
        self.reach_response = reach_response
        self.decide_response = decide_response
        self.prompts: List[str] = []
        self.schemas: List[Dict[str, Any]] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any],
             tier: Optional[str] = None) -> Any:
        self.prompts.append(prompt)
        self.schemas.append(tool_schema)
        if tool_schema.get("name") == "reach":
            return self.reach_response
        return self.decide_response

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


def build(provider: Any, *, web: Any = None, **cfg: Any) -> Orchestrator:
    return Orchestrator(retrieval=StubRetrieval({}), provider=provider,
                        registry=ModelRegistry(provider), config=OrchestratorConfig(**cfg),
                        web=web)


# ---------------------------------------------------------------------------
# normalize_verdict
# ---------------------------------------------------------------------------

def test_normalize_verdict_accepts_valid_verdicts_any_case_with_whitespace():
    for v in REACH_VERDICTS:
        assert normalize_verdict({"reach": f"  {v.upper()}  "}) == {"reach": v, "covered_by": None}


def test_normalize_verdict_rejects_a_non_dict():
    assert normalize_verdict("inside") is None
    assert normalize_verdict(None) is None
    assert normalize_verdict(["inside"]) is None
    assert normalize_verdict(42) is None


def test_normalize_verdict_rejects_a_missing_verdict():
    assert normalize_verdict({}) is None
    assert normalize_verdict({"covered_by": "something"}) is None


def test_normalize_verdict_rejects_a_hallucinated_verdict():
    assert normalize_verdict({"reach": "maybe"}) is None
    assert normalize_verdict({"reach": "elsewhere"}) is None


def test_normalize_verdict_rejects_a_wrong_type():
    assert normalize_verdict({"reach": 1}) is None
    assert normalize_verdict({"reach": ["outside"]}) is None
    assert normalize_verdict({"reach": None}) is None


def test_normalize_verdict_maps_null_like_covered_by_strings_to_none():
    for spelling in ("null", "none", "n/a", "NULL", "None", "N/A"):
        result = normalize_verdict({"reach": "outside", "covered_by": spelling})
        assert result["covered_by"] is None, spelling


def test_normalize_verdict_strips_covered_by():
    result = normalize_verdict({"reach": "outside", "covered_by": "  a-local-service  "})
    assert result == {"reach": "outside", "covered_by": "a-local-service"}


# ---------------------------------------------------------------------------
# parse_judge_text
# ---------------------------------------------------------------------------

def test_parse_judge_text_parses_a_bare_json_string():
    assert parse_judge_text('{"reach": "world"}') == {"reach": "world", "covered_by": None}


def test_parse_judge_text_parses_a_markdown_fenced_json_string():
    text = "```json\n{\"reach\": \"outside\", \"covered_by\": \"a-local-service\"}\n```"
    assert parse_judge_text(text) == {"reach": "outside", "covered_by": "a-local-service"}


def test_parse_judge_text_returns_none_for_prose():
    assert parse_judge_text("Sure, happy to help with that request.") is None


def test_parse_judge_text_returns_none_for_malformed_json():
    assert parse_judge_text('{"reach": "world"') is None
    assert parse_judge_text("") is None


def test_parse_judge_text_also_accepts_a_dict_directly():
    assert parse_judge_text({"reach": "inside"}) == {"reach": "inside", "covered_by": None}


def test_parse_judge_text_returns_none_for_other_types():
    assert parse_judge_text(42) is None
    assert parse_judge_text(None) is None


# ---------------------------------------------------------------------------
# verdict_block
# ---------------------------------------------------------------------------

def test_verdict_block_is_exactly_empty_for_inside():
    assert verdict_block({"reach": "inside", "covered_by": None}) == ""


def test_verdict_block_is_exactly_empty_for_none():
    assert verdict_block(None) == ""


def test_verdict_block_outside_covered_names_the_environment_and_says_hand_it_off():
    block = verdict_block({"reach": "outside", "covered_by": "a-local-service"})
    assert block.startswith(VERDICT_HEADING)
    assert "a-local-service" in block
    assert "Hand it off" in block


def test_verdict_block_outside_uncovered_says_hand_nothing_off():
    block = verdict_block({"reach": "outside", "covered_by": None})
    assert block.startswith(VERDICT_HEADING)
    assert "do not hand it off to anything" in block
    assert "Answer, and say plainly" in block


def test_verdict_block_world_tells_the_planner_to_answer():
    block = verdict_block({"reach": "world", "covered_by": None})
    assert block.startswith(VERDICT_HEADING)
    assert "answer it" in block.lower()
    assert "Do not hand it off" in block


def test_verdict_block_outside_uncovered_text_depends_on_web_configured_flag():
    verdict = {"reach": "outside", "covered_by": None}
    assert verdict_block(verdict) == verdict_block(verdict, web_configured=False)
    assert OUTSIDE_UNCOVERED_LINE in verdict_block(verdict, web_configured=False)
    assert OUTSIDE_UNCOVERED_LINE_WEB in verdict_block(verdict, web_configured=True)
    assert "{\"web\":" in verdict_block(verdict, web_configured=True)
    # the COVERED case (an environment handles it) is untouched by the flag either way
    covered = {"reach": "outside", "covered_by": "a-local-service"}
    assert verdict_block(covered, web_configured=True) == verdict_block(covered, web_configured=False)


# ---------------------------------------------------------------------------
# judge_prompt
# ---------------------------------------------------------------------------

def test_judge_prompt_includes_the_reach_summary_and_the_message():
    prompt = judge_prompt("please check on the deploy", "Can read local project notes.")
    assert "please check on the deploy" in prompt
    assert "Can read local project notes." in prompt


def test_judge_prompt_cuts_the_middle_of_an_over_long_message_and_keeps_the_ask_at_the_end():
    message = "START" + ("x" * 500) + "THE_ASK_AT_THE_END"
    prompt = judge_prompt(message, "a short summary", max_message_chars=100)
    assert "START" in prompt
    assert "THE_ASK_AT_THE_END" in prompt
    assert "x" * 200 not in prompt


# Captured by running quest-ai-runner's core/reach_judge.py AT ITS COMMIT PARENT TO bf609a8
# (`git show bf609a8^:quest_ai_runner/intelligence/mind/planner/reach_judge.py`), where judge_prompt() had no
# web_configured parameter at all, calling it with the exact same arguments this test uses. This
# is the real pin: comparing the default call against an explicit web_configured=False call, both
# through the NEW code (what this test used to do), proves nothing about whether either one
# matches what the judge actually said before web_configured existed.
_PRE_CHANGE_JUDGE_PROMPT_NO_WEB = (
    'Decide ONE thing about the request below, and nothing else. Do not answer it and do not plan it.\n\nWHAT THIS ASSISTANT CAN REACH:\na short summary\n\nTHE REQUEST:\ncheck the latest score\n\n"outside": doing or answering this needs a machine or server and its files, folders, processes,\n  jobs, logs or quotas; a code repository; or a document, spreadsheet, drive or service held\n  somewhere other than the readable sources above. Set "covered_by" to the environment whose\n  description covers that kind of work on that place, or null when none of them does.\n"world": it asks for a current public fact about the world (news, a price, the weather, a result,\n  what is happening now). General knowledge the assistant simply knows is NOT this.\n"general": a general question about how to do, practice, learn or improve something, or what a thing\n  is, that the person\'s own records could not settle however much they hold: the answer is\n  well-established general knowledge or published research, not a fact the person stored. That the\n  question is about a subject their quest covers does not make it "inside": ask whether a stranger\n  with no records could be given the same answer.\n"inside": everything it needs is in the readable sources above.\n\nJUDGE WHERE THE ANSWER LIVES, NOT WHERE THE WORK HAPPENED. A request about someone\'s own or their\nteam\'s work, plans, goals, tasks, records or progress is "inside" even when the work it describes\nis carried out elsewhere: the answer is in the records above. "How is that piece of work going",\n"what is the team on this week", "what is still open", "remind me to do X" are all "inside". It is\n"outside" only when the request needs you to INSPECT OR CHANGE the other place itself. A request\nthat merely RECORDS a fact about another place into these records is also "inside".\n'
)

ASKS_CHANGE_PARAGRAPH = (
    'ALSO set "asks_change": true if it asks you to do, make, send or change something (a polite "can you"\n'
    'or a bare defect report counts); false if it only asks a question or shares news.\n'
    '"asks_change" is false when the message is written TO ANOTHER PERSON rather than to this assistant (it greets or\n'
    '@-mentions a colleague, or puts a question, a review request or a to-do to them), even when it contains an order\n'
    'for that person: nobody asked the assistant. It is false too for a link, document or update shared with no\n'
    'question and no order.\n'
    'A live read from an outside service\'s own interface (an advertising platform, a mail provider, a payment system, any\n'
    'service whose current numbers only its own interface holds) is "outside", never "inside".\n'
)

NEEDS_RECORDS_PARAGRAPH = (
    'ALSO set "needs_records": true when a correct answer or action depends on something the person has stored\n'
    'about their own life or work that the request itself does not state: a note, a decision, a log entry or\n'
    'measurement, what a named person can do and when, a date, a deadline, a preference, or anything about a particular\n'
    'person or document of theirs that it names. A request to book,\n'
    'schedule, send or arrange something with or for a named person or on a date is always true. False for\n'
    'small talk, general knowledge and a request that carries everything it needs.\n'
)

ASKS_OWN_UPDATES_PARAGRAPH = (
    'ALSO set "asks_own_updates": true when the meaning of the request is "tell me what happened in my own work\n'
    'since I last looked", however short, lowercase or unpunctuated it is, and it names no subject. Wording and\n'
    'spelling never matter, only the meaning. False for any request that names a subject, a product, a topic or\n'
    'a thing in the world, and false for everything else.\n'
)

ASKS_STATUS_PARAGRAPH = (
    'ALSO set "asks_status": true when the meaning of the request is "where does this stand": the status or progress\n'
    'of a piece of work, or which item matters most or comes first (a priority). Wording and spelling never matter, only the meaning.\n'
    'False for a request to do or change something, for a question about how something works, and for a count.\n'
    'False for a message that only shares, states or plans something (news, priorities, a link) and asks nothing.\n'
    'False for a question whose answer is a figure or fact the person keeps in their own records (an amount spent,\n'
    'a total, a balance against a budget, an entry of a list): that needs the record itself read, not a progress summary.\n'
    'False too for a question about one kind of record a quest keeps: its asks and requests (how many are open, how old\n'
    'the oldest is), the decisions waiting on someone, its notes, the progress figures of its measurable outcomes, or\n'
    'what changed in a period of time. Each of those needs that record read, and a summary of goals does not hold it.\n'
    'False for a worry or feeling about such a thing too. The language of the message never matters.\n'
)


def test_judge_prompt_is_byte_for_byte_unchanged_when_web_is_not_configured():
    prompt_default = judge_prompt("check the latest score", "a short summary")
    # Unchanged apart from the no-em-dash rule every registered prompt now carries.
    assert prompt_default == (_PRE_CHANGE_JUDGE_PROMPT_NO_WEB + ASKS_CHANGE_PARAGRAPH + NEEDS_RECORDS_PARAGRAPH
                              + ASKS_OWN_UPDATES_PARAGRAPH + ASKS_STATUS_PARAGRAPH + "\n" + NO_EM_DASH_RULE + "\n\n" + US_SPELLING_RULE)
    prompt_explicit_false = judge_prompt("check the latest score", "a short summary",
                                         web_configured=False)
    assert prompt_explicit_false == prompt_default
    assert WEB_REACH_NOTE not in prompt_default


def test_judge_prompt_adds_the_web_sentence_when_web_is_configured():
    prompt = judge_prompt("check the latest score", "a short summary", web_configured=True)
    assert WEB_REACH_NOTE in prompt
    assert "a short summary" in prompt
    assert "check the latest score" in prompt


def test_judge_prompt_web_note_has_blank_line_framing():
    """Cosmetic fix: with web on, WEB_REACH_NOTE used to sit flush against its neighbors (no
    blank line before or after it), unlike every other section of this prompt. It now gets the
    same blank-line paragraph framing; the web-off rendering is untouched, pinned above."""
    prompt = judge_prompt("check the latest score", "a short summary", web_configured=True)
    assert "above.\n\n" + WEB_REACH_NOTE + "\n\nJUDGE WHERE" in prompt


def test_asks_change_is_kept_only_when_the_judge_answered_it_with_a_boolean():
    assert normalize_verdict({"reach": "inside", "asks_change": False}) == {
        "reach": "inside", "covered_by": None, "asks_change": False}
    assert normalize_verdict({"reach": "inside", "asks_change": True})["asks_change"] is True
    for garbled in ("false", "no", 0, 1, None, ["x"]):
        assert "asks_change" not in normalize_verdict({"reach": "inside", "asks_change": garbled}), garbled
    assert REACH_JUDGE_TOOL["input_schema"]["properties"]["asks_change"]["type"] == "boolean"
    assert "asks_change" not in REACH_JUDGE_TOOL["input_schema"]["required"]   # a missing one is unknown, not a failure


# ---------------------------------------------------------------------------
# Orchestrator.reach_verdict
# ---------------------------------------------------------------------------

def test_reach_verdict_returns_none_and_makes_no_call_when_judge_is_off():
    provider = RecordingProvider(response={"reach": "inside"})
    orch = build(provider, planner_reach_judge=False, read_reach_summary="Can read local notes.")
    assert orch.reach_verdict("restart the thing") is None
    assert provider.calls == []


def test_reach_verdict_returns_none_and_makes_no_call_when_summary_is_blank():
    provider = RecordingProvider(response={"reach": "inside"})
    for summary in ("", "   ", "\n\t"):
        orch = build(provider, planner_reach_judge=True, read_reach_summary=summary)
        assert orch.reach_verdict("restart the thing") is None
    assert provider.calls == []


def test_reach_verdict_normalizes_the_answer_and_caches_it_for_the_turn():
    provider = RecordingProvider(response={"reach": "OUTSIDE", "covered_by": " a-local-service "})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    first = orch.reach_verdict("restart the service")
    assert first == {"reach": "outside", "covered_by": "a-local-service"}
    second = orch.reach_verdict("restart the service")
    assert second == first
    assert len(provider.calls) == 1


def test_reach_verdict_returns_none_and_does_not_take_the_turn_down_when_the_provider_raises():
    provider = RecordingProvider(raises=RuntimeError("boom"))
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    assert orch.reach_verdict("restart the service") is None


def test_reach_verdict_returns_none_when_the_provider_answers_garbage():
    provider = RecordingProvider(response="sure, here is a plain sentence")
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    assert orch.reach_verdict("restart the service") is None
    provider_two = RecordingProvider(response={"reach": "sideways"})
    orch_two = build(provider_two, planner_reach_judge=True,
                     read_reach_summary="Can read local notes.")
    assert orch_two.reach_verdict("restart the service") is None


def test_reach_verdict_passes_tier_to_a_provider_whose_plan_accepts_it():
    provider = RecordingProvider(response={"reach": "inside"})
    assert provider_call_accepts_tier(provider.plan) is True
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.",
                planner_reach_judge_tier="best")
    orch.reach_verdict("restart the service")
    assert provider.calls[0]["tier"] == "best"


def test_reach_verdict_does_not_pass_tier_to_a_provider_whose_plan_does_not_accept_it():
    provider = NoTierProvider(response={"reach": "inside"})
    assert provider_call_accepts_tier(provider.plan) is False
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    # If the orchestrator tried to pass `tier` here it would hit a TypeError, which reach_verdict
    # swallows into None. Getting the real verdict back proves `tier` was never offered.
    verdict = orch.reach_verdict("restart the service")
    assert verdict == {"reach": "inside", "covered_by": None}
    assert len(provider.calls) == 1


# ---------------------------------------------------------------------------
# Orchestrator._plan: the verdict actually reaches the prompt (or does not)
# ---------------------------------------------------------------------------

def test_plan_appends_the_verdict_text_to_the_prompt_for_an_outside_verdict():
    provider = DispatchingProvider(
        reach_response={"reach": "outside", "covered_by": "a-local-service"},
        decide_response={"action": "answer", "rationale": "ok"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch._plan("restart the service", "", "", [])
    main_prompt = provider.prompts[-1]
    assert VERDICT_HEADING in main_prompt
    assert "a-local-service" in main_prompt


def test_plan_sends_no_verdict_heading_at_all_for_an_inside_verdict():
    provider = DispatchingProvider(
        reach_response={"reach": "inside"},
        decide_response={"action": "answer", "rationale": "ok"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch._plan("what is still open on my list", "", "", [])
    main_prompt = provider.prompts[-1]
    assert VERDICT_HEADING not in main_prompt


# ---------------------------------------------------------------------------
# The judge overlaps the turn instead of sitting in front of the first plan
# ---------------------------------------------------------------------------

class SlowJudgeProvider(DispatchingProvider):
    """Sleeps on the judge's call only, and records when the judge started."""

    def __init__(self, delay: float, **kwargs: Any):
        super().__init__(**kwargs)
        self.delay = delay
        self.judge_started = threading.Event()
        self.judge_calls = 0

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any],
             tier: Optional[str] = None) -> Any:
        if tool_schema.get("name") == "reach":
            self.judge_calls += 1
            self.judge_started.set()
            time.sleep(self.delay)
        return super().plan(prompt, model=model, tool_schema=tool_schema, tier=tier)


def test_prefetch_returns_the_same_future_for_the_same_request_and_judges_once():
    provider = SlowJudgeProvider(0.0, reach_response={"reach": "world"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    first = orch.prefetch_reach_verdict("what is the weather today")
    assert first is orch.prefetch_reach_verdict("what is the weather today")
    assert orch.reach_verdict("what is the weather today") == {"reach": "world", "covered_by": None}
    assert provider.judge_calls == 1


def test_prefetch_is_a_no_op_when_the_judge_is_off():
    provider = SlowJudgeProvider(0.0, reach_response={"reach": "world"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=False, read_reach_summary="Can read local notes.")
    assert orch.prefetch_reach_verdict("anything") is None
    assert provider.judge_calls == 0


def test_a_prefetched_verdict_costs_the_first_plan_no_wait():
    provider = SlowJudgeProvider(0.3, reach_response={"reach": "world"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.prefetch_reach_verdict("who won last night")
    time.sleep(0.4)  # stands in for request understanding and context assembly
    started = time.monotonic()
    orch._plan("who won last night", "", "", [])
    assert time.monotonic() - started < 0.2
    assert provider.judge_calls == 1


def test_a_judge_that_overruns_its_timeout_leaves_the_plan_without_a_verdict():
    provider = SlowJudgeProvider(1.0, reach_response={"reach": "outside", "covered_by": "x"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.",
                 planner_reach_judge_timeout_seconds=0.05)
    started = time.monotonic()
    assert orch.reach_verdict("restart the service") is None
    assert time.monotonic() - started < 0.5


def test_judge_reach_passes_web_configured_through_to_the_judge_prompt():
    """The orchestrator knows whether a web adapter is wired (``self.web``); that fact must reach
    the judge's own prompt, not only the verdict text stamped into the planner afterwards."""
    provider = RecordingProvider(response={"reach": "inside"})
    orch_no_web = build(provider, planner_reach_judge=True,
                        read_reach_summary="Can read local notes.")
    orch_no_web.judge_reach("what is the weather today")
    assert WEB_REACH_NOTE not in provider.calls[0]["prompt"]

    provider2 = RecordingProvider(response={"reach": "inside"})
    orch_with_web = build(provider2, web=object(), planner_reach_judge=True,
                          read_reach_summary="Can read local notes.")
    orch_with_web.judge_reach("what is the weather today")
    assert WEB_REACH_NOTE in provider2.calls[0]["prompt"]


def test_the_verdict_cache_is_bounded():
    provider = SlowJudgeProvider(0.0, reach_response={"reach": "inside"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.REACH_VERDICT_CACHE_SIZE = 3
    for i in range(10):
        orch.reach_verdict(f"request number {i}")
    assert len(orch.reach_verdict_cache) == 3
    assert list(orch.reach_verdict_cache) == [f"request number {i}"[:500] for i in (7, 8, 9)]


class WaitingAssembler:
    """A context assembler that records whether the judge had already started while it ran."""

    def __init__(self, provider: SlowJudgeProvider):
        self.provider = provider
        self.judge_running_during_assembly: Optional[bool] = None

    def assemble(self, message: str, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        self.judge_running_during_assembly = self.provider.judge_started.wait(timeout=2.0)
        return AssembledContext(context_view="")


def test_run_starts_the_judge_before_context_assembly_finishes():
    provider = SlowJudgeProvider(0.0, reach_response={"reach": "inside"},
                                 decide_response={"action": "answer", "rationale": "ok"})
    assembler = WaitingAssembler(provider)
    orch = Orchestrator(retrieval=StubRetrieval({}), provider=provider,
                        registry=ModelRegistry(provider), context_assembler=assembler,
                        config=OrchestratorConfig(planner_reach_judge=True,
                                                  read_reach_summary="Can read local notes."))
    orch.run("what is still open on my list")
    # Serial (the old shape), the judge could only start at the first plan, after assembly.
    assert assembler.judge_running_during_assembly is True
    assert provider.judge_calls == 1


def test_a_timed_out_judge_is_waited_on_once_per_turn_not_once_per_step():
    provider = SlowJudgeProvider(1.0, reach_response={"reach": "outside", "covered_by": "x"},
                                 decide_response={"action": "answer"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.",
                 planner_reach_judge_timeout_seconds=0.2)
    assert orch.reach_verdict("restart the service") is None
    started = time.monotonic()
    assert orch.reach_verdict("restart the service") is None   # a re-plan step: no second wait
    assert time.monotonic() - started < 0.1
    assert provider.judge_calls == 1


# ---------------------------------------------------------------------------
# Orchestrator.peek_reach_verdict + gate_docs_fallback (2026-10-06 token-usage pass): a
# NON-BLOCKING reuse of an already-resolved reach verdict to gate the context assembler's
# keyword-grep corpus fallback for a turn that is not about this corpus at all.
# ---------------------------------------------------------------------------

def test_peek_reach_verdict_is_a_miss_before_the_judge_resolves():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    # Nothing has started the judge yet: a peek is a miss, not a wait, and makes no call.
    assert orch.peek_reach_verdict("restart the service") is None
    assert provider.calls == []


def test_peek_reach_verdict_reuses_an_already_resolved_verdict_for_free():
    provider = RecordingProvider(response={"reach": "outside", "covered_by": "x"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    first = orch.reach_verdict("restart the service")  # the normal, blocking read
    assert first == {"reach": "outside", "covered_by": "x"}
    assert len(provider.calls) == 1
    # A LATER non-blocking peek for the SAME message reuses it without another call.
    assert orch.peek_reach_verdict("restart the service") == first
    assert len(provider.calls) == 1


def test_peek_reach_verdict_is_per_message_and_never_raises():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.reach_verdict("restart the service")
    # A DIFFERENT message was never asked about: still a clean miss, no call, no exception.
    assert orch.peek_reach_verdict("a completely different request") is None
    # An orchestrator with the judge off entirely: no cache exists at all; still no exception.
    off = build(RecordingProvider(response={"reach": "outside"}), planner_reach_judge=False,
                read_reach_summary="Can read local notes.")
    assert off.peek_reach_verdict("restart the service") is None


def test_gate_docs_fallback_sets_the_flag_only_for_a_resolved_non_inside_verdict():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.reach_verdict("restart the service")  # resolve it first, same as the planner would
    meta: Dict[str, Any] = {}
    orch.gate_docs_fallback(meta, "restart the service")
    assert meta.get("skip_corpus_fallback") is True


def test_gate_docs_fallback_does_nothing_for_an_inside_verdict():
    provider = RecordingProvider(response={"reach": "inside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.reach_verdict("what's on my list")
    meta: Dict[str, Any] = {}
    orch.gate_docs_fallback(meta, "what's on my list")
    assert "skip_corpus_fallback" not in meta


def test_gate_docs_fallback_does_nothing_when_no_verdict_is_resolved_yet():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    meta: Dict[str, Any] = {}
    # No reach_verdict()/prefetch call happened first: the peek is a miss, so the gate is a no-op
    # (today's unchanged fallback behavior), never a guess and never a wait.
    orch.gate_docs_fallback(meta, "restart the service")
    assert "skip_corpus_fallback" not in meta
    assert provider.calls == []


def test_gate_docs_fallback_never_overrides_an_explicit_caller_value():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.reach_verdict("restart the service")
    meta: Dict[str, Any] = {"skip_corpus_fallback": False}
    orch.gate_docs_fallback(meta, "restart the service")
    assert meta["skip_corpus_fallback"] is False


def test_gate_docs_fallback_is_a_no_op_on_none_meta():
    provider = RecordingProvider(response={"reach": "outside"})
    orch = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    orch.reach_verdict("restart the service")
    orch.gate_docs_fallback(None, "restart the service")  # must not raise


# ---------------------------------------------------------------------------
# needs_records: the right answer depends on what the person stored (a cheap planner books or answers
# from the goals it can see and never opens the note that holds the constraint)
# ---------------------------------------------------------------------------

def test_needs_records_is_kept_only_when_the_judge_answered_it_with_a_boolean():
    assert normalize_verdict({"reach": "inside", "needs_records": True})["needs_records"] is True
    assert normalize_verdict({"reach": "inside", "needs_records": False})["needs_records"] is False
    for garbled in ("true", "yes", 1, None, ["x"]):
        assert "needs_records" not in normalize_verdict({"reach": "inside", "needs_records": garbled}), garbled
    assert REACH_JUDGE_TOOL["input_schema"]["properties"]["needs_records"]["type"] == "boolean"
    assert "needs_records" not in REACH_JUDGE_TOOL["input_schema"]["required"]


def test_an_inside_verdict_adds_one_settled_line_only_when_records_are_needed():
    assert verdict_block({"reach": "inside", "needs_records": False}) == ""
    assert verdict_block({"reach": "inside", "covered_by": None}) == ""
    flagged = verdict_block({"reach": "inside", "needs_records": True})
    assert flagged == VERDICT_HEADING + RECORDS_LINE + "\n"
    assert "\u2014" not in flagged
    # An out-of-reach or world verdict keeps its own line; the flag never stacks a records line on it.
    assert RECORDS_LINE not in verdict_block({"reach": "world", "needs_records": True})
    assert RECORDS_LINE not in verdict_block({"reach": "outside", "covered_by": None, "needs_records": True})


def test_the_planner_prompt_carries_the_records_line_only_for_a_flagged_request():
    for profile in ("full", "compact"):
        flagged = DispatchingProvider(reach_response={"reach": "inside", "needs_records": True},
                                      decide_response={"action": "answer", "rationale": "ok"})
        build(flagged, planner_reach_judge=True, read_reach_summary="Can read notes.",
              planner_prompt_profile=profile)._plan("Can you help me book Ana for Friday?", "", "", [])
        assert RECORDS_LINE in flagged.prompts[-1], profile
        plain = DispatchingProvider(reach_response={"reach": "inside", "needs_records": False},
                                    decide_response={"action": "answer", "rationale": "ok"})
        build(plain, planner_reach_judge=True, read_reach_summary="Can read notes.",
              planner_prompt_profile=profile)._plan("Thanks!", "", "", [])
        assert RECORDS_LINE not in plain.prompts[-1], profile


# ---------------------------------------------------------------------------
# asks_own_updates: the person's own updates are read FIRST, decided by the judge's boolean only
# ---------------------------------------------------------------------------

class UpdatesRetrieval(StubRetrieval):
    """A retrieval that offers the optional own-updates read, counting how often it ran."""

    def __init__(self):
        super().__init__({})
        self.update_reads = 0

    def own_updates(self):
        self.update_reads += 1
        return Observation(kind="query", locator="own_updates", text="One task needs you.")


def build_with_updates(reach_response):
    provider = DispatchingProvider(reach_response=reach_response,
                                   decide_response={"action": "answer", "rationale": "ok"})
    retrieval = UpdatesRetrieval()
    orch = Orchestrator(retrieval=retrieval, provider=provider, registry=ModelRegistry(provider),
                        config=OrchestratorConfig(planner_reach_judge=True,
                                                  read_reach_summary="Can read local notes."))
    return orch, retrieval, provider


def test_asks_own_updates_is_kept_only_as_a_real_boolean_and_means_inside():
    assert normalize_verdict({"reach": "world", "asks_own_updates": True}) == {
        "reach": "inside", "covered_by": None, "asks_own_updates": True}
    assert normalize_verdict({"reach": "world", "asks_own_updates": False})["reach"] == "world"
    for garbled in ("true", 1, None, "yes"):
        verdict = normalize_verdict({"reach": "world", "asks_own_updates": garbled})
        assert "asks_own_updates" not in verdict and verdict["reach"] == "world", garbled
    assert REACH_JUDGE_TOOL["input_schema"]["properties"]["asks_own_updates"]["type"] == "boolean"
    assert "asks_own_updates" not in REACH_JUDGE_TOOL["input_schema"]["required"]


def test_a_request_for_own_updates_runs_the_update_read_first_and_gathers_the_digest():
    orch, retrieval, _ = build_with_updates({"reach": "world", "asks_own_updates": True})
    entries = orch.own_updates_observations("what's the latest?")
    assert retrieval.update_reads == 1
    assert entries[0]["text"] == "One task needs you."
    assert entries[1].get("planner_only") is True and "IS that answer" in entries[1]["text"]
    assert "\u2014" not in entries[1]["text"]


def test_the_update_read_runs_before_any_other_read_in_a_turn():
    orch, retrieval, provider = build_with_updates({"reach": "inside", "asks_own_updates": True})
    result = orch.run("what's the latest?")
    assert retrieval.update_reads == 1
    assert any(g.get("locator") == "own_updates" for g in (result.gathered or [])) or any(
        "One task needs you." in p for p in provider.prompts)


def test_no_update_read_when_the_judge_says_false_or_names_a_subject_or_is_silent():
    for reach in ({"reach": "world", "asks_own_updates": False}, {"reach": "world"},
                  {"reach": "world", "asks_own_updates": "true"}):
        orch, retrieval, _ = build_with_updates(reach)
        assert orch.own_updates_observations("what is the latest version of Go?") == []
        assert retrieval.update_reads == 0


def test_an_adapter_without_the_read_or_a_failing_one_changes_nothing():
    provider = DispatchingProvider(reach_response={"reach": "inside", "asks_own_updates": True},
                                   decide_response={"action": "answer"})
    plain = build(provider, planner_reach_judge=True, read_reach_summary="Can read local notes.")
    assert plain.own_updates_observations("what's new?") == []

    class Failing(UpdatesRetrieval):
        def own_updates(self):
            raise RuntimeError("down")
    orch, _, _ = build_with_updates({"reach": "inside", "asks_own_updates": True})
    orch.retrieval = Failing()
    assert orch.own_updates_observations("what's new?") == []


def test_the_composite_asks_only_the_first_member_that_offers_the_update_read():
    from hubofhubs.api import CompositeRetrievalAdapter
    first, second = UpdatesRetrieval(), UpdatesRetrieval()
    composite = CompositeRetrievalAdapter([StubRetrieval({}), first, second])
    assert composite.own_updates().text == "One task needs you."
    assert (first.update_reads, second.update_reads) == (1, 0)
    assert CompositeRetrievalAdapter([StubRetrieval({})]).own_updates().kind == "error"


# ---------------------------------------------------------------------------
# asks_own_updates with an OwnUpdates result: the consumer's text IS the reply, no planning
# ---------------------------------------------------------------------------

class DirectUpdatesRetrieval(UpdatesRetrieval):
    def __init__(self, result):
        super().__init__()
        self.result = result

    def own_updates(self):
        self.update_reads += 1
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class ExplodingWeb:
    def __getattr__(self, name):
        raise AssertionError("the web must not be touched on a direct own-updates answer")


def build_direct(reach_response, result):
    from quest_ai_runner.body.internal_context.interface import OwnUpdates  # noqa: F401
    provider = DispatchingProvider(reach_response=reach_response,
                                   decide_response={"action": "answer", "rationale": "ok"})
    retrieval = DirectUpdatesRetrieval(result)
    orch = Orchestrator(retrieval=retrieval, provider=provider, registry=ModelRegistry(provider),
                        config=OrchestratorConfig(planner_reach_judge=True, read_reach_summary="Can read local notes."),
                        web=ExplodingWeb())
    return orch, retrieval, provider


def test_a_message_that_also_asks_for_a_change_is_not_answered_by_the_update_read_alone():
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    orch, retrieval, provider = build_direct({"reach": "inside", "asks_own_updates": True, "asks_change": True}, OwnUpdates(text="One task needs you."))
    result = orch.run("anything back yet? if so add a goal for it")
    assert result.text != "One task needs you." and planner_calls(provider)


def planner_calls(provider):
    return [s for s in provider.schemas if s.get("name") != "reach"]


def test_judge_true_replies_with_the_digest_text_and_never_plans_reads_or_goes_deep():
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    digest = "One task needs you. Two finished."
    orch, retrieval, provider = build_direct({"reach": "world", "asks_own_updates": True}, OwnUpdates(text=digest))
    result = orch.run("what's the latest?")
    assert result.kind == "answer" and result.text == digest
    assert result.exit_reason == "verified" and result.goal_verdict["met"] is True
    assert retrieval.update_reads == 1
    assert planner_calls(provider) == [] and not result.deep_results


def test_nothing_new_replies_with_the_consumers_plain_sentence():
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    orch, _, provider = build_direct({"reach": "inside", "asks_own_updates": True},
                                     OwnUpdates(text="Nothing new since you last looked.", nothing_new=True))
    result = orch.run("what's new?")
    assert result.text == "Nothing new since you last looked." and planner_calls(provider) == []


def test_judge_false_is_unchanged_and_does_not_read():
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    orch, retrieval, provider = build_direct({"reach": "inside", "asks_own_updates": False}, OwnUpdates(text="X"))
    result = orch.run("what's the latest?")
    assert retrieval.update_reads == 0 and result.text != "X" and planner_calls(provider)


def test_a_failed_read_falls_through_to_the_normal_planner_path():
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    for bad in (RuntimeError("down"), Observation(kind="error", error="x"), OwnUpdates(text="  ")):
        orch, retrieval, provider = build_direct({"reach": "inside", "asks_own_updates": True}, bad)
        result = orch.run("what's the latest?")
        assert retrieval.update_reads == 1 and planner_calls(provider), bad
        assert result.text != "  "


def test_own_updates_wins_over_a_turn_start_clarifying_question():
    """A short message the understanding step would end on a clarifying question is still answered from the updates."""
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    orch, retrieval, provider = build_direct({"reach": "inside", "asks_own_updates": True}, OwnUpdates(text="Two tasks finished."))
    orch.conversation_store = object()
    orch._needs_context_to_understand = lambda message: True
    orch._understand_input = lambda *a, **k: (_ for _ in ()).throw(AssertionError("understanding must not run"))
    result = orch.run("whats the latest", conv_id="c1")
    assert result.kind == "answer" and result.text == "Two tasks finished."
    assert retrieval.update_reads == 1 and planner_calls(provider) == []


def test_a_missing_verdict_skips_the_short_circuit_and_says_why(caplog):
    from quest_ai_runner.body.internal_context.interface import OwnUpdates
    orch, retrieval, provider = build_direct({"reach": "inside", "asks_own_updates": True}, OwnUpdates(text="X"))
    orch.reach_verdict = lambda message: None
    with caplog.at_level("INFO"):
        result = orch.run("whats the latest")
    assert retrieval.update_reads == 0 and result.text != "X"
    assert "short circuit skipped: no reach verdict" in caplog.text


def test_general_verdict_is_accepted_and_tells_the_planner_not_to_search_records():
    assert "general" in REACH_VERDICTS
    verdict = normalize_verdict({"reach": "general"})
    assert verdict == {"reach": "general", "covered_by": None}
    block = verdict_block(verdict)
    assert block.startswith(VERDICT_HEADING)
    assert "do not search their records" in block
    assert "web" not in block.lower()
    assert '{"web"' in verdict_block(verdict, web_configured=True)


def test_general_verdict_keeps_a_web_read(tmp_path=None):
    from quest_ai_runner.world.tools import tool_guards
    reads = [{"web": "a query"}]
    assert tool_guards.drop_web_reads_for_own_records({"reach": "general"}, reads) == (reads, [])

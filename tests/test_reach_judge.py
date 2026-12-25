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
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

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


# ---------------------------------------------------------------------------
# normalize_verdict
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# parse_judge_text
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# verdict_block
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# judge_prompt
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Orchestrator.reach_verdict
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Orchestrator._plan: the verdict actually reaches the prompt (or does not)
# ---------------------------------------------------------------------------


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


class WaitingAssembler:
    """A context assembler that records whether the judge had already started while it ran."""

    def __init__(self, provider: SlowJudgeProvider):
        self.provider = provider
        self.judge_running_during_assembly: Optional[bool] = None

    def assemble(self, message: str, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        self.judge_running_during_assembly = self.provider.judge_started.wait(timeout=2.0)
        return AssembledContext(context_view="")


# ---------------------------------------------------------------------------
# Orchestrator.peek_reach_verdict + gate_docs_fallback (2026-10-06 token-usage pass): a
# NON-BLOCKING reuse of an already-resolved reach verdict to gate the context assembler's
# keyword-grep corpus fallback for a turn that is not about this corpus at all.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# needs_records: the right answer depends on what the person stored (a cheap planner books or answers
# from the goals it can see and never opens the note that holds the constraint)
# ---------------------------------------------------------------------------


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


def planner_calls(provider):
    return [s for s in provider.schemas if s.get("name") != "reach"]


def test_general_verdict_keeps_a_web_read(tmp_path=None):
    from quest_ai_runner.world.tools import tool_guards
    reads = [{"web": "a query"}]
    assert tool_guards.drop_web_reads_for_own_records({"reach": "general"}, reads) == (reads, [])

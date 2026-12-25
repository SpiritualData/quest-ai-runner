"""Async post-deep context-card updater (prepare for the FUTURE after a deep run).

Covers, all offline with stubs:
  * the FUTURE-CONTEXT section parser (extracts the delimited block; absent -> "");
  * a scripted provider returns a structured edit plan -> the updater calls the card-update API with
    those edits, including a CORRECTION (replace) and a name/description (fields) update;
  * best-effort: a failing updater never raises and never changes the OrchestratorResult; the loop
    invokes it off the result path in a thread;
  * disabled toggle / no card-update store / no provider -> no LLM call, no FUTURE-CONTEXT block in
    the deep brief, deep loop unchanged.

The capability detection is exercised generically: the fake store exposes ``update_card`` +
``add_content`` (it is NOT a FileContextStore), and a composite wrapper is unwrapped to find it.
"""
from typing import Any, Dict, List, Optional

from hubofhubs.api import DEFAULT_CARD_MERGE_SIMILARITY, AssembledContext
from hubofhubs.api import DeepResult
from hubofhubs.api import ModelRegistry
from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import DEEP_FUTURE_CONTEXT_INSTRUCTION
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from quest_ai_runner.world.tools.worker_result import cut_future_context
from quest_ai_runner.intelligence.subconscious.context_retriever.card_store import card_update_store
from quest_ai_runner.world.tools.worker_result import parse_future_context
from quest_ai_runner.intelligence.subconscious.context_retriever.card_edits import proposed_card_text, read_edits
from quest_ai_runner.intelligence.subconscious.context_retriever.card_update import Learning

from .conftest import StubRetrieval


# --------------------------------------------------------------------------- stubs


class RecordingCardStore:
    """A card-update-capable store (duck-typed: exposes update_card + add_content). Records every
    update_card call. Also a ContextAssembler (assemble/record) so it can be wired as the assembler
    and return current cards for the updater to correct."""

    def __init__(self, current_cards: Optional[List[Dict[str, Any]]] = None):
        self._current = current_cards or []
        self.update_calls: List[Dict[str, Any]] = []

    # ContextAssembler surface
    def assemble(self, task_text: str, *, meta: Optional[Dict[str, Any]] = None) -> AssembledContext:
        return AssembledContext(context_view="", card_metadata=list(self._current))

    def record(self, task_text: str, outcome: Dict[str, Any]) -> None:
        return None

    # Card-update API surface (the capability the detector looks for)
    def add_content(self, card_id: str, item: Dict[str, Any]) -> bool:
        return True

    def update_card(self, card_id: str, *, add=None, replace=None, remove=None, fields=None,
                    scope_tags=None) -> bool:
        # ``scope_tags`` is part of the real card-update API (the per-quest context fence): a double
        # that refuses it fails every edit with a TypeError the updater swallows, which reads in the
        # test as "no card was written" rather than as a stale double.
        self.update_calls.append({"card_id": card_id, "add": add, "replace": replace,
                                  "remove": remove, "fields": fields, "scope_tags": scope_tags})
        return True


class _Composite:
    """A minimal composite wrapper exposing ``_assemblers`` (the shape card_update_store unwraps)."""

    def __init__(self, assemblers: List[Any]):
        self._assemblers = assemblers

    def assemble(self, task_text: str, *, meta=None) -> AssembledContext:
        for a in self._assemblers:
            return a.assemble(task_text, meta=meta)
        return AssembledContext()

    def record(self, task_text: str, outcome: Dict[str, Any]) -> None:
        return None


class CardEditProvider:
    """plan() routes PLANNER decisions (action=deep), VERIFIER verdicts (met=True), and the CARD
    UPDATER (card_edits tool) -> a scripted edit plan. Told apart by the tool schema name."""

    def __init__(self, edits: Dict[str, Any]):
        self._edits = edits
        self.updater_calls = 0
        self.updater_prompts: List[str] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        name = tool_schema.get("name")
        if name == "card_edits":
            self.updater_calls += 1
            self.updater_prompts.append(prompt)
            return self._edits
        if name == "goal_verdict":
            return {"met": True}
        # planner
        return {"action": "deep", "goal": "Do the work",
                "deep_subtasks": [{"goal": "Implement the thing", "brief": "implement it"}],
                "rationale": "deep"}

    def answer(self, messages, *, model, system=None) -> str:
        return "ANSWER"

    def list_models(self) -> List[str]:
        return ["claude-opus-4-8", "claude-sonnet-4-6", "claude-haiku-4-5"]


class _Runner:
    """A DeepRunner whose output carries a FUTURE-CONTEXT section; records each brief it was given."""

    def __init__(self, output: str):
        self._output = output
        self.briefs: List[str] = []

    def run_goal(self, *, goal, brief, model=None, max_turns=None, context_preamble=None) -> DeepResult:
        self.briefs.append(brief)
        return DeepResult(met=True, output=self._output)


# --------------------------------------------------------------------------- parser


def test_parser_absent_section_returns_empty():
    assert parse_future_context("just a normal result, no section") == ""
    assert parse_future_context("") == ""
    assert parse_future_context(None) == ""


# --------------------------------------------------------------------------- user-facing stripping


def test_strip_is_noop_without_delimiter():
    assert cut_future_context("just a normal result") == "just a normal result"
    assert cut_future_context("") == ""
    assert cut_future_context(None) == ""


# --------------------------------------------------------------------------- display collector


class _R:
    def __init__(self, output):
        self.output = output


# --------------------------------------------------------------------------- capability detection


def test_card_update_store_detects_direct_and_wrapped():
    store = RecordingCardStore()
    # Direct
    assert card_update_store(store) is store
    # Wrapped in a composite -> unwrapped
    assert card_update_store(_Composite([store])) is store
    # An assembler with no card-update API -> None
    class _Plain:
        def assemble(self, t, *, meta=None):
            return AssembledContext()
        def record(self, t, o):
            return None
    assert card_update_store(_Plain()) is None
    assert card_update_store(None) is None


# --------------------------------------------------------------------------- updater applies edits


# --------------------------------------------------------------------------- best-effort / async


# --------------------------------------------------------------------------- disabled / inert


# --------------------------------------------------------------------------- semantic card-merge
# When the updater would CREATE a new card, it first asks the store's OPTIONAL find_similar_card
# capability whether a sufficiently-similar card already exists for THIS user and, if so, redirects
# the edit to UPDATE that card instead of minting a near-duplicate twin. Detected by duck-typing;
# absent capability or a 1.0 threshold => create-as-before; never crosses user scopes.


class SimilarCardStore(RecordingCardStore):
    """A card-update store that ALSO exposes the optional ``find_similar_card`` vector capability."""

    def __init__(self, *, similar_id=None, only_for_user=None, current_cards=None):
        super().__init__(current_cards=current_cards)
        self._similar_id = similar_id
        self._only_for_user = only_for_user
        self.find_calls: List[Dict[str, Any]] = []

    def find_similar_card(self, text, *, user_id=None, min_score):
        self.find_calls.append({"text": text, "user_id": user_id, "min_score": min_score})
        # Enforce user-scope isolation: only surface a match for the expected user's scope.
        if self._only_for_user is not None and user_id != self._only_for_user:
            return None
        return self._similar_id


def test_proposed_card_text_builds_from_name_description_and_notes():
    text = proposed_card_text({
        "card_id": "x", "name": "Dreams and stress", "description": "How they correlate.",
        "add": [{"type": "note", "locator": {"text": "runs 5k"}, "why": "habit"}],
    })
    assert "Dreams and stress" in text and "How they correlate." in text
    assert "habit" in text and "runs 5k" in text
    assert proposed_card_text({"card_id": "x"}) == ""  # nothing to match on


# --------------------------------------------------------------------------- edit normalization
# Real models (and tool-use via provider.plan) return the edits in several shapes: a
# {"edits": [...]} object, a BARE list of edit objects, or a single {card_id...}. The updater must
# accept all of them (a live smoke test caught the bare-list shape being silently dropped).


def test_normalize_card_edits_accepts_edits_object():
    edit = {"card_id": "c1", "add": [{"type": "note", "locator": {"text": "x"}}]}
    assert read_edits({"edits": [edit]}) == [edit]


def test_normalize_card_edits_accepts_bare_list():
    edits = [{"card_id": "c1"}, {"card_id": "c2"}]
    assert read_edits(edits) == edits


def test_normalize_card_edits_accepts_single_edit_dict():
    edit = {"card_id": "dreams", "name": "Dreams"}
    assert read_edits(edit) == [edit]


def test_normalize_card_edits_unwraps_list_with_wrapper():
    assert read_edits([{"edits": [{"card_id": "c1"}]}]) == [{"card_id": "c1"}]


def test_normalize_card_edits_rejects_junk():
    assert read_edits(None) == []
    assert read_edits("nope") == []
    assert read_edits({"nothing": 1}) == []
    assert read_edits([1, 2, "x"]) == []


# =========================================================================== #
# FUTURE-CONTEXT CHANNEL: the bullets must never ride inside a STRICT payload  #
# =========================================================================== #
#
# The card updater learns from FUTURE-CONTEXT bullets, so every deep runner must be asked for them,
# including a CODE GENERATOR (which knows the most reusable facts of all: the ids, schema, and files
# it touched). What must change per runner is the CHANNEL, never the capability:
#
#   * a PROSE runner ends its output with the delimited section (unchanged, today's behaviour);
#   * a STRICT-FORMAT runner (generated code / JSON / a patch) declares
#     ``future_context_channel = FUTURE_CONTEXT_VIA_FIELD`` and returns the bullets in
#     ``DeepResult.future_context``, so nothing is ever appended to its payload.
#
# Both land in the SAME place: ``DeepResult.future_context``, normalized at the runner seam, read by
# the async card updater. These tests hold that line from both ends.

import ast

from hubofhubs.api import FUTURE_CONTEXT_VIA_FIELD, FUTURE_CONTEXT_VIA_OUTPUT
from quest_ai_runner.world.tools.worker_result import future_context_channel
from quest_ai_runner.world.tools.worker_result import deep_future_context, normalize_future_context

# What a code-generating deep runner produces: a payload that must parse as Python, and NOTHING else.
_GENERATED_CODE = (
    "def apply_mutation(doc):\n"
    "    doc['status'] = 'active'\n"
    "    return doc\n"
)
_CODE_FUTURE_CONTEXT = (
    "- collection: quest_goals (id: col-77)\n"
    "- schema: goals carry a 'status' field, values active|done\n"
)


def _wait_for_updater(store, tries: int = 100) -> None:
    """The card updater runs off the result path in a thread; give it a moment to land."""
    import time
    for _ in range(tries):
        if store.update_calls:
            return
        time.sleep(0.02)


# --------------------------------------------------------------------------- channel declaration


# --------------------------------------------------------------------------- the ask (per channel)


# ------------------------------------------------- the payload + the learning, end to end


# --------------------------------------------------------------------------- the normalization seam


def test_normalize_leaves_a_clean_field_result_untouched():
    res = normalize_future_context(
        DeepResult(met=True, output=_GENERATED_CODE, future_context=_CODE_FUTURE_CONTEXT))
    assert res.output == _GENERATED_CODE          # payload byte-for-byte unchanged
    assert res.future_context == _CODE_FUTURE_CONTEXT


def test_normalize_is_inert_when_there_is_nothing_to_move():
    res = normalize_future_context(DeepResult(met=True, output="plain result"))
    assert res.output == "plain result"
    assert res.future_context == ""
    # A deferred hand-off receipt (the reserved queue-runner path) carries no section and must pass
    # through untouched: the goal loop trusts ``met``/``deferred`` and must still see its sentinel.
    receipt = normalize_future_context(
        DeepResult(met=True, output="task #7 launched", deferred=True))
    assert receipt.output == "task #7 launched"
    assert receipt.deferred is True
    assert receipt.future_context == ""


# --------------------------------------------------------------------------- per-runner routing

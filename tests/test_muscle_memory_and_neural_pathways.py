"""Muscle Memory offers the practiced operation that fits a request; Neural Pathways reads ahead what similar earlier requests needed and records what a turn did.

Drives ``Orchestrator.run`` with a scripted planner and a small tool registry; nothing here calls a model or the network."""
import time

from hubofhubs.api import FilePathwayLog, PathwayLog, offer_note

from quest_ai_runner.body.muscle_memory.standard_operations import QuestPracticedOperations, RECALL_LABELED_EXAMPLES, practiced_operations_note, recall_arm
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig
from hubofhubs.api import ModelRegistry
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

from .conftest import StubProvider, StubRetrieval

ASK = "what's on my schedule tomorrow?"
SIMILAR = "what is on my schedule tomorrow"
ANSWER = {"action": "answer", "user_intent": "ask", "rationale": "done", "pending_read": []}
CALLED = []


def tool(name, mutates=False, ok=True, delay=0.0):
    def handler(args, ctx):
        CALLED.append((name, dict(args)))
        if delay:
            time.sleep(delay)
        if not ok:
            raise RuntimeError("boom")
        if name == "find_quest":      # a listing, as the real tool answers: a write runs only on a quest that was listed
            return ToolResult(ok=True, text="- q1: Fitness and running")
        return ToolResult(ok=True, text=f"{name} receipt for {args}")
    return ToolSpec(name=name, description="d", mutates=mutates, handler=handler)


def registry(*specs):
    return ToolRegistry(list(specs) or [tool("get_schedule"), tool("create_quest_goal", mutates=True), tool("list_quest_goals"), tool("find_quest")])


class MemoryLog:
    """An in-memory PathwayLog: entries as the file arm loads them."""

    def __init__(self, entries=(), raises=False):
        self.entries = list(entries)
        self.recorded = []
        self.raises = raises

    def load(self, scope):
        if self.raises:
            raise RuntimeError("load failed")
        return list(self.entries)

    def record(self, scope, entry):
        if self.raises:
            raise RuntimeError("record failed")
        self.recorded.append((scope, dict(entry)))


def earlier(request, steps, met=True, tags=()):
    return {"request": request, "steps": steps, "met": met, "age_days": 1.0, "scope_tags": list(tags)}


SCHEDULE_STEP = {"kind": "read", "name": "get_schedule", "args": {"day": "tomorrow"}}
HISTORY = [earlier("what is on my schedule tomorrow", [SCHEDULE_STEP]), earlier("what's on my schedule tomorrow", [SCHEDULE_STEP])]


def finish_recording(orch):
    thread = getattr(orch, "pathway_thread", None)
    if thread is not None:
        thread.join(timeout=5)


# ---- Muscle Memory ------------------------------------------------------------------------------------------------------------------------------------------

def test_the_note_names_get_schedule_and_its_call_for_a_schedule_question():
    note = practiced_operations_note(None, ["get_schedule", "find_quest"], ASK)
    assert "Practiced operations that fit this request (call directly; no discovery needed):" in note
    assert '"name": "get_schedule"' in note and "tool_calls" in note and "free gaps" in note


def test_an_unrelated_message_gets_no_note():
    assert practiced_operations_note(None, ["get_schedule", "find_quest", "list_quest_goals"], "write a haiku about autumn rain") == ""


def test_an_operation_whose_tool_is_not_in_the_registry_is_not_offered():
    assert practiced_operations_note(None, ["find_quest"], ASK) == ""
    names = [op["name"] for op in QuestPracticedOperations(None, ["get_schedule", "create_quest_goal"]).operations()]
    assert names == ["get_schedule", "place_goal_at_time"]


# ---- Muscle Memory: the labeled-examples mode, wording first, confirmed by a model ---------------------------------------------------------------------------

NO_CALL = ["get_schedule", "find_quest"]


def confirming(name, confidence=0.9):
    def ask(prompt):
        return '{"operation": "%s", "confidence": %s}' % (name, confidence)
    return ask


def raising_ask(prompt):
    raise RuntimeError("model down")


def one_candidate(operation="find_quest", score=0.6):
    def search(request, k):
        return [{"operation": operation, "example": "which project is this", "score": score}]
    return search


def raising_search(request, k):
    raise RuntimeError("store down")


def test_a_wording_hit_is_a_candidate_that_a_model_confirms_or_refuses():
    """Shared words only propose: "open" in a request about a morning also matches a goals operation, so the model decides in this mode too."""
    calls = []

    def confirm(name):
        def ask(prompt):
            calls.append(prompt)
            return '{"operation": "%s", "confidence": 0.95}' % name
        return ask
    assert [f["name"] for f in recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, confirm("get_schedule"), raising_search).recall(ASK, 3)] == ["get_schedule"]
    assert recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, confirm(""), raising_search).recall(ASK, 3) == []
    assert len(calls) == 2
    assert [f["name"] for f in recall_arm(None, NO_CALL, "wording").recall(ASK, 3)][:1] == ["get_schedule"]     # the default mode asks no model


def test_a_wording_miss_with_a_confirmed_candidate_offers_exactly_that_operation():
    arm = recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, confirming("find_quest"), one_candidate("find_quest"))
    fits = arm.recall("point me to my writing project", 3)
    assert [f["name"] for f in fits] == ["find_quest"]
    assert "confirmed by a model" in fits[0]["why"]
    note = offer_note(fits, call_label="Call")
    assert '"name": "find_quest"' in note


def test_a_wording_miss_with_the_model_saying_none_offers_nothing():
    arm = recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, confirming(""), one_candidate("find_quest"))
    assert arm.recall("point me to my writing project", 3) == []


def test_an_unreachable_store_offers_nothing():
    arm = recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, confirming("find_quest"), raising_search)
    assert arm.recall("point me to my writing project", 3) == []


def test_an_ask_that_raises_offers_nothing():
    arm = recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, raising_ask, one_candidate("find_quest"))
    assert arm.recall("point me to my writing project", 3) == []


def test_quest_ranks_its_operations_by_the_single_nearest_example_not_the_hub_default_vote():
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import QuestLabeledExamples
    hits = [{"operation": "get_schedule", "example": "a", "score": 0.9}, {"operation": "get_schedule", "example": "b", "score": 0.2},
            {"operation": "get_schedule", "example": "c", "score": 0.2},
            {"operation": "find_quest", "example": "d", "score": 0.7}, {"operation": "find_quest", "example": "e", "score": 0.7},
            {"operation": "find_quest", "example": "f", "score": 0.7}]
    arm = QuestLabeledExamples(None, ["get_schedule", "find_quest"], search=lambda request, k: hits)
    assert [row["name"] for row in arm.recall("anything", 2)] == ["get_schedule", "find_quest"]      # a vote of three would put find_quest first
    from hubofhubs.api import LabeledExamples
    hub_default = LabeledExamples(arm.declared, search=lambda request, k: hits)
    assert [row["name"] for row in hub_default.recall("anything", 2)] == ["find_quest", "get_schedule"]


def test_with_no_ask_the_labeled_examples_arm_is_never_consulted():
    arm = recall_arm(None, NO_CALL, RECALL_LABELED_EXAMPLES, None, one_candidate("find_quest"))
    assert isinstance(arm, QuestPracticedOperations)
    assert arm.recall("point me to my writing project", 3) == []


# ---- Neural Pathways: prefetch -------------------------------------------------------------------------------------------------------------------------------


# ---- Neural Pathways: turn end -------------------------------------------------------------------------------------------------------------------------------


# ---- The file arm (round-trip, scope fencing and the newest-kept behaviour are the hub's own test: ------------------------------------------------------
# ai-hub-of-hubs-structure/hubofhubs/intelligence/subconscious/neural_pathways/tests/test_file_pathway_log.py). Here only that QAR's re-export under
# quest_ai_runner.api / hubofhubs.api gives back the hub's own objects, satisfying the hub's PathwayLog protocol.

def test_the_re_exported_file_log_satisfies_pathwaylog(tmp_path):
    log = FilePathwayLog(str(tmp_path / "pathways"))
    assert isinstance(log, PathwayLog) and log.load("u1") == []
    log.record("u1", {"request": "r", "steps": [SCHEDULE_STEP], "met": True, "scope_tags": ["quest:a"]})
    loaded = log.load("u1")
    assert loaded and loaded[0]["steps"] == [SCHEDULE_STEP] and loaded[0]["scope_tags"] == ["quest:a"]


# ---- Labeled examples: the host-run sync that reports counts and reasons ----------------------------------------------------------------------------------

class FakeStore:
    """A tiny stand-in for the Qdrant client: one collection, scroll, upsert and delete."""
    def __init__(self, points=None):
        self.points = dict(points or {})

    def collection_exists(self, collection_name):
        return True

    def scroll(self, collection_name, limit, offset, with_payload, with_vectors):
        from types import SimpleNamespace
        return [SimpleNamespace(id=pid, payload=payload) for pid, payload in self.points.items()], None

    def upsert(self, collection_name, points):
        self.points.update({point.id: point.payload for point in points})

    def delete(self, collection_name, points_selector):
        for pid in points_selector:
            self.points.pop(pid, None)


def test_sync_examples_reports_what_it_added_removed_and_held():
    from quest_ai_runner.body.muscle_memory import labeled_examples_store as store
    operations = [{"name": "find_quest", "when": "find a quest", "examples": ["show me my quests"]}]
    fake = FakeStore({1: {"source": "declared"}, 2: {"source": "use"}})
    outcome = store.sync_examples(fake, "c", operations, lambda texts: [[0.0, 1.0] for _ in texts], 2)
    assert outcome and outcome.added == len(store.examples_of(operations)) and outcome.removed == 1 and outcome.held == 1
    again = store.sync_examples(fake, "c", operations, lambda texts: [[0.0, 1.0] for _ in texts], 2)
    assert again and again.added == 0 and again.removed == 0


def test_sync_declared_examples_says_why_it_could_not_sync(monkeypatch):
    from quest_ai_runner.body.muscle_memory import labeled_examples_store as store
    monkeypatch.setattr(store, "client_from_env", lambda cards_dir=None: None)
    result = store.sync_declared_examples()
    assert result["ok"] is False and result["reason"] and set(result) == {"ok", "added", "removed", "held", "collection", "reason"}
    monkeypatch.setattr(store, "client_from_env", lambda cards_dir=None: FakeStore())
    monkeypatch.setattr(store, "embedder_from_env", lambda: (None, 0, ""))
    assert store.sync_declared_examples()["ok"] is False


def test_the_declared_digest_changes_with_the_embedder(monkeypatch):
    from quest_ai_runner.body.muscle_memory import labeled_examples_store as store
    monkeypatch.setattr(store, "embedder_from_env", lambda: (lambda texts: [], 4, "one"))
    first = store.declared_examples_digest()
    monkeypatch.setattr(store, "embedder_from_env", lambda: (lambda texts: [], 4, "two"))
    assert store.declared_examples_digest() != first

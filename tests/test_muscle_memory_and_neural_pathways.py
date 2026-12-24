"""Muscle Memory offers the practiced operation that fits a request; Neural Pathways reads ahead what similar earlier requests needed and records what a turn did.

Drives ``Orchestrator.run`` with a scripted planner and a small tool registry; nothing here calls a model or the network."""
import time

from hubofhubs.api import FilePathwayLog, PathwayLog, offer_note

from quest_ai_runner.body.muscle_memory.standard_operations import QuestPracticedOperations, RECALL_LABELED_EXAMPLES, practiced_operations_note, recall_arm
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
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


def build(decisions, tools=None, **config):
    provider = StubProvider(decisions)
    config.setdefault("practiced_operations_direct", False)         # these tests are about the note and Neural Pathways; the direct path has its own test below
    config.setdefault("practiced_operations_recall", "wording")     # these turns use a scripted planner model, which cannot play the confirming model too
    cfg = OrchestratorConfig(**config)
    cfg.overseer = False
    orch = Orchestrator(retrieval=StubRetrieval(), provider=provider, registry=ModelRegistry(provider), config=cfg, tools=tools or registry())
    return orch, provider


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


def test_the_planner_is_given_the_note_before_its_first_step():
    orch, provider = build([ANSWER])
    orch.run(ASK)
    assert "Practiced operations that fit this request" in provider.plan_prompts[0]


def test_off_switch_and_an_empty_declaration_leave_the_planner_input_unchanged():
    on, provider_on = build([ANSWER])
    off, provider_off = build([ANSWER], muscle_memory_enabled=False)
    empty, provider_empty = build([ANSWER], practiced_operations=[])
    for orch in (on, off, empty):
        orch.run(ASK)
    assert "Practiced operations" not in provider_off.plan_prompts[0]
    assert provider_empty.plan_prompts[0] == provider_off.plan_prompts[0]
    assert provider_on.plan_prompts[0] != provider_off.plan_prompts[0]


def test_a_consumers_own_declaration_replaces_the_default():
    mine = [{"name": "water_plants", "when": "water the plants", "examples": ["water the plants"], "call": 'tool "water"', "response": "done", "read_only": False}]
    orch, provider = build([ANSWER], practiced_operations=mine)
    orch.run("please water the plants")
    assert "water_plants" in provider.plan_prompts[0]
    orch2, provider2 = build([ANSWER], practiced_operations=mine)
    orch2.run(ASK)
    assert "Practiced operations" not in provider2.plan_prompts[0]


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

def test_a_learned_read_tool_runs_before_the_first_plan_and_the_planner_sees_its_receipt():
    CALLED.clear()
    orch, provider = build([ANSWER], pathway_log=MemoryLog(HISTORY), muscle_memory_enabled=False)
    orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    assert CALLED == [("get_schedule", {"day": "tomorrow"})]
    assert "get_schedule receipt" in provider.plan_prompts[0] and "Fetched ahead" in provider.plan_prompts[0]


def test_one_earlier_request_is_not_enough():
    CALLED.clear()
    orch, _ = build([ANSWER], pathway_log=MemoryLog(HISTORY[:1]))
    orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    assert CALLED == []


def test_a_mutating_step_is_listed_never_run():
    CALLED.clear()
    write = {"kind": "tool", "name": "create_quest_goal", "args": {"title": "Stretch"}}
    poisoned = {"kind": "read", "name": "create_quest_goal", "args": {"title": "Stretch"}}
    history = [earlier("add a stretch goal tomorrow", [write, poisoned]), earlier("add a stretch goal for tomorrow", [write, poisoned])]
    orch, provider = build([ANSWER], pathway_log=MemoryLog(history))
    orch.run("add a stretch goal tomorrow please", context_meta={"pathway_scope": "u1"})
    assert CALLED == []
    assert "Similar requests usually went on to call" in provider.plan_prompts[0]


def test_the_direct_path_reads_the_quest_list_before_its_confirming_call_and_runs_no_write():
    """A read made before the model confirms an operation is acceptable only when it is read-only and cheap: the quest list is both (no model call)."""
    CALLED.clear()
    orch, _ = build([ANSWER], practiced_operations_direct=True)
    orch.run("add a stretch goal tomorrow please")
    assert CALLED == [("find_quest", {})]       # the one read; the write is never run before a model has confirmed the operation


def test_scope_tags_fence_what_is_learned():
    CALLED.clear()
    log = MemoryLog([earlier(h["request"], h["steps"], tags=["quest:a"]) for h in HISTORY])
    orch, _ = build([ANSWER], pathway_log=log)
    orch.run(SIMILAR, quest_id="b", context_meta={"pathway_scope": "u1", "scope_tags": ["quest:b"]})
    assert CALLED == []
    orch2, _ = build([ANSWER], pathway_log=log)
    orch2.run(SIMILAR, quest_id="a", context_meta={"pathway_scope": "u1", "scope_tags": ["quest:a"]})
    assert CALLED == [("get_schedule", {"day": "tomorrow"})]


def test_a_failing_step_is_skipped_and_the_turn_still_answers():
    CALLED.clear()
    orch, provider = build([ANSWER], tools=registry(tool("get_schedule", ok=False)), pathway_log=MemoryLog(HISTORY))
    res = orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    assert res.kind == "answer" and "Fetched ahead" not in provider.plan_prompts[0]


def test_a_slow_step_is_given_up_on_inside_the_budget():
    orch, provider = build([ANSWER], tools=registry(tool("get_schedule", delay=1.0)), pathway_log=MemoryLog(HISTORY), pathway_prefetch_seconds=0.05)
    started = time.monotonic()
    res = orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    assert res.kind == "answer" and "Fetched ahead" not in provider.plan_prompts[0] and time.monotonic() - started < 0.9


def test_no_log_or_the_switch_off_leaves_the_planner_input_byte_identical():
    base, provider_base = build([ANSWER], muscle_memory_enabled=False)
    base.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    for config in ({"pathway_log": MemoryLog(HISTORY), "neural_pathways_enabled": False}, {"pathway_log": None}):
        orch, provider = build([ANSWER], muscle_memory_enabled=False, **config)
        orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
        assert provider.plan_prompts[0] == provider_base.plan_prompts[0]


def test_a_turn_without_a_scope_does_nothing():
    CALLED.clear()
    orch, _ = build([ANSWER], pathway_log=MemoryLog(HISTORY))
    orch.run(SIMILAR)
    assert CALLED == []


# ---- Neural Pathways: turn end -------------------------------------------------------------------------------------------------------------------------------

def test_the_turn_records_the_steps_it_executed_and_that_it_met_its_goal():
    CALLED.clear()
    log = MemoryLog()
    call = {"action": "tool", "tool_calls": [{"name": "get_schedule", "args": {"day": "tomorrow"}}, {"name": "create_quest_goal", "args": {"title": "Stretch"}}],
            "user_intent": "act", "rationale": "go", "pending_read": []}
    orch, _ = build([call, {**ANSWER, "user_intent": "act"}], pathway_log=log)
    orch.run("add a stretch goal tomorrow and show my schedule", context_meta={"pathway_scope": "u1", "scope_tags": ["quest:q"]})
    finish_recording(orch)
    assert len(log.recorded) == 1
    scope, entry = log.recorded[0]
    assert scope == "u1" and entry["met"] is True and entry["scope_tags"] == ["quest:q"] and entry["request"].startswith("add a stretch goal")
    assert [(s["kind"], s["name"]) for s in entry["steps"]] == [("read", "get_schedule"), ("tool", "create_quest_goal")]
    assert entry["steps"][0]["args"] == {"day": "tomorrow"}


def test_a_turn_that_ran_nothing_is_not_recorded():
    log = MemoryLog()
    orch, _ = build([ANSWER], pathway_log=log)
    orch.run("hello there", context_meta={"pathway_scope": "u1"})
    finish_recording(orch)
    assert log.recorded == []


def test_a_prefetched_step_is_recorded_again_so_the_pathway_keeps_its_strength():
    log = MemoryLog(HISTORY)
    orch, _ = build([ANSWER], pathway_log=log)
    orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    finish_recording(orch)
    assert [s["name"] for s in log.recorded[0][1]["steps"]] == ["get_schedule"]


def test_a_log_that_raises_never_breaks_a_turn():
    log = MemoryLog(HISTORY, raises=True)
    orch, _ = build([ANSWER], pathway_log=log)
    res = orch.run(SIMILAR, context_meta={"pathway_scope": "u1"})
    finish_recording(orch)
    assert res.kind == "answer"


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

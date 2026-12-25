"""Neural Pathways at the turn: read ahead what similar earlier requests needed, and record what this turn did.

Role: QAR's arm of the hub's ``Pathing``. At the start of a person's turn it asks the hub's ``StrengthenedPaths`` (over the consumer's ``PathwayLog``, fenced by
the turn's ``scope_tags``) for the steps that at least two similar earlier requests took and that met their goal. What this module knows that the hub cannot:
the planner's own read specs, the turn's tool registry (which tool mutates, which is flow-owned), how a step actually runs (the orchestrator's own reads, or
``run_tool_calls``, the path the planner's ``tool`` action uses so its observation and settled signature look as if the planner had called it), the turn's
context objects (``rs``, ``gathered``, ``emit``) and the config switches. Everything else (which steps may run ahead, running them inside a budget, shaping the
record a finished turn writes, and recording it off the reply path) is the hub's ``read_ahead``, ``run_ahead``, ``entry_for`` and ``record_later``.
Env: ``QAR_NEURAL_PATHWAYS=0`` turns it off (read in ``body/configuration/cli_config.py``); no log wired means off and prompts unchanged.

Gathering ahead (``QAR_GATHER_AHEAD=1``, config ``gather_ahead_enabled``; needs Neural Pathways on, no log required): the hub's ``MatchedPaths`` is asked instead, with
Quest's labeled-examples search (``body/muscle_memory/labeled_examples_store.py``) over the declared operations and the turn's embedder over the log, so the read-only
operations nearest the request in MEANING (and the log's steps nearest in meaning) run in parallel before the first plan, through the same governed read path. A declared
read whose arguments the turn does not give (which quest) is filled only from what the turn knows (``ToolContext``: the pinned quest) or skipped, never guessed, and no model
call is added. What a declared read returned is marked ``fetched_ahead="declared"`` and is not recorded as a step the turn took (only what the planner itself used teaches).
"""
from __future__ import annotations

import concurrent.futures
import json
import logging
import threading
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from esoi import implementation
from hubofhubs.api import EVENT_READ, MatchedPaths, ProgressEvent, StrengthenedPaths, as_tag_list, entry_for, read_ahead, record_later, run_ahead

from quest_ai_runner.intelligence.mind.context_intake.planner_context import gathered_content
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import planner_note_observation, read_spec_key
from quest_ai_runner.body.configuration.orchestrator_constants import log as orchestrator_log
from quest_ai_runner.world.tools import dry_run_writes
from quest_ai_runner.world.tools.tools import ToolContext
from quest_ai_runner.world.tools.tools_status import DONE_STATUSES

log = logging.getLogger("quest_ai_runner.pathways")

#: The status words of a tool outcome that holds.
DONE_VALUES = {status.value for status in DONE_STATUSES}
#: The most steps run ahead for one turn.
MAX_PREFETCH = 3
#: How many learned steps one turn asks for.
PATHWAY_LIMIT = 4
#: The name a recorded planner read spec carries (a tool step carries the tool's own name).
READ_STEP = "read"


def scope_of(meta: Optional[Dict[str, Any]]) -> str:
    """Whose log the turn uses: ``pathway_scope`` (the consumer's user id), else the turn's ``user_id``; empty means none."""
    meta = meta or {}
    return str(meta.get("pathway_scope") or meta.get("user_id") or "").strip()


def active_log(orch: Any, rs: Any) -> Optional[Any]:
    """The pathway log in force for this turn, or None: a person's turn, a log wired, the switch on, and a scope (the consumer's user id) given."""
    cfg = orch.cfg
    log_port = getattr(cfg, "pathway_log", None)
    if log_port is None or not getattr(cfg, "neural_pathways_enabled", True) or not rs.message_is_user_turn:
        return None
    return log_port if scope_of(rs._ctx_meta) else None


def is_web_spec(spec: Dict[str, Any]) -> bool:
    return spec.get("web") is not None or bool(spec.get("web_page"))


def note_reads(rs: Any, specs: List[Dict[str, Any]], observations: List[Any]) -> None:
    """Remember the read specs that returned something, in order, for the turn-end record. Never raises."""
    try:
        kept = getattr(rs, "pathway_reads", None)
        if kept is None:
            kept = rs.pathway_reads = []
        if len(specs) != len(observations):
            return
        for spec, obs in zip(specs, observations):
            if isinstance(spec, dict) and isinstance(obs, dict) and obs.get("kind") != "error" and not obs.get("discovery") and not is_web_spec(spec):
                if read_spec_key(spec) not in [read_spec_key(s) for s in kept]:
                    kept.append(dict(spec))
    except Exception:  # noqa: BLE001
        pass


def is_read_only(orch: Any, step: Mapping[str, Any]) -> bool:
    """QAR's knowledge of what a learned step is: a planner read spec (``kind=read``, literal ``name="read"``, non-web), or a tool call recorded as
    ``kind=read`` whose tool exists in this turn's registry, does not mutate and is not flow-owned. A mutating step is never read-only."""
    if str(step.get("kind") or "") != "read":
        return False
    name, args = str(step.get("name") or ""), step.get("args")
    args = args if isinstance(args, dict) else {}
    if name == READ_STEP:
        return bool(args) and not is_web_spec(args)
    spec = orch.tools.get(name) if orch.tools is not None and name else None
    return spec is not None and not spec.mutates and not spec.flow_owned


def run_one_step(orch: Any, rs: Any, emit: Any, step: Mapping[str, Any]) -> Tuple[str, Dict[str, Any], Any]:
    """Runs one learned step for real: a planner read spec through the orchestrator's own reads, or a non-mutating tool call through ``run_tool_calls`` (so
    its observation and settled signature look as if the planner had called it). Raises when the step did not finish well, so the hub's ``run_ahead`` skips it."""
    name = str(step.get("name") or "")
    args = step.get("args") if isinstance(step.get("args"), dict) else {}
    if name == READ_STEP:
        observations = orch._do_reads([dict(args)], rs.guidance_selected_ids, rs.card_context)
        observation = observations[0] if observations else None
        if not isinstance(observation, dict) or observation.get("kind") == "error":
            raise RuntimeError("pathway read failed")
        return ("read", dict(args), observation)
    meta = rs._ctx_meta or {}
    call = {"name": name, "args": dict(args)}
    local: List[Dict[str, Any]] = []
    signatures: Dict[Any, Any] = {}
    orch.run_tool_calls([call], gathered=local, exec_record=rs.exec_record, tool_ok_signatures=signatures, emit=emit, steps=0,
                        ctx=ToolContext(quest_id=rs.quest_id, user_id=meta.get("user_id"), task_id=meta.get("task_id"), meta={**meta, "turn_asks": rs.turn_asks}),
                        evidence=lambda: orch.turn_evidence(rs), order_gate=None, trace=None)
    if not local or not all(str(entry.get("tool_status")) in DONE_VALUES for entry in local):
        raise RuntimeError("pathway tool call failed")
    return ("tool", call, (local, signatures))


embedded_texts: Dict[str, Any] = {}      # text -> vector, once per process: an earlier request in the log is embedded one time, never again
embedded_lock = threading.Lock()
DECLARED_STEP = "declared"


def cached_embed(embed: Any):
    """``embed`` that asks the real embedder only for texts this process has not embedded yet."""
    def run(texts: List[str]) -> List[Any]:
        with embedded_lock:
            missing = list(dict.fromkeys(text for text in texts if text not in embedded_texts))
        if missing:
            vectors = embed(missing)
            with embedded_lock:
                embedded_texts.update(zip(missing, vectors))
        with embedded_lock:
            return [embedded_texts[text] for text in texts]
    return run


def gather_ahead_active(orch: Any, rs: Any) -> bool:
    """True for a person's turn when Neural Pathways is on and gathering ahead is on (a log is not needed)."""
    cfg = orch.cfg
    return bool(rs.message_is_user_turn and getattr(cfg, "neural_pathways_enabled", True) and getattr(cfg, "gather_ahead_enabled", False) and orch.tools is not None)


def turn_operations(orch: Any) -> Sequence[Mapping[str, Any]]:
    """The operations this turn declares: the config's own, else Quest's standard declaration."""
    declared = getattr(orch.cfg, "practiced_operations", None)
    if declared:
        return declared
    from quest_ai_runner.body.muscle_memory import standard_operations as standard
    return standard.standard_operations() if hasattr(standard, "standard_operations") else standard.STANDARD_OPERATIONS


def declared_operations(orch: Any) -> List[Dict[str, Any]]:
    """The turn's declared operations in the shape ``MatchedPaths`` takes: ``name``, ``examples``, ``read_only`` (declared read-only AND no tool it uses mutates; an operation with a tool this turn's registry lacks is left out) and, for a read, its ``steps`` (one read per tool the operation uses, no arguments: the turn fills them later)."""
    operations = turn_operations(orch)
    out: List[Dict[str, Any]] = []
    for operation in operations:
        tools = list(dict.fromkeys(str(t) for t in (operation.get("tools") or [step.get("call") for step in operation.get("steps") or ()]) if t))
        specs = [orch.tools.get(t) for t in tools]
        if not tools or any(spec is None for spec in specs):
            continue     # an operation whose tool this turn does not have is not one of its operations (never taken for a write that is nearer)
        read_only = bool(operation.get("read_only")) and all(not spec.mutates and not spec.flow_owned for spec in specs)
        out.append({"name": str(operation.get("name") or ""), "examples": [str(e) for e in operation.get("examples") or ()], "read_only": read_only,
                    "steps": [{"kind": "read", "name": t, "args": {}} for t in tools] if read_only else []})
    return out


def declared_search(operations: Any):
    """Quest's labeled-examples vector search in the shape ``MatchedPaths`` takes (``label`` for the operation's name)."""
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import build_search
    inner = build_search(operations=operations)

    def search(request: str, k: int) -> List[Dict[str, Any]]:
        return [{"label": hit["operation"], "example": hit["example"], "score": hit["score"]} for hit in inner(request, k)]
    return search


def choose_steps(orch: Any, rs: Any, history: List[Mapping[str, Any]], scope_tags: List[str]) -> List[Mapping[str, Any]]:
    """The steps ``MatchedPaths`` offers for this turn's request, inside ``gather_ahead_search_seconds`` (embedding and search are network calls); none when late."""
    operations = turn_operations(orch)
    embed = None
    if history:
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import embedder_from_env
        raw = embedder_from_env()[0]
        embed = cached_embed(raw) if raw is not None else None

    def work() -> List[Mapping[str, Any]]:
        arm = MatchedPaths(history, scope_tags=scope_tags, search=declared_search(operations), embed=embed, declared=declared_operations(orch))
        return list(arm.pathway(rs.user_message, PATHWAY_LIMIT))

    pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        return pool.submit(work).result(timeout=float(getattr(orch.cfg, "gather_ahead_search_seconds", 3.0)))
    except Exception:  # noqa: BLE001 -- late or failed: nothing is gathered ahead
        return []
    finally:
        pool.shutdown(wait=False)


def known_quest(rs: Any) -> str:
    """The one quest the turn is about: the turn's own quest id, else the single quest the conversation is pinned to (``quest_ids`` of the turn's meta); empty when it
    is about none or about several."""
    pinned = [str(q) for q in ((rs._ctx_meta or {}).get("quest_ids") or []) if q]
    return str(rs.quest_id or "") or (pinned[0] if len(pinned) == 1 else "")


def confirmed_arguments(rs: Any, name: str) -> List[Dict[str, Any]]:
    """The arguments the direct path's one confirming call already filled for the tool ``name`` this turn (the operation was the right one, only the rest of the
    request went beyond it): ``rs.practiced_direct_outcome["calls"]``. Nothing when the direct path did not run or confirmed another operation. No model call."""
    outcome = getattr(rs, "practiced_direct_outcome", None)
    calls = outcome.get("calls") if isinstance(outcome, dict) else None
    return [dict(call["arguments"]) for call in calls or ()
            if isinstance(call, dict) and str(call.get("call") or "") == name and isinstance(call.get("arguments"), dict)]


def fill_declared(orch: Any, rs: Any, step: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """A declared read with the arguments the turn can give, one per call the direct path's confirming call filled for it (or one with none of those), or nothing
    when it needs an argument the turn does not have. Only what the turn already knows is given: the quest it is about (where the tool takes the turn's quest),
    the person, and the arguments the confirming call filled from the request (only parameters the tool has; the turn's own values win). A required argument
    nothing here supplies skips the read, never a guess."""
    name = str(step.get("name") or "")
    spec = orch.tools.get(name) if orch.tools is not None else None
    if spec is None:
        return []
    meta = rs._ctx_meta or {}
    known = {"quest_id": known_quest(rs), "user_id": str(meta.get("user_id") or ""), "task_id": str(meta.get("task_id") or "")}
    args: Dict[str, Any] = {}
    for arg, key in (spec.context_args or {}).items():
        value = known.get(key) or str(meta.get(key) or "")
        if not value:
            return []
        args[arg] = value
    props = spec.properties()
    filled: List[Dict[str, Any]] = []
    seen_calls = set()
    for stated in confirmed_arguments(rs, name) or [{}]:
        merged = {**{k: v for k, v in stated.items() if k in props and v not in (None, "")}, **args}
        key = json.dumps(merged, sort_keys=True, default=str)
        if key in seen_calls:
            continue
        seen_calls.add(key)
        given = set(merged) | set(spec.defaults or {})
        if any(str(p) not in given for p in (spec.parameters or {}).get("required", ())):
            continue
        filled.append({**step, "args": merged})
    return filled


def prefetch(orch: Any, rs: Any, gathered: List[Dict[str, Any]], emit: Any) -> None:
    """Run the learned reads before the first plan and add what they returned (and one note) to ``gathered``. Never raises, never fails the turn."""
    try:
        port = active_log(orch, rs)
        gather = gather_ahead_active(orch, rs)
        if port is None and not gather:
            return
        meta = rs._ctx_meta or {}
        history = port.load(scope_of(meta)) if port is not None else []
        tags = as_tag_list(meta.get("scope_tags"))
        if gather:
            learned = choose_steps(orch, rs, history, tags)
        else:
            learned = StrengthenedPaths(history, scope_tags=tags).pathway(rs.user_message, PATHWAY_LIMIT)
        if not learned:
            return
        ahead, listed_all = read_ahead(list(learned), MAX_PREFETCH, lambda step: is_read_only(orch, step))
        listed = [step for step in listed_all
                  if str(step.get("kind") or "") == "tool" and orch.tools is not None and orch.tools.get(str(step.get("name") or "")) is not None]
        ahead = [filled for step in ahead for filled in (fill_declared(orch, rs, step) if int(step.get("seen") or 0) == 0 else [step])][:MAX_PREFETCH]
        fetched: List[str] = []
        if ahead:
            fetched = apply_ahead(orch, rs, gathered, emit, ahead)
        if fetched:
            emit.emit(ProgressEvent(type=EVENT_READ, step=0, data={"reads": len(fetched), "sources": [], "locators": [ahead_locator(label) for label in fetched[:12]]}))
            gathered.append(planner_note_observation(
                "Fetched ahead because similar earlier requests, or the operations kept for requests like this one, needed it (already in what you were given, with these exact arguments; do not read it again, "
                "and call it again with other arguments only if this request needs different ones): " + "; ".join(fetched) + ".", "pathway_prefetch"))
        if listed:
            gathered.append(planner_note_observation(
                "Similar requests usually went on to call (not run for you; decide whether this request asks for it): "
                + "; ".join(f"{c['name']} {json.dumps(c['args'], default=str)[:200]}" for c in listed) + ".", "pathway_hint"))
    except Exception:  # noqa: BLE001 -- a supporting step: the turn goes on without it
        orchestrator_log.debug("pathway prefetch failed", exc_info=True)


def ahead_locator(label: str) -> str:
    """The locator of a read made ahead: a data operation reads ``operation(name)`` as the same read does inside the loop, anything else ``ahead:<what was read>``."""
    if label.startswith("read "):
        try:
            spec = json.loads(label[len("read "):])
        except ValueError:          # the label is cut at 200 characters
            spec = {}
        query = spec.get("query") if isinstance(spec.get("query"), dict) else {}
        operation = spec.get("operation") or query.get("operation")
        if operation:
            return f"operation({operation})"
    return f"ahead:{label}"[:100]


def apply_ahead(orch: Any, rs: Any, gathered: List[Dict[str, Any]], emit: Any, ahead: List[Mapping[str, Any]]) -> List[str]:
    """Runs ``ahead`` through the hub's ``run_ahead`` and folds what finished well into ``gathered``, in the order ``ahead`` offered them. Returns one label
    per step added."""
    budget = float(getattr(orch.cfg, "pathway_prefetch_seconds", 8.0))
    outcomes = run_ahead(ahead, lambda step: run_one_step(orch, rs, emit, step), budget_seconds=budget, max_workers=max(1, len(ahead)))
    labels: List[str] = []
    content_before = len(gathered_content(gathered))
    taken = 0
    for step, (kind, payload, result) in outcomes:
        declared = int(step.get("seen") or 0) == 0
        if kind == "read":
            spec, observation = payload, result
            gathered.append(observation)
            rs.executed_reads[read_spec_key(spec)] = (0, content_before + taken)
            taken += 1
            note_reads(rs, [spec], [observation])
            labels.append(f"read {json.dumps(spec, default=str)[:200]}")
        else:
            call = payload
            local, signatures = result
            for entry in local:
                entry["fetched_ahead"] = DECLARED_STEP if declared else True
            gathered.extend(local)
            rs.tool_ok_signatures.update(signatures)
            labels.append(f"{call['name']} {json.dumps(call['args'], default=str, sort_keys=True)[:200]}")
    return labels


def steps_of_turn(orch: Any, rs: Any, gathered: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The steps this turn executed: its read specs and non-mutating tool calls that returned ok, then the mutating tool calls that succeeded, deduplicated.
    QAR's own knowledge (the tool registry, which tool mutates): the hub's ``entry_for`` shapes the finished record from this list."""
    reads: List[Dict[str, Any]] = [{"kind": "read", "name": READ_STEP, "args": dict(spec)} for spec in getattr(rs, "pathway_reads", None) or []]
    writes: List[Dict[str, Any]] = []
    seen = set()
    for entry in gathered:
        call = entry.get("call")
        if not isinstance(call, dict) or str(entry.get("tool_status")) not in DONE_VALUES or entry.get("fetched_ahead") == DECLARED_STEP:
            continue
        name, args = str(call.get("name") or ""), call.get("args") if isinstance(call.get("args"), dict) else {}
        spec = orch.tools.get(name) if orch.tools is not None else None
        if spec is None:
            continue
        key = (name, json.dumps(args, sort_keys=True, default=str))
        if key in seen:
            continue
        seen.add(key)
        step = {"kind": "tool" if spec.mutates else "read", "name": name, "args": dict(args)}
        (writes if spec.mutates else reads).append(step)
    return reads + writes


def record_turn(orch: Any, rs: Any, res: Any, gathered: List[Dict[str, Any]]) -> None:
    """After the reply is built: build the finished turn's entry (the hub's ``entry_for``) and record it off the reply path (the hub's ``record_later``,
    single-flight: while the last one runs this turn's record is skipped, never queued). A turn that ran nothing, or whose result is not an answer, is not
    recorded. Never raises."""
    try:
        port = active_log(orch, rs)
        if port is None or getattr(res, "kind", None) != "answer" or dry_run_writes.active():     # a dry run stores nothing
            return
        steps = steps_of_turn(orch, rs, gathered)
        if not steps:
            return
        verdict = getattr(res, "goal_verdict", None)
        met = not (isinstance(verdict, dict) and verdict.get("met") is False)
        meta = rs._ctx_meta or {}
        scope = scope_of(meta)
        entry = entry_for(rs.user_message, steps, met, as_tag_list(meta.get("scope_tags")))
        previous = getattr(orch, "pathway_thread", None)
        started = record_later(port, scope, entry, previous=previous,
                               on_error=lambda error: orchestrator_log.debug("pathway record failed", exc_info=error))
        if started is not None or previous is None or not previous.is_alive():
            orch.pathway_thread = started     # keeps the still-running thread's reference when this turn was skipped (single-flight)
    except Exception:  # noqa: BLE001 -- recording never breaks a turn
        orchestrator_log.debug("pathway record failed", exc_info=True)


@implementation("offer-steps-that-similar-requests-needed", "quest_turn")
class QuestTurnPathways:
    """Quest's arm of the hub's ``Pathing``: composes the hub's ``StrengthenedPaths`` over the pathway log the host supplies, with no rule of its own. The
    turn glue above (``prefetch``, ``record_turn``) is what actually runs a learned step inside a Quest turn; this class is the declared entry so a caller
    of ``quest_ai_runner.run("offer-steps-that-similar-requests-needed", ...)`` reaches the same learning the turn uses."""
    REQUIRES = ()     # standard library plus the hub

    def __init__(self, history: Sequence[Mapping[str, Any]] = (), scope_tags: Sequence[str] = ()):
        self._impl = StrengthenedPaths(history, scope_tags=scope_tags)

    def pathway(self, request: str, limit: int = 4) -> Sequence[Mapping[str, Any]]:
        return self._impl.pathway(request, limit)

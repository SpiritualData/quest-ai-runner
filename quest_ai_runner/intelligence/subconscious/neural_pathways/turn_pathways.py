"""Neural Pathways at the turn: read ahead what similar earlier requests needed, and record what this turn did.

Role: QAR's arm of the hub's ``Pathing``. At the start of a person's turn it asks the hub's ``StrengthenedPaths`` (over the consumer's ``PathwayLog``, fenced by
the turn's ``scope_tags``) for the steps that at least two similar earlier requests took and that met their goal. The ``read`` steps run BEFORE the first plan, at
most ``MAX_PREFETCH`` of them, in parallel, inside one time budget, as a supporting step: a failing or slow step is skipped silently and never fails the turn. A
read step is a planner read spec (run through the orchestrator's own reads) or a tool that does not change anything (run through the same ``run_tool_calls`` path
the planner's ``tool`` action uses, so its observation and settled signature look as if the planner had called it); a tool that mutates is never run. The ``tool``
steps (mutating) are only listed to the planner in one note. At the end of the turn the steps it executed are recorded, off the reply path, single-flight.
Env: ``QAR_NEURAL_PATHWAYS=0`` turns it off (read in ``body/configuration/cli_config.py``); no log wired means off and prompts unchanged.
"""
from __future__ import annotations

import json
import threading
from concurrent.futures import wait
from typing import Any, Dict, List, Optional, Tuple

from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from hubofhubs.api import StrengthenedPaths, as_tag_list

from quest_ai_runner.intelligence.mind.context_intake.planner_context import gathered_content
from quest_ai_runner.intelligence.mind.delegation.orchestrator_capabilities import planner_note_observation, read_spec_key
from quest_ai_runner.intelligence.mind.orchestrator_constants import log
from quest_ai_runner.world.tools import dry_run_writes
from quest_ai_runner.world.tools.tools import ToolContext
from quest_ai_runner.world.tools.tools_status import DONE_STATUSES

#: The status words of a tool outcome that holds.
DONE_VALUES = {status.value for status in DONE_STATUSES}
#: The most steps run ahead for one turn.
MAX_PREFETCH = 3
#: How many learned steps one turn asks for.
PATHWAY_LIMIT = 4
#: The name a recorded planner read spec carries (a tool step carries the tool's own name).
READ_STEP = "read"
#: The request text kept with an entry.
REQUEST_CHARS = 500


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


def classify(orch: Any, steps: List[Dict[str, Any]]) -> Tuple[List[Tuple[str, Dict[str, Any]]], List[Dict[str, Any]]]:
    """Split the learned steps into what may run ahead (``("tool", call)`` or ``("read", spec)``, at most ``MAX_PREFETCH``) and the mutating tool steps to list."""
    ahead: List[Tuple[str, Dict[str, Any]]] = []
    listed: List[Dict[str, Any]] = []
    tools = orch.tools
    for step in steps:
        name, args = str(step.get("name") or ""), step.get("args")
        args = args if isinstance(args, dict) else {}
        spec = tools.get(name) if (tools is not None and name and name != READ_STEP) else None
        if step.get("kind") == "tool":
            if spec is not None:
                listed.append({"name": name, "args": args})
        elif step.get("kind") == "read" and len(ahead) < MAX_PREFETCH:
            if spec is not None and not spec.mutates and not spec.flow_owned:
                ahead.append(("tool", {"name": name, "args": dict(args)}))
            elif name == READ_STEP and args and not is_web_spec(args):
                ahead.append(("read", dict(args)))
    return ahead, listed


def prefetch(orch: Any, rs: Any, gathered: List[Dict[str, Any]], emit: Any) -> None:
    """Run the learned reads before the first plan and add what they returned (and one note) to ``gathered``. Never raises, never fails the turn."""
    try:
        port = active_log(orch, rs)
        if port is None:
            return
        meta = rs._ctx_meta or {}
        history = port.load(scope_of(meta))
        learned = StrengthenedPaths(history, scope_tags=as_tag_list(meta.get("scope_tags"))).pathway(rs.user_message, PATHWAY_LIMIT)
        if not learned:
            return
        ahead, listed = classify(orch, list(learned))
        fetched: List[str] = []
        if ahead:
            fetched = run_ahead(orch, rs, gathered, emit, ahead)
        if fetched:
            gathered.append(planner_note_observation(
                "Fetched ahead because similar earlier requests needed it (already in what you were given, with these exact arguments; do not read it again, "
                "and call it again with other arguments only if this request needs different ones): " + "; ".join(fetched) + ".", "pathway_prefetch"))
        if listed:
            gathered.append(planner_note_observation(
                "Similar requests usually went on to call (not run for you; decide whether this request asks for it): "
                + "; ".join(f"{c['name']} {json.dumps(c['args'], default=str)[:200]}" for c in listed) + ".", "pathway_hint"))
    except Exception:  # noqa: BLE001 -- a supporting step: the turn goes on without it
        log.debug("pathway prefetch failed", exc_info=True)


def run_ahead(orch: Any, rs: Any, gathered: List[Dict[str, Any]], emit: Any, ahead: List[Tuple[str, Dict[str, Any]]]) -> List[str]:
    """Run the steps in parallel within the budget; add the ones that finished well, in order. Returns one label per step added."""
    meta = rs._ctx_meta or {}
    budget = float(getattr(orch.cfg, "pathway_prefetch_seconds", 8.0))
    specs = [payload for kind, payload in ahead if kind == "read"]
    calls = [payload for kind, payload in ahead if kind == "tool"]

    def read_task() -> List[Any]:
        return orch._do_reads(specs, rs.guidance_selected_ids, rs.card_context)

    def tool_task(call: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], Dict[Any, Any]]:
        local: List[Dict[str, Any]] = []
        signatures: Dict[Any, Any] = {}
        orch.run_tool_calls([call], gathered=local, exec_record=rs.exec_record, tool_ok_signatures=signatures, emit=emit, steps=0,
                            ctx=ToolContext(quest_id=rs.quest_id, user_id=meta.get("user_id"), task_id=meta.get("task_id"), meta={**meta, "turn_asks": rs.turn_asks}),
                            evidence=lambda: orch.turn_evidence(rs), order_gate=None, trace=None)
        return local, signatures

    pool = ThreadPoolExecutor(max_workers=len(ahead))
    try:
        read_future = pool.submit(read_task) if specs else None
        tool_futures = [(call, pool.submit(tool_task, call)) for call in calls]
        wait([f for f in [read_future] + [f for _, f in tool_futures] if f is not None], timeout=budget)
    finally:
        pool.shutdown(wait=False)
    labels: List[str] = []
    if read_future is not None and read_future.done() and read_future.exception() is None:
        observations = read_future.result()
        if len(observations) == len(specs):
            content_before = len(gathered_content(gathered))
            taken = 0
            for spec, obs in zip(specs, observations):
                if isinstance(obs, dict) and obs.get("kind") != "error":
                    gathered.append(obs)
                    rs.executed_reads[read_spec_key(spec)] = (0, content_before + taken)
                    taken += 1
                    labels.append(f"read {json.dumps(spec, default=str)[:200]}")
            note_reads(rs, specs, observations)
    for call, future in tool_futures:
        if not future.done() or future.exception() is not None:
            continue
        local, signatures = future.result()
        if not local or not all(str(entry.get("tool_status")) in DONE_VALUES for entry in local):
            continue
        for entry in local:
            entry["fetched_ahead"] = True
        gathered.extend(local)
        rs.tool_ok_signatures.update(signatures)
        labels.append(f"{call['name']} {json.dumps(call['args'], default=str, sort_keys=True)[:200]}")
    return labels


def steps_of_turn(orch: Any, rs: Any, gathered: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The steps this turn executed: its read specs and non-mutating tool calls that returned ok, then the mutating tool calls that succeeded, deduplicated."""
    reads: List[Dict[str, Any]] = [{"kind": "read", "name": READ_STEP, "args": dict(spec)} for spec in getattr(rs, "pathway_reads", None) or []]
    writes: List[Dict[str, Any]] = []
    seen = set()
    for entry in gathered:
        call = entry.get("call")
        if not isinstance(call, dict) or str(entry.get("tool_status")) not in DONE_VALUES:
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
    """After the reply is built: record the turn's executed steps off the reply path (a short daemon thread, single-flight: while the last one runs this turn's
    record is skipped, never queued). A turn that ran nothing, or whose result is not an answer, is not recorded. Never raises."""
    try:
        port = active_log(orch, rs)
        if port is None or getattr(res, "kind", None) != "answer" or dry_run_writes.active():     # a dry run stores nothing
            return
        steps = steps_of_turn(orch, rs, gathered)
        if not steps:
            return
        previous = getattr(orch, "pathway_thread", None)
        if previous is not None and previous.is_alive():
            return
        verdict = getattr(res, "goal_verdict", None)
        met = not (isinstance(verdict, dict) and verdict.get("met") is False)
        meta = rs._ctx_meta or {}
        scope = scope_of(meta)
        entry = {"request": str(rs.user_message)[:REQUEST_CHARS], "steps": steps, "met": met, "scope_tags": as_tag_list(meta.get("scope_tags"))}

        def write() -> None:
            try:
                port.record(scope, entry)
            except Exception:  # noqa: BLE001
                log.debug("pathway record failed", exc_info=True)

        thread = threading.Thread(target=write, daemon=True, name="qar-pathway-record")
        orch.pathway_thread = thread
        thread.start()
    except Exception:  # noqa: BLE001 -- recording never breaks a turn
        log.debug("pathway record failed", exc_info=True)

"""Each ESOI solution a piece of WORK touches gets its own consideration, through the hub (QAR's wiring of hubofhubs ``find-relevant-solutions`` and
``pass-requests-through-every-relevant-solution``).

For a goal whose working folder holds ESOI records (an ``esoi.toml`` at or above it, or ``QAR_SPEC_ROOT``): the hub names the solutions the
goal concerns and forms each one's prompt from its own network of records with only the knowledge that bears on the goal; one cheap pass per
solution says what it needs, the target its own metric sets, the risks and any conflict with its recorded results; narrower passes judge each
scope above and each solution relying on it. The deep agent's brief then carries each touched solution's generated prompt and what its pass
found, so the worker reads that solution's memory before general knowledge.

After a milestone step (``after_milestone``), the milestone's own solution is not passed again: its finding is the measured step itself
(``milestone_progress.milestone_pass``), and only its scopes above and its dependents get passes, when the milestone's solution is in records this
lane can read. Everything here is bounded by a time limit and never raises: no records, no provider or a slow pass is an empty block.

Only work runs it: a deep run (``brief_block``, called where the turn's own decision has already sent the goal to a deep worker) and a
milestone step (``after_milestone``). A quick chat answer or lookup never does. It is gated (only solutions the records index scores at or
above the hub gate's threshold get a pass) and capped (one pass per selected solution, at most one parent pass, no dependent passes).
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Any, Callable, Dict, List, Mapping, Optional

from quest_ai_runner.intelligence.critical_thinking.esoi_application.application_answers import applications_for, needs_block

log = logging.getLogger("quest-ai-runner.solution-consideration")

TIMEOUT_SECONDS = 120.0      # a deep goal's consideration: the passes run in parallel, so this bounds the slowest level of passes
MILESTONE_SECONDS = 45.0     # after a milestone step the person is waiting for the reply: the scopes above get less time
PROMPT_CHARS = 12000         # each touched solution's generated prompt in the brief, cut at a line beyond this
TIER = "fast"                # the passes are many small calls: the cheap tier, resolved by the tier chooser


def ask_for(provider: Any, tier: str = TIER) -> Optional[Callable[[str], str]]:
    """A one-argument model call at ``tier``, or None with no provider."""
    if provider is None:
        return None
    from quest_ai_runner.consciousness.representatives.personas import _judge_model
    model = _judge_model(provider, tier)

    def ask(prompt: str) -> str:
        return provider.answer([{"role": "user", "content": prompt}], model=model) or ""
    return ask


def bounded(work: Callable[[], Any], seconds: float) -> Any:
    """``work()`` within ``seconds``, else None (the thread is left to finish on its own); an error is logged and is None."""
    box: Dict[str, Any] = {}

    def run() -> None:
        try:
            box["value"] = work()
        except Exception:      # noqa: BLE001  consideration never fails the goal it informs
            log.exception("solution consideration failed")
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    thread.join(seconds)
    return box.get("value")


ROW_TABLES = {"intents": "intent_id", "problems": "problem_id", "ideals": "ideal_id", "solutions": "solution_id",
              "implementations": "implementation_id", "metrics": "metric_id", "knowledge": "knowledge_id"}
QUEST_NETWORKS: Dict[str, Any] = {}


def cell(value: Any) -> str:
    return ";".join(str(v) for v in value) if isinstance(value, (list, tuple)) else ("" if value is None else str(value))


def quest_rows(tables: Mapping[str, Any]) -> Dict[str, List[Dict[str, str]]]:
    """The quest's specification records (``{table: {record id: row}}`` as Quest returns them) as the rows the hub's network reads."""
    rows: Dict[str, List[Dict[str, str]]] = {}
    for table, id_column in ROW_TABLES.items():
        held = tables.get(table) or {}
        items = held.items() if isinstance(held, Mapping) else [(str(r.get(id_column, "")), r) for r in held]
        rows[table] = [{**{k: cell(v) for k, v in dict(row).items()}, id_column: str(rid)} for rid, row in items]
    return {k: v for k, v in rows.items() if v}


def quest_network(quest_id: str, tables: Mapping[str, Any]) -> Any:
    """The hub's network of a quest's records, built from rows (no folder) and kept until the records change."""
    import hashlib
    import json as json_module
    from hubofhubs.api import SolutionNetwork
    rows = quest_rows(tables)
    key = quest_id + ":" + hashlib.sha256(json_module.dumps(rows, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:12]
    if key not in QUEST_NETWORKS:
        QUEST_NETWORKS.clear()
        QUEST_NETWORKS[key] = SolutionNetwork.from_rows(rows, name=f"quest {quest_id}")
    return QUEST_NETWORKS[key]


def cut(text: str, chars: int = PROMPT_CHARS) -> str:
    if len(text) <= chars:
        return text
    return text[:chars].rsplit("\n", 1)[0] + "\n(cut for length: read the rest with `esoi spec prompt <solution>`)"


def finding_lines(finding: Mapping[str, Any]) -> List[str]:
    target = finding.get("target") or {}
    lines = [f"- Needs: {finding.get('needs') or 'nothing from this goal'}"]
    if target.get("metric_id") or target.get("done_when"):
        lines.append(f"- Target from its own metric: {target.get('metric_id') or ''} {target.get('value') or ''}. Done when: {target.get('done_when') or ''}".rstrip())
    lines += [f"- Risk: {r}" for r in finding.get("risks") or []]
    lines += [f"- Conflict with its records: {c.get('record', '')}: {c.get('conflict') or c.get('says') or ''}" if isinstance(c, Mapping) else f"- Conflict: {c}"
              for c in finding.get("conflicts") or []]
    if finding.get("error"):
        lines.append(f"- Its pass did not answer: {finding['error']}")
    return lines


def render(briefs: Mapping[str, Any], considered: Mapping[str, Any], applied: Optional[Mapping[str, Any]] = None) -> str:
    """The brief block: each touched solution's generated prompt and its finding, then the scopes above, the dependents and what was cut."""
    findings = {f["solution_id"]: f for f in considered.get("findings") or []}
    parts = ["## Each ESOI solution this goal touches, with its own records\n"
             "Each solution below was given its own consideration. Read its records before general knowledge; a recorded result outranks a "
             "reputation. Hold the part of the work for a solution to that solution's own target."]
    for brief in briefs.get("solutions") or []:
        sid = brief["solution_id"]
        parts.append(f"### {brief.get('name') or sid} ({sid})\nWhat its own pass found:\n" + "\n".join(finding_lines(findings.get(sid, {})))
                     + "\n\nIts records:\n" + cut(str(brief.get("prompt") or "")))
    scopes = [f"- {p.get('name') or p['solution_id']} (level {p.get('level')}): combination affected {p.get('combination_effect')}; "
              f"{p.get('metric_update') or 'no metric update'}; {p.get('why') or ''}" for p in considered.get("parents") or []]
    if scopes:
        parts.append("### The scopes above\n" + "\n".join(scopes))
    relying = [f"- {d.get('name') or d['solution_id']} relies on {', '.join(d.get('relies_on') or [])}: still holds {d.get('still_holds')}. {d.get('why') or ''}"
               for d in considered.get("dependents") or []]
    if relying:
        parts.append("### Solutions relying on these\n" + "\n".join(relying))
    if considered.get("cut"):
        parts.append("### Not considered (cap)\n" + "\n".join(f"- {c['solution_id']}: {c['why']}" for c in considered["cut"]))
    return "\n\n" + "\n\n".join(parts) + "\n" + (needs_block(applied) if applied else "")


def propose_parameters(network: Any, applied: Mapping[str, Any]) -> None:
    """Gives each setting the person stated that no parameter takes the change that would make the solution take it (``parameter_change``), on its finding, for whoever does the work."""
    from hubofhubs.api import parameter_change
    for entry in applied.get("applications") or []:
        for finding in entry.get("findings") or []:
            if finding.get("said"):
                finding["change"] = parameter_change(dict(network.row(entry["solution_id"]), solution_id=entry["solution_id"]), finding["said"])


def consider(request: str, root: Any, ask: Callable[[str], str], found: Optional[List[Mapping[str, Any]]] = None,
             own_passes: Optional[Mapping[str, Callable[..., Mapping[str, Any]]]] = None,
             on_finding: Optional[Callable[[Mapping[str, Any], Mapping[str, Any]], Any]] = None,
             limits: Optional[Mapping[str, int]] = None, with_values: bool = False) -> Dict[str, Any]:
    """The hub's flow for one request over the records at ``root``: relevant solutions (or ``found``), their briefs, their passes.
    ``with_values`` also asks, per touched solution, for the Interface values the request leaves out (``applied``). ``on_finding(finding, brief)`` is called for each relevant solution as soon as its own pass returns, before the parent passes."""
    from hubofhubs.api import NetworkPasses, RecordsIndex, briefs, network_of
    records = root if hasattr(root, "classify") else str(root)
    solutions = list(found) if found is not None else list(RecordsIndex().relevant(request, records)["solutions"])
    if not solutions:
        return {}
    prepared = briefs(network_of(records), solutions, request)
    by_id = {b["solution_id"]: b for b in prepared.get("solutions") or []}
    hook = (lambda finding: on_finding(finding, by_id.get(finding["solution_id"], {}))) if on_finding is not None else None
    considered = dict(NetworkPasses(None).consider(request, prepared, own_passes=own_passes, ask=ask, on_finding=hook, limits=limits))
    out = {"briefs": prepared, "considered": considered}
    if with_values:      # what each touched solution's Interface still needs from the person, asked with its own Application Question
        try:
            out["applied"] = applications_for(request, prepared, considered, ask)
            propose_parameters(network_of(records), out["applied"])
        except Exception:      # noqa: BLE001  never fails the consideration
            log.exception("application values failed")
    return out


def chosen_for(request: str, root: Any, min_score: float = 0.0) -> List[Mapping[str, Any]]:
    """The solutions a work request gets passes for: those the records index (no model call) scores at or above the hub gate's threshold
    (``min_score``, else the hub's ``DEFAULT_MIN_SCORE``, fixed from its relevance cases), each with its nearest scope above only."""
    from hubofhubs.api import DEFAULT_MIN_SCORE, RecordsIndex, selected
    found = RecordsIndex().relevant(request, root if hasattr(root, "classify") else str(root), depth=1)["solutions"]
    return [{**f, "dependents": {}} for f in selected(found, float(min_score or DEFAULT_MIN_SCORE))]


#: How a worker settles a choice between designs: by the hub's Choose approaches by likelihood, so the choice has reasons a later outcome can correct.
DECISIONS = ("\n\n### If this work must choose between designs\nDo not pick one by impression. Write the question, the ideals, the rules the person settled, the facts you traced and two or more "
             "candidates to a JSON file, run `quest-ai-runner decide FILE`, and give the person the choice with its likelihood, what was ruled out and whether it was a tie.\n")

NEAREST_BELOW_GATE = 2      # the solutions named when none passes the gate


def touched_ids(request: str, working_dir: Optional[str]) -> List[str]:
    """The ids of the folder's recorded solutions a deep goal concerns (the same gated ranking the brief block uses, no model call), so what a run
    learns is kept under the solution it worked on. Never raises: [] when the folder holds no records or the ranking fails."""
    try:
        from quest_ai_runner.intelligence.critical_thinking.esoi_application.repo_specs import slice_root
        from quest_ai_runner.body.configuration.runtime_settings import core_settings
        root = slice_root(working_dir)
        if root is None:
            return []
        return [str(f["solution_id"]) for f in chosen_for(request, root, core_settings().solution_consideration_min_score)]
    except Exception:      # noqa: BLE001
        return []


def define_block(request: str, root: Any) -> str:
    """The short block for a deep goal whose folder holds records but no solution passing the gate: the nearest solutions below it (the same
    ranking, no model call) and the instruction to extend one or define a new solution in the folder's own records before the work."""
    from hubofhubs.api import RecordsIndex, network_of
    found = RecordsIndex().relevant(request, root if hasattr(root, "classify") else str(root), depth=1)["solutions"][:NEAREST_BELOW_GATE]
    network = network_of(root if hasattr(root, "classify") else str(root))
    lines = []
    for f in found:
        purpose = " ".join(str(network.row(str(f["solution_id"])).get("purpose") or "").split())
        lines.append(f"- {f.get('name') or f['solution_id']} ({f['solution_id']})" + (f": {purpose}" if purpose else ""))
    return ("\n\n## No recorded solution fits this goal closely\n"
            + ("The nearest solutions in this folder's records, each below the relevance gate:\n" + "\n".join(lines) + "\n" if lines else "")
            + "Before doing the work, either extend the nearest solution (add to its records what this goal needs) or define a new solution in this "
              "folder's own records: its problem, the solution with its approach and one milestone, its ideal and its metric. Then do the work under that solution.\n" + DECISIONS)


def brief_block(request: str, working_dir: Optional[str], provider: Any, status: Optional[Callable[[str], None]] = None,
                seconds: float = TIMEOUT_SECONDS, min_score: float = 0.0, on_specs: Optional[Callable[[List[str]], Any]] = None, kept: Any = None, path: str = "") -> str:
    """The block for a deep goal's brief: "" when the folder holds no ESOI records, there is no provider, or it ran out of time. When records exist
    but no solution passes the gate, a short block (``define_block``) names the nearest ones and tells the worker to extend one or define a new
    solution before the work. Capped: one pass per selected solution and at most one
    parent pass, no dependent passes. ``on_specs`` is given the solutions whose own pass said the goal concerns them (the model's judgment, not the ranking's), so the request can be
    related to them. ``kept`` (a store) and ``path`` (the task) keep each pass's answer, so a task that stopped and goes on does not pay for the same passes again. A failure is said (a warning once per process), never silent."""
    try:
        from quest_ai_runner.intelligence.critical_thinking.esoi_application.repo_specs import slice_root
        root = slice_root(working_dir)
        ask = ask_for(provider)
        if root is None or ask is None:
            return ""
        if kept is not None and path:
            from hubofhubs.api import KeptAsk
            ask = KeptAsk(ask, kept, path, TIER)
        from quest_ai_runner.body.configuration.runtime_settings import core_settings
        chosen = chosen_for(request, root, min_score or core_settings().solution_consideration_min_score)
        if not chosen:
            log.info("Solution consideration: gated, the goal concerns no solution above the threshold")
            return define_block(request, root)
        if status is not None:
            status("Reading what each part of the design this touches already knows.")
        got = bounded(lambda: consider(request, root, ask, chosen, limits={"depth": 1, "calls": len(chosen) + 1}, with_values=True), seconds)
        if got and on_specs is not None:
            on_specs([f["solution_id"] for f in got["considered"].get("findings") or [] if f.get("applies") is not False and not f.get("error")])
        return render(got["briefs"], got["considered"], got.get("applied")) + DECISIONS if got else ""
    except Exception as error:      # noqa: BLE001
        failed({}, error)
        return ""


def after_milestone(made: Any, cue: Any, request: str, provider: Any, seconds: float = MILESTONE_SECONDS) -> str:
    """Lines for the reply after a milestone step: the scopes above the milestone's solution and its dependents, judged with the measured step as
    that solution's own finding. "" when the milestone's solution is not in records this lane can read, or on any failure."""
    try:
        from hubofhubs.api import network_of
        from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_progress import milestone_pass
        from quest_ai_runner.intelligence.critical_thinking.esoi_application.repo_specs import slice_root
        root: Any = slice_root(getattr(cue, "working_dir", None))
        sid = str(getattr(cue, "rid", "") or "")
        ask = ask_for(provider)
        if root is None and getattr(cue, "tables", None):
            root = quest_network(str(getattr(cue, "quest_id", "") or ""), cue.tables)      # the quest's own records, as Quest holds them
        if root is None or not sid or ask is None:
            return ""
        network = network_of(root if hasattr(root, "classify") else str(root))
        if not network.has(sid):
            return ""
        finding = milestone_pass(made, cue, request)
        found = [{"solution_id": sid, "name": network.name(sid), "score": 0.0, "via": [], "chain": network.chain(sid), "dependents": network.dependents(sid)}]
        got = bounded(lambda: consider(request, root, ask, found, {sid: lambda req, brief: finding}, limits={"depth": 1, "calls": 2}), seconds)
        if not got:
            return ""
        considered = got["considered"]
        lines = [f"{p.get('name') or p['solution_id']}: {p.get('why') or ''}".strip() for p in considered.get("parents") or []
                 if p.get("combination_effect") or p.get("metric_update")]
        lines += [f"{d.get('name') or d['solution_id']} may no longer get what it relies on: {d.get('why') or ''}".strip()
                  for d in considered.get("dependents") or [] if d.get("still_holds") is False]
        return "\n".join(lines)
    except Exception:      # noqa: BLE001
        log.exception("after-milestone consideration failed")
        return ""


# -- chat turns --------------------------------------------------------------------------------------------------------------------

FAILURE_LOCK = threading.Lock()
FAILURES = {"count": 0, "said": False}      # considerations that failed in this process; the first is said as a warning


def failed(ctx_meta: Dict[str, Any], error: BaseException) -> None:
    """A consideration that failed is never silent: the turn's meta says so (``solution_consideration``), the process says it once as a
    warning (a missing library or records cannot fail quietly on every turn) and counts every failure after that."""
    with FAILURE_LOCK:
        FAILURES["count"] += 1
        first = not FAILURES["said"]
        FAILURES["said"] = True
    ctx_meta["solution_consideration"] = {"status": "failed", "error": f"{type(error).__name__}: {error}"[:300], "failures_in_process": FAILURES["count"]}
    if first:
        log.warning("Solution consideration failed and will be counted on every turn after this one: %s: %s", type(error).__name__, error, exc_info=error)
    else:
        log.info("Solution consideration failed (%d in this process): %s: %s", FAILURES["count"], type(error).__name__, error)

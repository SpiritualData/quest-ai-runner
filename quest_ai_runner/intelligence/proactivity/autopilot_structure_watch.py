"""Binds the hub's structure watch to an autopilot run: one small adapter from a quest's records to the hub's digest shape. The logic (digest, caps, the best-tier call, the repeat rule, the
route of each item through Judgment Calls) stays in the hub; this module only maps and files the proposals.

A quest's specification records are the hub's solutions, implementations and metrics, with a mark on each the AI wrote and no person edited, so a gap in the AI's own structure is
the AI's to close (the run's own brief picks it up) and is never asked of a person. A quest's goals are the hub's milestones (a goal's deadline is its target, a goal another waits on is in ``blocked_by``), its experiments and investigations map by field name, and the
quest's recent autopilot work is the runs. Every goal, experiment and investigation is a person's (no review mark), so an item about one is a PROPOSAL through the existing confirmation path (a decision request) and no
edit is ever applied: a person's goal is never renamed or re-described, and what a running experiment holds fixed is never reopened. The watch makes no call when nothing changed since the
last run, and none once the run is at the soft share of its ceilings. Standard library plus ``hubofhubs.api``."""
import logging
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

log = logging.getLogger(__name__)


def goals_of(listing: Mapping[str, Any]) -> List[Mapping[str, Any]]:
    return [g for group in (listing or {}).get("period_groups") or () for g in group.get("goals") or ()]


def structure_of(quest_id: str, outcome: str, goals: Sequence[Mapping[str, Any]], experiments: Sequence[Mapping[str, Any]], investigations: Sequence[Mapping[str, Any]],
                 runs: Sequence[Mapping[str, Any]], now: str, spec: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """The hub's structure input for one quest. ``spec`` is the quest's specification as Quest returns it. Only its AI-written, unedited records get a ``review`` mark, so the hub
    treats every other record as a person's. An abandoned goal is no
    milestone: the person dropped it, so it is never reported overdue and nothing waits on it (Joshua, 16 Nov 2026, declining a dropped goal raised again)."""
    milestones = [{"id": str(g.get("id")), "solution": str(g.get("spec_solution_id") or quest_id), "text": str(g.get("name") or ""), "met": bool(g.get("completed")), "target": str(g.get("deadline") or "")[:10],
                   "blocked_by": str(g.get("parent_goal_id") or "")} for g in goals if not g.get("abandoned")]
    exps = [{"experiment_id": str(e.get("id")), "status": str(e.get("status") or "running"), "reevaluate_time": str(e.get("reevaluate_time") or "")[:10], "held_fixed": str(e.get("held_fixed") or ""),
             "links": f"solution:{quest_id}", "name": str(e.get("name") or e.get("research_question") or "")} for e in experiments]
    invs = [{"investigation_id": str(i.get("id")), "status": "open" if not i.get("closed") else "superseded", "refresh_on": str(i.get("refresh_on") or "")[:10], "links": f"solution:{quest_id}",
             "question": str(i.get("question") or "")} for i in investigations]
    held = spec_tables(spec)
    out = {"intent": outcome or quest_id, "tables": {**held["tables"], "experiments": exps, "investigations": invs, "milestones": milestones},
           "results": [], "runs": list(runs), "now": now}
    return dict(out, review=held["review"]) if held["review"] else out


SPEC_TABLES = {"solution": ("solutions", "solution_id"), "implementation": ("implementations", "implementation_id"), "metric": ("metrics", "metric_id")}


def spec_tables(spec: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """The specification's stored solutions, implementations and metrics as the hub's tables, and ``review``: ``{table:id: "ai"}`` for each the AI wrote and no person edited or kept.
    A solution's metrics are the ones that name it, since Quest keeps that link on the metric."""
    tables: Dict[str, List[Dict[str, str]]] = {"solutions": [], "implementations": [], "metrics": []}
    review: Dict[str, str] = {}
    for record in (spec or {}).get("records") or []:
        table, key = SPEC_TABLES.get(str(record.get("type")), ("", ""))
        if not table or record.get("derived"):
            continue
        rid = str(record.get("recordId"))
        row = {name: ";".join(map(str, value)) if isinstance(value, (list, tuple)) else str(value) for name, value in (record.get("fields") or {}).items() if value not in (None, "")}
        tables[table].append({**row, key: rid})
        edited = any((meta or {}).get("editedByUser") for meta in (record.get("fieldMeta") or {}).values())
        if record.get("author") == "ai" and not edited and not record.get("kept"):
            review[f"{table}:{rid}"] = "ai"
    for row in tables["solutions"]:
        measuring = [m["metric_id"] for m in tables["metrics"] if row["solution_id"] in str(m.get("solution_ids") or "").split(";")]
        row["metric_ids"] = ";".join(dict.fromkeys([i for i in str(row.get("metric_ids") or "").split(";") if i] + measuring))
    return {"tables": tables, "review": review}


#: Steps on a specification record that the AI takes by itself, whoever wrote the record: they add to it or measure it, and never change what a person wrote. The run's own brief (``autopilot_esoi``) picks the
#: solution with no metric first, and which implementation is selected is the metric's call.
AI_STEPS = ("add-metric", "rerun-metric", "select-implementation")


def record_names(structure: Mapping[str, Any]) -> Dict[str, str]:
    """Record id to name for the specification records, so an ask names a solution the way the person knows it."""
    return {str(row[key]): str(row["name"]) for table, key in SPEC_TABLES.values() for row in structure["tables"].get(table) or () if row.get("name")}


def for_a_person(item: Mapping[str, Any]) -> bool:
    """Whether an item is asked of the quest's owner: not when the hub settled it without a person (``noted``, ``applied``), and not a step on a
    specification record that the AI takes by itself."""
    on_record = str(item.get("subject") or "").partition(":")[0] in {table for table, _ in SPEC_TABLES.values()}
    return item.get("route") not in ("noted", "applied") and not (on_record and str(item.get("step") or "") in AI_STEPS)


def raise_proposals(client: Any, quest_id: str, items: Sequence[Mapping[str, Any]], names: Optional[Mapping[str, str]] = None) -> int:
    """File each item as a decision request on the quest (the existing confirmation path); returns how many were filed. Never edits a record."""
    filed = 0
    items = [i for i in items if for_a_person(i) and not is_date_upkeep(i)]
    owner = quest_owner(client, quest_id) if items else ""
    if items and not owner:
        log.info("structure watch on %s: %d item(s) not filed, the quest names no owner who is a person to ask", quest_id, len(items))
        return 0
    titles = {**dict(names or {}), **goal_titles(client, quest_id)} if items else {}
    for item in items:
        summary = f"Structure needs attention ({item['severity']}): {item['what']} Why now: {item['why_now']} Risk: {item['risk']} Proposed: {item.get('step_text') or item['step']}"
        summary = readable(summary, titles)
        client.create_decision(summary[:900], quest_id=quest_id, assignee_user_id=owner, default_on_silence="hold",
                               dedupe_key=f"watch-the-structure:{quest_id}:{item['subject']}:{item['step']}")
        filed += 1
    return filed


RECORD_ID = re.compile(r"\b(?:goal|esr|quest|rep|team|note)_[0-9a-f]{8,}\b|\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")


def goal_titles(client: Any, quest_id: str) -> Dict[str, str]:
    """Goal id to title, for writing an ask a person can read; empty when the goals cannot be read."""
    try:
        return {str(g.get("id")): str(g.get("name") or "") for g in goals_of(client.list_quest_goals(quest_id)) if g.get("name")}
    except Exception:  # noqa: BLE001 - an unreadable list only costs the titles
        return {}


def readable(text: str, titles: Mapping[str, str]) -> str:
    """An ask names records by title, never by id (Joshua, 25 Nov 2026: "Please don't expect me to understand IDs"). A known goal id becomes its quoted
    title; any other record id is dropped, with the comma or bracket left around it."""
    def name(m: "re.Match") -> str:
        title = titles.get(m.group(0))
        return f'"{title}"' if title else ""
    out = RECORD_ID.sub(name, text)
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r",\s*(?=[,.;)])|\s+(?=[,.;)])", "", out)
    return re.sub(r"\s{2,}", " ", out).strip()


def is_date_upkeep(item: Mapping[str, Any]) -> bool:
    """A milestone past its date is the AI's to keep current, never the person's to replan: Joshua, 17 Nov 2026, "AI should maintain these dates on its
    own without asking me to replan them", and again 25 Nov 2026 on the 1,000 subscribers quest, where the same upkeep came back worded as "set one revised
    phase plan" and "close, re-date or drop". Such an item is not filed as an ask, whatever step name it carries."""
    if not str(item.get("subject") or "").startswith("milestones:"):
        return False
    if str(item.get("step") or "") in ("restrategize", "redate", "re-date"):
        return True
    said = " ".join(str(item.get(k) or "") for k in ("what", "why_now", "step_text")).lower()
    return any(w in said for w in ("has passed", "passed target", "target passed", "overdue", "re-date", "redate", "replan", "phase plan", "new date"))


def quest_owner(client: Any, quest_id: str) -> str:
    """The quest's first owner who is not this runner's own account, "" when none can be read. Quest refuses an ask with nobody to answer it, and an ask to the runner's own
    account reaches no person, so a proposal goes to the person who owns the quest or is not filed."""
    try:
        owners = [str(o) for o in ((client.get_quest(quest_id) or {}).get("owner_user_ids") or []) if o]
        own = str(client.own_user_id() or "") if hasattr(client, "own_user_id") else ""
    except Exception:      # noqa: BLE001 an unreadable quest means no owner is known
        return ""
    return next((o for o in owners if o != own), "")


def watch_quest(client: Any, quest_id: str, *, now: str, store: Any, ask: Optional[Callable[..., Any]], runs: Sequence[Mapping[str, Any]] = (), outcome: str = "",
                ceilings: Optional[Mapping[str, Any]] = None, dry_run: bool = False, off: bool = False) -> Mapping[str, Any]:
    """Run the hub's structure watch once over a quest and file its items as decision requests. Never raises; a dry run reads and files nothing."""
    from hubofhubs.api import BestTierCall, SeverityPolicy
    quiet = {"called": False, "items": [], "filed": 0, "reason": "off"}
    if dry_run or off:
        return quiet
    try:
        structure = structure_of(quest_id, outcome, goals_of(client.list_quest_goals(quest_id)), client.list_experiments(quest_id), investigations_of(client, quest_id), runs, now,
                                 client.get_spec("quest", quest_id) if hasattr(client, "get_spec") else None)
        result = dict(BestTierCall(ask=ask, store=store, judge=SeverityPolicy().decide, applier=None, ceilings=ceilings).watch(structure, now))
        result["filed"] = raise_proposals(client, quest_id, result["items"], record_names(structure))
        return result
    except Exception as error:      # noqa: BLE001 the watch never fails a run
        log.warning("structure watch on %s did not run: %s", quest_id, error)
        return dict(quiet, reason=f"failed: {type(error).__name__}")


def investigations_of(client: Any, quest_id: str) -> List[Mapping[str, Any]]:
    return client.list_investigations(quest_id) if hasattr(client, "list_investigations") else []


def provider_ask(provider: Any, call: str = "watch-the-structure") -> Callable[..., Mapping[str, Any]]:
    """The hub's ``ask(prompt, tier, cap)`` over the lane's own model provider: the model is the tier of the call's role in the hub's table (never a named model), and the reply carries
    the tokens and cost this one call used, read from the provider's per-thread counters (an absent counter reads as 0, and the hub then estimates from the text)."""
    from hubofhubs.api import ModelRegistry
    from quest_ai_runner.world.model_plumbing.spend import llm_budget

    def ask(prompt: str, tier: str, cap: int) -> Mapping[str, Any]:
        before = [float(getattr(provider, name, 0) or 0) for name in ("tokens_in", "tokens_out", "cost_usd")]
        registry = ModelRegistry(provider)
        model = registry.resolve_role(call)
        if tier == "best" and "best" not in registry.selected() and "best" not in registry._user_overrides:
            raise RuntimeError(f"no model is chosen for the best tier (the hub's public choice names none for this lane's providers, and none is pinned), so the structure watch does not run on {model}")
        with llm_budget.guard().role("watch-the-structure"):        # the hub's call guard lets this role, and no other automation, use the best tier
            text = provider.answer([{"role": "user", "content": prompt}], model=model) or ""
        after = [float(getattr(provider, name, 0) or 0) for name in ("tokens_in", "tokens_out", "cost_usd")]
        used = [max(a - b, 0.0) for a, b in zip(after, before)]
        log.info("structure watch call: tier %s, %d tokens in, %d out, cost %.4f", tier, used[0], used[1], used[2])
        return {"text": text, "tokens_in": int(used[0]), "tokens_out": int(used[1]), "cost_usd": used[2], "model": model}
    return ask


def build_structure_watch(client: Any, provider: Any, folder: str, *, enabled: bool = True, now: Optional[Callable[[], Any]] = None) -> Optional[Callable[[str, bool], Any]]:
    """The ``watch(quest_id, dry_run)`` an autopilot run is given, or None when the lane switched it off or holds no model provider. Each quest keeps its own record of the last
    watch under ``folder`` (so a quest whose records did not change since its last run makes no call); the watch never raises."""
    if not enabled or provider is None or client is None:
        return None
    from hubofhubs.api import RunStore
    from datetime import datetime, timezone
    ask, stores = provider_ask(provider), {}

    def watch(quest_id: str, dry_run: bool = False) -> Any:
        if dry_run:
            return None
        try:
            if quest_id not in stores:
                stores[quest_id] = RunStore(str(Path(folder) / quest_id) if folder else "")
            stamp = (now() if now else datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
            return watch_quest(client, quest_id, now=stamp, store=stores[quest_id], ask=ask)
        except Exception as error:      # noqa: BLE001 the watch never fails a run
            log.warning("structure watch on %s did not run: %s", quest_id, error)
            return None
    return watch

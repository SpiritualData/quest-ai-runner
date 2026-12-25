"""What the arms of an end-to-end case share: the world a case starts in, the record ``interface.py`` names, and the real ``send`` command."""
from assist_a_terminal_session import arms as terminal_arms
from end_to_end.world import World

PRIORITY = ("confirm", "clarify", "deep", "queue", "act", "web", "answer")


def handed_off(result):
    """True when the planner asked for deep work in an answer turn (answer + deferred hand-off) that nothing executed: the
    execution record holds a fact that neither succeeded nor failed (no deep runner stands in the offline world; a deployment's
    runner would queue it). A structured fact of the run, never a reading of the reply."""
    facts = getattr(getattr(result, "execution_record", None), "facts", None) or []
    return any(not f.succeeded and not f.failed for f in facts)


def fold(case, world, result):
    """The record of a finished turn: reply, writes, reads, web queries and the one route it took."""
    kind = getattr(result, "kind", "answer")
    exit_reason = getattr(result, "exit_reason", "") or ""
    tags = set()
    if world.asks or kind == "confirm" or exit_reason in ("confirm", "overseer_escalated_human", "parked"):
        tags.add("confirm")
    if exit_reason == "clarify":
        tags.add("clarify")
    if kind == "deep" or handed_off(result):
        tags.add("deep")
    if any(w["tool"] == "create_task" for w in world.writes):
        tags.add("queue")
    if any(w["tool"] != "create_task" for w in world.writes):
        tags.add("act")
    if world.web.queries:
        tags.add("web")
    text = getattr(result, "text", None) or getattr(result, "question", None) or ""
    route = next((t for t in PRIORITY if t in tags), "answer")
    return dict(reply=str(text), writes=list(world.writes), reads=[r["tool"] for r in world.reads], web=list(world.web.queries), asks=list(world.asks),
                route=route, exit_reason=exit_reason, kind=kind)


def new_world(case):
    spec = case.get("world") or {}
    return World(pinned=spec.get("pinned"), web=case.get("web"), docs=spec.get("docs"), docs_only=bool(spec.get("docs_only")),
                 science=bool(spec.get("science")), bulk=spec.get("bulk"), history=spec.get("history"),
                 jarvis_tools=bool(spec.get("jarvis_tools")), context_lines=spec.get("context_lines"), pages=spec.get("pages"), only_quests=spec.get("only_quests"))


def run_terminal(case, provider_factory):
    """The real ``send`` command; ``provider_factory`` is None for the no-model floor."""
    out = terminal_arms.run_ack({"request": case["message"], "create_task": "ok"}, provider_factory)
    return dict(reply=out["stdout"], writes=[], reads=[], web=[], route="terminal", terminal=out)

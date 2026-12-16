"""CURRENT: QAR's planner decides, and the route is read off its decision (``PlannerDerived``). Only the planning step runs: no answer, no tool, no deep run is ever executed.
Paid: one planning call per request; stage it with ``--sample N`` and ``--max-calls``.

On a private path case the arm is the chain the live turn has without the path-first call (``decide_path``: the practiced direct path with every changing step recorded and none made, the reach
judge, then the planner's first decision read by structure) over the end-to-end fixture world's tools, with no conversation context view: it names a path. The invented public cases get the route."""
PAID = True
import os

import offline_orchestrator
from end_to_end.world import World
from quest_ai_runner.intelligence.mind.planner.path_decision import decide_path
from quest_ai_runner.intelligence.mind.request_router.planner_derived import report_of
from hubofhubs.api import route_from_report


def build(meter):
    tier = os.environ.get("QAR_EVAL_MODEL", "haiku")
    orch = offline_orchestrator.build_offline_orchestrator(meter, planner_tier=tier)
    path_orch = []

    def path_of(args):
        if not path_orch:
            path_orch.append(offline_orchestrator.build_offline_orchestrator(meter, registry=World().registry, planner_tier=tier))
        context = args.get("context") or {}
        return decide_path(path_orch[0], args["request"], {"transcript": str(context.get("before") or ""), "context_view": ""})["path"]

    def route(kind, args):  # noqa: ARG001
        if "fold" in (args.get("context") or {}):
            return path_of(args)
        view = str((args.get("context") or {}).get("view") or "")
        return route_from_report(report_of(orch._plan(args["request"], "", view, [])))["route"]
    return route

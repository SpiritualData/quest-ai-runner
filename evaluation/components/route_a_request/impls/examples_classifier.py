"""ALTERNATIVE: Quest's arm of Route a Request that decides the path in one call (``quest_ai_runner.intelligence.mind.request_router.examples_path.ExamplesPath``): the hub's ``ExamplesClassifier``
over the labelled requests nearest in meaning (Voyage embeddings), the table of paths, where the message came from, the message before it and one cheap model call.

On a private path case it learns only from the other folds of the tagged set (``fold_arms.py``: five folds, a fixed hash, a case is never an example for itself or its fold) and names a path. On the
invented public cases it recalls from the invented starter set and names the route the path implies. Paid: one cheap call per request and the embeddings of the labelled set; stage it with ``--max-calls``."""
PAID = True
import offline_orchestrator
import os

from hubofhubs.api import RouteError
from quest_ai_runner.intelligence.mind.request_router.examples_path import ExamplesPath, ModelPlumbing

from route_a_request import fold_arms


def build(meter):
    plumbing = ModelPlumbing(offline_orchestrator.build_offline_orchestrator(meter, planner_tier=os.environ.get("QAR_EVAL_MODEL", "haiku")))
    starter = []

    def route(kind, args):  # noqa: ARG001
        context = args.get("context") or {}
        try:
            if "fold" in context:
                return ExamplesPath(plumbing, fold_arms.labelled_for(context["fold"])).route(args["request"], {"facts": context.get("facts"), "before": context.get("before")})["path"]
            if not starter:
                starter.append(ExamplesPath(plumbing))
            return starter[0].route(args["request"], context)["route"]
        except RouteError:
            return "error"
    return route

"""ALTERNATIVE: Quest's arm of Route a Request that decides the path with no model call (``quest_ai_runner.intelligence.mind.request_router.examples_path.NearestPath``): the paths of the labelled
requests nearest in meaning vote, each by its closeness.

On a private path case it votes over only the other folds of the tagged set (``fold_arms.py``) and names a path; on the invented public cases it votes over the invented starter set and names the
route the path implies. Paid in embeddings only (the labelled set and each request, Voyage); no model is called."""
PAID = True
from hubofhubs.api import RouteError
from quest_ai_runner.intelligence.mind.request_router.examples_path import NearestPath

from route_a_request import fold_arms


def build(meter):  # noqa: ARG001
    starter = []

    def route(kind, args):  # noqa: ARG001
        context = args.get("context") or {}
        try:
            if "fold" in context:
                return NearestPath(fold_arms.labelled_for(context["fold"])).route(args["request"], context)["path"]
            if not starter:
                starter.append(NearestPath())
            return starter[0].route(args["request"], context)["route"]
        except RouteError:
            return "error"
    return route

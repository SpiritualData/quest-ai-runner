"""ALTERNATIVE (the floor): the hub's always-information arm. Zero model calls: the bound the others have to beat. On a private path case the floor is the commonest path of the other folds
(``fold_arms.majority_path``), the same floor over the nine paths."""
from hubofhubs.api import MajorityFloor

from route_a_request import fold_arms


def build(meter):  # noqa: ARG001
    arm = MajorityFloor()

    def route(kind, args):  # noqa: ARG001
        context = args.get("context") or {}
        if "fold" in context:
            return fold_arms.majority_path(context["fold"])
        return arm.route(args["request"], context or None)["route"]
    return route

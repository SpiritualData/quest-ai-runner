"""Score one route-a-request case: does the arm say the route (information, act, draft or clarify) or the path (nine of them) the case expects?

One number: the share of requests routed to what they ask for, with the share per route beside it, and for the private sets (when present) their own counts. The cases are the invented
public requests of ``cases.json``, the private route-labelled set (``private_routes.py``) and the private path-tagged set (``private_paths.py``) when the machine holds them. No row, log or note
ever carries request text: a failure names the case id, what the arm said and what the case expects.

A path case (``kind`` is ``path``) is right when the path the arm names is the expected path, one of its also-needed paths or an adjudicated acceptable path. An arm that names only a route
(``planner_derived`` over the old four, ``single_classifier``, ``majority_floor``) is right on a path case when its route is the one the expected path or an accepted path implies
(``PATH_ROUTE``), a coarser bar than the nine paths ask: the row says ``route only`` so the two are never read as one. A team-chat message the chat's own gate stops before any arm (``gate`` is ``silent``) is taken as ``no_action`` for every arm."""
from route_a_request import private_paths, private_routes
import json
from pathlib import Path

from hubofhubs.api import PATHS, PATH_ROUTE

ROUTES = ("information", "act", "draft", "clarify")


def load_cases():
    here = Path(__file__).resolve().parent
    return json.loads((here / "cases.json").read_text(encoding="utf-8")) + private_routes.load_cases() + private_paths.load_cases()


def score_path_case(fn, case):
    context = case["args"]["context"]
    gated = context.get("gate") == "silent"
    got = "no_action" if gated else fn(case["kind"], case["args"])
    right = {case["expect"], *case.get("accept", [])}
    if got in PATHS:
        ok = got in right
        how = "path"
    else:
        ok = got in {PATH_ROUTE[path] for path in right}
        how = "route only"
    note = "" if ok else f"expected {case['expect']}"
    return dict(ok=ok, got=str(got), kind=case["expect"], source=case.get("source"), note=(note + ("" if how == "path" else f" ({how})")).strip(), fold=context.get("fold"), gated=gated)


def score_case(fn, case):
    if case["kind"] == "path":
        return score_path_case(fn, case)
    got = fn(case["kind"], case["args"])
    ok = got == case["expect"]
    return dict(ok=ok, got=str(got), kind=case["kind"], source=case.get("source") or "public", note="" if ok else f"expected {case['expect']}")


def aggregate(rows):
    out = {f"{kind}_passed": f"{sum(bool(r['ok']) for r in rows if r.get('kind') == kind)}/{sum(1 for r in rows if r.get('kind') == kind)}" for kind in ROUTES}
    private = [r for r in rows if r.get("source") == private_routes.SOURCE]
    out["private_passed"] = f"{sum(bool(r['ok']) for r in private)}/{len(private)}" if private else "private set absent"
    tagged = [r for r in rows if r.get("source") == private_paths.SOURCE]
    out["path_passed"] = f"{sum(bool(r['ok']) for r in tagged)}/{len(tagged)}" if tagged else "path set absent"
    if tagged:
        out["path_strict"] = f"{sum(r['got'] == r['kind'] for r in tagged)}/{len(tagged)}"
        out["path_gated"] = sum(bool(r.get('gated')) for r in tagged)
    return out

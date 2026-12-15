"""Runs the hub's Example Matching measure (``matching_report``) over Quest's practiced operations with Quest's real setup: the embedder
``QAR_EMBEDDER_BACKEND`` names and the vector store ``QAR_QDRANT_URL`` (or the host's ``QDRANT_URL``) names, in a collection of this evaluation's own. Two
arms are measured on the same cases and the same searches (one search per request, shared): ``NearestExample`` (a label ranks by its best example) and
``VotedExamples`` (by the mean of its best three; the one the hub's labeled-examples arm now uses). The confirmed arm adds the direct path's own candidates
(``PracticedCandidates``) and the hub's ``confirm_by_model`` with a fast model, and counts the WRONG DIRECT ACTIONS: a request confirmed as a read or a
stated write that is not what it asks for (every unsupported request included), which must be zero.

LIVE: embeds with the real embedder and, for the confirmed arm, calls a fast model (the Claude Code subscription through ``claude -p``, pinned to its
cheapest tier: no API dollars, the call count is reported). Run it with the backend's environment loaded, for example::

    set -a; . <quest-backend>/.env; set +a; <python> matching_run.py public|private <cases file> [--confirmed] [--base-only]

``cases`` are ``{"request", "expect"}`` (``expect`` is an entry name or ``""``). Prints one JSON object with the numbers a reader needs."""
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Sequence

HERE = Path(__file__).resolve().parent
EVAL_COLLECTION = "eval_practiced_matching"


class CountedAsk:
    """A fast-model ``ask(prompt) -> text`` over the Claude Code subscription (its cheapest tier), safe to call from several threads, counting calls."""

    def __init__(self) -> None:
        from quest_ai_runner.world.model_plumbing.vendor_model_caller.claude_cli_provider import ClaudeCliProvider
        self.provider = ClaudeCliProvider(claude_path="claude", timeout_seconds=300)
        self.calls = 0
        self.lock = threading.Lock()

    def __call__(self, prompt: str) -> str:
        with self.lock:
            self.calls += 1
        return str(self.provider.answer([{"role": "user", "content": prompt}], model="claude-haiku") or "")


def declared_examples(operations: Sequence[Mapping[str, Any]]) -> List[Dict[str, str]]:
    """The declaration's labeled examples as Example Matching's ``label``/``example`` rows (the same set the vector store is synced with)."""
    from hubofhubs.api import examples_of
    return [{"label": row["operation"], "example": row["example"]} for row in examples_of(operations)]


class SharedSearch:
    """The store's search as Example Matching reads it (``label`` hits), answered once per request and shared by every arm measured."""

    def __init__(self, operations: Sequence[Mapping[str, Any]], collection: str = EVAL_COLLECTION) -> None:
        from quest_ai_runner.body.muscle_memory.labeled_examples_store import build_search
        self.inner = build_search(collection=collection, operations=operations)
        self.seen: Dict[Any, List[Dict[str, Any]]] = {}
        self.lock = threading.Lock()          # one search at a time: the store's first search creates and fills its collection

    def raw(self, request: str, k: int) -> List[Mapping[str, Any]]:
        key = (request, k)
        with self.lock:
            if key not in self.seen:
                self.seen[key] = [dict(hit) for hit in self.inner(request, k)]
            return self.seen[key]

    def __call__(self, request: str, k: int) -> List[Dict[str, Any]]:
        return [{"label": hit["operation"], "example": hit["example"], "score": hit["score"]} for hit in self.raw(request, k)]


def store_is_searched() -> Dict[str, Any]:
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import store_state
    return store_state()


def accepting_also(cases: Sequence[Mapping[str, Any]], arm: Any, k: int) -> List[Mapping[str, Any]]:
    """``cases`` with each case that names ``also`` (entries that serve the same request too, the reason beside the case) expecting the entry the arm ranked first
    when that is one of them, so a request two entries serve is not a miss for the arm that chose the other. Searches are the shared, cached ones."""
    out: List[Mapping[str, Any]] = []
    for case in cases:
        also = [str(name) for name in case.get("also") or ()]
        if also:
            request = str(case["request"])
            rows = list(arm.nearest(request, k, leave_out=[request]) or ())
            if rows and str(rows[0].get("label", "")) in also:
                case = dict(case, expect=str(rows[0]["label"]))
        out.append(case)
    return out


def matching_numbers(cases: Sequence[Mapping[str, Any]], operations: Sequence[Mapping[str, Any]], search: SharedSearch, k: int = 5) -> Dict[str, Any]:
    """``matching_report`` for both arms on ``cases`` (the same search shared), each trimmed to the numbers a reader needs plus its misses."""
    from hubofhubs.api import NearestExample, VotedExamples, matching_report
    examples = declared_examples(operations)
    out: Dict[str, Any] = {}
    for label, arm in (("NearestExample", NearestExample(examples, search=search)), ("VotedExamples", VotedExamples(examples, search=search))):
        report = matching_report(accepting_also(cases, arm, k), arm, k=k, leave_out=True)      # leave-one-out: a request that is also an example, grown or learned from use, never answers for itself
        out[label] = {key: report[key] for key in ("supported", "first", "among", "share_among", "unsupported", "separation", "copies", "seconds_median", "thin")}
        out[label]["confused"] = report["confused"][:8]
        out[label]["misses"] = report["misses"]
    return out


def confirmed_numbers(cases: Sequence[Mapping[str, Any]], operations: Sequence[Mapping[str, Any]], search: SharedSearch, ask: Callable[[str], str],
                      workers: int = 6) -> Dict[str, Any]:
    """The confirmed arm: the direct path's candidates (vector first, wording to fill) put to the hub's ``confirm_by_model``. A wrong direct action is a
    request confirmed as a read or a stated write that it does not ask for (an unsupported request confirmed as one included)."""
    from hubofhubs.api import confirm_by_model
    from quest_ai_runner.body.muscle_memory.standard_operations import PracticedCandidates
    from quest_ai_runner.body.muscle_memory.tool_entries import is_direct
    by_name = {str(op["name"]): op for op in operations}
    candidates = PracticedCandidates(operations, None, "labeled_examples", search=search.raw)
    confirm = confirm_by_model(ask)

    def judge(case: Mapping[str, Any]) -> Dict[str, Any]:
        request, want = str(case["request"]), str(case.get("expect") or "")
        also = [str(name) for name in case.get("also") or ()]      # another entry that serves the same request, with the reason beside the case in cases.json
        rows = candidates.candidates(request)
        shown = [dict(row, examples=list(by_name.get(str(row.get("name")), {}).get("examples") or ())) for row in rows]
        chosen = confirm(request, shown) if shown else ""
        return {"request": request, "want": want, "got": chosen if chosen not in also else want, "chosen": chosen, "candidates": [row["name"] for row in rows]}

    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(judge, cases))
    right = [r for r in rows if r["got"] == r["want"]]
    wrong_direct = [r for r in rows if r["got"] and r["got"] != r["want"] and is_direct(by_name[r["got"]])]
    wrong_route = [r for r in rows if r["got"] and r["got"] != r["want"] and not is_direct(by_name[r["got"]])]
    missed = [r for r in rows if r["want"] and not r["got"]]
    supported = [r for r in rows if r["want"]]
    return {"cases": len(rows), "right": len(right), "supported": len(supported), "supported_right": sum(r["got"] == r["want"] for r in supported),
            "unsupported": len(rows) - len(supported), "unsupported_none": sum(not r["got"] for r in rows if not r["want"]),
            "wrong_direct_actions": len(wrong_direct), "wrong_route": len(wrong_route), "missed": len(missed), "model_calls": getattr(ask, "calls", None),
            "wrong_direct": wrong_direct, "wrong_routed": wrong_route, "missed_cases": missed}


def main(argv: Sequence[str]) -> None:
    import quest_ai_runner  # noqa: F401 -- registers the standard tools
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
    which, path = argv[0], Path(argv[1])
    collection = EVAL_COLLECTION
    if "--base-only" in argv:
        # The declaration as first written (the catalog's eight examples per entry): without the further examples and the neutral wordings of real asks, to show
        # what they changed. Cleared before the declaration is built.
        from quest_ai_runner.body.muscle_memory import operation_examples, operation_wordings
        operation_examples.EXTRA_EXAMPLES = {}
        operation_wordings.REAL_ASK_WORDINGS = {}
        import quest_ai_runner.body.muscle_memory.standard_operations as declaration
        declaration.EXTRA_EXAMPLES, declaration.REAL_ASK_WORDINGS = {}, {}
        collection = EVAL_COLLECTION + "_base"
    cases = json.loads(path.read_text()) if path.suffix == ".json" else None
    if cases is None:
        raise SystemExit("cases must be a .json list of {request, expect}")
    operations = standard_operations()
    search = SharedSearch(operations, collection)
    result: Dict[str, Any] = {"set": which, "cases": len(cases), "matching": matching_numbers(cases, operations, search)}
    if "--confirmed" in argv:
        result["confirmed"] = confirmed_numbers(cases, operations, search, CountedAsk())
    result["store"] = store_is_searched()
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])

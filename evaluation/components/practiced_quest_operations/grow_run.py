"""Grows Quest's practiced-operation examples from the mistakes the evaluation shows, with the hub's ``improve_examples`` (leave-one-out, so a request is never
matched against itself), and measures the result on sets the loop never saw.

* development set: the supported and unsupported public cases of ``cases.json``; the loop reads its misses, so its figures say how far the loop can go;
* held-out set: ``heldout_cases.json`` (``build_heldout.py``), measured only before the loop and after its last round, never shown to it;
* private real asks (optional third argument, a file kept outside this repository): measured before and after as counts only; their text is never printed.

LIVE: the real embedder ``QAR_EMBEDDER_BACKEND`` names (the same callable that embeds a request in production, one role for examples and requests) with every
text embedded once, kept in a cache file between runs; one fast-model call per miss (the Claude Code subscription, so no API dollars). The ranking is run
in memory (``embedded_search``) so the vector store is not churned; the final examples reach the store through its own sync the next time it is searched
(``matching_run.py`` does so). Writes ``grown_examples.json`` (beside ``operation_catalog.py``). Run with the backend's environment and no API key for the model::

    set -a; . <quest-backend>/.env; set +a; env -u ANTHROPIC_API_KEY <python> grow_run.py <cache file> <result file> [<private cases file>] [--rounds N] [--target X]

Prints a short JSON summary and writes the full result (misses included) to ``<result file>``."""
import json
import sys
import threading
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
BATCH = 64


class CachedEmbed:
    """The real embedder with every text embedded once: ``embed(texts)`` answers from the cache file and calls the embedder only for texts it has not seen."""

    def __init__(self, raw, path: Path) -> None:
        self.raw, self.path, self.lock = raw, path, threading.Lock()
        self.vectors: Dict[str, List[float]] = json.loads(path.read_text()) if path.exists() else {}
        self.embedded = 0          # texts that reached the vendor in this run

    def embed(self, texts: Sequence[str]) -> List[List[float]]:
        with self.lock:
            missing = list(dict.fromkeys(text for text in texts if text not in self.vectors))
            for start in range(0, len(missing), BATCH):
                part = missing[start:start + BATCH]
                self.vectors.update(zip(part, [list(map(float, v)) for v in self.raw(part)]))
                self.embedded += len(part)
            if missing:
                self.path.write_text(json.dumps(self.vectors))
            return [self.vectors[text] for text in texts]


def matrix_search(examples: Sequence[Mapping[str, str]], embed):
    """The hub's ``embedded_search`` over a numpy matrix (the same cosine, clamped to 0..1, the same ``leave_out``), because the growing loop searches a few
    thousand examples for a few thousand requests and the pure-Python search would take an hour. In-memory only: the vector store is not touched."""
    import numpy as np
    from hubofhubs.body.example_matching.matching_report import normalised
    rows = [{"label": str(e["label"]), "example": str(e["example"])} for e in examples]
    matrix = np.array(embed([row["example"] for row in rows]), dtype=np.float32)
    matrix /= np.maximum(np.linalg.norm(matrix, axis=1, keepdims=True), 1e-12)
    keys = [normalised(row["example"]) for row in rows]

    def search(request: str, k: int, leave_out: Sequence[str] = ()) -> List[Dict[str, Any]]:
        query = np.array(embed([request])[0], dtype=np.float32)
        norm = float(np.linalg.norm(query))
        scores = np.clip(matrix @ (query / norm), 0.0, 1.0) if norm else np.zeros(len(rows))
        skip = {normalised(text) for text in leave_out}
        order = np.argsort(-scores, kind="stable")
        out = []
        for index in order:
            if keys[index] in skip:
                continue
            out.append(dict(rows[index], score=float(scores[index])))
            if len(out) >= k:
                break
        return out

    search.accepts_leave_out = True  # type: ignore[attr-defined]
    return search


def per_entry(examples: Sequence[Mapping[str, str]], names: Sequence[str]) -> Dict[str, int]:
    counts = Counter(row["label"] for row in examples)
    sizes = sorted(counts.get(name, 0) for name in names)
    return {"min": sizes[0], "median": sizes[len(sizes) // 2], "max": sizes[-1], "total": sum(sizes)}


def numbers(report: Mapping[str, Any]) -> Dict[str, Any]:
    return {key: report[key] for key in ("supported", "first", "among", "share_among", "unsupported", "separation", "copies")}


def main(argv: Sequence[str]) -> None:
    import quest_ai_runner  # noqa: F401 -- registers the standard tools
    from hubofhubs.api import NearestExample, VotedExamples, improve_examples, matching_report
    from matching_run import CountedAsk, declared_examples
    from build_cases import load_cases, plain
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import embedder_from_env
    from quest_ai_runner.body.muscle_memory.operation_catalog import grown_examples
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations

    args = [a for a in argv if not a.startswith("--")]
    flags_with_value = ("--rounds", "--target")
    rounds = int(argv[argv.index("--rounds") + 1]) if "--rounds" in argv else 3
    target = float(argv[argv.index("--target") + 1]) if "--target" in argv else 0.98
    for flag in ("--rounds", "--target"):
        if flag in argv:
            args.remove(argv[argv.index(flag) + 1])
    cache_path, result_path = Path(args[0]), Path(args[1])
    private = json.loads(Path(args[2]).read_text()) if len(args) > 2 else []
    raw, _size, _id = embedder_from_env()
    if raw is None:
        raise SystemExit("no embedder: QAR_EMBEDDER_BACKEND and its key must be in the environment")
    cached = CachedEmbed(raw, cache_path)
    ask = CountedAsk()
    operations = standard_operations()
    names = [str(op["name"]) for op in operations]
    labels = [{"label": str(op["name"]), "what": str(op["when"])} for op in operations]
    previous = {name: set(words) for name, words in grown_examples().items()}
    resume = "--continue" in argv      # keep the wordings already grown and grow further from them (the file is rewritten with the old and the new)
    start = [row for row in declared_examples(operations) if resume or row["example"] not in previous.get(row["label"], ())]     # the set before any growing
    dev, heldout = load_cases(), json.loads((HERE / "heldout_cases.json").read_text())
    cached.embed([row["example"] for row in start] + [str(c["request"]) for c in dev + heldout + private])      # every text at once, so one call serves a batch
    make = lambda examples: NearestExample(examples, search=matrix_search(examples, cached.embed))      # noqa: E731
    make_voted = lambda examples: VotedExamples(examples, search=matrix_search(examples, cached.embed))      # noqa: E731

    def measure(examples):
        out = {}
        for label, cases in (("heldout", heldout), ("private", private)):
            if cases:
                nearest = matching_report(cases, make(examples), k=5, leave_out=True)
                out[label] = dict(numbers(nearest), voted_among=matching_report(cases, make_voted(examples), k=5, leave_out=True)["among"])
                out[label + "_misses"] = [dict(m, example="") for m in nearest["misses"]] if label == "private" else nearest["misses"]
        return out

    before = measure(start)
    result = improve_examples(dev, labels, start, make, ask, rounds=rounds, target=target, k=5)
    # a grown wording equal to a held-out or private request is dropped (it would make the later measure a copy); the loop never saw those sets
    forbidden = {plain(case["request"]) for case in list(heldout) + list(private)}
    final = [row for row in result["examples"] if plain(row["example"]) not in forbidden or row in start]
    dropped = len(result["examples"]) - len(final)
    added = [row for row in result["added"] if plain(row["example"]) not in forbidden]
    grown: Dict[str, List[Dict[str, str]]] = {}
    if resume:
        rows = json.loads((Path(quest_ai_runner.__file__).resolve().parent / "body/muscle_memory/grown_examples.json").read_text())
        grown = {name: list(words) for name, words in rows.items()}
    for row in added:
        grown.setdefault(row["label"], []).append({"wording": row["example"], "source": row["source"]})
    (Path(quest_ai_runner.__file__).resolve().parent / "body/muscle_memory/grown_examples.json").write_text(json.dumps(grown, indent=1, ensure_ascii=False) + "\n")
    after = measure(final)
    last = matching_report(dev, make(final), k=5, leave_out=True)
    voted_final = matching_report(dev, make_voted(final), k=5, leave_out=True)
    full = {"rounds": [{k: v for k, v in r.items() if k != "report"} for r in result["rounds"]], "stopped": result["stopped"], "dropped_for_heldout_or_private": dropped,
            "dev_final": numbers(last), "dev_final_voted": numbers(voted_final), "dev_misses": last["misses"], "dev_confused": last["confused"][:15],
            "before": before, "after": after, "examples_before": per_entry(start, names), "examples_after": per_entry(final, names),
            "added": len(added), "model_calls": ask.calls, "texts_embedded": cached.embedded}
    result_path.write_text(json.dumps(full, indent=1))
    brief = {key: full[key] for key in ("stopped", "model_calls", "texts_embedded", "added", "examples_before", "examples_after", "dev_final", "dev_final_voted")}
    brief["rounds"] = [{k: v for k, v in r.items() if k != "per_label"} | {"per_label": r["per_label"]} for r in full["rounds"]]
    brief["heldout"] = {"before": before.get("heldout"), "after": after.get("heldout")}
    brief["private"] = {"before": before.get("private"), "after": after.get("private")}
    print(json.dumps(brief, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])

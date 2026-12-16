"""The labelled requests a path arm learns from, one set per fold, for the cross-validated private path cases (``private_paths.py``).

A case of fold ``f`` may be shown only the examples of the other folds, so a request is never an example for itself or for its own fold. Every text is embedded once for the whole run (the
embedder is cached by text), and each fold's ``LabelledPaths`` is built once. No text leaves the process: nothing here writes a file or a log line."""
from hubofhubs.api import LabelledPaths

from route_a_request import private_paths

_folds = {}
_vectors = {}


def embedder():
    """The deployment's document embedder, cached by text for this process."""
    from quest_ai_runner.body.internal_context.card_store.qdrant_embedders import make_voyage_embedder
    base = make_voyage_embedder(input_type="document")

    def embed(texts):
        missing = [t for t in dict.fromkeys(texts) if t not in _vectors]
        for start in range(0, len(missing), 64):
            batch = missing[start:start + 64]
            _vectors.update(zip(batch, base(batch)))
        return [_vectors[t] for t in texts]
    return embed


def labelled_for(fold):
    """The ``LabelledPaths`` of every example outside ``fold``."""
    if fold not in _folds:
        _folds[fold] = LabelledPaths(private_paths.examples_for(fold), embedder())
    return _folds[fold]


def majority_path(fold):
    """The commonest label outside ``fold``: what a model-free floor says for a case of that fold."""
    counts = {}
    for example in private_paths.examples_for(fold):
        counts[example["label"]] = counts.get(example["label"], 0) + 1
    return max(sorted(counts), key=lambda label: counts[label]) if counts else "direct_reply"

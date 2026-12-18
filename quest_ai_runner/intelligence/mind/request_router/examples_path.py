"""Quest's arm of Route a Request that decides the path in one call: the hub's ``ExamplesClassifier`` over labelled requests the deployment supplies.

Role: ``decide_path`` used to let several judges decide in turn (the task detector, the practiced matcher, the reach judge, the planner), and a prompt edit to any one of them moved the path
only within run noise. This arm decides once. It recalls the labelled requests nearest in meaning to the message (Voyage embeddings through the hub's embedded search), shows them with the table
of paths, where the message came from and the message before it, and one cheap call names the path. The labelled requests are the deployment's own (``QAR_PATH_EXAMPLES_FILE``, one JSON object per
line: ``label`` a path name, ``example`` the request, optional ``context`` the card text shown for it); without that file a small invented starter set in ``path_examples.jsonl`` is used.
Nothing here names a person or an organisation, and a deployment's real requests never enter this repository.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import struct
import threading
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import ExamplesClassifier, LabelledPaths, NearestVote, answer_with_reasoning

from quest_ai_runner.body.internal_context.card_store.qdrant_embedders import make_voyage_embedder

STARTER = Path(__file__).with_name("path_examples.jsonl")
NEAREST = 8

_labelled: Dict[str, LabelledPaths] = {}
_lock = threading.Lock()


def examples_file() -> Path:
    """The labelled requests in use: the deployment's own file when ``QAR_PATH_EXAMPLES_FILE`` names one, else the invented starter set."""
    named = (os.getenv("QAR_PATH_EXAMPLES_FILE") or "").strip()
    return Path(named) if named else STARTER


def read_examples(path: Path) -> List[Dict[str, Any]]:
    """One labelled request per line; a blank line is skipped, a line that is not a JSON object raises."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


class StableEmbedder:
    """An embedder that gives one text one vector for good. The same texts embedded in two batches came back with cosines that differ by about 0.002 (Voyage, measured 2026-12-17),
    enough to reorder near-equal neighbours and so to change the labelled requests a prompt shows, and with them the path. A vector is kept per (embedder id, text hash): in memory,
    and in the sqlite file ``cache_file`` when one is named (vectors only, never the text). ``embed`` is the embedder handed in; ``name`` says which embedder made the vectors."""

    def __init__(self, embed: Callable[[List[str]], Sequence[Sequence[float]]], name: str, cache_file: Optional[Path] = None) -> None:
        self.embed, self.name, self.lock = embed, name, threading.Lock()
        self.memory: Dict[str, List[float]] = {}
        self.db: Optional[sqlite3.Connection] = None
        if cache_file is not None:
            self.db = sqlite3.connect(str(cache_file), check_same_thread=False)
            self.db.execute("CREATE TABLE IF NOT EXISTS vectors (key TEXT PRIMARY KEY, dims INTEGER, blob BLOB)")
            self.db.commit()

    def key(self, text: str) -> str:
        return hashlib.sha256(f"{self.name}\n{text}".encode("utf-8")).hexdigest()

    def stored(self, key: str) -> Optional[List[float]]:
        if key in self.memory:
            return self.memory[key]
        row = self.db.execute("SELECT dims, blob FROM vectors WHERE key = ?", (key,)).fetchone() if self.db is not None else None
        if row is None:
            return None
        vector = list(struct.unpack(f"<{row[0]}d", row[1]))
        self.memory[key] = vector
        return vector

    def __call__(self, texts: List[str]) -> List[List[float]]:
        with self.lock:
            keys = [self.key(t) for t in texts]
            missing = list(dict.fromkeys(t for t, k in zip(texts, keys) if self.stored(k) is None))
            if missing:
                for text, vector in zip(missing, self.embed(missing)):
                    vector = [float(x) for x in vector]
                    self.memory[self.key(text)] = vector
                    if self.db is not None:
                        self.db.execute("INSERT OR REPLACE INTO vectors VALUES (?, ?, ?)", (self.key(text), len(vector), struct.pack(f"<{len(vector)}d", *vector)))
                if self.db is not None:
                    self.db.commit()
            return [list(self.memory[k]) for k in keys]


def stable_voyage_embedder(cache_file: Optional[Path] = None) -> StableEmbedder:
    """The Voyage document embedder behind a ``StableEmbedder``; ``cache_file`` keeps the vectors across processes."""
    from quest_ai_runner.body.internal_context.card_store.qdrant_embedders import voyage_embedder_id
    return StableEmbedder(make_voyage_embedder(input_type="document"), voyage_embedder_id(), cache_file)


def labelled_paths(path: Optional[Path] = None) -> LabelledPaths:
    """The labelled requests of ``path`` (default: ``examples_file()``), embedded once per process and file, with vectors kept next to a deployment's own file (``<file>.vectors.sqlite``;
    the starter set stays in memory) so a restart recalls the same neighbours."""
    where = path or examples_file()
    key = str(where)
    with _lock:
        if key not in _labelled:
            kept = None if where == STARTER else Path(f"{where}.vectors.sqlite")
            _labelled[key] = LabelledPaths(read_examples(where), stable_voyage_embedder(kept))
        return _labelled[key]


STEP = "route"      # the call's role: a provider that declares ``step`` can pin the model and a temperature of 0 for a decision, and run it without the chat persona or the clock
SYSTEM = "You choose the cheapest path that fully serves a request. Reply with JSON only."


class ModelPlumbing:
    """The hub's model plumbing seat over a turn's own provider: ``ask(prompt, tier)`` is one call at the named tier, never a hard-coded model. The call is a decision, so it names its
    ``STEP`` and carries its own short system prompt: the same request must get the same path, which a persona, a live clock or a fallback to another model would not give."""

    def __init__(self, orch: Any) -> None:
        self.orch = orch

    def ask(self, prompt: str, tier: str = "cheap") -> str:
        model = self.orch.registry.resolve_tier("fast" if tier == "cheap" else tier)
        provider = self.orch.get_provider_for_model(model)
        return str(answer_with_reasoning(provider, [{"role": "user", "content": prompt}], model=model, step=STEP, system=SYSTEM) or "")


def facts_of(context: Mapping[str, Any]) -> str:
    return str(context.get("facts") or "")


@implementation("route-a-request", "examples_classifier")
class ExamplesPath(ExamplesClassifier):
    """One call over the nearest labelled requests: the arm ``decide_path`` uses when it is the selected implementation of Route a Request."""
    REQUIRES = ()     # the model it is handed
    PAID = True       # one model call per request
    DECIDES_PATH = True      # it names the turn's path in one call, so a live typed turn asks it first (``route_to_documentation``)

    def __init__(self, plumbing: Any, labelled: Optional[LabelledPaths] = None, k: int = NEAREST) -> None:
        super().__init__(plumbing, labelled if labelled is not None else labelled_paths(), k=k)


@implementation("route-a-request", "nearest_vote")
class NearestPath(NearestVote):
    """The vote of the nearest labelled requests, with no model call."""
    REQUIRES = ()
    PAID = False
    DECIDES_PATH = True      # it names the turn's path in one step, so a live typed turn asks it first

    def __init__(self, labelled: Optional[LabelledPaths] = None, k: int = NEAREST) -> None:
        super().__init__(labelled if labelled is not None else labelled_paths(), k=k)

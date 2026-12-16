"""Quest's arm of Route a Request that decides the path in one call: the hub's ``ExamplesClassifier`` over labelled requests the deployment supplies.

Role: ``decide_path`` used to let several judges decide in turn (the task detector, the practiced matcher, the reach judge, the planner), and a prompt edit to any one of them moved the path
only within run noise. This arm decides once. It recalls the labelled requests nearest in meaning to the message (Voyage embeddings through the hub's embedded search), shows them with the table
of paths, where the message came from and the message before it, and one cheap call names the path. The labelled requests are the deployment's own (``QAR_PATH_EXAMPLES_FILE``, one JSON object per
line: ``label`` a path name, ``example`` the request, optional ``context`` the card text shown for it); without that file a small invented starter set in ``path_examples.jsonl`` is used.
Nothing here names a person or an organisation, and a deployment's real requests never enter this repository.
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import ExamplesClassifier, LabelledPaths, NearestVote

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


def labelled_paths(path: Optional[Path] = None) -> LabelledPaths:
    """The labelled requests of ``path`` (default: ``examples_file()``), embedded once per process and file."""
    where = path or examples_file()
    key = str(where)
    with _lock:
        if key not in _labelled:
            _labelled[key] = LabelledPaths(read_examples(where), make_voyage_embedder(input_type="document"))
        return _labelled[key]


class ModelPlumbing:
    """The hub's model plumbing seat over a turn's own provider: ``ask(prompt, tier)`` is one call at the named tier, never a hard-coded model."""

    def __init__(self, orch: Any) -> None:
        self.orch = orch

    def ask(self, prompt: str, tier: str = "cheap") -> str:
        model = self.orch.registry.resolve_tier("fast" if tier == "cheap" else tier)
        provider = self.orch.get_provider_for_model(model)
        return str(provider.answer([{"role": "user", "content": prompt}], model=model) or "")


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

"""CANDIDATE: the risk-gated review as committed (``adapters/context_risk_gate.folder_gate``, commit ac61f64).

Cheap structural signals (three or more card stores under one folder, a series of dated or numbered sibling
copies, a very large folder) put a folder in front of the folder review whatever the corpus size; when the review
cannot run, a folder with a stores or series signal is not read. Folders with no signal keep the review's
fail-open behaviour. The library's own function, unchanged."""
from hubofhubs.api import folder_gate
from quest_ai_runner.body.configuration.card_store_settings import gate_settings


def build(meter):  # noqa: ARG001
    return lambda walk_root, skip_dirs, provider, model, cards_dir, **kw: folder_gate(
        walk_root, skip_dirs, provider, model, cards_dir, gate_settings(), **kw)

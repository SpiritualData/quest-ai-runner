"""The STRUCTURAL sufficiency gate: an abridged context item is opened before it is answered from.

The failure this reproduces, from a real turn: the assembled context surfaced a card whose content
was a short synthesized SUMMARY of a note whose full text was live-fetchable, and the planner
answered at step 0 anyway, telling the user it had "only the note header" and asking whether it
should go and get the rest. The prose SUFFICIENCY gate in the planner prompt said not to do that;
nothing enforced it.
"""
from typing import Any, Dict, List

from hubofhubs.api import NoteResolver
from hubofhubs.api import AssembledContext
from quest_ai_runner.body.internal_context.adapters_values import Observation
from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider

FULL_NOTE = "GAP LIST: 1) pricing page has no CTA. 2) onboarding drops at step 3. 3) no refund copy."
SUMMARY = "Notes on the remaining gaps"
FETCH_SPEC: Dict[str, Any] = {
    "query": {"kind": "goal_context", "goal_id": "g1", "quest_id": "q1", "include_notes": True}
}


def _abridged_card() -> Dict[str, Any]:
    """One card whose single content item is a summary that declares how to fetch the real source."""
    return {
        "id": "card_gaps",
        "title": "Remaining gaps",
        "items": [{
            "id": "item_1",
            "type": "note",
            "why": "the gap list for this goal",
            "text": SUMMARY,
            "locator": {"text": SUMMARY, "full_ref": FETCH_SPEC},
            "pointer_eligible": False,
        }],
    }


class StubAssembler:
    """A ContextAssembler that hands back one card carrying an abridged note item."""

    def __init__(self, cards: List[Dict[str, Any]]):
        self.cards = cards
        self.calls: List[str] = []

    def assemble(self, task_text: str, meta: Dict[str, Any] | None = None) -> AssembledContext:
        self.calls.append(task_text)
        view_lines = []
        for c in self.cards:
            view_lines.append(f"## {c.get('title') or c.get('id')}")
            for it in c.get("items", []):
                view_lines.append(f"  - (note) {it.get('why', '')}")
                view_lines.append(f"      {it.get('text', '')}")
        return AssembledContext(context_view="\n".join(view_lines),
                                card_ids=[c["id"] for c in self.cards],
                                card_metadata=list(self.cards))

    def record(self, *a: Any, **kw: Any) -> None:  # pragma: no cover - not used by these tests
        return None


class RecordingRetrieval:
    """A RetrievalAdapter that records every query spec and serves the full note for the fetch."""

    def __init__(self, fail: bool = False):
        self.query_specs: List[Dict[str, Any]] = []
        self.fail = fail

    def read_section(self, rel_path, *, start_line=None, end_line=None, heading=None,
                     max_bytes=None):
        return Observation(kind="error", rel_path=rel_path, error="not found")

    def grep(self, pattern, *, scope=None, max_hits=None):
        return Observation(kind="grep", pattern=pattern, scope=scope, hits=[])

    def query(self, spec):
        self.query_specs.append(dict(spec))
        if self.fail:
            return Observation(kind="error", error="upstream unavailable")
        return Observation(kind="query", locator="goal_context", text=FULL_NOTE)


# --- the note resolver (the unit tests of the gate live in the hub: tests/test_critique_sufficiency.py) ---

def test_note_resolver_marks_an_abridged_note_and_leaves_a_plain_one_alone():
    r = NoteResolver()
    plain = r.resolve({"text": "a durable fact"})
    assert plain == "a durable fact"                          # unchanged, as before
    marked = r.resolve({"text": SUMMARY, "full_ref": FETCH_SPEC})
    assert marked.startswith(SUMMARY)
    assert "abridged" in marked and "goal_context" in marked
    # The marker survives the char cap: the text is what gets trimmed, never the warning.
    tight = r.resolve({"text": "x" * 500, "full_ref": FETCH_SPEC}, max_chars=200)
    assert "abridged" in tight and len(tight) <= 200


# --- the orchestrator gate -------------------------------------------------------------------

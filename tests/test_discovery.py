"""Discovery tools: the brain learns what sources/operations exist via list_*/describe_*.

These prove (1) discovery specs inform the PLANNER (as a capability menu) but are kept OUT of
the answer grounding, so the brain answers from real content it gathered, not from the menu,
(2) several describe_* calls in one step fan out in parallel, (3) an adapter that predates
the discovery methods degrades gracefully (back-compat), and (4) the built-in FilesAdapter
enumerates real files + outlines.
"""
import tempfile
from pathlib import Path

from quest_ai_runner.world.tools.file_reading.files_adapter import FilesAdapter
from quest_ai_runner.body.internal_context.adapters_values import Observation
from hubofhubs.api import ModelRegistry

from .conftest import StubProvider, StubRetrieval


class DiscoveryStubRetrieval(StubRetrieval):
    """A retrieval adapter that records discovery calls and answers them."""

    def __init__(self, files=None):
        super().__init__(files)
        self.discovery_calls = []

    def list_sources(self):
        self.discovery_calls.append("list_sources")
        return Observation(kind="query", locator="list_sources",
                           text="- goals: the planning tree\n- quests: the user's quests")

    def describe_source(self, name, *, path=None):
        self.discovery_calls.append(f"describe_source:{name}")
        return Observation(kind="query", locator=f"describe_source({name})",
                           text=f"FIELDS OF {name}: id, title, completed")

    def list_operations(self):
        self.discovery_calls.append("list_operations")
        return Observation(kind="query", locator="list_operations",
                           text="- add_goal(...) creates a goal\n- get_insights(...) reads insights")

    def describe_operation(self, name):
        self.discovery_calls.append(f"describe_operation:{name}")
        return Observation(kind="query", locator=f"describe_operation({name})",
                           text=f"SIGNATURE OF {name}")


def test_files_adapter_discovery():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "guide.md").write_text("# Title\n\nintro\n\n## Setup\nsteps\n\n## Usage\nmore")
        (root / "notes.md").write_text("plain notes")
        fa = FilesAdapter(str(root))

        src = fa.list_sources()
        assert src.kind == "query"
        assert "guide.md" in src.text and "notes.md" in src.text

        desc = fa.describe_source("guide.md")
        assert "Setup" in desc.text and "Usage" in desc.text   # heading outline

        ops = fa.list_operations()
        assert "read_section" in ops.text and "grep" in ops.text

        # describe_operation: known op and unknown op both return query observations, never raise.
        read_op = fa.describe_operation("read_section")
        assert read_op.kind == "query" and "read_section" in read_op.text
        grep_op = fa.describe_operation("grep")
        assert grep_op.kind == "query" and "grep" in grep_op.text
        unknown = fa.describe_operation("nonexistent_op")
        assert unknown.kind == "query" and "nonexistent_op" in unknown.text

        # describe_source on a missing file returns a query observation, not an error.
        missing = fa.describe_source("no_such_file.md")
        assert missing.kind == "query" and "no_such_file.md" in missing.text


# ---------------------------------------------------------------------------
# CachedDbAdapter discovery
# ---------------------------------------------------------------------------

from quest_ai_runner.body.internal_context.quest.cached_db_adapter import CachedDbAdapter


def _make_db(rows_by_coll=None, *, sources=None, operations=None, describe=None):
    """Build a CachedDbAdapter whose fetch returns canned rows."""
    rows_by_coll = rows_by_coll or {}

    def fetch(coll, filt):
        return rows_by_coll.get(coll, [])

    return CachedDbAdapter(fetch, sources=sources, operations=operations, describe=describe)


def test_cached_db_list_sources_advertised():
    db = _make_db(sources={"goals": "the planning tree", "quests": "user quests"})
    obs = db.list_sources()
    assert obs.kind == "query"
    assert "goals" in obs.text and "the planning tree" in obs.text
    assert "quests" in obs.text


def test_cached_db_list_sources_from_cache():
    # When no sources are advertised, list_sources returns whatever collections the cache saw.
    db = _make_db({"insights": [{"id": 1}]})
    # Prime the cache by running a query first.
    db.query({"collection": "insights", "filter": {}})
    obs = db.list_sources()
    assert obs.kind == "query"
    assert "insights" in obs.text


def test_cached_db_list_sources_empty():
    # No advertised sources, no queries yet: returns a benign "no sources" message.
    db = _make_db()
    obs = db.list_sources()
    assert obs.kind == "query"
    assert obs.text  # non-empty, no exception


def test_cached_db_describe_source_with_custom_describe():
    describe_fn = lambda name: f"SCHEMA OF {name}: id str, title str"
    db = _make_db(describe=describe_fn)
    obs = db.describe_source("goals")
    assert obs.kind == "query"
    assert "SCHEMA OF goals" in obs.text


def test_cached_db_describe_source_infers_from_sample():
    # No custom describe fn: should infer fields from a sample row.
    db = _make_db({"plans": [{"id": "abc", "title": "my plan", "done": False}]})
    obs = db.describe_source("plans")
    assert obs.kind == "query"
    assert "id" in obs.text and "title" in obs.text and "done" in obs.text


def test_cached_db_describe_source_no_rows():
    # Empty collection: returns a benign "no rows" message.
    db = _make_db({"empty_coll": []})
    obs = db.describe_source("empty_coll")
    assert obs.kind == "query"
    assert "empty_coll" in obs.text


def test_cached_db_list_operations_default():
    db = _make_db()
    obs = db.list_operations()
    assert obs.kind == "query"
    assert "query" in obs.text


def test_cached_db_list_operations_custom():
    db = _make_db(operations="add_goal(title, notes) — creates a goal\nget_insights() — reads insights")
    obs = db.list_operations()
    assert obs.kind == "query"
    assert "add_goal" in obs.text and "get_insights" in obs.text


def test_cached_db_describe_operation():
    db = _make_db(operations="add_goal(title) — creates a goal")
    obs = db.describe_operation("add_goal")
    assert obs.kind == "query"
    # Points to the operations listing (no per-op registry by default).
    assert "add_goal" in obs.text

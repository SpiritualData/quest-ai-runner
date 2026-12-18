"""The Quest adapter for ``esoi remote``, run through the library's own sync against a fake Quest client that models an older and a newer server. No network."""
import csv
import itertools
import json
import shutil

import pytest

esoi = pytest.importorskip("esoi.understanding.remote_copy_sync.remote_sync")
from esoi.structure.intent_registry import config as esoi_config
from esoi.structure.intent_registry.tables import read_csv
from esoi.understanding.remote_copy_sync import remote_sync
from esoi.standards.the_standard import scaffold

from quest_ai_runner.body.internal_context.quest.client.quest_client_support import WriteResult
from quest_ai_runner.body.internal_context.quest.remote_copy_adapter import (
    QuestRemoteAdapter, RemoteRefused, entries_from_cell, make_adapter, milestone_cell)
from quest_ai_runner.world.tools.tools_status import ToolStatus

QUEST = "quest_1"
CATALOG = {"templateVersion": 10, "types": {
    "problem": {"libraryColumns": ["name", "description", "who_has_it", "significance", "impediment", "constraints", "workarounds", "solution_ids", "ideal_ids",
                                   "parent_problem_ids", "parent_ideal_ids"], "derived": ["solution_ids", "ideal_ids"], "retired": ["parent_problem_ids", "parent_ideal_ids"]},
    "ideal": {"libraryColumns": ["name", "principle", "state_description", "hints_of_measurement", "problem_ids", "solution_ids"], "derived": ["solution_ids"], "retired": []},
    "solution": {"libraryColumns": ["name", "description", "purpose", "approach", "milestones", "problem_ids", "ideal_ids", "metric_ids", "implementations", "selected", "tags"],
                 "derived": ["metric_ids", "implementations"], "retired": [], "edgeColumns": ["ideal_limitations", "metric_limitations"]},
    "implementation": {"libraryColumns": ["solution_id", "name", "description", "advantages", "disadvantages", "artifacts", "sub_intent"], "derived": ["sub_intent"], "retired": []},
    "metric": {"libraryColumns": ["name", "purpose", "record", "limitations", "cascading_conditionals", "expiration", "solution_ids", "command"], "derived": [], "retired": []}}}


def done(data):
    return WriteResult(data, ToolStatus.APPLIED)


def refused(code, message="no", **extra):
    return WriteResult({"refused": True, "status": 409, "code": code, "message": message, "lockedFields": [], **extra}, ToolStatus.REFUSED, detail=message)


class FakeQuest:
    """What the Quest API does that the adapter relies on. ``newer`` gives the subject block, the catalog, ``repoId`` and ``limitations``; otherwise an
    older server: pretend computed rows, ``disadvantages``, no block, no catalog, no ``repoId``."""
    last_error = ""

    def __init__(self, newer=True):
        self.newer = newer
        self.records = {}
        self.ids = itertools.count(1)
        self.subject = {"name": "Greetings", "visionStatement": "Everyone is greeted well.", "opportunity": "", "owner": None, "background": None,
                        "solutionCoherence": "", "solutionDiagram": "", "revision": 3}
        self.locked = set()
        self.standards = set()
        self.calls = []

    def blind(self):
        return "limitations" if self.newer else "disadvantages"

    def get_spec(self, subject_type, subject_id):
        records = [dict(r) for r in self.records.values()]
        if not self.newer:
            records.append({"recordId": "derived:q:solution:plan", "type": "solution", "revision": 1, "derived": True, "fields": {"name": "Plan"}})
            return {"subjectType": "quest", "subjectId": subject_id, "records": records}
        return {"subjectType": "intent", "subjectId": "int_q", "records": records,
                "subject": {"subjectType": "intent", "subjectId": "int_q", "questId": QUEST, **self.subject}}

    def get_spec_columns(self):
        return CATALOG if self.newer else None

    def list_intents(self, **kw):
        return {"intents": []}

    def create_spec_record(self, subject_type, subject_id, record_type, fields, *, before=None, repo_id=None, milestone_entries=None, human_statement=None):
        self.calls.append(("create", record_type, dict(fields), repo_id, human_statement))
        if (record_type, fields.get("name") or fields.get("description")) in self.standards:
            return refused("FIELD_STANDARDS", status=422, findings=[{"rule": "one-liner", "severity": "error", "field": "description", "message": "One line."}])
        stored = {k: v for k, v in fields.items() if self.newer or k not in ("artifacts",)}
        for name in [n for n in stored if record_type == "metric" and n in ("limitations", "disadvantages")]:
            stored[self.blind()] = stored.pop(name)
        edges = {k: v for k, v in stored.items() if k.endswith("_limitations") and record_type == "solution"}
        for k, v in edges.items():
            if any(i not in self.records for i in v):
                return refused("INVALID", "an edge names a record that is not in the specification")
        rid = f"esr_{next(self.ids)}"
        record = {"recordId": rid, "type": record_type, "revision": 1, "fields": stored, "milestoneEntries": milestone_entries or [], "author": "ai"}
        if self.newer and repo_id:
            record["repoId"] = repo_id
        self.records[rid] = record
        self.link_derived(rid)
        return done({"recordId": rid, "revision": 1})

    def link_derived(self, rid):
        record = self.records[rid]
        if record["type"] == "metric":
            for sid in record["fields"].get("solution_ids") or []:
                if sid in self.records:
                    self.records[sid]["fields"].setdefault("metric_ids", []).append(rid)

    def edit_spec_record(self, record_id, fields, expected_revision, *, status=None, milestone_entries=None, repo_id=None, human_statement=None):
        self.calls.append(("edit", record_id, dict(fields), human_statement))
        record = self.records[record_id]
        if expected_revision != record["revision"]:
            return refused("REVISION_CONFLICT")
        if any((record_id, k) in self.locked for k in fields):
            return refused("FIELD_LOCKED", lockedFields=sorted(fields))
        if any((record_id, k) in self.standards for k in fields):
            return refused("FIELD_STANDARDS", status=422, findings=[{"rule": "one-liner", "severity": "error", "field": sorted(fields)[0], "message": "One line."}])
        for name, value in fields.items():
            record["fields"][self.blind() if name in ("limitations", "disadvantages") and record["type"] == "metric" else name] = value
        if milestone_entries is not None:
            record["milestoneEntries"] = milestone_entries
        record["revision"] += 1
        record["author"] = "ai"
        return done({"recordId": record_id, "revision": record["revision"]})

    def set_milestone_met(self, record_id, milestone_id, met, **kw):
        self.calls.append(("met", record_id, milestone_id))
        return refused("FORBIDDEN", "a milestone is marked met by a person")

    def archive_spec_record(self, record_id, **kw):
        return refused("FORBIDDEN", "an AI may not archive")

    def update_spec_subject(self, subject_type, subject_id, expected_revision, **fields):
        self.calls.append(("subject", dict(fields)))
        key = {"opportunity": "opportunity", "vision_statement": "visionStatement", "solution_coherence": "solutionCoherence", "solution_diagram": "solutionDiagram"}
        if "name" in fields or "vision_statement" in fields:
            return WriteResult({"pending": True, "decisionId": "dec_1"}, ToolStatus.HELD)
        self.subject.update({key.get(k, k): v for k, v in fields.items()})
        return done({})

    def person_edits(self, record_id, fields):
        """What a person does in Quest."""
        record = self.records[record_id]
        record["fields"].update(fields)
        record["revision"] += 1
        record["author"] = "user"


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "demo"
    root.mkdir()
    scaffold.init(root, "demo", say=lambda text: None)
    return root


def with_metric_blind_spot(repo):
    """A repository that still carries the metric's own ``limitations`` column. The library moved a metric's limitations to its
    measuring solution, so a fresh scaffold has none; a repository written before that keeps the column, and the adapter writes it
    under the name the server stores it by (``limitations`` on a newer server, ``disadvantages`` on an older one)."""
    path = repo / "esoi" / "metrics.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        table = list(csv.DictReader(handle))
    names = list(table[0]) + ["limitations"]
    for row in table:
        row["limitations"] = "It cannot see tone."
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        writer.writerows(table)
    return repo


def run(repo, adapter, mode="sync", **options):
    return remote_sync.run(esoi_config.load(repo), adapter, "", mode, **options)


def rows(repo, name):
    return {next(iter(r.values())): r for r in read_csv(repo / "esoi" / name)}


def adapter_for(server):
    return QuestRemoteAdapter(server, quest_id=QUEST)


def test_a_first_sync_to_a_newer_server_creates_every_record_with_the_repository_id_and_no_stated_person(repo):
    with_metric_blind_spot(repo)
    server = FakeQuest()
    run(repo, adapter_for(server))
    created = [c for c in server.calls if c[0] == "create"]
    assert {c[1] for c in created} == {"problem", "ideal", "solution", "implementation", "metric"}
    assert {c[3] for c in created} >= {"greeting-by-hand"} and all(c[4] is None for c in server.calls if c[0] in ("create", "edit"))     # never a human statement
    metric = next(r for r in server.records.values() if r["type"] == "metric")
    assert "limitations" in metric["fields"] and "disadvantages" not in metric["fields"]
    problem = next(r for r in server.records.values() if r["type"] == "problem")
    assert problem["repoId"] == "greeting-by-hand"
    solution = next(r for r in server.records.values() if r["type"] == "solution")
    assert solution["milestoneEntries"] and solution["fields"]["problem_ids"] and solution["fields"]["problem_ids"][0] == problem["recordId"]    # links translated


def test_the_same_first_sync_against_an_older_server_writes_disadvantages_and_never_reads_the_pretend_rows(repo):
    with_metric_blind_spot(repo)
    server = FakeQuest(newer=False)
    adapter = adapter_for(server)
    run(repo, adapter)
    metric = next(r for r in server.records.values() if r["type"] == "metric")
    assert "disadvantages" in metric["fields"] and "limitations" not in metric["fields"]
    assert not adapter.columns("intent")                                                  # an older server has no fields of a quest's own intent
    assert all(r["remote_id"] != "derived:q:solution:plan" for r in adapter.read()["records"])
    again = run(repo, adapter_for(server))                                                # nothing differs the second time
    assert not [line for line in again.lines if "changed" in line or "new" in line]


def test_a_second_run_matches_by_the_repository_id_when_the_state_file_is_lost(repo):
    server = FakeQuest()
    run(repo, adapter_for(server))
    count = len(server.records)
    remote_sync.state_path(esoi_config.load(repo)).unlink()
    run(repo, adapter_for(server))
    assert len(server.records) == count


def test_what_a_person_changes_in_quest_is_pulled_and_local_columns_are_untouched(repo):
    server = FakeQuest()
    run(repo, adapter_for(server))
    problem_id = next(r["recordId"] for r in server.records.values() if r["type"] == "problem")
    keep = rows(repo, "problems.csv")["greeting-by-hand"]["constraints"]
    server.person_edits(problem_id, {"description": "People are greeted by hand, so names come out wrong."})
    run(repo, adapter_for(server), "pull")
    assert rows(repo, "problems.csv")["greeting-by-hand"]["description"].endswith("names come out wrong.")
    assert rows(repo, "problems.csv")["greeting-by-hand"]["constraints"] == keep


def test_a_field_a_person_edited_in_quest_skips_that_record_with_a_note_and_the_next_run_pushes_it(repo, capsys):
    from esoi.structure.intent_registry import tables
    server = FakeQuest()
    run(repo, adapter_for(server))
    solution_id = next(r["recordId"] for r in server.records.values() if r["type"] == "solution")
    server.locked.add((solution_id, "purpose"))
    path = repo / "esoi" / "solutions.csv"
    header, data = tables.read_header(path), tables.read_csv(path)
    data[0]["purpose"] = "Greet every person by their own name."
    tables.write_csv(path, header, data)
    result = run(repo, adapter_for(server), "push")
    assert "a person edited purpose" in capsys.readouterr().err and "left for the next run" in " ".join(result.lines)
    assert server.records[solution_id]["fields"]["purpose"] != "Greet every person by their own name."
    server.locked.clear()
    run(repo, adapter_for(server), "push")
    assert server.records[solution_id]["fields"]["purpose"] == "Greet every person by their own name."


def test_a_field_standards_refusal_on_update_is_a_note_and_a_skip_and_on_create_it_stops_the_run(repo, capsys):
    server = FakeQuest()
    run(repo, adapter_for(server))
    problem_id = next(r["recordId"] for r in server.records.values() if r["type"] == "problem")
    server.standards.add((problem_id, "description"))
    adapter = adapter_for(server)
    adapter.load()
    from esoi.understanding.remote_copy_sync.remote_adapter import RevisionChanged
    with pytest.raises(RevisionChanged):
        adapter.update(problem_id, {"description": "two\nlines"}, str(server.records[problem_id]["revision"]))
    assert "breaks a field standard" in capsys.readouterr().err and "One line." in adapter.notes[-1]
    server.standards.add(("problem", "A new problem"))
    with pytest.raises(RemoteRefused) as stopped:
        adapter.create("problem", {"description": "A new problem"}, "prob-new")
    assert "not created" in str(stopped.value) and "One line." in str(stopped.value)


def test_a_rename_or_a_new_vision_is_a_held_ask_and_the_intents_other_fields_are_written(repo):
    server = FakeQuest()
    adapter = adapter_for(server)
    assert {"opportunities", "owner", "background"} <= set(adapter.columns("intent"))
    adapter.update_intent({"opportunities": "A first cohort."})
    assert server.subject["opportunity"] == "A first cohort."
    adapter.update_intent({"vision_statement": "Everyone is greeted well, always."})
    assert "held as an ask" in adapter.notes[-1] and server.subject["visionStatement"] == "Everyone is greeted well."


def test_columns_left_local_are_never_held_and_a_metrics_blind_spot_is_held_under_both_names():
    adapter = adapter_for(FakeQuest())
    solution = adapter.columns("solution")
    assert not {"implementations", "selected", "tags", "sub_intent"} & set(solution) and {"metric_ids_limitations", "ideal_ids_limitations"} <= set(solution)
    assert {"limitations", "disadvantages"} <= set(adapter.columns("metric")) and "parent_problem_ids" not in adapter.columns("problem")
    assert set(adapter.derived_columns("problem")) == {"solution_ids", "ideal_ids"} and "sub_intent" not in adapter.columns("implementation")
    old = adapter_for(FakeQuest(newer=False))
    assert "milestones" in old.columns("solution") and "disadvantages" in old.columns("implementation")


def test_conditionals_are_read_as_text_or_a_list_of_text_and_an_unknown_structure_is_left_alone():
    server = FakeQuest()
    adapter = adapter_for(server)
    for value in ("cheap > costly", ["cheap", "costly"], [{"stage": "cheap"}]):
        server.records["esr_m"] = {"recordId": "esr_m", "type": "metric", "revision": 1, "fields": {"name": "M", "cascading_conditionals": value}}
        fields = adapter.read()["records"][0]["fields"]
        if isinstance(value, list) and value and isinstance(value[0], dict):
            assert "cascading_conditionals" not in fields
        else:
            assert fields["cascading_conditionals"] == "cheap > costly"


def test_milestones_round_trip_keeps_the_attributes_quest_alone_holds():
    entries = [{"id": "a", "sentence": "Ten signups.", "strategy": "Ads", "metricId": "esr_m", "targetValue": 10.0, "direction": "up", "final": True, "optional": False,
                "metAt": "2026-12-01T10:00:00Z"},
               {"id": "b", "sentence": "Fifty signups.", "strategy": "", "metricId": None, "direction": "up", "final": False, "optional": False}]
    cell = milestone_cell({"milestoneEntries": entries})
    assert cell == "1. Ten signups. [met: 2026-12-01] 2. Fifty signups."
    kept, to_mark = entries_from_cell("1. Ten signups. [met: 2026-12-01] 2. Fifty signups. 3. A hundred signups.", entries)
    assert kept[0] == entries[0] and kept[1] == entries[1] and kept[2]["sentence"] == "A hundred signups." and not kept[2]["final"] and to_mark == []
    reordered, _ = entries_from_cell("1. Fifty signups. 2. Ten signups.", entries)
    assert [e["id"] for e in reordered] == ["b", "a"] and reordered[1]["targetValue"] == 10.0
    assert milestone_cell({"fields": {"milestones": "1. Plain text."}}) == "1. Plain text."


def test_a_met_marker_quest_will_not_set_skips_the_record_with_a_note():
    server = FakeQuest()
    adapter = adapter_for(server)
    server.records["esr_s"] = {"recordId": "esr_s", "type": "solution", "revision": 1, "fields": {"name": "S"},
                               "milestoneEntries": [{"id": "a", "sentence": "Ten signups.", "strategy": "", "metricId": None, "direction": "up", "final": False, "optional": False}]}
    adapter.load()
    from esoi.understanding.remote_copy_sync.remote_adapter import RevisionChanged
    with pytest.raises(RevisionChanged):
        adapter.update("esr_s", {"milestones": "1. Ten signups. [met: 2026-12-01]"}, "1")
    assert server.records["esr_s"]["milestoneEntries"][0].get("metAt") is None and "milestone met marker" in adapter.notes[-1]


def test_an_edge_text_on_a_new_solution_waits_for_its_metric_and_is_sent_when_the_metric_exists():
    server = FakeQuest()
    adapter = adapter_for(server)
    solution = adapter.create("solution", {"name": "S", "metric_ids_limitations": {"metric-local": "It cannot see tone."}}, "sol-local")
    assert "metric_limitations" not in server.records[solution]["fields"]
    metric = adapter.create("metric", {"name": "M", "solution_ids": [solution]}, "metric-local")
    assert server.records[solution]["fields"]["metric_limitations"] == {metric: "It cannot see tone."}


def test_nothing_is_ever_archived_and_the_factory_reads_no_key_from_the_options(tmp_path, monkeypatch):
    adapter = adapter_for(FakeQuest())
    with pytest.raises(RemoteRefused):
        adapter.remove("esr_1")
    seen = {}
    import quest_ai_runner
    monkeypatch.setattr(quest_ai_runner, "load_client", lambda path=None, **kw: seen.setdefault("path", path) or FakeQuest())
    made = make_adapter({"quest_id": QUEST, "config_file": str(tmp_path / "lane.toml")}, tmp_path)
    assert seen["path"] == str(tmp_path / "lane.toml") and made.subject_type == "quest"
    with pytest.raises(ValueError):
        QuestRemoteAdapter(FakeQuest())
    with pytest.raises(ValueError):
        QuestRemoteAdapter(FakeQuest(), quest_id="a", intent_id="b")


def test_a_structured_ladder_is_held_under_its_keys_and_reads_back_as_the_same_list_while_a_prose_ladder_stays_text():
    from quest_ai_runner.body.internal_context.quest import remote_copy_adapter as rca
    items = [{"key": "tier-two", "metrics": [], "met": "2026-10-26", "target": "", "archived": ""}, {"key": "people", "metrics": [], "met": "", "target": "", "archived": ""}]
    entries, to_mark = rca.entries_from_structured(items, {"tier-two": "Faults are caught.", "people": "People use it."}, [])
    assert [e["id"] for e in entries] == ["tier-two", "people"] and [e["sentence"] for e in entries] == ["Faults are caught.", "People use it."] and to_mark == ["tier-two"]
    assert rca.is_structured_ladder(entries)
    entries[0]["metAt"] = "2026-10-26T00:00:00Z"
    again, words = rca.structured_from_entries(entries)
    assert again == items and words == {"tier-two": "Faults are caught.", "people": "People use it."}
    prose, _ = rca.entries_from_cell("1. First thing. 2. Second thing.", [])
    assert not rca.is_structured_ladder(prose) and not rca.is_structured_ladder([{"id": "m1"}, {"id": "m2"}])

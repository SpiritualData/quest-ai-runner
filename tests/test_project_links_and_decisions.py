"""Local projects under their owner's intents, the solutions a run was for, and choices between designs kept with what happened after."""
import json
from types import SimpleNamespace

from quest_ai_runner.body.internal_context.run_store import executor_reporting
from quest_ai_runner.intelligence.critical_thinking import kept_decisions
from quest_ai_runner.intelligence.critical_thinking.esoi_application import solution_consideration
from quest_ai_runner.intelligence.higher_mind.objectives.project_links import home_of, project_index, project_links

INTENTS = [{"intentId": "int_1", "name": "Garden", "repoId": "garden-app"}, {"intentId": "int_2", "name": "House app"}, {"intentId": "int_3", "name": "Twin"}, {"intentId": "int_4", "name": "Twin"}]


def index(project, name=""):
    return {"projectId": project, "name": name or project, "solutions": [{}], "serves": ""}


def test_a_project_is_linked_a_single_candidate_or_unlinked_and_a_candidate_is_never_linked_by_itself():
    rows = {r["project_id"]: (r["state"], r["intent_id"]) for r in project_links([index("garden-app"), index("house-app"), index("twin"), index("boat")], INTENTS)}
    assert rows == {"garden-app": ("linked", "int_1"), "house-app": ("one_candidate", "int_2"), "twin": ("unlinked", ""), "boat": ("unlinked", "")}


def test_a_projects_index_is_read_from_its_files_and_carries_no_machine_path(tmp_path):
    from esoi.standards.the_standard.scaffold import init
    init(tmp_path, "demo", say=lambda *a: None)
    got = project_index(tmp_path)
    assert got["projectId"] and got["version"] and next(s for s in got["solutions"] if s["id"] == "greet-a-person")["purpose"]
    assert got["home"] == "" and str(tmp_path) not in json.dumps(got) and home_of(tmp_path) == ""


def test_what_a_run_learns_is_kept_under_the_solution_it_concerned(monkeypatch, tmp_path):
    (tmp_path / "esoi.toml").write_text("", encoding="utf-8")
    monkeypatch.setattr(solution_consideration, "chosen_for", lambda *a, **k: [{"solution_id": "plan-the-beds", "score": 9.0}])
    assert solution_consideration.touched_ids("plan the beds", str(tmp_path)) == ["plan-the-beds"]


def test_a_task_is_related_to_the_solutions_its_runs_were_for_and_an_older_server_costs_nothing():
    sent = []
    owner = next(c for c in vars(executor_reporting).values() if isinstance(c, type) and hasattr(c, "report_spec_refs"))
    result = SimpleNamespace(deep_results=[SimpleNamespace(spec_refs=["a", "b"]), SimpleNamespace(spec_refs=["b"]), SimpleNamespace()])
    owner.report_spec_refs(SimpleNamespace(_client=SimpleNamespace(update_task=lambda t, f: sent.append((t, f)))), "t1", result)
    assert sent == [("t1", {"spec_refs": ["a", "b"]})]

    def refuse(task_id, fields):
        raise RuntimeError("422")
    owner.report_spec_refs(SimpleNamespace(_client=SimpleNamespace(update_task=refuse)), "t1", result)
    owner.report_spec_refs(SimpleNamespace(_client=SimpleNamespace(update_task=lambda t, f: sent.append(1))), "t1", SimpleNamespace(deep_results=None))
    assert len(sent) == 1


DECISION = {"question": "Where should notes live?", "ideals": ["Found again"], "candidates": [{"name": "Folder", "how": "One file each."}, {"name": "Board", "how": "One card each."}]}


def rater(prompt):
    level = ("Shown", "Converging", "Running") if "\nFolder: " in prompt else ("Stated only", "One view", "Described")
    return json.dumps({"breaks": [], "parts": {a: {"level": v, "reason": "A fact."} for a, v in zip(("Effectiveness", "Perspectives", "Carrier"), level)}})


def test_a_choice_is_kept_and_its_outcome_moves_the_next_one(tmp_path):
    first = kept_decisions.decide(DECISION, [rater], tmp_path)
    assert first["chosen"] == "Folder" and "Chosen: Folder." in kept_decisions.in_words(first) and first["id"] in kept_decisions.in_words(first)
    assert kept_decisions.record_outcome(first["id"], False, tmp_path) and not kept_decisions.record_outcome("nope", True, tmp_path)
    second = kept_decisions.decide(DECISION, [rater], tmp_path)
    assert second["ranked"][0]["likelihood"] < first["ranked"][0]["likelihood"] and "1 recorded outcome" in second["ranked"][0]["basis"]

"""Quest's arm of Route a Request, offline: the planner decision is read by structure, and the private labelled cases carry labels and ids but are never written out."""
import json
from types import SimpleNamespace

import pytest

from hubofhubs.api import route_from_report
from quest_ai_runner.intelligence.mind.request_router.planner_derived import report_of


def plan(**fields):
    return SimpleNamespace(**{"action": "answer", "user_intent": None, "deep_target": None, **fields})


@pytest.mark.parametrize("decision,route", [
    (plan(action="answer", user_intent="ask"), "information"),
    (plan(action="read", user_intent="ask"), "information"),
    (plan(action="answer", user_intent="inform"), "information"),
    (plan(action="deep", user_intent="act"), "act"),
    (plan(action="tool"), "act"),
    (plan(action="confirm"), "act"),
    (plan(action="answer", user_intent="act", deep_target="draft_in_chat"), "draft"),
    (plan(action="clarify", user_intent="act"), "clarify"),
])
def test_the_route_is_read_off_the_planner_decision_by_structure(decision, route):
    assert route_from_report(report_of(decision))["route"] == route


def test_the_private_routes_are_found_through_the_environment_and_carry_no_text_into_a_label(tmp_path, monkeypatch):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components"))
    from route_a_request import private_routes
    (tmp_path / "poorly_answered_inputs.jsonl").write_text(json.dumps({"case_id": "X-1", "input_text": "invented request one"}) + "\n" + json.dumps({"case_id": "X-2", "input_text": "invented two"}) + "\n")
    (tmp_path / "route_labels.jsonl").write_text(json.dumps({"source": "poorly_answered_inputs", "case_id": "X-1", "route": "draft", "basis": "test"}) + "\n"
                                                 + json.dumps({"source": "poorly_answered_inputs", "case_id": "X-9", "route": "act", "basis": "no text for it"}) + "\n"
                                                 + json.dumps({"source": "poorly_answered_inputs", "case_id": "X-2", "route": "deep", "basis": "not a route"}) + "\n")
    monkeypatch.setattr(private_routes, "SOURCES_FILE", tmp_path / "local.json")
    env = {"QAR_PRIVATE_POOR_ANSWERS_DATASET": str(tmp_path)}
    cases = private_routes.load_cases(env)
    assert [(c["id"], c["expect"], c["args"]["request"]) for c in cases] == [("private-X-1", "draft", "invented request one")]
    assert "invented" not in (tmp_path / "local.json").read_text() and private_routes.digest_part(env).startswith("route_labels:")
    assert private_routes.load_cases({}) == [] and private_routes.digest_part({}) == private_routes.ABSENT and not (tmp_path / "local.json").exists()


def path_dataset(tmp_path):
    """An invented tagged dataset in the private layout: tags, request files, adjudicated paths. Eleven requests, so every fold of five holds a case."""
    tagging = tmp_path / "tagging"
    (tagging / "chunks").mkdir(parents=True)
    (tagging / "agreement").mkdir()
    tags, chunks = [], []
    for n in range(11):
        sample = f"chat_{n:02d}"
        tags.append({"sample_id": sample, "input_class": "real_request", "sure": 0.9, "verdict": "right", "input_key": f"key{n}", "expected_path": "product_docs" if n % 2 else "direct_reply",
                     "also_needs": ["no_action"] if n == 3 else []})
        chunks.append({"sample_id": sample, "input": f"invented request {n}", "before": "", "on_quest": False, "store": "team_chat" if n == 5 else "quest_ai_chat", "ai_reply": ""})
    tags.append({"sample_id": "chat_x", "input_class": "real_request", "sure": 0.4, "verdict": "right", "input_key": "low", "expected_path": "decline", "also_needs": []})
    (tagging / "chat_sample_tags.jsonl").write_text("\n".join(json.dumps(t) for t in tags) + "\n")
    (tagging / "chunks" / "chunk_00.jsonl").write_text("\n".join(json.dumps(c) for c in chunks) + "\n")
    (tagging / "agreement" / "adjudicated.jsonl").write_text(json.dumps({"sample_id": "chat_03", "acceptable_paths": ["account_read"]}) + "\n")
    return tmp_path


def test_the_private_path_tags_become_cross_validated_cases_without_leaving_the_machine(tmp_path, monkeypatch):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components"))
    from route_a_request import private_paths, score
    env = {private_paths.ENV: str(path_dataset(tmp_path))}
    cases = private_paths.load_cases(env)
    by = {c["id"]: c for c in cases}
    assert len(cases) == 11 and "private-path-chat_x" not in by                     # a tag the reader was not sure of is no case
    assert by["private-path-chat_03"]["accept"] == ["account_read", "no_action"]     # the tag's own also-needed paths and the adjudicated ones
    assert by["private-path-chat_05"]["args"]["context"]["gate"] == "silent" and by["private-path-chat_04"]["args"]["context"]["gate"] == "open"
    for case in cases:                                  # a case is never an example for itself or for its fold
        fold = case["args"]["context"]["fold"]
        shown = {e["example"] for e in private_paths.examples_for(fold, env)}
        assert case["args"]["request"] not in shown and len(shown) < 11
        assert all(private_paths.fold_of(c["id"].replace("private-path-", "")) != fold for c in cases if c["args"]["request"] in shown)
    assert private_paths.digest_part(env).startswith("path_tags:") and private_paths.digest_part({}) == private_paths.ABSENT and private_paths.load_cases({}) == []
    assert score.score_case(lambda kind, args: "account_read", by["private-path-chat_03"])["ok"]            # an adjudicated acceptable path is right
    assert not score.score_case(lambda kind, args: "web_search", by["private-path-chat_03"])["ok"]
    gated = score.score_case(lambda kind, args: 1 / 0, by["private-path-chat_05"])                         # the chat's own gate answers: no arm is called
    assert gated["got"] == "no_action" and gated["gated"]
    assert score.score_case(lambda kind, args: "information", by["private-path-chat_04"])["ok"]            # a route-only arm: information is what product_docs implies
    assert "invented request" not in json.dumps(score.score_case(lambda kind, args: "decline", by["private-path-chat_04"]))


def test_copies_of_a_request_become_one_case_and_share_one_fold():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components"))
    from route_a_request import private_paths

    def row(sample, text, path):
        return {"id": sample, "input": text, "tag": {"expected_path": path}}
    rows = [row("s09", "Show me my goals, please!", "account_read"), row("s02", "please show me my GOALS", "account_read"),        # same words, another order and case
            row("s05", "what is on my calendar for the next three days this week", "account_read"),
            row("s07", "what is on my calendar for the next three days this week please", "account_read"),                        # near copy, same path
            row("s11", "what is on my calendar for the next three days this week please", "web_search"),                          # same words as s07: a copy whatever its path
            row("s03", "what is on my calendar for the next three days this week sir", "product_docs"),                             # near but another path: its own case
            row("s04", "write a poem about rivers", "direct_reply")]
    groups = private_paths.groups_of(rows)
    assert sorted(sorted(r["id"] for r in g) for g in groups) == [["s02", "s09"], ["s03"], ["s04"], ["s05", "s07", "s11"]]
    assert all(g[0]["id"] == min(r["id"] for r in g) for g in groups)                      # the smallest id leads each group
    assert private_paths.jaccard(private_paths.wording_of("a b c"), private_paths.wording_of("c b a")) == 1.0
    assert private_paths.NEAR_COPY == 0.7


def test_every_member_of_a_group_takes_the_fold_of_its_smallest_id(monkeypatch):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components"))
    from route_a_request import private_paths
    rows = [{"id": f"c{n:02d}", "input": "show my goals now" if n % 2 else "show my goals now please", "tag": {"expected_path": "account_read"}} for n in range(1, 9)]
    monkeypatch.setattr(private_paths, "eligible", lambda environ=None: rows)
    kept, folds = private_paths.distinct()
    assert [r["id"] for r in kept] == ["c01"] and set(folds.values()) == {private_paths.fold_of("c01")} and len(folds) == 8

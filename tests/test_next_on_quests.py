"""What is next on quests: Quest's records reach ESOI with their meaning and its candidates come back as things Quest can open. Plain records, no database, no model."""
import copy

import pytest

import quest_ai_runner
from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests import quest_situation as Q
from quest_ai_runner.intelligence.higher_mind.objectives.next_on_quests.interface import QuestNext

NOW = "2026-06-15T09:00:00+00:00"
OLD = "2026-05-01T09:00:00+00:00"


def own(record_id="songs", **more):
    return {"record_id": record_id, "name": record_id.title(), "application_question": f"Which {record_id}?", "created_at": NOW, "metric_id": "m", "final_milestone": True, "carried_out": True, **more}


def held(*quests, **more):
    return {"now": NOW, "quests": [{"quest_id": f"q{n}", "name": f"Quest {n}", "created_at": OLD, **q} for n, q in enumerate(quests)], **more}


def answer(text="Ten", by="person", certainty="decided", at=NOW):
    return {"text": text, "drafted_by": by, "certainty": certainty, "updated_at": at}


def ask(holdings, **more):
    return quest_ai_runner.run(QuestNext).next(holdings, **more)


def rows(got):
    return [(a["waiting"], a["application_id"]) for a in got["applications"]]


def test_a_quests_own_question_is_next_with_what_is_held_for_it():
    got = ask(held({"solutions": [own()]}))
    one = got["next"]
    assert (one["application_id"], one["waiting"], one["question"], one["record_id"], one["quest_name"], one["waits_on"]) == ("own|q0|songs", "answer", "Which songs?", "songs", "Quest 0", ["application_answer"])
    drafted = ask(held({"solutions": [own(answer=answer("The ones at breakfast", by="ai", certainty="unsure"))]}))["next"]
    assert (drafted["waiting"], drafted["draft"]) == ("confirm", "The ones at breakfast")
    assert ask(held({"solutions": [own(answer=answer())]}))["next"] is None


def test_a_milestone_is_looked_back_at_by_its_last_look_and_never_when_values_decide_it():
    songs = own(answer=answer(), created_at=OLD, milestones=[{"id": "m1", "sentence": "I know ten birds"}, {"id": "m2", "sentence": "40 counted", "target_value": 40}])
    got = ask(held({"solutions": [songs]}))
    assert rows(got) == [("milestone", "milestone|q0|songs|m1")] and got["next"]["question"] == "I know ten birds" and got["priority"]["text"] == "I know ten birds"
    assert not rows(ask(held({"solutions": [{**songs, "looks": [{"milestone_id": "m1", "at": "2026-06-14T09:00:00+00:00"}]}]})))
    met = copy.deepcopy(songs)
    met["milestones"][0]["met_at"] = OLD
    assert not rows(ask(held({"solutions": [met]})))


APPLIED = {"applied_id": "a1", "origin": "@esoi/measure-count", "solution_id": "measure-count", "name": "Count", "application_question": "What do you count?", "application_answer": "", "by": "person", "updated_at": NOW,
           "open_inputs": ["target"], "parameters": {"thing": "walks", "target": "3"}, "source_labels": {"target": "From your quest: Walks"},
           "items": [{"name": "thing", "label": "Thing", "required": True}, {"name": "target", "label": "Target: how many", "required": True}, {"name": "period", "label": "Period", "required": True}, {"name": "note", "label": "Note"}]}


def test_everything_a_used_solution_waits_on_is_one_application_led_by_the_first():
    one = ask(held({"applied": [APPLIED]}))["next"]
    assert (one["application_id"], one["waits_on"], one["question"], one["draft"], one["draft_label"], one["origin"]) == (
        "applied|q0|a1", ["target", "period"], "Target: how many", "3", "From your quest: Walks", "@esoi/measure-count")
    assert one["asks"] == [{"name": "target", "question": "Target: how many", "value": "3", "label": "From your quest: Walks"}, {"name": "period", "question": "Period", "value": "", "label": ""}]


SELF = {"intent_id": "me", "solutions": [{"record_id": "s1", "name": "Dawn walks", "application_question": "When?"}, {"record_id": "s2", "name": "Rest"},
                                        {"record_id": "s3", "name": "Share", "milestones": [{"id": "m", "sentence": "One evening a week"}]}], "under": {"q0": "s1"}}


def test_my_integrated_self_gives_the_question_of_a_placement_and_a_solution_to_take_on():
    got = ask(held({}, integrated_self=SELF))
    assert rows(got) == [("answer", "placed|q0|me|s1"), ("apply", "apply|q0|me|s3")]
    assert got["applications"][1]["origin"] == "@intent:me/s3" and got["applications"][1]["question"] == "One evening a week"
    used = held({"applied": [{**APPLIED, "origin": "@intent:me/s3", "open_inputs": [], "items": [], "application_answer": "Sunday", "certainty": 1.0}]}, integrated_self=SELF)
    assert rows(ask(used)) == [("answer", "placed|q0|me|s1")]
    assert [(r["record_id"], said) for r, said in Q.offers_in_order(SELF, ["s1"])] == [("s3", "One evening a week"), ("s2", "")]


REVIEWED = {"reviewed": True, "problems": 2, "ideals": 1, "solutions": [own(answer=answer(), metric_id=None), own("sights", answer=answer(), final_milestone=False), own("share", answer=answer(), final_milestone=False)],
            "goals": [{"id": "g1", "name": "Ten songs", "start": "2026-06-01", "end": "2026-06-30", "milestone": True, "spec_solution_id": "songs", "period_label": "June 2026"},
                      {"id": "g2", "name": "Fix the gate", "start": "2026-06-01", "end": "2026-07-31", "milestone": True, "period_label": "July"},
                      {"id": "g3", "name": "Over", "start": "2026-05-01", "end": "2026-05-31", "milestone": True}],
            "ideals_without_strategy": [{"id": "i1", "name": "Quiet"}], "unplaced_strategies": ["x", "y"],
            "found": [{"lack": "ending", "about": ["out1"], "solution_id": "share", "finding": {"id": "link:out1:share", "kind": "link_outcome", "outcome_id": "out1"}}]}


def test_gaps_come_back_as_the_findings_the_review_page_draws_in_the_order_of_need():
    got = ask(held(REVIEWED, due=True))
    found = [(a["finding"]["id"], a["finding"]["kind"], a["needed"], a["accept_in"]) for a in got["applications"] if a["waiting"] == "review"]
    assert found == [("plan:g1", "plan_gap", "holds_up", "flow"), ("metric:songs", "add_metric", "serves_next", "flow"), ("unmapped:g2", "unmapped_milestone", "same_quest", "card"),
                     ("final:sights", "set_final_milestone", "same_quest", "flow"), ("link:out1:share", "link_outcome", "same_quest", "card"), ("ideals:uncovered", "uncovered_ideals", "same_quest", "flow"),
                     ("strategies:unplaced", "place_existing", "same_quest", "flow")]
    assert got["applications"][-2]["finding"]["prefill_instructions"] == "Propose strategies for the ideals I have none for yet: Quiet."
    assert got["next"]["finding"]["period_label"] == "June 2026" and got["why"][0] == "holds_up" and got["priority"] == {
        "quest_id": "q0", "quest_name": "Quest 0", "text": "Ten songs", "by": "2026-06-30", "solution_id": "songs", "solution_name": "Songs", "goal_id": "g1", "milestone_id": ""}
    assert got["applications"][0]["waiting"] == "do", "the work under way comes first, and never asks"
    assert ask(held({**REVIEWED, "created_at": NOW}))["next"] is None, "a quest made today is not asked about its gaps"


def test_what_was_not_read_is_not_called_missing_and_an_app_gets_only_the_kinds_it_shows():
    bare = held({"solutions": [{"record_id": "songs", "name": "Songs", "application_question": "Which?"}]})
    assert {a["waiting"] for a in ask(bare)["applications"]} == {"answer"}
    assert {a["waiting"] for a in ask(held(REVIEWED, kinds=["review"]))["applications"]} == {"review"}
    assert ask(held({**REVIEWED, "problems": 0}))["applications"][-1]["finding"] is not None


@pytest.mark.parametrize("holdings", [held({"solutions": [own()]}), held({"applied": [APPLIED]}), held({}, integrated_self={**SELF, "under": {}}), held(REVIEWED),
                                      held({"solutions": [own(answer=answer(), created_at=OLD, milestones=[{"id": "m1", "sentence": "x"}])]})])
def test_what_is_passed_over_rests_under_the_id_quest_keeps(holdings):
    runner = quest_ai_runner.run(QuestNext)
    first = runner.next(holdings)["next"]
    history = runner.learned({}, first["application_id"], first["waiting"], "skipped", "2026-06-14T09:00:00+00:00")
    after = runner.next(holdings, history)["next"]
    assert set(history["questions"]) == {first["application_id"]} and (after is None or after["application_id"] != first["application_id"])


def test_what_was_skipped_for_good_is_marked_and_the_next_asks():
    first = ask(held(REVIEWED))["next"]["application_id"]
    got = ask(held(REVIEWED, set_aside=[first]), invited=True)
    assert [a["application_id"] for a in got["applications"] if a["set_aside"]] == [first] and got["next"]["application_id"] != first


def test_the_choice_is_there_for_anyone_with_a_quest():
    assert ask(held({}))["choice"]["waiting"] == "choose" and ask(held())["choice"] is None and ask(held())["quiet"] == "nothing_open"


def test_across_quests_the_first_steps_are_compared_and_the_recommended_one_is_weighed_first():
    holdings = held({"solutions": [own("songs")]}, {"solutions": [own("boat")]})
    seen = []

    def model(prompt):
        seen.append(prompt)
        if "Reply with JSON only, in this order" in prompt:
            return '{"better": %d}' % (1 if "1. boat" in prompt.lower() else 2)
        if "Recommended to do next" in prompt:
            return '{"why": "It cannot wait.", "first_if": "it rains"}'
        return '{"can_do_now": true, "helps": 2, "same": [], "needs": ""}'

    runner = quest_ai_runner.run(QuestNext)
    steps = [{"quest_id": "q0", "quest_name": "Quest 0", "text": "Songs"}, {"quest_id": "q1", "quest_name": "Quest 1", "text": "Boat"}]
    said = runner.recommend(steps, model)
    assert said == {"first": "q1", "why": "It cannot wait."} and any("the one that matters most first: 1. Quest 0; 2. Quest 1" in p for p in seen)
    assert not any("Name ONE" in p for p in seen)      # nothing new is thought of: the options are the quests' own steps
    assert runner.next(holdings)["next"]["application_id"] == "own|q0|songs"
    assert runner.next({**holdings, "first": said["first"]})["next"]["application_id"] == "own|q1|boat"
    assert runner.recommend(steps[:1], model) == {}

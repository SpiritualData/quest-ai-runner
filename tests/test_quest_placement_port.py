"""``place-on-a-quest``: the port the host fills and the library arm for a runner with no host."""
from quest_ai_runner.intelligence.higher_mind.objectives.place_on_a_quest.interface import QuestPlacing
from quest_ai_runner.intelligence.higher_mind.objectives.place_on_a_quest.quest_placement import LibraryQuestJudge

QUESTS = [{"quest_id": "a", "title": "Ship the app", "state": ""}, {"quest_id": "b", "title": "Run a marathon", "state": ""}]


def test_library_judge_places_on_the_quest_the_model_names_and_none_otherwise():
    def model(prompt, schema):
        return {"results": [{"item": 1, "quest_id": "b" if "run" in prompt else "", "ranking": ["b", "a"]}]}
    judge = LibraryQuestJudge(QUESTS, model)
    assert judge.place("go for a run")["picked"] == ["b"] and isinstance(judge, QuestPlacing)
    assert judge.place("what is the weather")["picked"] == []

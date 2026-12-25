"""ALTERNATIVE, offline: the model call is dropped. The quest ranker falls back to the home quest (else none),. Zero model calls."""
from quest_ai_runner.intelligence.higher_mind.objectives import quest_judge


def build(meter):  # noqa: ARG001
    def dropped(prompt, tool):  # noqa: ARG001
        raise RuntimeError("the judge call is dropped")

    def judge(kind, args):
        rows = quest_judge.rank_quests(args["items"], args["quests"], dropped, home_quest_id=args.get("home"))
        return {"chosen": [chosen for chosen, ranking in rows]}
    return judge

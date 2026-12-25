"""CURRENT: the production deterministic halves of the judges, driven with a scripted provider: the quest judge's ``rank_quests`` and the sufficiency
gate's ``collect_abridged_items`` / ``unfetched_abridged`` are the live functions. Zero model calls."""
from hubofhubs.api import sufficiency
from quest_ai_runner.intelligence.higher_mind.objectives import quest_judge


def build(meter):  # noqa: ARG001
    def judge(kind, args):
        if kind == "quest_rank":
            def call(prompt, tool):  # noqa: ARG001
                if args["raw"] == "__raise__":
                    raise RuntimeError("judge down")
                return args["raw"]
            res = quest_judge.rank_quests(args["items"], args["quests"], call, home_quest_id=args.get("home"),
                                          fallback_order=args.get("fallback"))
            return {"results": [[c, r] for c, r in res]}
        if kind == "sufficiency":
            items = sufficiency.collect_abridged_items(args["cards"])
            pending = sufficiency.unfetched_abridged(items, args["executed"])
            return {"pending": [i.label for i in pending],
                    "notice": bool(sufficiency.render_abridged_notice(pending))}
        raise ValueError(kind)
    return judge

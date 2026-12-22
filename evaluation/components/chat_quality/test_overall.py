"""The Tier 4 set of overall Quest AI (datasets/overall.json): 30 diverse cases over every surface, each valid and checkable.
Run:  .venv/bin/python3 -m pytest evaluation/components/chat_quality/test_overall.py -q"""
import runner

AREAS = ("chat", "saving", "multi-step", "own records", "next focus", "deep routing", "quest creation", "placing solutions", "applying solutions")


def test_thirty_cases_cover_every_area():
    cases = runner.load_cases("overall")
    assert [c["id"] for c in cases] == [f"OVR-{n:02d}" for n in range(1, 31)]
    covered = {c["area"].split(":")[0] for c in cases}
    assert covered == set(AREAS)


def test_app_actions_name_their_steps():
    for case in runner.load_cases("overall"):
        for step in case.get("api_steps") or []:
            assert {"name", "method", "path"} <= set(step), case["id"]
            assert step["path"].startswith("/api/")


def test_fill_reads_quest_ids_and_earlier_replies():
    world = {"quests": {"family": "quest_1"}}
    replies = {"match": {"matches": [{"origin": "@a/b"}]}}
    assert runner.fill({"p": "/q/{quest:family}", "o": "{reply:match.matches.0.origin}"}, world, replies) == {"p": "/q/quest_1", "o": "@a/b"}

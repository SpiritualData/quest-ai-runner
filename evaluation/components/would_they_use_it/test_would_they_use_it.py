"""The scoring and the counting of reviews, on made-up reviews. No model is called. Run by its path."""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from would_they_use_it import interface, keep_reviews, prepare, score  # noqa: E402

V1 = {"version": "qar=a backend=b model=m", "hub": "h1"}
V2 = {"version": "qar=c backend=b model=m", "hub": "h1"}
OTHER_HUB = {"version": V1["version"], "hub": "h2"}


def ratings(purpose, rest=1):
    return {name: purpose if name == "purpose" else rest for name in interface.NAMES}


def review(number, purpose=1, stops=False):
    issues = [{"severity": "stops me", "where": "day 1", "saw": "made up", "better": "made up"}] if stops else []
    return {"id": f"P-{number:03d}", "judge": "made-up", "tried": "nothing", "seen_in_quest": "made up", "issues": issues, "assistant": ratings(purpose), "usual_way": ratings(0.5, 0.5),
            "decision": "try", "feedback": "I made this up."}


@pytest.fixture
def folder(tmp_path, monkeypatch):
    shutil.copy(HERE / "cases.json", tmp_path)
    monkeypatch.setattr(interface, "HERE", tmp_path)
    return tmp_path


def keep(folder, name, rows, played=V1):
    path = folder / f"{name}.json"
    path.write_text(json.dumps(rows))
    keep_reviews.keep(played, [str(path)])
    return interface.reviews()


def cases():
    return {case["id"]: case for case in json.loads((HERE / "cases.json").read_text())}


def one(identifier, way="assistant"):
    return score.score_case(interface.reader(way), cases()[identifier])


def thirty(purpose=1):
    return [review(n, purpose) for n in range(1, 31)]


def test_the_hundred_and_the_first_thirty():
    people = [case for case in cases().values() if case["kind"] == "perspective"]
    assert len(people) == 100 and len({case["args"]["doubt"] for case in people}) == 100
    assert [case["id"] for case in people if case["stratum"].startswith("first-")] == [f"P-{n:03d}" for n in range(1, 31)]
    assert {case["area"] for case in people} == {case["area"] for case in people[:30]} == set(keep_reviews.AREAS)
    everybody, first = Counter(c["area"] for c in people), Counter(c["area"] for c in people[:30])
    assert all(abs(first[area] - 0.3 * count) < 1 for area, count in everybody.items())


@pytest.mark.parametrize("purpose, rest, got, ok", [(1, 1, 1.0, True), (0.5, 1, 0.75, True), (0.75, 0.75, 0.75, True), (0.5, 0.75, 0.625, False), (0, 1, 0.5, False)])
def test_value_and_the_level_that_passes(purpose, rest, got, ok):
    assert interface.value(ratings(purpose, rest)) == got and (got >= score.LIKELY) is ok


def test_nobody_asked_is_an_error_never_a_zero(folder):
    with pytest.raises(interface.NotAsked):
        one("P-001")
    assert not one("A-1")["ok"]


def test_the_one_skeptic_counts_once_on_a_version_and_hub(folder):
    keep(folder, "one", [review(1, 0.5)])
    assert one("A-1")["ok"] and one("P-001")["ok"] and one("P-001", "usual_way")["value"] == 0.5
    assert keep(folder, "again", [review(1)])["P-001"]["run"] == "one"
    assert keep(folder, "hub-moved-on", [review(1)], OTHER_HUB)["P-001"]["hub"] == "h2"


def test_thirty_count_once_and_one_asked_again_never_replaces_a_result(folder):
    keep(folder, "thirty", [review(n, 1 if n <= 27 else 0, stops=n > 27) for n in range(1, 31)])
    assert sum(one(f"P-{n:03d}")["ok"] for n in range(1, 31)) == 27 and one("A-1")["ok"]
    keep(folder, "alone", [review(30)])
    keep(folder, "same-version", thirty())
    assert not one("P-030")["ok"] and one("P-030")["stops"] == 1 and interface.reviews()["P-030"]["run"] == "thirty"
    keep(folder, "next", thirty(), V2)
    assert one("P-030")["ok"] and one("A-1")["ok"]


def test_part_of_the_thirty_and_a_review_that_never_looked_in_quest_do_not_count(folder):
    unseen = review(3)
    unseen["seen_in_quest"] = ""
    assert keep(folder, "part", [review(1), review(2)]) == {}
    assert keep(folder, "unseen", [unseen, {"id": "P-004", "error": "no review"}]) == {}
    assert not one("A-1")["ok"]


@pytest.mark.parametrize("other", [V2, OTHER_HUB])
def test_a_later_review_counts_only_on_the_version_and_hub_of_the_thirty(folder, other):
    keep(folder, "dozen", [review(n) for n in range(31, 43)], other)
    keep(folder, "thirty", thirty())
    with pytest.raises(interface.NotAsked):
        one("P-031")
    keep(folder, "rest", [review(n) for n in range(31, 101)])
    assert one("P-031")["ok"] and one("P-100")["ok"]


def test_uncommitted_or_moved_code_counts_for_nothing(folder):
    for mark in ("+dirty", "+moved"):
        assert keep(folder, f"run{mark}", thirty(), {"version": V1["version"], "hub": "h1" + mark}) == {}
    assert len((folder / "rounds.jsonl").read_text().splitlines()) == 60


def test_a_review_that_names_another_hub_is_refused(folder):
    with pytest.raises(SystemExit):
        keep(folder, "mixed", [{**review(1), "hub": "h2"}])


def test_the_sheet_keeps_the_owners_feedback(folder):
    keep(folder, "one", [review(1)])
    sheet = folder / "perspectives.csv"
    lines = sheet.read_text().splitlines()
    lines[1] += "look at this"
    sheet.write_text("\n".join(lines) + "\n")
    keep_reviews.table(interface.reviews())
    assert "look at this" in sheet.read_text()


def test_each_reviewer_gets_an_account_of_their_own_and_is_not_told_what_is_hoped_for(tmp_path):
    copy = tmp_path / "evaluation" / "components" / "would_they_use_it"
    copy.mkdir(parents=True)
    (tmp_path / "metrics.csv").write_text('metric_id,bar\nmetric-would-they-use-it,"90 of\n100"\nmetric-other,x\n')
    (tmp_path / "page.md").write_text("Would they use it: 90 of 100\nAnother line\n")
    prepare.strip(tmp_path)
    assert not copy.exists()
    left = (tmp_path / "metrics.csv").read_text() + (tmp_path / "page.md").read_text()
    assert "90 of" not in left and "metric-other" in left
    prepare.command(tmp_path, "P-007", tmp_path / "backend", tmp_path / "accounts", "some-model")
    assert "eval-account-207.env" in (tmp_path / "run-P-007").read_text()
    how = (HERE / "how_to_review.md").read_text()
    assert not any(word in how for word in ("0.75 or more", "27 of", "90 of", "Tier", "tier", " bar "))

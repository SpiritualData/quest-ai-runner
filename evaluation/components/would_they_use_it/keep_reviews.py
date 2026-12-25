"""Keep what the reviewers said: ``python keep_reviews.py DIR RESULT.json [...]`` takes the folder ``prepare.py`` made and the results of ``review_with_subagents.js`` played in it, and writes three
files. ``reviews.json`` holds the reviews that count, which the metric reads. ``rounds.jsonl`` holds every review ever given, so none is lost. ``perspectives.csv`` has one line for each perspective,
for a sheet; what the owner wrote in its feedback column is kept. No model is called.

``DIR/version.json`` says what was played: ``version`` (this repository, the backend and the model) and ``hub`` (the hub's version). Both are recorded with each review.

What counts is fixed here, so a result can't be bought by asking again:
* the thirty count only when one result file holds all thirty, and never twice on the same version and hub;
* before that, a result file holding only P-001 of the thirty is the one skeptic, and counts once on a version and hub;
* each of the later seventy counts once on a version and hub;
* nothing counts when the code had uncommitted changes (``+dirty``) or changed between preparing the folder and keeping the results (``+moved``).
Anything else is a try that shows whether a fix helped: it is kept in ``rounds.jsonl`` and counts for nothing."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from would_they_use_it import interface, prepare  # noqa: E402
from would_they_use_it.interface import FIRST, incomplete, number, played_on, value  # noqa: E402

AREAS = {"owner": "The author", "work": "Job and family", "new": "Retired or new to AI", "strain": "In grief or under stress", "letdown": "Let down by an assistant before", "volunteer": "Volunteer coordinator",
         "teammate": "Gets asks from someone else's AI", "ops": "Operations lead", "privacy": "Privacy", "access": "Accessibility", "behaviour": "Behaviour science", "philosophy": "Philosophy",
         "engineer": "Engineer who would run it", "payer": "Pays for it"}
HEADER = ["Id", "Who", "Rating of the assistant", "In their words", "Would they use it", "Rating of their usual way", "Biggest issue", "What would solve it", "What they did", "What Quest held after",
          "Their week", "How they do it now", "Their doubt", "Kind", "First run in", "Version played", "Hub version", "Feedback from the owner"]


def cases() -> List[Dict[str, Any]]:
    return [case for case in json.loads((interface.HERE / "cases.json").read_text(encoding="utf-8")) if case["kind"] == "perspective"]


def read(paths: List[str], played: Dict[str, str]) -> Dict[str, Dict[str, Dict[str, Any]]]:
    """The complete reviews of each result file, keyed by run name and perspective id."""
    known = {case["id"]: case["args"] for case in cases()}
    runs: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for name in paths:
        found = json.loads(Path(name).read_text(encoding="utf-8"))
        run = runs.setdefault(Path(name).stem, {})
        for one in found["result"] if isinstance(found, dict) else found:
            lacks = one.get("error") or incomplete(one)
            if lacks or one["id"] not in known:
                print(f"{one['id']}: {lacks or 'no such perspective'}; not kept")
                continue
            if one.get("hub", played["hub"]) != played["hub"]:
                sys.exit(f"{name}: {one['id']} names another hub version than the folder it was played in; nothing kept")
            run[one["id"]] = {**{key: item for key, item in one.items() if key != "id"}, "judge": f"ai:{one['judge']}", "perspective": known[one["id"]], "version": played["version"], "hub": played["hub"],
                              "run": Path(name).stem}
    return runs


def count(said: Dict[str, Any], run: Dict[str, Dict[str, Any]], played: Dict[str, str]) -> List[str]:
    """Put into ``said`` what of one run counts, and return the ids that do."""
    on = (played["version"], played["hub"])
    if any(mark in part for part in on for mark in ("+dirty", "+moved")):
        return []
    first = {i: one for i, one in run.items() if number(i) <= FIRST}
    held = {i: one for i, one in said.items() if number(i) <= FIRST}
    again = lambda identifier: identifier in said and played_on(said[identifier]) == on
    taken: Dict[str, Dict[str, Any]] = {}
    if len(first) == FIRST:
        if not (len(held) == FIRST and {played_on(one) for one in held.values()} == {on}):
            for identifier in held:
                del said[identifier]
            taken.update(first)
    elif set(first) == {"P-001"} and len(held) < FIRST and not again("P-001"):
        taken.update(first)
    taken.update({i: one for i, one in run.items() if number(i) > FIRST and not again(i)})
    said.update(taken)
    return sorted(taken)


def keep(played: Dict[str, str], paths: List[str]) -> None:
    said = interface.reviews()
    for name, run in read(paths, played).items():
        taken = count(said, run, played)
        with (interface.HERE / "rounds.jsonl").open("a", encoding="utf-8") as history:
            for identifier, one in sorted(run.items()):
                history.write(json.dumps({"id": identifier, "counted": identifier in taken, **one}, ensure_ascii=False, sort_keys=True) + "\n")
        likely = sum(value(one["assistant"]) >= 0.75 for one in run.values())
        stopped = sum(any(issue["severity"] == "stops me" for issue in one["issues"]) for one in run.values())
        print(f"{name}: {len(run)} reviews, {likely} at the level that means likely, {stopped} with something that stops them, {len(taken)} counted")
    (interface.HERE / "reviews.json").write_text(json.dumps(said, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    table(said)


def table(said: Dict[str, Any]) -> None:
    path = interface.HERE / "perspectives.csv"
    notes: Dict[str, str] = {}
    if path.is_file():
        with path.open(newline="", encoding="utf-8") as handle:
            notes = {row["Id"]: row.get("Feedback from the owner") or "" for row in csv.DictReader(handle)}
    with path.open("w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(HEADER)
        for case in cases():
            a, one = case["args"], said.get(case["id"])
            worst = (one["issues"] or [{"saw": "", "better": "", "where": ""}])[0] if one else {}
            rated = [value(one["assistant"]), one["feedback"], one["decision"], value(one["usual_way"]), f"{worst['where']}: {worst['saw']}".strip(": "), worst["better"], one.get("tried", ""),
                     one["seen_in_quest"]] if one else [""] * 6 + [a["tests"], ""]
            out.writerow([case["id"], a["who"], *rated, a["case"], a["usual_way"], a["doubt"], AREAS[case["area"]], "Tier 4" if number(case["id"]) <= FIRST else "Tier 5",
                          one["version"] if one else "", one["hub"] if one else "", notes.get(case["id"], "")])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    keep(prepare.played(Path(sys.argv[1])), sys.argv[2:])

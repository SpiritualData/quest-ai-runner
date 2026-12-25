"""Offline tests for select_a_rep: the case file is well
formed, the selected arm runs, and the scorer separates a good function from a bad one. No model call, no network.
Run: .venv/bin/python3 -m pytest evaluation/components/test_anatomy_components.py -q -p no:cacheprovider"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402,F401
from select_a_rep import score as rep_score  # noqa: E402

METER = common.CallMeter(max_calls=0)


def cases(name):
    return json.loads((HERE / name / "cases.json").read_text())


def test_case_files_have_unique_ids_and_enough_cases():
    found = cases("select_a_rep")
    assert len({c["id"] for c in found}) == len(found) >= 9


def test_select_a_rep_scores_the_label_and_the_floor_loses():
    live = common.load_impl("persona_resolver_precedence", "select_a_rep")(METER)
    floor = common.load_impl("first_registered", "select_a_rep")(METER)
    live_ok = sum(rep_score.score_case(live, c)["ok"] for c in cases("select_a_rep"))
    floor_ok = sum(rep_score.score_case(floor, c)["ok"] for c in cases("select_a_rep"))
    assert live_ok > floor_ok

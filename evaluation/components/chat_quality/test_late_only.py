import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge as J  # noqa: E402

CASE = {"id": "X", "suite": "breadth", "max_seconds": 15}
LATE = {"hard_failures": ["max_seconds 15: turn 1 took 17s"], "checks": [{"name": "max_seconds 15: turn 1 took 17s", "ok": False}]}


def judged(*items):
    return {"verdict": {"score": 1.0 if all(items) else 0.8, "routing_ok": True, "side_effects_ok": True, "rubric": [{"pass": p} for p in items]}}


def test_a_slow_reply_is_right_only_when_every_item_holds():
    assert J.right_apart_from_time(CASE, LATE, judged(True, True))
    assert not J.right_apart_from_time(CASE, LATE, judged(True, False))

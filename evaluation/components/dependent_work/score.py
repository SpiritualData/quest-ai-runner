"""Scored as a chat-quality case is (``chat_quality.score``), over the ``dependent_work`` suite alone."""
from chat_quality.score import input_of, route_summary, score_case, scored  # noqa: F401  (the harness reads these names)

CASES = "../chat_quality/datasets/dependent_work.json"


def load_cases():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chat_quality"))
    import runner
    return runner.load_cases("dependent_work")

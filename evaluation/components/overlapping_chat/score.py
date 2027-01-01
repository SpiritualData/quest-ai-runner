"""Scored as a chat-quality case is (``chat_quality.score``), over the ``overlapping_chat`` suite alone."""
from chat_quality.score import input_of, route_summary, score_case, scored  # noqa: F401  (the harness reads these names)

CASES = "../chat_quality/datasets/overlapping_chat.json"


def load_cases():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chat_quality"))
    import runner
    return runner.load_cases("overlapping_chat")

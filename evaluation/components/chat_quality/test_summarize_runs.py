import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from summarize_runs import against, read_run, report  # noqa: E402


def a_run(folder, passed):
    (folder / "raw").mkdir(parents=True)
    for case, ok in passed.items():
        (folder / "raw" / f"{case}.json").write_text(json.dumps({"id": case, "passed": ok, "seconds": 10}))
    (folder / "calls.jsonl").write_text("".join(json.dumps({"case": c}) + "\n" for c in passed for _ in range(3)))
    return read_run(folder)


def test_a_case_that_always_passed_and_never_passes_now_is_named(tmp_path):
    before = [a_run(tmp_path / f"b{i}", {"A": True, "B": i == 0}) for i in range(3)]
    after = [a_run(tmp_path / f"a{i}", {"A": False, "B": True}) for i in range(3)]
    assert against(before, after) == (True, ["A"])
    assert "model calls per case: 3.0" in report(after)

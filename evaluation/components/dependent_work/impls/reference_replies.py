"""VALIDITY (offline, no model): each case's checks accept the stored tasks and records it describes and reject a chat that got the order wrong."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "chat_quality"))
import dependency  # noqa: E402
import runner  # noqa: E402
from chat_quality.impls import reference_replies as replies_arm  # noqa: E402


def reference(case):
    """Stored tasks that do everything ``expect_tasks`` and ``finish`` ask. A task's words are its name, matched by name alone here."""
    expected = case["expect_tasks"]
    tasks = [{"id": t["name"], "text": t["name"], "needs": t.get("needs") or [], "run_when": t.get("run_when") or ("prev_met" if t.get("needs") else "always"),
              "state": "held" if t.get("needs") else "released"} for t in expected]
    finish = [{"http": 200, "states": dict(step["expect"])} for step in case.get("finish") or []]
    return {"tasks": tasks, "finish": finish}


def build(meter):
    replies = replies_arm.build(meter)

    def converse(case):
        record = replies(case)          # the reply checks, as chat_quality validates its own
        if "expect_tasks" not in case or not record["passed"]:
            return record
        by_name = dict(case, expect_tasks=[dict(t, match=[rf"^{t['name']}$"]) for t in case["expect_tasks"]])
        good = reference(case)
        failed = [c["name"] for c in dependency.checks(by_name, good) if not c["ok"]]
        flat = {"tasks": [dict(t, needs=[], state="released") for t in good["tasks"]] or [{"id": "x", "text": "x"}], "finish": []}
        ordered = any(t.get("needs") for t in case["expect_tasks"])
        rejected = any(not c["ok"] for c in dependency.checks(by_name, flat)) if ordered or not good["tasks"] else True
        ok = not failed and rejected
        return dict(record, passed=ok, score=1.0 if ok else 0.0,
                    judged={"summary": "reference tasks accepted, unordered tasks rejected" if ok else f"accepted={failed} rejected={rejected}"})
    return converse

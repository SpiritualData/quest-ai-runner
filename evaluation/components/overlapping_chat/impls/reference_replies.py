"""VALIDITY (offline, no model): each case's checks accept what ``expect_overlap`` describes and reject a chat that lost the replies."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "chat_quality"))
import overlap  # noqa: E402
import runner  # noqa: E402


def reference(case):
    """An observation that does everything ``expect_overlap`` asks."""
    expect = case["expect_overlap"]
    sent = [0] + [n for n, step in enumerate(case["followups"], 1) if "message" in step]
    counts = {int(i): n for i, n in (expect.get("replies_to") or {}).items()}
    names = {int(i): v for i, v in (expect.get("answered_by") or {}).items()}
    for index, who in names.items():
        counts[index] = len(who)
    total = expect.get("ai_replies", sum(counts.values()))
    total = total[0] if isinstance(total, list) else total
    free = [i for i in [*(expect.get("reply_order") or []), *sent] if i not in counts]
    for index in dict.fromkeys(free):
        counts[index] = int(sum(counts.values()) < total or index in (expect.get("reply_order") or []))
    order = expect.get("reply_order") or []
    answered = sorted((i for i in sent for _ in range(counts.get(i, 0))), key=lambda i: order.index(i) if i in order else len(order))
    taken = {}
    replies = []
    for place, index in enumerate(answered):
        taken[index] = taken.get(index, 0) + 1
        by = (names.get(index) or ["Quest AI"] * taken[index])[taken[index] - 1]
        replies.append({"to": index, "text": "Done.", "by": by, "position": len(sent) + place, "note": False})
    relations = {str(i): [v[0] if isinstance(v, list) else v] for i, v in (expect.get("relations") or {}).items()}
    steps = list(enumerate(case["followups"], 1))
    return {"messages": [{"index": i, "stored": 1, "position": p} for p, i in enumerate(sent)], "replies": replies, "relations": relations,
            "overlapped": {str(n): True for n, _ in steps},
            "stops": {str(n): (expect.get("stops") or {}).get(str(n), "stopped") for n, step in steps if "stop" in step}}


def build(meter):  # noqa: ARG001
    def converse(case):
        runner.validate_case(case, "reference_replies")
        good = reference(case)
        failed = [c["name"] for c in overlap.checks(case, good) if not c["ok"]]
        lost = dict(good, replies=[], overlapped={k: False for k in good["overlapped"]})
        rejected = any(not c["ok"] for c in overlap.checks(case, lost))
        ok = not failed and rejected
        note = "reference chat accepted, lost replies rejected" if ok else f"accepted={failed} rejected={rejected}"
        return {"passed": ok, "score": 1.0 if ok else 0.0, "precheck": {"hard_failures": failed}, "judged": {"summary": note}, "error": None, "seconds": 0}
    return converse

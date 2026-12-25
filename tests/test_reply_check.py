"""The reply check (the hub's Decision Check on a chat reply), offline with a scripted cheap-tier model: a claim of a change the record does not hold is removed alone."""
import json
from types import SimpleNamespace


REPLY = "I read the plan. I added the weekly task to the quest. The deadline is on the plan."
EXECUTED = "Changes made this turn:\n- tool create_note: a note on the plan"


def scripted(replies):
    seen = []

    def ask(prompt):
        seen.append(prompt)
        for key, answer in replies.items():
            if key in prompt:
                return json.dumps(answer)
        return json.dumps({"findings": []})
    ask.seen = seen
    return ask


def turn(enabled=True):
    cfg = SimpleNamespace(reply_check=enabled, reply_check_tier="fast", reply_check_max_calls=6)
    return SimpleNamespace(cfg=cfg), SimpleNamespace(gathered=[{"locator": "doc", "text": "The plan: deadline is Friday."}], exec_record=None, _ctx_meta={"participants": [{"name": "Sam"}]})


def test_a_failed_chat_evaluation_case_becomes_a_mistake_of_the_view_its_recorded_facts_name():
    from quest_ai_runner.intelligence.critical_thinking.decision_check.mistake_sources import eval_failure_mistakes
    rows = [{"case_id": "A", "passed": False, "reply": "Total is 300.", "reason": "figures never read", "unsupported_figures": ["300"], "reads_seen": [{"text": "revenue page"}]},
            {"case_id": "B", "passed": False, "reply": "Nothing changed.", "reason": "it did change", "unexpected_writes": ["goal added"], "changes": ["goal added x"]},
            {"case_id": "C", "passed": False, "reply": "Rude.", "reason": "tone"},
            {"case_id": "D", "passed": True, "reply": "ok", "unsupported_figures": ["1"]}]
    got = eval_failure_mistakes(rows, "2026-11-08")
    assert [(m.check_id, m.case_id, m.source) for m in got] == [("reads", "A", "eval_failure"), ("actions", "B", "eval_failure")]
    assert got[0].input_slice == "revenue page" and got[1].input_slice == "goal added x" and got[1].right == "it did change"

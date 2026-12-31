"""A queued task's ask of a person is judged on whether the work needs it; its other changes are judged on the brief alone."""
from hubofhubs.api import Operation
from hubofhubs.intelligence.mind.request_flow import Parts, Step

from quest_ai_runner.consciousness.request_intake.task_turn import ASK_NEEDED, TASK_AGREEMENT, task_is_asked

BRIEF = "Publish the listing."


def judged_by(verdicts):
    seen = []

    def not_asked_for(said, changes, standards):
        seen.append((said, [(operation.does, step.operation) for operation, step in changes]))
        return [verdicts.get(step.operation, "") for _, step in changes]

    parts = Parts(None, None, None, not_asked_for, None)
    return task_is_asked(parts).not_asked_for, seen


def change(name):
    return Operation(name, f"does {name}", effect="adds"), Step(name, {}, BRIEF)


def test_an_ask_carries_the_agreement_and_other_changes_do_not():
    check, seen = judged_by({"add_note": "refused"})
    changes = [change("add_note"), change("hand_to_deep_worker"), change("ask_person")]
    assert check(BRIEF, changes, [(), (), ()]) == ["refused", "", ""]
    assert seen == [(BRIEF, [("does add_note", "add_note")]), (BRIEF + TASK_AGREEMENT, [(ASK_NEEDED, "ask_person")])]


def test_handing_to_the_worker_alone_calls_no_judge():
    check, seen = judged_by({})
    assert check(BRIEF, [change("hand_to_deep_worker")], [()]) == [""]
    assert seen == []

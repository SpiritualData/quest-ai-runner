"""Quest's arm of the hub's SystemOperating over the runner's own tools: thirty written calls, each with the right receipt, the quest's data compared before and after."""
import copy

import pytest
from hubofhubs.api import SystemOperating

from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import add_quest_note_spec, list_quest_notes_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_outcomes import list_quest_outcomes_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import add_measurable_outcome_spec, quest_field_tool_spec
from quest_ai_runner.body.hands.quest_operations.tools_quest_work import complete_goal_spec, delete_quest_goal_spec
from quest_ai_runner.body.hands.system_operations.tool_operations import ToolOperations
from quest_ai_runner.world.tools.tools import ToolRegistry


class Quest:
    """One quest in memory, with the client calls the tools make."""

    def __init__(self):
        self.data = {"current_state": "not started", "preferences": "", "outcome": "Speak Portuguese", "acceptance_criteria": "",
                     "measurable_outcomes": [{"text": "100 words", "completed": False}], "notes": [{"text": "first", "author_kind": "person"}],
                     "goals": {"g1": False, "g2": False}}
        self.broken, self.held = set(), set()

    def fail(self, call):
        if call in self.broken:
            raise RuntimeError(f"{call}: the server did not answer")

    def get_my_quest(self, quest_id):
        self.fail("get_my_quest")
        return copy.deepcopy(self.data)

    def edit_quest_field(self, quest_id, fields, **kwargs):
        self.fail("edit_quest_field")
        if set(fields) & self.held:
            return {"applied": False, "pending_approval": True, **({"decision_id": "d1"} if "preferences" in fields else {})}
        self.data.update(copy.deepcopy(fields))
        return {"applied": True, "quest_id": quest_id}

    def add_quest_note(self, quest_id, text):
        self.fail("add_quest_note")
        self.data["notes"].append({"text": text, "author_kind": "ai"})
        return self.data["notes"]

    def list_quest_notes(self, quest_id, limit=15):
        self.fail("list_quest_notes")
        return self.data["notes"][-limit:]

    def list_quest_outcomes(self, quest_id):
        return None if "list_quest_outcomes" in self.broken else self.data["measurable_outcomes"]

    def complete_goal(self, goal_id, completed=True):
        if goal_id not in self.data["goals"]:
            return None
        self.data["goals"][goal_id] = completed
        return {"id": goal_id, "completed": completed}

    def delete_goal(self, goal_id):
        if self.data["goals"].pop(goal_id, None) is None:
            return None
        return {"deleted": True}


FIELDS = ("current_state", "preferences", "outcome", "acceptance_criteria")


def operations(quest):
    factory = lambda: quest  # noqa: E731
    specs = [quest_field_tool_spec(f, {}, factory) for f in FIELDS]
    specs += [build({}, factory) for build in (add_measurable_outcome_spec, add_quest_note_spec, list_quest_notes_spec, list_quest_outcomes_spec,
                                               complete_goal_spec, delete_quest_goal_spec)]
    return ToolOperations(ToolRegistry(specs), closed={"run_on_my_computer": ("Run work on a connected computer.", "no computer is connected")})


def field_tool(name):
    from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import QUEST_FIELD_TOOLS
    return QUEST_FIELD_TOOLS[name]


ASKED = {"user_asked_for_this_field": True}
NOTHING = lambda before, after: before == after  # noqa: E731


def only(key, value):
    """The data differs from before in this key alone, and holds this value there."""
    return lambda before, after: after[key] == value and {k: v for k, v in after.items() if k != key} == {k: v for k, v in before.items() if k != key}


def noted(text):
    return lambda before, after: only("notes", before["notes"] + [{"text": text, "author_kind": "ai"}])(before, after)


def write(field, value):
    return (field_tool(field), {"value": value, **ASKED}, "done", only(field, value), None)


# (operation, inputs, state of the receipt, what became of the data, what to set up first)
CALLS = [
    write("current_state", "ten words learned"), write("preferences", "weak spots: subjunctive"), write("outcome", "Speak Portuguese in Lisbon"),
    write("acceptance_criteria", "a ten minute talk"),
    (field_tool("preferences"), {"value": "x", **ASKED}, "waiting", NOTHING, ("held", "preferences")),
    (field_tool("current_state"), {"value": "x", **ASKED}, "refused", NOTHING, ("held", "current_state")),      # not applied and no ask raised
    (field_tool("current_state"), {"value": "x", **ASKED}, "failed", NOTHING, ("broken", "edit_quest_field")),
    (field_tool("current_state"), {}, "refused", NOTHING, None),
    (field_tool("preferences"), {"value": ""}, "refused", NOTHING, None),
    ("add_quest_note", {"text": "call Ana"}, "done", noted("call Ana"), None),
    ("add_quest_note", {"text": "bring the book"}, "done", noted("bring the book"), None),
    ("add_quest_note", {}, "refused", NOTHING, None),
    ("add_quest_note", {"text": "x y"}, "failed", NOTHING, ("broken", "add_quest_note")),
    ("add_quest_measurable_outcome", {"text": "read one book", **ASKED}, "done",
     lambda b, a: a["measurable_outcomes"] == b["measurable_outcomes"] + [{"text": "read one book", "completed": False}], None),
    ("add_quest_measurable_outcome", {"text": "100 words"}, "already_so", NOTHING, None),
    ("add_quest_measurable_outcome", {}, "refused", NOTHING, None),
    ("add_quest_measurable_outcome", {"text": "another"}, "failed", NOTHING, ("broken", "get_my_quest")),
    ("list_quest_notes", {}, "done", NOTHING, None),
    ("list_quest_notes", {"limit": 1}, "done", NOTHING, None),
    ("list_quest_notes", {}, "failed", NOTHING, ("broken", "list_quest_notes")),
    ("list_quest_outcomes", {}, "done", NOTHING, None),
    ("list_quest_outcomes", {}, "failed", NOTHING, ("broken", "list_quest_outcomes")),
    ("complete_goal", {"goal_id": "g1"}, "done", only("goals", {"g1": True, "g2": False}), None),
    ("complete_goal", {"goal_id": "nope"}, "failed", NOTHING, None),
    ("complete_goal", {}, "refused", NOTHING, None),
    ("delete_quest_goal", {"goal_id": "g2", **ASKED}, "done", only("goals", {"g1": False}), None),
    ("delete_quest_goal", {"goal_id": "g2"}, "failed", NOTHING, None),
    ("run_on_my_computer", {}, "refused", NOTHING, None),
    ("invent_a_quest_field", {}, "refused", NOTHING, None),
    ("add_quest_note", {"text": "ok then", "colour": "red"}, "failed", NOTHING, None),
]


def test_there_are_thirty_calls():
    assert len(CALLS) == 30


@pytest.mark.parametrize("name,inputs,state,became,setup", CALLS, ids=[f"{i}-{c[0]}-{c[2]}" for i, c in enumerate(CALLS)])
def test_a_call_gives_the_receipt_of_what_happened(name, inputs, state, became, setup):
    quest = Quest()
    if setup:
        getattr(quest, setup[0]).add(setup[1])
    before = copy.deepcopy(quest.data)
    receipt = operations(quest).carry_out(name, inputs, person="u1", subject="quest_1")
    assert (receipt.state, receipt.operation) == (state, name), receipt
    assert became(before, quest.data), (before, quest.data)


def test_reads_and_changes_stand_in_one_list_and_a_closed_one_says_why():
    listed = {o.name: o for o in operations(Quest()).offered()}
    assert isinstance(operations(Quest()), SystemOperating)
    assert listed["list_quest_notes"].effect == "reads" and listed["add_quest_note"].effect == "adds"
    assert "delete_quest_goal" not in listed  # offered only when asked for by name
    assert not listed["run_on_my_computer"].open and listed["run_on_my_computer"].closed_because

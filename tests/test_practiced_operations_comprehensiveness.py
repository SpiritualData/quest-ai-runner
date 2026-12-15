"""Comprehensiveness of the practiced-operations catalog: every standard tool is classified, every direct entry is well formed,
no two entries share an example, and the direct path actually carries a confirmed operation out."""
from quest_ai_runner.body.muscle_memory.standard_operations import (
    MIN_EXAMPLES, STANDARD_OPERATIONS, TOOL_PATHS, carry_out_request, practiced_operations_coverage)
from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS


def test_every_standard_tool_is_classified_with_a_reason():
    for name in STANDARD_TOOL_BUILDERS:
        row = TOOL_PATHS.get(name)
        assert row is not None, f"{name} has no path classification"
        assert row["path"] in ("direct", "ask_first", "planner")
        assert row["reason"].strip()


def test_every_direct_entry_has_enough_varied_examples_steps_and_reply():
    direct_names = {name for name, row in TOOL_PATHS.items() if row["path"] == "direct"}
    by_name = {operation["name"]: operation for operation in STANDARD_OPERATIONS}
    for operation in STANDARD_OPERATIONS:
        steps = operation.get("steps") or []
        assert steps, f"{operation['name']} declares no steps"
        for step in steps:
            assert step["call"] in STANDARD_TOOL_BUILDERS or step["call"] in by_name, (
                f"{operation['name']} step calls {step['call']!r}, which is neither a standard tool nor another entry")
        assert len(operation.get("examples") or ()) >= MIN_EXAMPLES, f"{operation['name']} has fewer than {MIN_EXAMPLES} examples"
        assert operation.get("reply") in ("result", "say")
    # Every tool a direct entry's steps touch is itself classified direct.
    for operation in STANDARD_OPERATIONS:
        for tool in operation.get("tools") or ():
            if tool in TOOL_PATHS:
                assert TOOL_PATHS[tool]["path"] == "direct", f"{operation['name']} uses {tool}, classified {TOOL_PATHS[tool]['path']}"


def test_no_two_entries_share_an_example():
    seen = {}
    for operation in STANDARD_OPERATIONS:
        for example in operation.get("examples") or ():
            key = example.strip().lower()
            assert key not in seen, f"{example!r} appears in both {seen.get(key)} and {operation['name']}"
            seen[key] = operation["name"]


def test_every_required_argument_of_a_direct_entrys_first_step_is_fillable_or_from_context():
    # The first "from: request" step's arguments must each be something a request can supply (described as such).
    for operation in STANDARD_OPERATIONS:
        first = next((step for step in operation.get("steps") or () if step.get("from", "request") == "request"), None)
        if first is None:
            continue
        for name, description in (first.get("arguments") or {}).items():
            assert isinstance(description, str) and description.strip(), (
                f"{operation['name']} step {first['call']} argument {name} has no description of where it comes from")


def test_the_coverage_table_lists_every_tool_once():
    rows = practiced_operations_coverage(case_tools=["get_schedule"])
    names = [row["tool"] for row in rows]
    assert len(names) == len(set(names)) == len(STANDARD_TOOL_BUILDERS)
    by_name = {row["tool"]: row for row in rows}
    assert by_name["get_schedule"]["exercised"] is True
    assert by_name["get_schedule"]["examples"] >= MIN_EXAMPLES
    assert by_name["send_quest_email"]["path"] == "ask_first"


def test_carry_out_request_runs_a_direct_read_with_one_model_call():
    def ask(prompt):
        return ('{"operation": "get_schedule", "confidence": 0.95, "whole_request": true, '
               '"calls": [{"call": "get_schedule", "arguments": {"day": "tomorrow"}}]}')

    calls = []

    def run_step(name, arguments):
        calls.append((name, dict(arguments)))
        return {"ok": True, "text": "free all day"}

    out = carry_out_request("what's on my schedule tomorrow", None, None, ask, run_step)
    assert out["direct"] is True
    assert out["model_calls"] == 1
    assert calls == [("get_schedule", {"day": "tomorrow"})]


def test_carry_out_request_falls_back_on_a_general_question():
    def ask(prompt):
        return '{"operation": "", "confidence": 0.9, "whole_request": false, "calls": []}'

    out = carry_out_request("how should I plan a week with three kids?", None, None, ask, lambda n, a: {"ok": True, "text": ""})
    assert out["direct"] is False


def test_carry_out_request_never_calls_a_tool_with_no_candidates():
    seen = []

    def ask(prompt):
        seen.append(prompt)
        return "{}"

    out = carry_out_request("tell me a joke", None, None, ask, lambda n, a: {"ok": True, "text": ""})
    assert out["direct"] is False
    assert seen == []

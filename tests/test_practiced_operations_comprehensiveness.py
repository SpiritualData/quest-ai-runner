"""Comprehensiveness of the practiced-operations catalog: every standard tool is an entry, its property is derived from its own ToolSpec and the catalog
and never contradicts it, every entry that the direct path may carry out is well formed, no two entries share an example, and the direct path carries a
confirmed operation out (or recognises and routes one that must not be carried out). Nothing here calls a model or the network."""
from collections import Counter

import pytest

from quest_ai_runner.body.muscle_memory.operation_catalog import ASK_FIRST, COMPOSED, DECLARED, PROPERTIES, READ, TEXT, WRITE_STATED
from quest_ai_runner.body.muscle_memory.standard_operations import (
    MIN_EXAMPLES, carry_out_request, learnable_wording, learn_from_direct_turn, practiced_operations_coverage, standard_operations)
from quest_ai_runner.body.muscle_memory.tool_entries import ROUTE_STEP, contradictions, is_direct, property_of, route_call, standard_specs
from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS


def test_every_standard_tool_builds_a_spec_and_has_an_entry():
    specs = standard_specs()
    assert set(specs) == set(STANDARD_TOOL_BUILDERS), "a builder returned no spec under the catalog environment"
    used = {tool for operation in standard_operations() for tool in operation["tools"]}
    assert set(specs) <= used, f"no entry uses {sorted(set(specs) - used)}"
    rows = practiced_operations_coverage()
    assert [row["tool"] for row in rows] == list(specs)
    assert all(row["property"] in PROPERTIES and row["reason"].strip() and row["entries"] for row in rows)


def test_the_catalog_holds_no_stale_row():
    specs = standard_specs()
    assert set(DECLARED) <= set(specs) and set(TEXT) <= set(specs)
    hand = {operation["name"] for operation in standard_operations()} - set(specs)
    assert hand == {"current_goals", "recent_changes", "add_goal", "place_goal_at_time", "move_goal", "move_goal_to_period"}


def test_a_read_is_derived_from_the_spec_and_a_mutating_tool_needs_a_declaration():
    specs = standard_specs()
    for name, spec in specs.items():
        if name not in DECLARED:
            assert spec.mutates is False, f"{name} changes something and is not declared"
            assert property_of(name, spec)["property"] == READ
        else:
            assert DECLARED[name][0] in PROPERTIES and DECLARED[name][1].strip()

    class Mutating:
        mutates = True

    with pytest.raises(KeyError):
        property_of("a_new_tool_that_writes", Mutating())


def test_no_property_contradicts_a_toolspec():
    assert contradictions(standard_operations(), standard_specs()) == []
    specs = standard_specs()
    wrong = [dict(operation, property=READ, read_only=True) for operation in standard_operations() if operation["name"] == "add_quest_note"]
    assert contradictions(wrong, specs)                                             # a mutating tool marked read is found
    unrouted = [dict(operation, steps=[{"call": "list_asks", "arguments": {}, "from": "request"}]) for operation in standard_operations() if operation["name"] == "send_quest_email"]
    assert contradictions(unrouted, specs)                                          # an ask_first entry that would be run is found


def test_the_properties_are_counted_and_the_two_that_never_run_directly_are_named():
    counts = Counter(operation["property"] for operation in standard_operations())
    assert set(counts) == set(PROPERTIES)
    assert counts[READ] >= 19 and counts[ASK_FIRST] == 5 and counts[COMPOSED] >= 12
    assert {name for name, row in DECLARED.items() if row[0] == ASK_FIRST} == {
        "send_quest_email", "file_email_draft", "assign_goal", "create_decision", "delete_quest_experiment"}


def test_every_entry_has_enough_varied_examples_and_a_well_formed_declaration():
    by_name = {operation["name"]: operation for operation in standard_operations()}
    assert len(by_name) == len(standard_operations())
    specs = standard_specs()
    for operation in standard_operations():
        name = operation["name"]
        assert len(operation["examples"]) >= MIN_EXAMPLES, f"{name} has fewer than {MIN_EXAMPLES} examples"
        assert operation["when"].strip() and operation["call"].strip() and operation["response"].strip()
        assert operation["reply"] in ("result", "say", "template")
        assert operation["reply"] != "template" or operation["template"].strip()
        steps = operation["steps"]
        assert steps and steps[0].get("from", "request") == "request", f"{name} has no first step the request fills"
        for step in steps:
            assert step.get("from", "request") in ("request", "results")
            if is_direct(operation):
                assert step["call"] in specs, f"{name} step calls {step['call']!r}, which is not a standard tool"
            else:
                assert step["call"] == route_call(name) and step["call"].startswith(ROUTE_STEP)


def test_an_entry_the_direct_path_carries_out_fills_every_required_argument_the_turn_does_not_supply():
    specs = standard_specs()
    for operation in standard_operations():
        if not is_direct(operation) or operation["name"] in ("move_goal", "move_goal_to_period", "place_goal_at_time", "add_goal", "current_goals", "get_schedule", "find_quest", "list_quest_goals"):
            continue
        spec = specs[operation["tools"][0]]
        last = operation["steps"][-1]
        supplied = set(last["arguments"])
        needed = set((spec.parameters or {}).get("required", [])) - set(spec.context_args or {})
        assert needed <= supplied, f"{operation['name']} does not fill {sorted(needed - supplied)}"
        for name, description in last["arguments"].items():
            assert isinstance(description, str) and description.strip(), f"{operation['name']} argument {name} has no description"


def test_no_two_entries_share_an_example():
    seen = {}
    for operation in standard_operations():
        for example in operation["examples"]:
            key = " ".join(example.lower().split())
            assert key not in seen, f"{example!r} appears in both {seen.get(key)} and {operation['name']}"
            seen[key] = operation["name"]


def test_no_example_carries_an_em_dash_or_a_machine_path():
    for operation in standard_operations():
        for text in [operation["when"], operation["call"], *operation["examples"]]:
            assert chr(0x2014) not in text and "/home/" not in text


def test_the_coverage_table_lists_every_tool_once():
    rows = practiced_operations_coverage(case_tools=["get_schedule"])
    names = [row["tool"] for row in rows]
    assert len(names) == len(set(names)) == len(STANDARD_TOOL_BUILDERS)
    by_name = {row["tool"]: row for row in rows}
    assert by_name["get_schedule"]["exercised"] is True and by_name["get_schedule"]["direct"] is True
    assert by_name["send_quest_email"]["property"] == ASK_FIRST and by_name["send_quest_email"]["direct"] is False
    assert by_name["create_quest_goal"]["entries"] == ["place_goal_at_time", "add_goal"] or set(by_name["create_quest_goal"]["entries"]) == {"add_goal", "place_goal_at_time"}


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


def test_a_stated_write_is_carried_out_after_the_quests_are_read_with_one_model_call():
    asked = []

    def ask(prompt):
        asked.append(prompt)
        return ('{"operation": "add_quest_note", "confidence": 0.95, "whole_request": true, "calls": [{"call": "add_quest_note", '
                '"arguments": {"quest_id": "q-demo", "text": "the tutor moved to Thursdays"}}]}')

    calls = []

    def run_step(name, arguments):
        calls.append((name, dict(arguments)))
        return {"ok": True, "text": "- q-demo: Reach B1 Spanish" if name == "find_quest" else "Note saved."}

    out = carry_out_request("note on the Spanish quest: the tutor moved to Thursdays", None, None, ask, run_step, context="Today is a demo day.")
    assert out["direct"] is True and out["operation"] == "add_quest_note" and out["model_calls"] == 1
    assert [name for name, _ in calls] == ["find_quest", "add_quest_note"] and calls[1][1]["text"] == "the tutor moved to Thursdays"
    assert "q-demo: Reach B1 Spanish" in asked[0] and "Today is a demo day." in asked[0]       # the confirming call was told the person's quests and the date


def test_the_quests_are_not_read_for_a_request_no_quest_entry_leads():
    calls = []

    def ask(prompt):
        return '{"operation": "get_schedule", "confidence": 0.95, "whole_request": true, "calls": [{"call": "get_schedule", "arguments": {"day": "today"}}]}'

    carry_out_request("what is on my schedule today", None, None, ask, lambda name, arguments: calls.append(name) or {"ok": True, "text": "free"})
    assert calls == ["get_schedule"]


@pytest.mark.parametrize("request_text,entry,route", [("email my team that the review moved to Friday", "send_quest_email", ASK_FIRST),
                                                       ("refresh the specification for this quest", "refresh_spec", COMPOSED)])
def test_an_ask_first_or_composed_entry_is_recognised_and_never_run(request_text, entry, route):
    ran = []

    def ask(prompt):
        return '{"operation": "%s", "confidence": 0.97, "whole_request": true, "calls": []}' % entry

    out = carry_out_request(request_text, None, None, ask, lambda name, arguments: ran.append(name) or {"ok": True, "text": "done"})
    assert ran == [] and out["direct"] is False and out["candidate"] == entry and out["route"] == route


@pytest.mark.parametrize("request_text,entry,route", [("Ask Priya Test to approve a $400 ad spend for the mentorship launch by Friday.", "create_decision", ASK_FIRST),
                                                       ("refresh the specification for this quest", "refresh_spec", COMPOSED)])
def test_a_routed_entry_is_never_held_as_a_ready_to_run_card_when_writes_wait_for_a_yes(request_text, entry, route):
    ran = []

    def ask(prompt):
        return '{"operation": "%s", "confidence": 0.97, "whole_request": true, "calls": []}' % entry

    out = carry_out_request(request_text, None, None, ask, lambda name, arguments: ran.append(name) or {"ok": True, "text": "done"}, approve="writes")
    assert set(ran) <= {"find_quest"} and out["direct"] is False and out.get("state") != "awaiting_approval" and out["candidate"] == entry and out["route"] == route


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

    out = carry_out_request("zzz qqq xxx", None, None, ask, lambda n, a: {"ok": True, "text": ""})
    assert out["direct"] is False
    assert seen == []


def test_the_vector_candidates_come_first_and_the_wording_ones_fill_the_room():
    from quest_ai_runner.body.muscle_memory.standard_operations import PracticedCandidates
    hits = [{"operation": "list_asks", "example": "which of my asks are done", "score": 0.8}]
    arm = PracticedCandidates(None, None, "labeled_examples", search=lambda request, k: hits)
    found = arm.candidates("show the schedule for tomorrow")
    assert found[0]["name"] == "list_asks" and "get_schedule" in [row["name"] for row in found]
    assert all(row["name"] != "list_asks" for row in PracticedCandidates(None, None, "wording").candidates("show the schedule for tomorrow"))


def test_only_a_finished_short_request_is_learned_and_a_writes_content_is_not_kept():
    done = {"direct": True, "operation": "add_quest_note", "steps": [{"call": "add_quest_note", "arguments": {"text": "the landlord agreed"}, "ok": True, "text": "saved"}]}
    assert learnable_wording("save a note that the landlord agreed", done) == "save a note that ..."
    assert learnable_wording("what is on tomorrow", {"direct": True, "operation": "get_schedule",
                                                    "steps": [{"call": "get_schedule", "arguments": {"day": "tomorrow"}, "ok": True, "text": "x"}]}) == "what is on tomorrow"
    assert learnable_wording("x" * 201, done) == ""
    assert learnable_wording("save a note", dict(done, steps=[dict(done["steps"][0], ok=False)])) == ""
    assert learnable_wording("save a note", {"direct": False}) == ""
    assert learn_from_direct_turn("save a note", {"direct": False}) is None


def test_an_entry_whose_tool_this_chat_lacks_is_a_candidate_but_nothing_is_run_for_it():
    ran = []

    def ask(prompt):
        assert "list_asks" in prompt                  # the entry is put to the confirming call although the chat lacks its tool
        return '{"operation": "list_asks", "confidence": 0.95, "whole_request": true, "calls": [{"call": "list_asks", "arguments": {"quest_id": "q1"}}]}'

    out = carry_out_request("which asks are still open", None, ["get_schedule", "find_quest", "list_quest_goals"], ask,
                            lambda name, arguments: ran.append(name) or {"ok": True, "text": "q1: a quest"})
    assert out["direct"] is False and "list_asks" not in ran


def test_a_goal_named_by_words_is_found_in_a_bounded_list_of_open_goals_and_marked_done_in_one_model_call():
    asked, calls = [], []

    def ask(prompt):
        asked.append(prompt)
        return '{"operation": "complete_goal", "confidence": 0.95, "whole_request": true, "calls": [{"call": "complete_goal", "arguments": {"goal_id": "goal-b2"}}]}'

    def run_step(name, arguments):
        calls.append((name, dict(arguments)))
        if name == "find_quest":
            return {"ok": True, "text": "Quests you can reach:\n- quest-a: First quest\n- quest-b: Second quest"}
        if name == "list_quest_goals":
            many = [f"- goal-{arguments['quest_id'][-1]}{n} [open] due 2026-01-0{n} (day) for unassigned: Unrelated chore {n}" for n in range(1, 8)]
            return {"ok": True, "text": "\n".join(many + ["- goal-b2 [open] due 2026-01-02 (day) for unassigned: Review verb list"])}
        return {"ok": True, "text": "Marked goal done."}

    out = carry_out_request("Mark 'Review verb list' as done.", None, None, ask, run_step)
    assert out["direct"] is True and out["operation"] == "complete_goal" and out["model_calls"] == 1
    assert [name for name, _ in calls] == ["find_quest", "list_quest_goals", "list_quest_goals", "complete_goal"] and calls[-1][1] == {"goal_id": "goal-b2"}
    assert "goal-b2" in asked[0] and "Unrelated chore" not in asked[0]          # only goals that share words with the request are shown


def test_a_request_whose_chosen_entry_needs_a_quest_the_best_candidate_did_not_is_not_asked_which_quest():
    """The best candidate is a composed entry (no quest list read ahead) and the model picks the goal entry below it: the quests are read and the call repeated."""
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
    by_name = {op["name"]: op for op in standard_operations()}
    rows = [dict(by_name["create_goal"], score=0.7, why="test"), dict(by_name["add_goal"], score=0.6, why="test")]
    prompts, ran = [], []

    def ask(prompt):
        prompts.append(prompt)
        quest = '"quest_id": "q_fit", ' if "q_fit: Run club" in prompt else ""
        return ('{"operation": "add_goal", "confidence": 0.9, "whole_request": true, "calls": [{"call": "create_quest_goal", "arguments": {%s"title": "Run three times", '
                '"period": "2026_W51", "user_asked_for_this_field": true}}]}' % quest)

    def run_step(name, arguments):
        ran.append(name)
        return {"ok": True, "text": "q_fit: Run club - run more" if name == "find_quest" else "ok", "data": None}

    out = carry_out_request("Add a goal to run three times this week.", None, None, ask, run_step, found=rows, quest_id="q_fit")
    assert out["direct"] is True and out["state"] == "done" and out["operation"] == "add_goal"
    assert ran == ["find_quest", "create_quest_goal"] and len(prompts) >= 2 and out["model_calls"] >= 2


def test_the_note_and_record_ask_tools_say_they_contact_no_one_and_create_decision_takes_the_named_teammate():
    specs = standard_specs()
    for name in ("add_quest_note", "record_ask"):
        assert "create_decision with assignee" in specs[name].description and "—" not in specs[name].description, name
    when = specs["create_decision"].when_to_use
    assert "assignee" in when and "no one was contacted" in when and "—" not in when


def test_a_host_can_build_the_ask_tool_over_its_own_logic():
    """The chat host registers ``create_decision`` with its own handler, so the library hands out the spec and the turn-ledger note."""
    import dataclasses
    from quest_ai_runner.api import create_decision_spec, record_turn_ask
    spec = dataclasses.replace(create_decision_spec({}, lambda: None), handler=lambda args, ctx: None)
    ledger = []
    record_turn_ask(ledger, decision_id="d1", assignee_user_id="u2", summary="Approve")
    assert spec.name == "create_decision" and "assignee" in spec.parameters["properties"] and ledger[0]["decision_id"] == "d1"

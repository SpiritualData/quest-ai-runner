"""A direct reply reads as a person says it: names instead of ids, dates and times as people say them, and no internal identifier ever reaches the person.

Scripted model replies and tool results; nothing here calls a model or the network."""
import json

from quest_ai_runner.body.hands.quest_operations.tools_quest_standard import create_quest_goal_spec
from quest_ai_runner.body.muscle_memory.reply_presentation import Names, clock_words, has_internal_id, plain_text
from quest_ai_runner.body.muscle_memory.standard_operations import carry_out_request
from quest_ai_runner.world.tools.tools import ToolContext

CONTEXT = "Today is Monday, December 14, 2026."
QUESTS = {"ok": True, "text": "Quests you can reach (pass the id as quest_id):\n- quest_aa11bb22cc33: Reach B1 Spanish\n- quest_dd44ee55ff66: Launch the weekly newsletter",
          "data": [{"quest_id": "quest_aa11bb22cc33", "name": "Reach B1 Spanish"}, {"quest_id": "quest_dd44ee55ff66", "name": "Launch the weekly newsletter"}]}
GOALS = {"ok": True, "text": "- 890b41bc-0e21-4bde-b51c-571ec72edd6d [open] due 2026-12-15 (day) for unassigned: Review verb list",
         "data": [{"id": "890b41bc-0e21-4bde-b51c-571ec72edd6d", "title": "Review verb list"}]}


def scripted(operation, calls, extra=None):
    asked = []

    def ask(prompt):
        asked.append(prompt)
        if len(asked) == 1:
            return json.dumps({"operation": operation, "confidence": 0.95, "whole_request": True, "narrow": False, "calls": calls, **(extra or {})})
        return "Reply worded by the model."
    return ask, asked


def runner(result_for):
    def run_step(call, arguments):
        return result_for(call, arguments)
    return run_step


def test_a_stated_goal_write_reads_with_the_quest_named_and_the_day_said_and_costs_one_model_call():
    ask, asked = scripted("add_goal", [{"call": "create_quest_goal", "arguments": {"quest_id": "quest_aa11bb22cc33", "title": "Call the dentist", "period": "2026-12-14", "user_asked_for_this_field": True}}])
    out = carry_out_request("Add 'Call the dentist' to my Spanish quest today.", None, None, ask,
                            runner(lambda call, args: QUESTS if call == "find_quest" else {"ok": True, "text": "Created the 2026-12-14 goal 'Call the dentist' on quest quest_aa11bb22cc33."}), context=CONTEXT)
    assert out["direct"] and out["model_calls"] == 1
    assert out["reply"] == "Added 'Call the dentist' to Reach B1 Spanish for today, Monday, December 14."
    assert not has_internal_id(out["reply"])


def test_marking_a_goal_done_names_the_goal_by_its_title_and_a_timed_placement_says_the_time_on_a_12_hour_clock():
    ask, _ = scripted("complete_goal", [{"call": "complete_goal", "arguments": {"goal_id": "890b41bc-0e21-4bde-b51c-571ec72edd6d"}}])
    out = carry_out_request("Mark 'Review verb list' as done.", None, None, ask,
                            runner(lambda call, args: {"find_quest": QUESTS, "list_quest_goals": GOALS}.get(call) or {"ok": True, "text": "Marked goal 890b41bc-0e21-4bde-b51c-571ec72edd6d done."}), context=CONTEXT)
    assert out["reply"] == "Marked 'Review verb list' done." and out["model_calls"] == 1
    assert clock_words("15:00") == "3:00 PM" and clock_words("00:30") == "12:30 AM" and clock_words("12:00") == "12:00 PM"


def test_a_reply_that_still_carries_an_identifier_is_worded_again_from_plain_texts_and_never_shown_as_it_was():
    ask, asked = scripted("get_schedule", [{"call": "get_schedule", "arguments": {"day": "tomorrow"}}])
    out = carry_out_request("what's on my schedule tomorrow", None, None, ask, runner(lambda call, args: {"ok": True, "text": "07:00-08:30 Long run (task atask_0123456789ab)"}), context=CONTEXT)
    assert out["direct"] and not has_internal_id(out["reply"]) and out["reply"] == "Reply worded by the model."
    assert "atask_0123456789ab" not in asked[-1]


def test_names_are_kept_from_a_text_result_when_no_structured_rows_came():
    names = Names(CONTEXT)
    names.note("find_quest", None, QUESTS["text"])
    names.note("list_quest_goals", None, GOALS["text"])
    assert names.show("quest_id", "quest_dd44ee55ff66") == "Launch the weekly newsletter" and names.show("goal_id", "890b41bc-0e21-4bde-b51c-571ec72edd6d") == "Review verb list"
    assert names.show("due_date", "2026-12-15") == "tomorrow, Tuesday, December 15" and names.show("start_time", "07:30") == "7:30 AM"
    assert plain_text(GOALS["text"]) == "- [open] due 2026-12-15 (day) for unassigned: Review verb list"


def test_a_goal_with_a_blank_quest_is_refused_not_created():
    created = []

    class Client:
        def create_goal(self, *args, **kwargs):
            created.append(kwargs)

    handler = create_quest_goal_spec({}, client_factory=lambda: Client()).handler
    for blank in ("", "  ", "None", "null"):
        result = handler({"quest_id": blank, "title": "Long run 14k", "period": "2026-12-16", "user_asked_for_this_field": True}, ToolContext())
        assert not result.ok and "needs a quest" in result.text
    assert created == []


def test_a_quest_or_goal_the_turn_has_not_named_is_read_once_so_the_reply_names_it():
    from quest_ai_runner.body.muscle_memory.practiced_actions import Kit
    calls = []

    def run_step(call, arguments):
        calls.append(call)
        return {"find_quest": QUESTS, "list_quest_goals": GOALS}.get(call, {"ok": True})
    kit = Kit(run_step, context=CONTEXT)
    assert kit.show("quest_id", "quest_dd44ee55ff66") == "Launch the weekly newsletter"
    assert kit.show("quest_id", "quest_aa11bb22cc33") == "Reach B1 Spanish" and calls.count("find_quest") == 1
    assert kit.show("goal_id", "890b41bc-0e21-4bde-b51c-571ec72edd6d") == "Review verb list"
    assert kit.show("title", "Call the dentist") is None


def test_a_tools_own_goal_list_lines_are_not_a_reply_even_when_their_ids_are_short():
    from quest_ai_runner.body.muscle_memory.reply_presentation import not_for_a_person
    assert not_for_a_person("- g_1 [open] due 2026-12-18 for the owner: Long easy ride")
    assert not not_for_a_person("You have one open goal, a long easy ride due December 18.")
    assert not_for_a_person("ok: update_goal") and not_for_a_person("get_schedule: nothing to show")
    assert not not_for_a_person("Added the goal to your quest.")


def test_the_week_after_the_52nd_is_the_53rd_in_a_year_that_has_one():
    from datetime import date
    from quest_ai_runner.body.muscle_memory.reply_presentation import periods_now
    said = periods_now(date(2026, 12, 24))
    assert "this week 2026_W52" in said and "next week 2026_W53" in said and "the week after 2027_W01" in said and "next month 2027_01" in said

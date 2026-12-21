"""The planner prompt's budget goes to what THIS request needs: a catalogue is never shown whole beyond a few items, the tools of the practiced operation the
hub's muscle memory matched come first with their whole guidance, the rest are shown briefly, and a paragraph already in the block is not printed twice. Fully offline: no model is called."""
from quest_ai_runner.world.tools.tools import (
    EXTRAS_WITH_MATCHED_PATHWAY, FULL_GUIDANCE_FOR, SHOW_ALL_AT_OR_BELOW, ToolRegistry, ToolSpec)

PREAMBLE = "WHAT A QUEST IS: " + "a structure that helps a person specify and fulfill an intent. " * 4


def spec(name, guidance="", **kw):
    return ToolSpec(name=name, description=f"{name} does its job.\n\n{PREAMBLE}\n\nHOW TO WRITE IT: {guidance or name + ' guidance'}", handler=lambda args, ctx: "ok",
                    when_to_use=f"use {name}", keywords=kw.pop("keywords", ()), **kw)


def big_registry():
    specs = [spec(f"filler_{i}") for i in range(SHOW_ALL_AT_OR_BELOW + 4)]
    specs += [spec("add_goal_tool", keywords=("goal", "add")), spec("add_note_tool", keywords=("note", "add")), spec("add_strategy_tool", keywords=("strategy", "add"))]
    return ToolRegistry(specs)


def test_matched_tools_come_first_and_the_search_adds_at_most_the_parameter():
    reg = big_registry()
    shown = [s.name for s in reg.select("add a goal", pins=(), also=("add_goal_tool",))]
    assert shown[0] == "add_goal_tool"
    assert len(shown) <= 1 + EXTRAS_WITH_MATCHED_PATHWAY
    assert [s.name for s in reg.select("add a goal", also=("add_goal_tool",), extras_when_matched=0)] == ["add_goal_tool"]


def test_only_the_matched_tool_carries_its_whole_guidance_and_the_preamble_is_not_repeated():
    reg = big_registry()
    block = reg.render_planner_block("write a note", also=("add_goal_tool",))
    assert "HOW TO WRITE IT: add_goal_tool guidance" in block
    assert "HOW TO WRITE IT: add_note_tool guidance" not in block
    assert block.count("WHAT A QUEST IS") <= 1
    assert "Shown briefly" in block and '{"tools":' in block


def test_without_a_match_the_best_ranked_tools_carry_the_guidance_and_the_rest_are_brief():
    reg = big_registry()
    block = reg.render_planner_block("add a goal", k=4)
    assert block.count("HOW TO WRITE IT") <= FULL_GUIDANCE_FOR


def test_a_small_catalogue_is_shown_whole_the_way_it_always_was():
    reg = ToolRegistry([spec("a_tool"), spec("b_tool")])
    assert [s.name for s in reg.select("anything")] == ["a_tool", "b_tool"]

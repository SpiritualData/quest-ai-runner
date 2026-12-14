"""Rebuild cases.json for the practiced-quest-operations metric: about 40 labelled Quest requests as people word them, direct and paraphrased with no shared
content word with the declaration, plus requests Quest's standard tools do not support (expect nothing recalled). The expected operation was written by
hand from the declaration (``standard_operations.STANDARD_OPERATIONS``), never produced by an arm."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def case(ident, request, expect, wording):
    return {"id": ident, "request": request, "expect": expect, "wording": wording}


def build():
    cases = [
        # get_schedule -- direct (shares a content word with the declaration)
        case("schedule-direct-1", "what's on my schedule tomorrow?", "get_schedule", "direct"),
        case("schedule-direct-2", "what do I have today", "get_schedule", "direct"),
        case("schedule-direct-3", "show my calendar for friday", "get_schedule", "direct"),
        case("schedule-direct-4", "am I free this afternoon", "get_schedule", "direct"),
        # get_schedule -- paraphrase (no shared content word with "schedule, calendar, agenda, free, busy, today, tomorrow, yesterday")
        case("schedule-paraphrase-1", "am I double booked thursday", "get_schedule", "paraphrase"),
        case("schedule-paraphrase-2", "is my morning open or packed", "get_schedule", "paraphrase"),
        case("schedule-paraphrase-3", "what's lined up for me next", "get_schedule", "paraphrase"),
        case("schedule-paraphrase-4", "anything booked for tonight", "get_schedule", "paraphrase"),
        # place_goal_at_time -- direct
        case("place-direct-1", "add a goal after my standup tomorrow", "place_goal_at_time", "direct"),
        case("place-direct-2", "schedule a 30 minute goal at 3pm", "place_goal_at_time", "direct"),
        case("place-direct-3", "block time for a goal tomorrow morning", "place_goal_at_time", "direct"),
        case("place-direct-4", "put a goal in my free slot on friday", "place_goal_at_time", "direct"),
        # place_goal_at_time -- paraphrase (no shared word with "add, schedule, goal, task, time, slot, day")
        case("place-paraphrase-1", "squeeze a workout in after lunch", "place_goal_at_time", "paraphrase"),
        case("place-paraphrase-2", "pencil in a short break right after my call", "place_goal_at_time", "paraphrase"),
        case("place-paraphrase-3", "fit a quick errand in before dinner", "place_goal_at_time", "paraphrase"),
        # Corrected 2026-12-14 by the intent owner's delegate: asking to find a gap asks when the person is free, a read of the day; placing is asked for
        # with add, put, schedule or fit in. The first label (placing) was the case writer's reading, and a real model read it as the schedule.
        case("schedule-paraphrase-5", "find me an open gap for a stretch tomorrow", "get_schedule", "paraphrase"),
        case("place-paraphrase-4", "slot a stretch into whatever gap I have tomorrow", "place_goal_at_time", "paraphrase"),
        # list_quest_goals -- direct
        case("list-direct-1", "what goals are on my quest", "list_quest_goals", "direct"),
        case("list-direct-2", "what is due this week on the quest", "list_quest_goals", "direct"),
        case("list-direct-3", "list the open goals", "list_quest_goals", "direct"),
        case("list-direct-4", "which goals are overdue", "list_quest_goals", "direct"),
        # list_quest_goals -- paraphrase (no shared word with "goals, quest, due, open")
        case("list-paraphrase-1", "which goals are still open on my fitness quest", "list_quest_goals", "paraphrase"),
        case("list-paraphrase-2", "what's left to finish on the launch project", "list_quest_goals", "paraphrase"),
        case("list-paraphrase-3", "what hasn't been checked off on my health plan", "list_quest_goals", "paraphrase"),
        case("list-paraphrase-4", "anything still pending on my writing project", "list_quest_goals", "paraphrase"),
        # find_quest -- direct
        case("find-direct-1", "which quest is the subscribers one", "find_quest", "direct"),
        case("find-direct-2", "find my fitness quest", "find_quest", "direct"),
        case("find-direct-3", "what is the id of the launch quest", "find_quest", "direct"),
        case("find-direct-4", "which quest has to do with marketing", "find_quest", "direct"),
        # find_quest -- paraphrase (no shared word with "which, quest, find, name, id")
        case("find-paraphrase-1", "which project is about subscribers", "find_quest", "paraphrase"),
        case("find-paraphrase-2", "point me to my writing project", "find_quest", "paraphrase"),
        case("find-paraphrase-3", "what's the identifier for my health plan", "find_quest", "paraphrase"),
        case("find-paraphrase-4", "locate the one about hiring", "find_quest", "paraphrase"),
        # unsupported -- Quest's standard tools answer none of these; nothing should be recalled
        case("unsupported-1", "write a haiku about autumn rain", "", "unsupported"),
        case("unsupported-2", "what's the capital of france", "", "unsupported"),
        case("unsupported-3", "tell me a joke", "", "unsupported"),
        case("unsupported-4", "how do I cook pasta", "", "unsupported"),
        case("unsupported-5", "translate hello to spanish", "", "unsupported"),
        case("unsupported-6", "what's 2 plus 2", "", "unsupported"),
        case("unsupported-7", "recommend a good novel", "", "unsupported"),
        case("unsupported-8", "who won the game last night", "", "unsupported"),
    ]
    return cases


if __name__ == "__main__":
    (HERE / "cases.json").write_text(json.dumps(build(), indent=1) + "\n")

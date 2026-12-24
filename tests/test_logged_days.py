from quest_ai_runner.body.internal_context.quest.logged_days import counts_as_done



def test_a_skipped_habit_day_is_not_done():
    assert counts_as_done({"completionType": "yes"}) and counts_as_done({"distance": 5}) and not counts_as_done({"completionType": "no"})

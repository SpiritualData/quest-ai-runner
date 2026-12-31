"""The runner picks the Solution an autopilot run iterates and puts it in the brief (runner/autopilot_esoi.py)."""
from quest_ai_runner.intelligence.critical_thinking.esoi_application import autopilot_esoi as esoi
from quest_ai_runner.intelligence.proactivity.autopilot_briefs import compose_batch_text


def sol(rid, name, metrics=None, milestones="M1 do it"):
    return {"type": "solution", "recordId": rid,
            "fields": {"name": name, "milestones": milestones, "metric_ids": metrics or []}}


def met(rid, record, at="2026-10-20T00:00:00+00:00", solution_ids=None):
    return {"type": "metric", "recordId": rid, "fieldMeta": {"record": {"at": at}},
            "fields": {"name": f"metric {rid}", "record": record, "command": "count rows",
                       "solution_ids": solution_ids or []}}


# A computed row: an older server's pretend plan row (a newer server serves none) is never a Solution to iterate.
PLAN = {"type": "solution", "recordId": "derived:q:solution:plan", "derived": True, "fields": {"name": "Plan"}}


def test_a_computed_row_is_never_picked():
    assert esoi.pick_solution([PLAN]) is None


def test_gap_first_then_unmeasured_then_oldest():
    records = [PLAN, sol("s1", "A", ["m1"]), sol("s2", "B", ["m2"]), sol("s3", "C"),
               met("m1", "5 (2026-10-26)", "2026-10-26T00:00:00+00:00"),
               met("m2", "7 (2026-10-20)", "2026-10-20T00:00:00+00:00")]
    assert esoi.pick_solution(records)[0]["recordId"] == "s3"          # no metric at all
    records = [r for r in records if r["recordId"] != "s3"]
    assert esoi.pick_solution(records)[0]["recordId"] == "s2"          # measured longest ago
    records.append(sol("s4", "D", ["m4"]))
    records.append(met("m4", "Not yet measured (2026-10-23).", "2026-10-23T00:00:00+00:00"))
    picked = esoi.pick_solution(records)
    assert picked[0]["recordId"] == "s4" and "never measured" in picked[2]


def test_metric_linked_from_the_metric_side_and_string_ids():
    records = [sol("s1", "A", "['m1']"), sol("s2", "B"), met("m2", "3", solution_ids="['s2']"),
               met("m1", "4", "2026-10-01T00:00:00+00:00")]
    assert esoi.pick_solution(records)[0]["recordId"] == "s1"


def test_thin_spec_reports_gaps_and_refreshes_once():
    calls = []

    class Client:
        def get_spec(self, t, i):
            return {"records": [PLAN, sol("s1", "Legacy strategy", milestones="")]}

        def refresh_spec(self, t, i, reason="manual", force=False):
            calls.append(reason)

    text = esoi.esoi_readiness(Client(), "quest_x")
    assert calls == ["autopilot"]
    assert "no Metric record at all" in text and "quest note" in text and "Legacy strategy" in text and "none written" in text


def test_full_spec_does_not_refresh_and_names_metric():
    class Client:
        def get_spec(self, t, i):
            return {"records": [sol("s1", "P1", ["m1"]), met("m1", "64.7% (2026-10-27)")]}

        def refresh_spec(self, *a, **k):
            raise AssertionError("a complete specification is not refreshed")

    text = esoi.esoi_readiness(Client(), "quest_x")
    assert "Iterate this Solution: P1" in text and "64.7%" in text and "record_metric_result" in text


def test_unavailable_client_gives_none():
    class Boom:
        def get_spec(self, *a):
            raise RuntimeError("down")

    assert esoi.esoi_readiness(object(), "q") is None
    assert esoi.esoi_readiness(Boom(), "q") is None


def test_block_rides_in_every_batch_brief():
    text = compose_batch_text("Outcome", "Zee", esoi_readiness="ESOI READINESS pick S1")
    assert "ESOI READINESS pick S1" in text and text.index("ESOI READINESS") < text.index("IMPROVE ONE SOLUTION")


def test_solution_with_milestone_beats_bare_strategy_without_metric():
    records = [sol("user_1", "Bare strategy", milestones=""), sol("s1", "P1", ["m1"]), met("m1", "4 (2026-10-26)")]
    assert esoi.pick_solution(records)[0]["recordId"] == "s1"


def test_the_readiness_block_tells_the_run_to_follow_the_metrics_cascade():
    records = [sol("s1", "A", ["m1"]), met("m1", "5 (2026-10-26)", "2026-10-26T00:00:00+00:00")]
    text = esoi.render({"records": records}, esoi.pick_solution(records), refreshed=False)
    assert "cheapest cascading stage first" in text and "a stage not run stays empty" in text
    assert "—" not in text


def test_a_proposed_solution_is_asked_for_by_priority_and_through_sub_intents():
    text = esoi.render({"records": []}, None, False)
    assert "priority order for the intent" in text and "never by appending" in text and "sub-intent" in text
    assert "—" not in text


def _two_areas():
    return [sol("esr_aaaaaaaa", "Area A", ["m1"]), sol("esr_bbbbbbbb", "Area B", ["m2"]), sol("esr_cccccccc", "Area C", ["m3"]),
            met("m1", "5", "2026-10-01T00:00:00+00:00"), met("m2", "7", "2026-10-20T00:00:00+00:00"),
            met("m3", "9", "2026-10-25T00:00:00+00:00")]


def test_a_character_iterates_only_the_solutions_its_instructions_name():
    read = ({"records": _two_areas()}, False)
    quest_wide = esoi.readiness_for(read, "Work the quest.")
    assert "Iterate this Solution: Area A" in quest_wide                      # no line: the oldest measured of all, as before
    mine = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: esr_bbbbbbbb, esr_cccccccc\nYou are the lead of B and C.")
    assert "Iterate this Solution: Area B (esr_bbbbbbbb)" in mine and "Area A" not in mine
    assert "Chosen among the Solutions your instructions name" in mine


def test_a_character_that_names_no_solution_iterates_none_and_an_unknown_id_falls_back():
    read = ({"records": _two_areas()}, False)
    none = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: none (weekly review of all solutions)\nReview.")
    assert "iterates none" in none and "Iterate this Solution" not in none
    unknown = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: esr_zzzzzzzz")
    assert "Iterate this Solution: Area A" in unknown and "not Solutions of this quest" in unknown
    assert esoi.named_solutions("no line here") is None and esoi.readiness_for(None, "x") is None


def impl(rid, solution_id, filepath):
    return {"type": "implementation", "recordId": rid, "fields": {"name": f"impl {rid}", "solution_id": solution_id, "filepath": filepath}}


def test_the_specification_links_a_character_to_its_solutions_and_wins_over_the_line():
    records = _two_areas() + [impl("i1", "esr_bbbbbbbb", "autopilot:rep_11111111, rep_22222222"), impl("i2", "esr_cccccccc", "autopilot:rep_22222222"),
                              impl("i3", "esr_aaaaaaaa", "docs/rep_11111111.md")]          # not an autopilot path: no link
    assert esoi.linked_solutions(records, "rep_11111111") == ["esr_bbbbbbbb"]
    assert esoi.linked_solutions(records, "rep_22222222") == ["esr_bbbbbbbb", "esr_cccccccc"]
    assert esoi.linked_solutions(records, "rep_33333333") == [] and esoi.linked_solutions(records, None) == []
    assert esoi.linked_solutions(_two_areas() + [impl("i4", ["esr_cccccccc"], "Autopilot:rep_11111111")], "rep_11111111") == ["esr_cccccccc"]   # a list cell
    read = ({"records": records}, False)
    mine = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: esr_bbbbbbbb", "rep_11111111")
    assert "Iterate this Solution: Area B (esr_bbbbbbbb)" in mine and "specification links to you" in mine and "different set" not in mine
    differs = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: esr_aaaaaaaa", "rep_22222222")
    assert "Iterate this Solution: Area B" in differs and "names a different set (esr_aaaaaaaa)" in differs
    no_line = esoi.readiness_for(read, "Work the quest.", "rep_22222222")
    assert "Iterate this Solution: Area B" in no_line and "different set" not in no_line


def test_a_character_the_specification_links_to_nothing_falls_back_to_its_instructions():
    read = ({"records": _two_areas() + [impl("i1", "esr_bbbbbbbb", "autopilot:rep_11111111")]}, False)
    reviewer = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: none (weekly review)", "rep_99999999")
    assert "iterates none" in reviewer
    by_line = esoi.readiness_for(read, "SOLUTIONS YOU ITERATE: esr_cccccccc", "rep_99999999")
    assert "Iterate this Solution: Area C" in by_line and "your instructions name" in by_line


def test_the_authoritative_metric_is_the_one_a_solution_is_iterated_by():
    consolidated = sol("s1", "Consolidated", ["m_old", "m_auth"])
    consolidated["fields"]["authoritative_metric_id"] = "m_auth"
    records = [consolidated, met("m_old", "3", "2026-09-01T00:00:00+00:00"), met("m_auth", "8", "2026-11-01T00:00:00+00:00")]
    picked = esoi.pick_solution(records)
    assert picked[1]["recordId"] == "m_auth" and "2026-11-01" in picked[2]          # not the stalest milestone metric
    consolidated["fields"]["authoritative_metric_id"] = "m_gone"                     # names a record that is not there: as before
    assert esoi.pick_solution(records)[1]["recordId"] == "m_old"


def test_a_complete_specification_is_refreshed_when_quest_says_the_quest_changed_since():
    asked = []

    class Client:
        def get_spec(self, t, i):
            return {"records": [sol("s1", "A", ["m1"]), met("m1", "5")], "refreshDue": not asked}

        def refresh_spec(self, t, i, reason="manual", force=False):
            asked.append(reason)
    spec, refreshed = esoi.read_readiness(Client(), "q")
    assert refreshed and asked == ["autopilot"] and not spec["refreshDue"]


def laddered(rid, entries, knowledge=""):
    return {"type": "solution", "recordId": rid, "milestoneEntries": entries,
            "fields": {"name": rid, "milestones": "\n\n".join(e["sentence"] for e in entries), "knowledge": knowledge}}


def test_the_next_unmet_milestone_is_worked_not_the_first_written():
    record = laddered("s1", [{"sentence": "First", "metAt": "2026-10-01"}, {"sentence": "Second", "strategy": "Ask ten people"}])
    assert esoi.open_milestone(record) == ("Second", "Ask ten people", False)
    text = esoi.readiness_for(({"records": [record]}, False))
    assert "Next milestone (work this): Second How: Ask ten people" in text and "First" not in text
    assert "knowledge field" in text and "mark it met" in text


def test_a_text_ladder_honours_met_marks_and_all_met_is_said():
    assert esoi.open_milestone(sol("s1", "A", milestones="1. a [met: 2026-10-01] 2. b"))[0] == "b"
    done = laddered("s1", [{"sentence": "First", "metAt": "2026-10-01"}])
    assert "every written one is met" in esoi.readiness_for(({"records": [done]}, False))


def test_a_solution_with_nothing_open_comes_after_one_with_an_open_milestone():
    records = [laddered("s1", [{"sentence": "a", "metAt": "x"}]), laddered("s2", [{"sentence": "b"}])]
    assert [r[0]["recordId"] for r in esoi.ordered_solutions(records)] == ["s2", "s1"]


def test_earlier_knowledge_reaches_the_brief_newest_kept():
    record = laddered("s1", [{"sentence": "a"}], knowledge="old " * 600 + "newest lesson")
    text = esoi.readiness_for(({"records": [record]}, False))
    assert "newest lesson" in text and "[earlier entries cut]" in text


def test_a_recurring_task_is_told_where_the_quest_stands_without_a_spec_rewrite():
    class Client:
        def get_spec(self, t, i):
            return {"records": [laddered("s1", [{"sentence": "a", "metAt": "x"}, {"sentence": "b"}], "Mornings work")], "refreshDue": True}

        def refresh_spec(self, *a, **k):
            raise AssertionError("a recurring task never pays for a specification rewrite")

    text = esoi.recurring_readiness(Client(), "quest_x")
    assert "THIS TASK REPEATS" in text and "Next unmet milestone: b" in text and "Mornings work" in text
    assert "knowledge field" in text
    assert esoi.recurring_readiness(object(), "quest_x") is None


def test_the_executor_adds_the_block_to_the_context_view():
    from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor

    class Client:
        def get_spec(self, t, i):
            return {"records": [laddered("s1", [{"sentence": "b"}])]}

    executor = TaskExecutor.__new__(TaskExecutor)
    executor._client = Client()
    assert executor._with_recurring_block("view", "quest_x").startswith("view\n\nTHIS TASK REPEATS")
    assert executor._with_recurring_block("view", "") == "view"

    noted = executor._with_recurring_block("view", "", {"reaction": "not_helpful", "run_feedback": {"note": "Shorter, please", "headline": "Weekly list"}})
    assert "Not helpful" in noted and "Shorter, please" in noted and "Weekly list" in noted


def test_a_report_says_what_the_run_worked():
    from quest_ai_runner.consciousness.request_intake.executor_support import metric_report_data

    record = laddered("s1", [{"sentence": "a", "metAt": "x"}, {"sentence": "Ten replies"}])
    worked = esoi.worked_on(record)
    assert worked == {"solution_id": "s1", "solution": "s1", "milestone": "Ten replies"}
    assert metric_report_data(type("R", (), {"worked": worked, "deep_results": []})()) == {"worked": worked}
    assert esoi.worked_on(None) == {}

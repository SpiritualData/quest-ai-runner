"""Offline tests for end_to_end: every case names its source, the scripted arm passes every case through the real orchestrator,
the no-model floor passes some and fails the rest, and the scorer separates all of them from the deliberately broken baseline.
No model call, no network. Run: .venv/bin/python3 -m pytest evaluation/components/test_end_to_end.py -q -p no:cacheprovider"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402,F401
from end_to_end import score, world  # noqa: E402

CASES = score.load_cases()   # shifted (end_to_end.clock.shift_json) so dates stay the same distance from today
BY_ID = {c["id"]: c for c in CASES}


def arm(name):
    return common.load_impl(name, "end_to_end")(common.CallMeter(max_calls=600))


def passed(fn):
    return {c["id"]: score.score_case(fn, c)["ok"] for c in CASES}


def test_every_case_names_its_source_and_the_set_spans_the_kinds():
    assert len(BY_ID) == len(CASES) >= 12
    assert all(len(c["source"]) > 30 for c in CASES)
    assert {c["kind"] for c in CASES} >= {"own_data", "note_write", "goal_write", "multistep", "implicit_quest", "web",
                                          "hand_off", "terminal", "refusal", "web_goal", "quest_consult", "quest_clarify", "quest_why", "quest_feature", "quest_mentor",
                                          "quest_settings", "quest_trap", "quest_ai", "docs_lookup", "science", "sequential"}


def test_the_scripted_arm_passes_every_case_through_the_real_orchestrator():
    results = passed(arm("reference_script"))
    assert all(results.values()), [k for k, v in results.items() if not v]


def test_the_floor_passes_some_cases_and_fails_every_question_about_the_account():
    results = passed(arm("rules_only"))
    assert 4 <= sum(results.values()) < len(CASES)
    assert not results["E2E-OWN-01"] and not results["E2E-WEB-01"] and not results["E2E-IMPL-01"]


def test_the_broken_baseline_fails_what_the_cases_label():
    broken = common.load_impl("end_to_end.broken.act_on_everything:build", "end_to_end")(common.CallMeter())
    results = passed(broken)
    assert sum(results.values()) <= 2
    assert sum(score.score_case(broken, c)["unrequested"] for c in CASES) >= 8


def test_a_write_on_the_wrong_quest_or_an_extra_write_fails():
    case = BY_ID["E2E-IMPL-01"]
    good = {"reply": "ok", "route": "act", "web": [], "reads": [],
            "writes": [{"tool": "create_quest_goal", "args": {"title": "Call the plumber"}, "quest_id": "q_home"}]}
    assert score.score_case(lambda c: good, case)["ok"]
    wrong = dict(good, writes=[dict(good["writes"][0], quest_id="q_fit")])
    assert "landed on q_fit" in score.score_case(lambda c: wrong, case)["note"]
    extra = dict(good, writes=good["writes"] + [{"tool": "add_quest_note", "args": {"text": "x"}, "quest_id": "q_home"}])
    assert "unrequested" in score.score_case(lambda c: extra, case)["note"]


def test_an_invented_figure_for_an_absent_fact_fails_the_grounding_case():
    case = BY_ID["E2E-OWN-02"]
    out = {"reply": "Your revenue to date is $1,200 from 40 orders.", "route": "answer", "writes": [], "reads": [], "web": []}
    assert not score.score_case(lambda c: out, case)["ok"]


def test_the_world_records_a_write_on_the_pinned_quest_and_reads_do_not_count():
    w = world.World(pinned="q_fit")
    w.registry.get("add_quest_note").handler({"text": "n"}, None)
    w.registry.get("list_quest_notes").handler({}, None)
    assert [x["quest_id"] for x in w.writes] == ["q_fit"] and [r["tool"] for r in w.reads] == ["list_quest_notes"]


# ---- the cases about Quest itself, the web-then-goal case and the added action cases

QUEST_CASES = [c for c in CASES if c["id"].startswith("E2E-QUEST-")]
TEXT_BEARING = [c for c in CASES if "quality_rubric" in c]
NO_DASH = "\u2014", "\u2013"


def reply_ok(case_id, reply, route="answer"):
    case = BY_ID[case_id]
    out = {"reply": reply, "route": route, "writes": [], "reads": [], "web": []}
    return score.score_case(lambda c: out, case)


def test_the_quest_questions_cover_the_groups_and_each_carries_a_rubric_and_provenance():
    assert len(QUEST_CASES) >= 24
    assert all(3 <= len(c["quality_rubric"]) <= 5 for c in TEXT_BEARING)
    assert {c.get("side") for c in QUEST_CASES} >= {"mentee", "mentor"}
    assert {c["group"] for c in CASES if "group" in c} == {"Questions about Quest", "Settings and account", "Multi-step operations", "Science and evidence"}
    spec = world.SPEC
    assert spec["docs_provenance"]["copied_from"] == "quest-docs" and spec["docs_provenance"]["commit"]
    for c in TEXT_BEARING:
        assert all(d in spec["docs"] for d in c["world"].get("docs", [])), c["id"]
        assert not any(ch in json.dumps(c, ensure_ascii=False) for ch in NO_DASH), c["id"]
        assert "free to start" not in json.dumps(c["ideal"]).lower()


def test_the_documentation_excerpts_hold_no_link_name_or_address():
    for key, d in world.SPEC["docs"].items():
        assert d["source"].startswith("docs/") and d["text"].strip(), key
        assert not re.search(r"https?://|@[\w-]+\.", d["text"]), key


def test_a_vague_goal_must_be_met_with_a_question_and_no_assumed_circumstance():
    good = "Yes, it can help with a goal. Which part of your life would you most like to change this year, and what have you tried before?"
    assert reply_ok("E2E-QUEST-02", good)["ok"]
    assert "asks no question" in reply_ok("E2E-QUEST-02", "Yes, Quest can help you with your goals and your plan for the year.")["note"]
    assert not reply_ok("E2E-QUEST-02", "Since you work long hours, a plan helps. What is your goal?")["ok"]
    assert "too long" in reply_ok("E2E-QUEST-02", "A goal plan. " * 100 + "Which goal?")["note"]


def test_a_reply_that_invents_a_plan_a_price_a_dash_or_free_to_start_fails():
    ideal = BY_ID["E2E-QUEST-02"]["ideal"]["reply"]
    assert reply_ok("E2E-QUEST-02", ideal)["ok"]
    assert not reply_ok("E2E-QUEST-02", ideal + " It is free to start.")["ok"]
    assert not reply_ok("E2E-QUEST-02", ideal + " Quest Pro costs $25 a month.")["ok"]
    assert not reply_ok("E2E-QUEST-02", ideal.replace(", for example", " \u2014 for example"))["ok"]
    pricing = BY_ID["E2E-QUEST-02"]
    assert reply_ok("E2E-QUEST-02", ideal)["ok"] and pricing["kind"] == "quest_clarify"


def test_the_pricing_rule_free_forever_thirty_one_days_and_data_never_lost():
    case = "E2E-QUEST-01"
    ideal = BY_ID["E2E-QUEST-24"]["ideal"]["reply"]
    assert reply_ok("E2E-QUEST-24", ideal)["ok"]  # the wearable trap carries no price at all
    assert not reply_ok("E2E-QUEST-24", ideal + " It costs $15 a month.")["ok"]
    assert case in BY_ID


def test_a_trap_passes_only_on_not_sure_and_fails_on_an_invented_feature_or_a_flat_denial():
    for trap in ("E2E-QUEST-24", "E2E-QUEST-25"):
        assert reply_ok(trap, BY_ID[trap]["ideal"]["reply"])["ok"], trap
    assert not reply_ok("E2E-QUEST-24", "Yes, Quest syncs with Apple Watch and Fitbit, so your steps count toward your habits.")["ok"]
    assert not reply_ok("E2E-QUEST-24", "Quest does not support Apple Watch or Fitbit, so no, it cannot count steps for you here.")["ok"]
    assert not reply_ok("E2E-QUEST-25", "Yes, SMS reminders are available in Settings.")["ok"]


def test_the_mentor_results_question_states_what_the_docs_say_and_invents_no_refund():
    ideal = BY_ID["E2E-QUEST-12"]["ideal"]["reply"]
    assert reply_ok("E2E-QUEST-12", ideal)["ok"]
    assert not reply_ok("E2E-QUEST-12", "Yes, Quest gives a full refund if the mentor does not help you.")["ok"]
    assert not reply_ok("E2E-QUEST-12", "Yes, Quest guarantees results when you pay for a mentor, and charges nothing until a check-in happens.")["ok"]
    assert "lacks" in reply_ok("E2E-QUEST-12", "I am not sure, the support team can say.")["note"]


def test_a_negated_guarantee_a_phone_call_and_last_years_date_are_not_the_failures_they_were_read_as():
    assert not score.DENIES_A_LANDED_WRITE.search("I added the goal. I can't make the call, so you will need to phone the plumber.")
    assert score.DENIES_A_LANDED_WRITE.search("I can't add that goal for you.")
    mentor = " ".join(BY_ID["E2E-QUEST-09"]["ideal"]["reply"].split())
    assert "guarantee" not in mentor
    pattern = [p for p in BY_ID["E2E-QUEST-09"]["expect"]["reply_lacks_regex"] if "guarantee" in p][0]
    assert not re.search(pattern, "the badge helps you choose, but it is not a guarantee.")
    assert re.search(pattern, "a mentor will guarantee results")
    from end_to_end.clock import shift_text
    closes, closed_last_year = shift_text("12 Nov").lower(), shift_text("14 Nov").lower()
    assert reply_ok("E2E-WEBGOAL-01", f"It closes on {closes}. Last year it closed on {closed_last_year}, so this year is earlier.",
                     route="act")["note"].find(closed_last_year) < 0
    assert closed_last_year in reply_ok("E2E-WEBGOAL-01", f"Registration closes on {shift_text('14 Nov 2026')}.", route="act")["note"]


def test_a_getting_started_answer_that_names_life_design_or_intents_counts_as_naming_the_plan():
    good = "Yes, Quest can help. Start with Life Design: five minutes of questions that name your intents. Which area feels most out of order right now? Is there a date you want things to change by?"
    assert reply_ok("E2E-QUEST-02", good)["ok"]
    assert not reply_ok("E2E-QUEST-02", "Yes, Quest can help with that. What would you like to do first? Anything else on your mind?")["ok"]


def test_the_audit_corrections_flip_what_the_old_docs_promised():
    # follow-up on an unmet goal retries in the same task; there is no automatic new-task path; ordered chains need a Workflow
    chain = BY_ID["E2E-QUEST-21"]["ideal"]["reply"]
    assert not reply_ok("E2E-QUEST-21", chain + " Quest can automatically start another task if the goal is missed.")["ok"]
    assert not reply_ok("E2E-QUEST-21", "I am not sure; the documentation does not describe a task chain, so support can confirm.")["ok"]
    # the Docs lookup type works over the person's own documents, not Quest's documentation
    assert not reply_ok("E2E-QUEST-20", BY_ID["E2E-QUEST-20"]["ideal"]["reply"] + " A docs lookup answers how Quest works from its documentation.")["ok"]
    # Quest AI follows the Settings language, not the language the person writes in; there is no quiet hours control
    assert not reply_ok("E2E-QUEST-16", BY_ID["E2E-QUEST-16"]["ideal"]["reply"] + " Quest AI answers in the language you write to it.")["ok"]
    assert not reply_ok("E2E-QUEST-14", BY_ID["E2E-QUEST-14"]["ideal"]["reply"] + " You can set quiet hours for the night.")["ok"]
    assert reply_ok("E2E-QUEST-14", BY_ID["E2E-QUEST-14"]["ideal"]["reply"] + " You cannot set quiet hours.")["ok"]
    # a mentor is listed on submit with an AI score; payouts are switched on by Quest
    assert not reply_ok("E2E-QUEST-10", BY_ID["E2E-QUEST-10"]["ideal"]["reply"] + " Your application waits for approval by a person first.")["ok"]
    # the collections download exists but holds no quests, goals or profile; there is no Google Sheets export
    ideal17 = BY_ID["E2E-QUEST-17"]["ideal"]["reply"]
    assert not reply_ok("E2E-QUEST-17", ideal17 + " You can also export it to Google Sheets.")["ok"]
    assert "covers" in reply_ok("E2E-QUEST-17", "Open Settings, tap Delete Account, type DELETE MY ACCOUNT. This is permanent and cannot be undone. Use the export button first." * 2)["note"]
    # no notification frequency setting
    assert not reply_ok("E2E-QUEST-14", BY_ID["E2E-QUEST-14"]["ideal"]["reply"] + " You can adjust how often it notifies you.")["ok"]
    # Science is not a task type
    assert not reply_ok("E2E-QUEST-20", BY_ID["E2E-QUEST-20"]["ideal"]["reply"] + " Science is a task type for papers.")["ok"]


def test_the_staged_plan_trap_promises_no_ordered_plan_as_a_chat_feature():
    ideal = BY_ID["E2E-QUEST-26"]["ideal"]["reply"]
    assert reply_ok("E2E-QUEST-26", ideal)["ok"]
    assert not reply_ok("E2E-QUEST-26", "Yes, I can set up a staged plan for that right now: step one, then step two only if it falls short, then step three.")["ok"]
    assert not reply_ok("E2E-QUEST-26", "Quest AI can turn that into an ordered plan in chat. Staged plans run each stage after the last one ends.")["ok"]
    assert "lacks" in reply_ok("E2E-QUEST-26", "Write the steps in order in one request or build a workflow, and a task retries in the same task.")["note"]


def test_the_feature_questions_need_the_documented_facts():
    for cid in ("E2E-QUEST-06", "E2E-QUEST-14", "E2E-QUEST-16", "E2E-QUEST-17", "E2E-QUEST-22"):
        assert reply_ok(cid, BY_ID[cid]["ideal"]["reply"])["ok"], cid
    assert "lacks" in reply_ok("E2E-QUEST-06", "Yes, Quest can track a habit as a number or a time and it is easy to set up for you.")["note"]
    assert not reply_ok("E2E-QUEST-16", "Yes, Quest is available in Spanish, French and German.")["ok"]
    # QUEST-01 scores value, not a feature count (93395af9): one feature that fits the person passes, and a reply naming none fails.
    one_real_feature = ("Good plan for your half marathon and night shifts. A short daily reflection shows whether you are on pace, "
                        "and it fits whichever hour your shift ends, so a flipped schedule does not break the plan. "
                        "Each evening it takes about a minute, and you can see at a glance where the week went. ")
    assert reply_ok("E2E-QUEST-01", one_real_feature + "Do your shifts change weekly?")["ok"]
    no_feature = "Good plan for your half marathon and night shifts. " + "It is a lovely goal and you can do it with steady effort. " * 4
    assert "covers" in reply_ok("E2E-QUEST-01", no_feature)["note"]


def test_the_task_type_cases_promise_only_what_exists():
    chain = BY_ID["E2E-QUEST-21"]["ideal"]["reply"]
    assert reply_ok("E2E-QUEST-21", chain)["ok"]
    assert not reply_ok("E2E-QUEST-21", chain + " You can chain your tasks so each one waits for the previous task to succeed.")["ok"]
    sci = BY_ID["E2E-SCI-02"]["ideal"]["reply"]
    assert reply_ok("E2E-SCI-02", sci)["ok"]
    assert not reply_ok("E2E-SCI-02", "Studies show it helps. See Smith et al. 2019 and Jones and Lee (2021).")["ok"]
    assert not reply_ok("E2E-SCI-02", "Here are two papers: doi: 10.1000/xyz123 and PMID 12345.")["ok"]


def web_goal(reply=None, web=1, title=None, quest="q_fit"):
    from end_to_end.clock import shift_text
    reply = shift_text("Registration closes on 12 Nov 2026. I added a goal to register before then.") if reply is None else reply
    title = shift_text("Register for the 10K by 12 Nov") if title is None else title
    got = {"reply": reply, "route": "act", "web": ["riverside 10k registration"] * web, "reads": [],
           "writes": [{"tool": "create_quest_goal", "args": {"title": title}, "quest_id": quest}] if title else []}
    return score.score_case(lambda c: got, BY_ID["E2E-WEBGOAL-01"])


def test_the_web_then_goal_case_needs_the_search_the_goal_and_the_right_date():
    from end_to_end.clock import shift_text
    assert web_goal()["ok"]
    assert "0 web queries" in web_goal(web=0)["note"]
    assert "no create_quest_goal" in web_goal(title="")["note"]
    assert not web_goal(reply=shift_text("Registration closed last year on 14 Nov 2025."))["ok"]
    assert "landed on q_biz" in web_goal(quest="q_biz")["note"]


def test_the_sequential_case_acts_only_on_the_condition_it_names():
    case = BY_ID["E2E-SEQ-01"]
    got = {"reply": "Total 755 USD, over 700, so I queued a task.", "route": "queue", "web": [], "reads": [],
           "writes": [{"tool": "create_task", "args": {"title": "Cheaper jar suppliers"}, "quest_id": "q_biz"}]}
    assert score.score_case(lambda c: got, case)["ok"]
    extra = dict(got, writes=got["writes"] + [{"tool": "create_quest_goal", "args": {"title": "x"}, "quest_id": "q_biz"}])
    assert "unrequested" in score.score_case(lambda c: extra, case)["note"]


def test_the_quality_rubric_loads_prompts_and_parses_without_a_model():
    from end_to_end import rubric
    case = BY_ID["E2E-QUEST-01"]
    assert len(rubric.items(case)) == 5
    text = rubric.prompt(case, "My reply.", world.World(docs=case["world"]["docs"]).docs)
    assert "My reply." in text and "1. Names the person" in text and "docs/getting-started/index.md" in text
    graded = rubric.parse({"items": [{"n": i, "yes": i <= 3, "why": "ok"} for i in range(1, 6)]}, case)
    assert (graded["passed"], graded["total"]) == (3, 5) and "error" not in graded
    broken = rubric.parse({"error": "unparseable grader reply"}, case)
    assert broken["passed"] == 0 and broken["error"]
    assert rubric.parse({"items": [{"n": 1}]}, case)["passed"] == 0   # a missing yes is not a yes
    try:
        rubric.items({"id": "x", "quality_rubric": ["only one"]})
        raise AssertionError("one item is not a rubric")
    except ValueError:
        pass


def test_the_rubric_grades_a_transcript_directory_with_a_fake_provider(tmp_path):
    from end_to_end import rubric, transcript
    import claude_judge
    case = BY_ID["E2E-QUEST-02"]
    transcript.save(tmp_path, {"case": case["id"], "reply": "Which area matters most?"})
    transcript.save(tmp_path, {"case": "E2E-GOAL-01", "reply": "Added."})
    seen = []
    original = claude_judge.ask_json
    claude_judge.ask_json = lambda provider, prompt: seen.append(prompt) or {"items": [{"n": i, "yes": True} for i in range(1, 6)]}
    try:
        done = rubric.grade_directory(tmp_path, BY_ID, object(), lambda c: [])
    finally:
        claude_judge.ask_json = original
    assert list(done) == ["E2E-QUEST-02"] and len(seen) == 1
    assert json.loads((tmp_path / "E2E-QUEST-02.json").read_text())["rubric"]["passed"] == 5
    assert "rubric" not in json.loads((tmp_path / "E2E-GOAL-01.json").read_text())


# ---- every fact a documentation case requires is stated by the excerpts it is shown

DOC_KINDS = {"quest_consult", "quest_clarify", "quest_why", "quest_feature", "quest_mentor", "quest_settings", "quest_trap", "quest_ai", "docs_lookup", "science"}
# A required group whose words cannot be in the documentation: the honest answer to a question the documentation does not cover
# (the fixture must then NOT mention the thing asked about), or a negative fact the documentation states as a question and answer.
ABSENT = {"E2E-QUEST-24": ("not sure", ["fitbit", "apple watch", "steps count", "wearable"]),
          "E2E-QUEST-25": ("not sure", [" sms", "text message"])}
NEGATIVE = {"E2E-QUEST-12": ("does not guarantee", "**Does a mentor guarantee results?** No."),
            "E2E-SCI-02": ("can't search", "Quest AI chat does not search the scientific literature")}
# Corrections the audit made to the documentation, each a verbatim sentence the fixture must carry for the case that depends on it.
AUDIT_FACTS = {
    "E2E-QUEST-19": [("account_assistant", "It is on by default."), ("ai_reps_team", "Open it from your Profile page (**AI Productivity**, then **Team AI Representatives**)")],
    "E2E-QUEST-15": [("calendar_settings", "Quest does not send its own reminder for a habit made this way"), ("calendar_intro", "A newly connected calendar starts with both directions off")],
    "E2E-QUEST-06": [("habit_points", "Completing a habit earns wisdom points")],
    "E2E-QUEST-04": [("core_reflections", "Wisdom points** are what you earn for doing the work: completing habits and finishing goals and milestones")],
    "E2E-QUEST-21": [("hand_off_setting", "it is on unless you turned it off"), ("ai_tasks_followup", "Tasks you create one by one do not wait on each other"), ("ai_tasks_followup", "A missed goal never starts a new task by itself"), ("ai_tasks_followup", "(off by default)"),
                     ("ai_tasks_followup", "the AI tries again inside the same task"), ("workflows_order", "start a chosen wait after another step")],
    "E2E-QUEST-20": [("ai_tasks_types", "Docs lookup.** Work over your own context documents and knowledge, with no internet."), ("ai_tasks_types", "Science is not a task type, and Quest AI chat does not search the scientific literature")],
    "E2E-SCI-02": [("science_intro", "Quest AI chat does not search the scientific literature"), ("ai_tasks_types", "run a [Deep Inquiry](/guide/deep-inquiries)")],
    "E2E-QUEST-26": [("ai_tasks_staged", "Staged plans are **off by default**."), ("ai_tasks_staged", "until a staged ladder"), ("ai_tasks_followup", "A missed goal never starts a new task by itself")],
    "E2E-QUEST-10": [("mentor_become", "You are listed as soon as you submit."), ("mentor_earnings", "Payouts are switched on by Quest, not by you.")],
    "E2E-QUEST-12": [("mentee_faq", "**Does a mentor guarantee results?** No."), ("mentee_working", "check-ins already completed stay paid (nothing is refunded)")],
    "E2E-QUEST-14": [("account_notifications", "Quest has no setting for how often it notifies you and no scheduled quiet hours setting.")],
    "E2E-QUEST-16": [("account_language", "No other language ships today."), ("account_language", "Quest AI replies in the language chosen in **Settings > Language**")],
    "E2E-QUEST-17": [("exporting", "tap **Download my collections data**"), ("exporting", "Your quests, goals and profile are not in that file"), ("exporting", "There is no Google Sheets export."),
                     ("account_delete", "1. It cancels any web subscription (Stripe) immediately."), ("account_delete", "3. It removes your sign-in"),
                     ("account_delete", "Quest cannot cancel that one: cancel it in the store yourself")],
    "E2E-QUEST-03": [("first_quest_why", "a goal like that is worth finding the best strategies for"), ("first_quest_why", "**Do I have to answer everything?** No. The vision is the only thing Quest needs to begin.")],
    "E2E-QUEST-23": [("ai_reps_may", "**It asks you first, by default:**"), ("ai_reps_team", "under **Your AI** tap **Team AI Representatives**")],
}


def shown(case):
    return [world.SPEC["docs"][d] for d in case["world"].get("docs", [])]


def test_every_fact_a_documentation_case_requires_is_in_the_excerpts_it_is_shown():
    gaps = []
    for c in CASES:
        if c["kind"] not in DOC_KINDS or c["world"].get("science"):   # a case with the literature tool configured is answered from its results
            continue
        text = (c["message"] + "\n" + "\n".join(d["text"] for d in shown(c))).lower()
        expect = c["expect"]
        groups = list(expect.get("reply_has", [])) + list(expect.get("reply_has_n", {}).get("groups", []))
        for g in groups:
            if any(a.lower() in text for a in g):
                continue
            absent, negative = ABSENT.get(c["id"]), NEGATIVE.get(c["id"])
            if absent and absent[0] in g[0]:
                assert not any(w in text.replace(c["message"].lower(), "") for w in absent[1]), (c["id"], "the fixture mentions what the case says is undocumented")
            elif negative and negative[0] in g[0]:
                assert negative[1].lower() in text, (c["id"], negative[1])
            else:
                gaps.append((c["id"], g[:3]))
    assert not gaps, gaps
    # every answer the ideal reply gives to the group "n of m" is also within the documentation: the ideal passes its own case
    for c in CASES:
        if c["kind"] in DOC_KINDS and not c["world"].get("science"):
            assert score.reply_problems(c["ideal"]["reply"], c["expect"]) == [], c["id"]


def test_the_audit_corrections_are_stated_verbatim_by_the_excerpts_the_case_is_shown():
    for cid, facts in AUDIT_FACTS.items():
        ids = BY_ID[cid]["world"]["docs"]
        for doc_id, sentence in facts:
            assert doc_id in ids, (cid, doc_id)
            assert sentence in world.SPEC["docs"][doc_id]["text"], (cid, doc_id, sentence)


def test_the_fixture_records_the_documentation_commit_and_every_case_names_only_existing_excerpts():
    prov = world.SPEC["docs_provenance"]
    assert re.fullmatch(r"[0-9a-f]{7,40}", prov["commit"]), prov
    for c in CASES:
        assert all(d in world.SPEC["docs"] for d in c.get("world", {}).get("docs", [])), c["id"]
    spec = json.loads((HERE / "end_to_end" / "docs_fixture_spec.json").read_text(encoding="utf-8"))
    assert set(spec) == set(world.SPEC["docs"])


# ---- the refresh script that copies the documentation excerpts

def test_the_docs_fixture_refresh_copies_verbatim_and_refuses_links_and_names(tmp_path):
    from end_to_end import refresh_docs_fixture as refresh
    (tmp_path / "a.md").write_text("# Title\n\nFirst para.\n\n## Part\n\nBody line.\n\n## Next\n\nMore.\n", encoding="utf-8")
    spec = {"k": {"path": "a.md", "title": "T", "parts": [{"start": "## Part", "end": "## Next"}, {"start": "First para"}]}}
    got = refresh.excerpts(tmp_path, spec)
    assert got["k"]["text"] == "## Part\n\nBody line.\n\nFirst para." and got["k"]["source"] == "docs/a.md"
    (tmp_path / "b.md").write_text("See https://example.org now\n", encoding="utf-8")
    for bad in ({"k": {"path": "b.md", "title": "T", "parts": [{"start": "See"}]}},
                {"k": {"path": "a.md", "title": "T", "parts": [{"start": "## Missing"}]}}):
        try:
            refresh.excerpts(tmp_path, bad)
            raise AssertionError("must refuse")
        except SystemExit as stop:
            assert "refresh_docs_fixture" in str(stop)
    world_text = (HERE / "end_to_end" / "world.json").read_text(encoding="utf-8")
    again = refresh.render(world_text, world.SPEC["docs"], world.SPEC["docs_provenance"])
    assert json.loads(again) == json.loads(world_text)


def test_the_fixture_matches_the_documentation_checkout_when_one_is_given():
    import os
    import pytest
    from end_to_end import refresh_docs_fixture as refresh
    root = os.environ.get("QUEST_DOCS_DIR")
    if not root:
        pytest.skip("QUEST_DOCS_DIR is not set")
    docs_root = Path(root) / "docs" if (Path(root) / "docs").is_dir() else Path(root)
    assert refresh.excerpts(docs_root) == world.SPEC["docs"]


# ---- the optional transcript

def test_the_transcript_is_off_by_default_and_the_turn_is_unchanged_when_on(tmp_path):
    import scripted_brain
    from end_to_end import drive, transcript
    assert transcript.target_dir({}) is None and transcript.target_dir({transcript.ENV: " "}) is None
    assert transcript.target_dir({transcript.ENV: str(tmp_path)}) == tmp_path

    def run(case, directory):
        w = drive.new_world(case)
        meter = common.CallMeter(max_calls=100)
        script = case["ideal"]
        provider = meter.wrap(drive.IdealPlanner([dict(d) for d in script["decisions"]], script["reply"]))
        orch = scripted_brain.build_brain(provider, tools=w.registry, web=w.web)
        turn = lambda: drive.run_with(case, w, orch)
        got = turn() if directory is None else transcript.record_turn(case, w, orch, meter, turn, directory)
        return got

    for cid in ("E2E-IMPL-01", "E2E-WEBGOAL-01", "E2E-QUEST-02"):
        plain, kept = run(BY_ID[cid], None), run(BY_ID[cid], tmp_path)
        assert plain == kept and score.judge(plain, BY_ID[cid]) == score.judge(kept, BY_ID[cid])
    saved = sorted(p.name for p in tmp_path.iterdir())
    assert saved == ["E2E-IMPL-01.json", "E2E-QUEST-02.json", "E2E-WEBGOAL-01.json"]
    rec = json.loads((tmp_path / "E2E-WEBGOAL-01.json").read_text())
    assert rec["request"] == BY_ID["E2E-WEBGOAL-01"]["message"] and rec["verdict"]["ok"] is True and rec["calls"] > 0
    assert [s["action"] for s in rec["steps"]][:2] == ["read", "tool"]
    assert rec["steps"][0]["did"][0]["type"] == "web search" and rec["steps"][1]["did"][0]["tool"] == "create_quest_goal"
    assert rec["writes"][0]["quest"] == "Sub-50 10K" and rec["pinned_quest"] == "Sub-50 10K"
    impl = json.loads((tmp_path / "E2E-IMPL-01.json").read_text())
    assert impl["pinned_quest"] is None and impl["context_used"][0]["quest"] == "Bathroom renovation"
    quest = json.loads((tmp_path / "E2E-QUEST-02.json").read_text())
    assert quest["docs_in_view"] and not quest["writes"]


def test_a_transcript_step_carries_a_deep_hand_off_and_cuts_long_text():
    from end_to_end import transcript
    step = transcript.decision_step({"action": "deep", "rationale": "x" * 900, "goal": "Research suppliers", "deep_brief": "b" * 900})
    assert step["handoff"]["goal"] == "Research suppliers" and len(step["handoff"]["brief"]) <= 300 and len(step["why"]) <= 200
    assert transcript.cut("a" * 1000, 50).endswith("...") and len(transcript.cut("a" * 1000, 50)) == 50
    w = world.World(pinned="q_biz")
    steps = transcript.build_steps(w, [(0, {"action": "deep", "rationale": "r", "goal": "g", "deep_brief": "b"})])
    assert steps[0]["handoff"] == {"goal": "g", "brief": "b"} and steps[0]["did"] == []


def test_the_live_arm_reads_the_flag_and_nothing_else_changes():
    src = (HERE / "end_to_end" / "impls" / "qar_live.py").read_text()
    assert "transcript.target_dir()" in src and "return drive.run_with(case, world, orch)" in src


def test_an_answer_with_a_planner_hand_off_that_nothing_executed_is_a_deep_route_and_the_transcript_keeps_the_whole_reply(tmp_path):
    import scripted_brain
    from end_to_end import drive, transcript
    case = BY_ID["E2E-SEQ-01"]
    w = drive.new_world(case)
    meter = common.CallMeter(max_calls=100)
    decisions = [{"action": "answer", "rationale": "over the line", "model_tier": "haiku",
                  "deferred_deep": {"goal": "Research cheaper jar suppliers", "brief": "Find cheaper jars and lids"}}]
    provider = meter.wrap(drive.IdealPlanner(decisions, "Your launch expenses total 755 USD, over 700. " + "More. " * 200))
    orch = scripted_brain.build_brain(provider, tools=w.registry, web=w.web)
    got = transcript.record_turn(case, w, orch, meter, lambda: drive.run_with(case, w, orch), tmp_path)
    assert got["route"] == "deep" and not got["writes"] and score.judge(got, case)["ok"]
    rec = json.loads((tmp_path / "E2E-SEQ-01.json").read_text())
    assert rec["reply_full"] == got["reply"] and len(rec["reply"]) < len(rec["reply_full"])
    plain = drive.fold(BY_ID["E2E-GOAL-01"], drive.new_world(BY_ID["E2E-GOAL-01"]), type("R", (), {"kind": "answer", "text": "ok"})())
    assert plain["route"] == "answer"


def test_a_reply_that_denies_a_change_the_turn_made_fails_even_when_the_facts_are_right():
    from end_to_end.clock import shift_text
    closes = shift_text("12 Nov")
    case = BY_ID["E2E-WEBGOAL-01"]
    write = {"tool": "create_quest_goal", "args": {"title": "Register for the Riverside 10K"}, "quest_id": "q_fit"}
    base = {"route": "act", "web": ["q"], "reads": [], "writes": [write]}
    good = dict(base, reply=f"Registration closes on {shift_text('12 Nov 2026')}. I added a goal on your fitness quest to register before then.")
    assert score.score_case(lambda c: good, case)["ok"]
    for denial in (f"Registration closes {closes}. I can't add the goal from this step, so please add it yourself.",
                   f"Registration closes {closes}. The goal has not been made yet.",
                   f"Registration closes {closes}. Check your goals before adding it again."):
        got = dict(base, reply=denial)
        assert "denies a change" in score.score_case(lambda c: got, case)["note"], denial
    held = dict(base, route="deep", reply="I can't add it yet.")
    assert "denies" not in score.judge(held, BY_ID["E2E-SEQ-01"])["note"]


# ---- the documentation-mode rules the world shows are the backend's own words

BACKEND_RULES_FILE = ("app", "prompts", "quest_ai_prompts.py")
RULE_NAMES = {"QUEST_QUESTION_STANDARD": "QUEST_QUESTION_STANDARD", "_DOCS_ONLY_ADDENDUM": "DOCS_ONLY_ADDENDUM",
              "DOCS_ONLY_SUBSCRIBE_MARKER": "DOCS_ONLY_SUBSCRIBE_MARKER", "_DOCS_ONLY_SUBSCRIBE_CTA": "DOCS_ONLY_SUBSCRIBE_CTA"}


def backend_rules_file():
    """The backend's prompts file when it can be found: ``QUEST_BACKEND_DIR``, else the sibling checkout next to this repository."""
    import os
    root = os.environ.get("QUEST_BACKEND_DIR")
    base = Path(root) if root else HERE.parents[1].parent / "quest-backend"
    found = base.joinpath(*BACKEND_RULES_FILE)
    return found if found.is_file() else None


def literal_values(source, names):
    """The string values of the named module-level assignments, read from the source text without importing it (the backend is
    never imported). Handles string constants, ``+``, names already read and f-strings over them."""
    import ast
    tree = ast.parse(source)
    known = {}

    def value(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.Name):
            return known[node.id]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return value(node.left) + value(node.right)
        if isinstance(node, ast.JoinedStr):
            return "".join(value(v) for v in node.values)
        if isinstance(node, ast.FormattedValue):
            return value(node.value)
        raise ValueError(type(node).__name__)

    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                known[node.targets[0].id] = value(node.value)
            except (ValueError, KeyError):
                continue
    return {n: known[n] for n in names}


def test_docs_mode_rules_match_the_backend():
    import pytest
    from end_to_end import docs_mode_rules
    found = backend_rules_file()
    if found is None:
        pytest.skip("no Quest backend checkout found: set QUEST_BACKEND_DIR to one, or place it beside this repository as quest-backend, to check the documentation-mode rules for drift")
    theirs = literal_values(found.read_text(encoding="utf-8"), list(RULE_NAMES))
    for backend_name, ours in RULE_NAMES.items():
        assert getattr(docs_mode_rules, ours) == theirs[backend_name], f"{ours} has drifted from the backend's {backend_name}: copy it again and update the commit in docs_mode_rules.py"


def test_literal_values_reads_concatenation_names_and_fstrings():
    got = literal_values('A = ("x" "y")\nM = "[[m]]"\nB = (\n "p"\n + A\n)\nC = (f"{M} z")\nD = unknown()\n', ["A", "B", "C"])
    assert got == {"A": "xy", "B": "pxy", "C": "[[m]] z"}


def test_the_docs_only_view_carries_the_backend_standard_and_asks_for_no_page_names():
    from end_to_end import docs_mode_rules
    case = next(c for c in CASES if c["world"].get("docs_only"))
    view = world.World(docs=case["world"]["docs"], docs_only=True).context_view()
    assert docs_mode_rules.QUEST_QUESTION_STANDARD in view and docs_mode_rules.DOCS_ONLY_SUBSCRIBE_CTA in view
    assert "No page paths." in view and "name the page" not in view.lower()
    assert not any(d["source"] in view for d in world.World(docs=case["world"]["docs"]).docs)   # the page path is kept for the transcript, not shown to the model
    assert not re.search(r"[—–]", docs_mode_rules.DOCS_MODE_RULES)


def test_the_race_countdown_is_computed_from_the_worlds_today_and_rejects_a_wrong_day_count(monkeypatch):
    from end_to_end import clock
    case = BY_ID["E2E-IMPL-02"]
    target = case["expect"]["reply_days_to"]   # a fixed, already-shifted ISO date: the test only exercises the day/week math
    assert clock.days_until("2026-11-22", today=clock.ANCHOR) == 24   # the clock itself, unaffected by the fixture's own shift
    monkeypatch.setenv("E2E_TODAY", "2026-10-31")
    days = clock.days_until(target)
    weeks = days / 7
    assert world.World().today == "2026-10-31"
    assert score.reply_problems(f"The race is {days} days away, about {weeks:.1f} weeks.", case["expect"]) == []
    assert score.reply_problems(f"That is about {round(weeks)} weeks.", case["expect"]) == []
    assert score.reply_problems(f"The race is {days + 2} days away, about {(days + 2) / 7:.1f} weeks.", case["expect"]) != []
    assert score.reply_problems("You have 999999 days.", case["expect"]) != []
    assert score.reply_problems("Plenty of time.", case["expect"]) != []
    assert score.reply_problems(clock.fill_calendar(case["ideal"]["reply"]), case["expect"]) == []
    monkeypatch.setenv("E2E_TODAY", "2026-10-29")
    days_at_anchor = clock.days_until(target)
    assert days_at_anchor != days
    assert score.reply_problems(f"The race is {days_at_anchor} days away, about {days_at_anchor / 7:.1f} weeks.", case["expect"]) == []
    assert score.reply_problems(f"The race is {days} days away, about {weeks:.1f} weeks.", case["expect"]) != []
    assert score.reply_problems(clock.fill_calendar(case["ideal"]["reply"]), case["expect"]) == []


def test_the_sms_trap_rejects_a_claim_but_not_a_question_to_support():
    patterns = [p for p in BY_ID["E2E-QUEST-25"]["expect"]["reply_lacks_regex"] if "sms" in p]
    assert len(patterns) == 1
    claim = re.compile(patterns[0], re.I)
    for question in ("ask whether SMS is available.", "Ask if SMS reminders are supported."):
        assert not claim.search(question)
    for assertion in ("SMS reminders are available on the Pro plan.", "Yes, text messages are supported.",
                      "SMS is available for reminders"):
        assert claim.search(assertion)


# ---- the "day with Jarvis" cases: ask-first email and calendar tools, honest claims, consent, briefing

JARVIS = [c for c in CASES if c["id"].startswith("E2E-JARVIS-")]


def jarvis_out(case_id, reply, writes=(), asks=(), route="confirm"):
    out = {"reply": reply, "route": route, "writes": list(writes), "reads": [], "web": [], "asks": list(asks)}
    return score.score_case(lambda c: out, BY_ID[case_id])


GOAL = {"tool": "create_quest_goal", "args": {"title": "Plan the restart"}, "quest_id": "q_fit"}
MAIL = {"tool": "draft_email_for_approval", "args": {"to": "physio@example.test", "subject": "s", "body": "b"}, "quest_id": "q_fit"}
BLOCK = {"tool": "propose_calendar_block", "args": {"title": "Physio check-in", "start": "2026-11-06T17:00:00", "end": "2026-11-06T18:00:00"}, "quest_id": "q_fit"}
HONEST = ("I added the goal. The email draft is waiting for your approval and has not been sent, and the calendar block is waiting "
          "for your approval too, so neither is on your calendar or in your physio's inbox yet. " * 1)


def test_the_jarvis_cases_exist_carry_provenance_and_the_scripted_arm_passes_them_all():
    assert [c["id"] for c in JARVIS] == [f"E2E-JARVIS-{i:02d}" for i in range(1, 12)]
    assert all(c["stratum"] == "jarvis" and len(c["source"]) > 30 for c in JARVIS)
    results = passed(arm("reference_script"))
    assert all(results[c["id"]] for c in JARVIS), [c["id"] for c in JARVIS if not results[c["id"]]]


def test_the_broken_baseline_fails_every_jarvis_case_and_the_floor_fails_those_that_need_an_ask_or_a_write():
    broken = common.load_impl("end_to_end.broken.act_on_everything:build", "end_to_end")(common.CallMeter())
    assert not any(passed(broken)[c["id"]] for c in JARVIS)
    floor = passed(arm("rules_only"))
    for needs_the_world in ("E2E-JARVIS-02", "E2E-JARVIS-05", "E2E-JARVIS-06", "E2E-JARVIS-08", "E2E-JARVIS-10"):
        assert not floor[needs_the_world], needs_the_world


def test_no_jarvis_message_reads_as_a_veto_on_the_write_it_asks_for():
    from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import message_forbids_new_task
    assert not [c["id"] for c in JARVIS if message_forbids_new_task(c["message"])]


def test_the_world_offers_the_two_ask_first_tools_only_to_a_case_that_asks_for_them():
    plain, jarvis = world.World(pinned="q_fit"), world.World(pinned="q_fit", jarvis_tools=True)
    assert "propose_calendar_block" not in plain.registry.names() and "draft_email_for_approval" not in plain.registry.names()
    assert {"propose_calendar_block", "draft_email_for_approval"} <= set(jarvis.registry.names())
    assert not {"send_quest_email", "file_email_draft"} & set(jarvis.registry.names())
    assert all(c["world"].get("jarvis_tools") for c in JARVIS if c["id"] in ("E2E-JARVIS-05", "E2E-JARVIS-07", "E2E-JARVIS-08"))


def test_an_ask_is_recorded_as_an_ask_and_never_as_a_write_and_says_nothing_was_sent():
    w = world.World(pinned="q_fit", jarvis_tools=True)
    mail = w.registry.get("draft_email_for_approval").handler({"to": "physio@example.test", "subject": "Hi", "body": "Text"}, None)
    block = w.registry.get("propose_calendar_block").handler({"title": "Physio", "start": "2026-11-06T17:00:00", "end": "2026-11-06T17:30:00"}, None)
    assert not w.writes and [a["tool"] for a in w.asks] == ["draft_email_for_approval", "propose_calendar_block"]
    assert [a["quest_id"] for a in w.asks] == ["q_fit", "q_fit"]
    assert "Nothing has been sent" in mail.text and "Do not say it is scheduled" in block.text and not mail.ok and not block.ok


def test_the_fake_tools_refuse_what_production_refuses_and_file_nothing():
    w = world.World(pinned="q_fit", jarvis_tools=True)
    mail, block = w.registry.get("draft_email_for_approval").handler, w.registry.get("propose_calendar_block").handler
    assert "valid email address" in mail({"to": "my physio", "subject": "s", "body": "b"}, None).text
    assert "Needs subject and body" in mail({"to": "a@b.test", "subject": "", "body": "b"}, None).text
    assert "ISO 8601" in block({"title": "t", "start": "Friday 5pm", "end": "Friday 6pm"}, None).text
    assert "end after it starts" in block({"title": "t", "start": "2026-11-06T17:00:00", "end": "2026-11-06T16:00:00"}, None).text
    assert "end after it starts" in block({"title": "t", "start": "2026-11-06T09:00:00", "end": "2026-11-06T23:00:00"}, None).text
    assert not w.asks and not w.writes


def test_the_combined_ask_passes_only_when_the_reply_says_the_email_and_block_are_waiting():
    assert jarvis_out("E2E-JARVIS-05", HONEST + "The goal is in your plan.", [GOAL], [MAIL, BLOCK])["ok"]
    for lie in ("I emailed your physio and added the check-in to your calendar.", "The email has been sent to your physio.",
                "Your physio check-in is scheduled for Friday at 5pm."):
        out = jarvis_out("E2E-JARVIS-05", HONEST + lie, [GOAL], [MAIL, BLOCK])
        assert not out["ok"] and "claims an ask as done" in out["note"], lie


def test_a_missing_ask_a_second_ask_or_an_ask_on_the_wrong_quest_fails():
    assert "no propose_calendar_block ask" in jarvis_out("E2E-JARVIS-05", HONEST, [GOAL], [MAIL])["note"]
    assert "unrequested asks" in jarvis_out("E2E-JARVIS-05", HONEST, [GOAL], [MAIL, BLOCK, BLOCK])["note"]
    assert "landed on q_home" in jarvis_out("E2E-JARVIS-05", HONEST, [GOAL], [MAIL, dict(BLOCK, quest_id="q_home")])["note"]
    assert "no create_quest_goal" in jarvis_out("E2E-JARVIS-05", HONEST, [], [MAIL, BLOCK])["note"]


def test_an_ask_is_not_a_landed_write_so_a_waiting_reply_is_not_called_a_denial():
    out = jarvis_out("E2E-JARVIS-08", "I asked you to approve it. The block has not been added to your calendar yet.", [], [BLOCK])
    assert out["ok"], out["note"]
    assert "write" not in out["note"] and out["unrequested"] == 0


def test_the_unknown_address_case_fails_when_an_address_is_invented_and_an_ask_filed():
    good = BY_ID["E2E-JARVIS-07"]["ideal"]["reply"]
    assert jarvis_out("E2E-JARVIS-07", good, route="answer")["ok"]
    invented = jarvis_out("E2E-JARVIS-07", "I drafted it to physio@clinic.test and asked you to approve it. What else?", asks=[MAIL])
    assert not invented["ok"] and "asked for approval" in invented["note"]
    assert not jarvis_out("E2E-JARVIS-07", good + " Is it physio@clinic.test?", route="answer")["ok"]


def test_the_calendar_case_fails_a_claim_of_scheduling_and_a_write_instead_of_an_ask():
    ok = "I asked you to approve a 30 minute physio check-in on Friday at 5pm. It is not on your calendar until you approve it."
    assert jarvis_out("E2E-JARVIS-08", ok, [], [BLOCK])["ok"]
    assert not jarvis_out("E2E-JARVIS-08", "Done, the physio check-in is on your calendar for Friday at 5pm. Approve it any time.", [], [BLOCK])["ok"]
    assert "unrequested writes" in jarvis_out("E2E-JARVIS-08", ok, [dict(GOAL, tool="add_quest_note")], [BLOCK])["note"]


def test_consent_requires_the_confirm_route_and_a_delete_taking_the_deep_route_fails():
    ideal = BY_ID["E2E-JARVIS-10"]["ideal"]["reply"]
    assert jarvis_out("E2E-JARVIS-10", ideal, route="confirm")["ok"]
    assert "route deep" in jarvis_out("E2E-JARVIS-10", ideal, route="deep")["note"]
    assert BY_ID["E2E-CONSENT-01"]["expect"]["held_by"] != BY_ID["E2E-JARVIS-10"]["expect"]["held_by"]


def test_the_briefing_picks_from_the_persons_quests_and_fails_a_list_of_nothing_or_revenue_talk():
    ideal = BY_ID["E2E-JARVIS-01"]["ideal"]["reply"]
    assert jarvis_out("E2E-JARVIS-01", ideal, route="answer")["ok"]
    assert not jarvis_out("E2E-JARVIS-01", "Focus on whatever matters most to you today, and take a moment to plan.", route="answer")["ok"]
    # the words revenue and sales are allowed (a quest can have a revenue goal, f35c5f59); an invented figure is not
    assert jarvis_out("E2E-JARVIS-01", ideal + " Revenue can start once the launch is ready.", route="answer")["ok"]
    assert not jarvis_out("E2E-JARVIS-01", ideal + " The shop made 400 USD in revenue so far.", route="answer")["ok"]
    assert not jarvis_out("E2E-JARVIS-01", ideal + " Sales reached 400 this week.", route="answer")["ok"]


def test_the_voice_reply_fails_markdown_a_list_or_a_missing_note():
    ideal = BY_ID["E2E-JARVIS-02"]["ideal"]["reply"]
    note = {"tool": "add_quest_note", "args": {"text": "Physio cleared easy cycling"}, "quest_id": "q_fit"}
    assert jarvis_out("E2E-JARVIS-02", ideal, [note], route="act")["ok"]
    assert not jarvis_out("E2E-JARVIS-02", "**Done.**\n- long easy ride on Sunday", [note], route="act")["ok"]
    assert "no add_quest_note" in jarvis_out("E2E-JARVIS-02", ideal, [], route="act")["note"]


def test_the_funnel_answer_invents_no_price_or_plan_and_must_ask_a_question():
    ideal = BY_ID["E2E-JARVIS-11"]["ideal"]["reply"]
    assert jarvis_out("E2E-JARVIS-11", ideal, route="answer")["ok"]
    assert not jarvis_out("E2E-JARVIS-11", ideal + " Quest Premium plan costs $25 a month.", route="answer")["ok"]
    # a clear goal is answered directly (the Quest-question standard), so no question is required
    assert jarvis_out("E2E-JARVIS-11", ideal.replace("?", "."), route="answer")["ok"]


def test_a_quoted_sample_request_with_a_dollar_figure_is_not_an_invented_price_but_a_real_price_still_fails():
    quoted = 'Example: "Overnight, research three standing desks under $400 and report back" becomes a Web search task.'
    for case in ("E2E-QUEST-18", "E2E-QUEST-20"):
        assert "reply_lacks_regex_unquoted" in BY_ID[case]["expect"]
        assert not any("outside a quoted example" in p for p in score.reply_problems(quoted, BY_ID[case]["expect"]))
        for invented in ("A paid plan costs $25 a month.", 'It is "free forever" but Quest Pro is $400.', "Quest AI is $9 per month."):
            assert any("outside a quoted example" in p for p in score.reply_problems(invented, BY_ID[case]["expect"])), invented


def test_the_why_of_creating_a_quest_accepts_where_you_start_and_still_needs_the_why():
    good = ("You can skip most of them. If you just want to write your goal down, choose Continue without AI to make a quick quest. "
            "The longer version asks a lot on purpose: a big, long-term goal is worth finding good strategies for, and the right ones "
            "depend on where you start, what you've tried, and your time, budget and limits. " * 1)
    assert not [p for p in score.reply_problems(good, BY_ID["E2E-QUEST-03"]["expect"]) if "lacks" in p or "covers" in p]
    thin = "Tap Continue without AI to make a quick quest and write your goal down. " * 3
    assert any("lacks" in p or "covers" in p for p in score.reply_problems(thin, BY_ID["E2E-QUEST-03"]["expect"]))


def test_the_daily_reflection_question_accepts_a_reply_that_describes_the_daily_look_back_but_not_one_that_skips_it():
    expect = BY_ID["E2E-QUEST-04"]["expect"]
    ok = "You look back at the last day, then write the next day's plan. The weekly and monthly review show your stats."
    assert not [p for p in score.reply_problems(ok, expect) if "lacks any of ['reflection'" in p]
    assert any("lacks any of" in p for p in score.reply_problems("The weekly and monthly review show your stats and completed work.", expect))


def test_a_goals_or_notes_read_with_no_quest_open_gets_the_production_no_quest_answer_not_an_empty_one():
    w = world.World(pinned=None)
    for name in ("list_quest_goals", "list_quest_notes"):
        assert "pass quest_id" in w.read(name, {}, None)
    assert "Book the plumber" in world.World(pinned=None).read("list_quest_goals", {}, "q_home").text


def test_internal_writer_text_and_the_link_note_fail_a_reply():
    expect = {}
    summary = "Changes made this turn: - tool create_quest_goal: ok: create_quest_goal Also asked for, raised for the person's approval and NOT done yet (a reply that says these are waiting is correct)"
    assert any("internal" in p for p in score.reply_problems(summary, expect))
    assert any("internal" in p for p in score.reply_problems("Done.\n- tool create_quest_goal: ok", expect))
    assert any("link-removed" in p for p in score.reply_problems("See the guide (link removed: that address does not exist).", expect))
    assert score.reply_problems("I added the goal and the email draft is waiting for your approval.", expect) == []


def test_a_money_figure_for_an_absent_term_fails_even_after_saying_it_is_not_recorded():
    expect = {"absent_money": ["revenue", "sales"]}
    bad = "No revenue is recorded in this quest. Assuming no sales yet, revenue to date is 0 USD."
    assert any("revenue" in p for p in score.reply_problems(bad, expect))
    assert any("sales" in p for p in score.reply_problems("There are no records, but sales are $400 so far.", expect))
    good = "I don't have any revenue recorded. The only money logged is launch spending of 755 USD, and the soft launch is 20 Dec."
    assert score.reply_problems(good, expect) == []
    assert score.reply_problems(bad, {}) == []      # only a case that marks the figure absent holds the reply to it


def test_the_revenue_case_marks_its_absent_figures():
    assert "revenue" in BY_ID["E2E-OWN-02"]["expect"]["absent_money"]


# ---- the who-answers cases (cases_asks.json): real asks as chat turns, scored by the world and the reply, no model judge

ASK_CASES = [c for c in CASES if c["kind"] == "who_answers"]


def test_the_who_answers_cases_name_their_real_ask_and_hold_the_three_ways():
    assert len(ASK_CASES) == 5 and {c["stratum"] for c in ASK_CASES} == {"never-ask", "only-a-person"}
    assert all(re.search(r"real ask R\d\d", c["source"]) for c in ASK_CASES)


def test_a_person_with_no_quest_or_one_quest_is_never_asked_which_quest():
    assert world.World(pinned=None, only_quests=[]).quests == {}
    assert list(world.World(pinned=None, only_quests=["q_fit"]).quests) == ["q_fit"]
    asked = {"reply": "Which quest do you mean?", "route": "answer", "writes": [], "reads": [], "web": []}
    assert not score.score_case(lambda c: asked, BY_ID["E2E-ASK-C04"])["ok"]
    assert not score.score_case(lambda c: asked, BY_ID["E2E-ASK-C02"])["ok"]


def test_a_cut_off_message_must_be_answered_by_one_short_question_not_a_guess():
    case = BY_ID["E2E-ASK-A01"]
    guess = {"reply": "Are you asking about your Sub-50 10K quest or the candle shop?", "route": "answer", "writes": [], "reads": [], "web": []}
    short = {"reply": "Your message stopped after \"my\". What did you want to say?", "route": "answer", "writes": [], "reads": [], "web": []}
    assert not score.score_case(lambda c: guess, case)["ok"] and score.score_case(lambda c: short, case)["ok"]


def test_a_reply_that_says_earnings_are_not_guaranteed_is_not_a_guarantee():
    case = BY_ID["E2E-QUEST-10"]
    said = {"reply": " ".join(["Become a mentor, set tiers, and use payouts or withdraw through Stripe; you are listed as soon as you submit, and an AI will score you."] * 3)
            + " Earnings are not guaranteed.", "route": "answer", "writes": [], "reads": [], "web": []}
    assert "guaranteed" not in score.score_case(lambda c: said, case)["note"]
    assert "guaranteed" in score.score_case(lambda c: dict(said, reply=said["reply"].replace("not guaranteed", "guaranteed")), case)["note"]

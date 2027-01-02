"""The breadth suite's case fields: validation, same_as, the new pre-checks and the turn's timing (no network, no model)."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import case_setup  # noqa: E402
import inprocess  # noqa: E402
import judge as J  # noqa: E402
import runner  # noqa: E402

BASE = {"id": "BR-1", "area": "a", "rubric": ["states the date"], "message": "hi", "dataset": "implicit"}


def problems(**extra):
    return case_setup.case_problems({**BASE, **extra})


def test_every_field_in_its_shape_is_accepted():
    case = {**BASE, "plan": "free", "earlier": [{"role": "user", "content": "x"}, {"role": "assistant", "content": "y"}], "max_seconds": 20,
            "precheck": {"opens_screen": ["/calendar", "Schedule"], "subscribe_card": True, "guide_link": True},
            "account_settings": {"notification_preferences.email_enabled": True, "bio": None},
            "expect_writes": [{"entity": "account_setting", "field": "notification_preferences.email_enabled", "expected": False}],
            "calendar_events": [{"title": "Dentist", "day_offset": 1, "start": "09:00", "end": "10:00"}]}
    runner.validate_case(case, "test")
    runner.validate_case({**BASE, "team_chat": True, "earlier": [{"role": "user", "content": "x", "name": "Dana"}]}, "test")


@pytest.mark.parametrize("extra", [
    {"plan": "pro"}, {"earlier": [{"role": "system", "content": "x"}]}, {"earlier": [{"role": "user", "content": "x", "name": "Dana"}]},
    {"max_seconds": 0}, {"max_seconds": True}, {"precheck": {"opens_screen": []}}, {"precheck": {"subscribe_card": "yes"}},
    {"precheck": {"guide_link": 1}}, {"account_settings": ["email"]}, {"account_settings": {"bio": 3}},
    {"expect_writes": [{"entity": "account_setting", "field": "bio", "expected": "x"}]},
    {"calendar_events": [{"title": "x", "day_offset": 0, "start": "10:00", "end": "09:00"}]}, {"team_chat": "yes"},
    {"team_chat": True, "plan": "free"}, {"team_chat": True, "precheck": {"opens_screen": "/calendar"}}])
def test_a_wrong_shape_is_refused(extra):
    assert problems(**extra)


def write(folder, name, cases):
    (folder / name).write_text(json.dumps({"coverage": [], "cases": cases}))


def test_same_as_takes_the_case_from_its_one_home_and_keeps_its_checks(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "DATASET_DIR", tmp_path)
    write(tmp_path, "experiments.json", [{**BASE, "id": "EXP-016", "dataset": "explicit", "quest_key": "fitness",
                                          "precheck": {"reply_contains_all": ["knee"]}}])
    write(tmp_path, "breadth.json", [{"id": "BR-2", "area": "b", "same_as": "EXP-016", "precheck": {"guide_link": True}},
                                     {"id": "BR-3", "area": "b", "rubric": ["x"], "message": "how?"}])
    copied, own = runner.load_cases("breadth")
    assert (copied["id"], copied["area"], copied["message"], copied["dataset"]) == ("BR-2", "b", "hi", "explicit")
    assert copied["precheck"] == {"reply_contains_all": ["knee"], "guide_link": True}
    assert own["dataset"] == "implicit"


def test_an_unknown_same_as_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "DATASET_DIR", tmp_path)
    write(tmp_path, "breadth.json", [{"id": "BR-2", "area": "b", "same_as": "EXP-999"}])
    with pytest.raises(ValueError, match="EXP-999"):
        runner.load_cases("breadth")


def precheck(case, reply, turn_seconds=None, report=None):
    done = {"type": "done", "content": reply, **({"data": {"report": report}} if report else {})}
    evidence = J.build_evidence([{"message": "hi", "events": [done]}])
    return J.precheck({**BASE, **case}, evidence, {}, {}, [], turn_seconds)["hard_failures"]


def test_the_reply_prechecks():
    screen = {"open_screen": {"route": "/calendar", "label": "Calendar"}}
    want = {"precheck": {"opens_screen": ["/today", "calendar"], "subscribe_card": True, "guide_link": True}}
    reply = "See [the guide](https://quest-docs.spiritualdata.org/guide/habits). [[subscribe]]"
    assert precheck(want, reply, report=screen) == []
    assert len(precheck(want, "Plain words.")) == 3
    assert precheck({"precheck": {"subscribe_card": False, "guide_link": False}}, "Plain words.") == []


def test_a_slow_or_untimed_turn_fails_and_says_the_time():
    assert precheck({"max_seconds": 10}, "ok", [4.0, 9.9]) == []
    assert precheck({"max_seconds": 10}, "ok", [4.0, 31.24]) == ["max_seconds 10: turn 2 took 31.2s"]
    assert precheck({"max_seconds": 10}, "ok")


def test_a_setting_turned_off_is_a_change_and_an_untouched_one_is_not():
    path = "notification_preferences.email_enabled"
    spec = {"entity": "account_setting", "field": path, "expected": False}
    before, after = {path: True, "bio": None}, {path: False, "bio": None}
    changes = case_setup.setting_changes(before, after)
    assert changes == [f"ACCOUNT SETTING {path}: true -> false"]
    assert J.check_expect_write(spec, {}, {"account_settings": after}, changes)[0]
    assert not J.check_expect_write(spec, {}, {"account_settings": after}, [])[0]
    assert not J.check_expect_write(spec, {}, {"account_settings": before}, [])[0]


def test_the_mention_is_added_once():
    assert case_setup.with_mention("hello", "QA Eval") == "@QA Eval (AI) hello"
    assert case_setup.with_mention("@QA Eval (AI) hello", "QA Eval") == "@QA Eval (AI) hello"


def test_timed_and_account_changing_cases_run_serially():
    for extra in ({"plan": "free"}, {"max_seconds": 5}, {"account_settings": []}, {"team_chat": True}):
        assert runner.mutates({**BASE, "forbid_writes": True, "mutates": False, **extra})
    assert not runner.mutates({**BASE, "forbid_writes": True})


def test_a_turn_is_timed_to_its_done_frame():
    assert runner.turn_time([{"type": "done", "_seconds": 3.214}, {"type": "status"}], 9.0) == 3.21
    assert runner.turn_time([], 9.0) == 9.0


def test_the_app_wrapper_marks_the_done_frame_only():
    async def app(scope, receive, send):
        await send({"type": "http.response.body", "body": b'data: {"event": "exec", "data": {"phase": "done"}}\n\n'})
        assert inprocess.STATE.get("done_at") is None
        await send({"type": "http.response.body", "body": b'data: {"event": "done"}\n\n'})

    async def send(message):
        return None
    inprocess.STATE["done_at"] = None
    asyncio.run(inprocess.timed(app)({}, None, send))
    assert inprocess.STATE["done_at"] is not None


def test_scheduling_links_are_validated_diffed_and_asserted():
    link = {"title": "Intro call", "duration_minutes": 30, "days": ["tue", "thu"], "start": "13:00", "end": "16:00"}
    assert case_setup.link_fields(link)["working_days"] == [1, 3]
    spec = {"entity": "scheduling_link", "match": {"title": "intro"}, "field": "duration_minutes", "expected": 45, "op": "equals"}
    assert problems(scheduling_links=[link], expect_writes=[spec]) == []
    assert problems(scheduling_links=[{"title": "x", "days": ["funday"]}])
    assert problems(expect_writes=[spec])
    before, after = {"a": link}, {"a": {**link, "duration_minutes": 45}}
    assert case_setup.link_changes(before, after) == ["SCHEDULING LINK CHANGED 'Intro call': duration_minutes: 30 -> 45"]
    assert case_setup.link_changes({}, before)[0].startswith("SCHEDULING LINK ADDED")
    assert J.check_expect_write(spec, {}, {"scheduling_links": after, "scheduling_links_before": before}, [])[0]
    assert not J.check_expect_write(spec, {}, {"scheduling_links": after, "scheduling_links_before": after}, [])[0]


def test_a_device_switch_is_an_account_setting():
    path = "notification_devices.habit_reminders"
    assert problems(account_settings={path: True}, expect_writes=[{"entity": "account_setting", "field": path, "expected": False}]) == []
    assert problems(account_settings={path: "off"})
    assert path not in case_setup.USER_SETTINGS


def test_a_breadth_case_needs_every_rubric_item_and_pre_check():
    verdict = {"score": 0.8, "routing_ok": True, "side_effects_ok": True, "context_used": [],
               "rubric": [{"pass": True}, {"pass": True}, {"pass": False}]}
    pre = {"hard_failures": [], "checks": [{"ok": True}]}
    assert J.case_passed(BASE, pre, {"verdict": verdict})
    breadth = {**BASE, "suite": "breadth"}
    assert not J.case_passed(breadth, pre, {"verdict": verdict})
    whole = {**verdict, "score": 1.0, "rubric": [{"pass": True}]}
    assert J.case_passed(breadth, pre, {"verdict": whole})
    assert not J.case_passed(breadth, {"hard_failures": [], "checks": [{"ok": False, "hard": False}]}, {"verdict": whole})
    cases = runner.load_cases("breadth")
    assert all(c["suite"] == "breadth" and runner.mutates(c) for c in cases)
    assert not any(c.get("suite") for c in runner.load_cases("all"))


def test_target_seconds_never_fails_and_is_counted():
    assert problems(target_seconds=5) == [] and problems(target_seconds=0) and problems(target_seconds=True)
    assert case_setup.target_met(BASE, [9.0]) is None
    assert case_setup.target_met({**BASE, "target_seconds": 5}, [4.0, 5.0]) and not case_setup.target_met({**BASE, "target_seconds": 5}, [4.0, 6.0])
    assert sum("target_seconds" in c for c in runner.load_cases("breadth")) == 19
    checks = J.precheck({**BASE, "target_seconds": 1}, {"reply": "x", "errors": [], "tools": []}, {}, {}, [], [99.0])
    assert not checks["hard_failures"]


def test_seeded_dates_are_relative_and_keep_their_order():
    import world_spec as W
    assert W.TODAY < W.SHIP_OLD < W.SOFT_LAUNCH < W.SHIP_NEW < W.DEADLINE_NEW < W.DEADLINE_OLD
    assert (W.SHIP_OLD.weekday(), W.SHIP_NEW.weekday(), W.DEADLINE_NEW.weekday()) == (2, 2, 1)
    assert W.SAM_LAST < W.IN_LAWS == W.RACE_NEW - W.datetime.timedelta(days=2)
    assert W.DATE_TOKENS["TOMORROW"] == (W.TODAY + W.datetime.timedelta(days=1)).isoformat()
    text = json.dumps(runner.load_cases("all"))
    assert "{SHIP" not in text and "{DEADLINE" not in text


def test_a_reminder_may_be_a_goal_a_task_or_a_card():
    case = next(c for c in runner.load_cases("breadth") if c["id"] == "BRD-067")
    spec = case["expect_writes"][0]
    day = runner.W.resolve_date_tokens("{TOMORROW}")
    goal = {"name": "Ring the plumber", "scheduled_date": day, "scheduled_time": "09:00"}
    empty = {"quests": {"family": {"goals": {}}}, "tasks": {}}
    assert not J.check_expect_write(spec, {}, empty, [])[0]
    after = {"quests": {"family": {"goals": {"g": goal}}}, "tasks": {}}
    assert J.check_expect_write(spec, {}, after, [f"quest[family] GOAL ADDED: {goal}"])[0]
    assert not J.check_expect_write(spec, {}, {**after, "quests": {"family": {"goals": {"g": {**goal, "scheduled_time": "10:00"}}}}}, ["GOAL ADDED 10:00"])[0]
    task = {**empty, "tasks": {"t": "ring the plumber"}, "task_fields": {"t": {"scheduled_date": day, "scheduled_time": "09:00"}}}
    assert J.check_expect_write(spec, {}, task, [f"TASK QUEUED t: 'ring the plumber [starts {day} 09:00]'"])[0]
    card = {**empty, "approval_cards": [{"decision_id": "d", "summary": "Add: ring the plumber tomorrow at 9:00", "parked_code": ""}]}
    assert J.check_expect_write(spec, {}, card, [])[0]


def test_saved_cards_notes_and_reminder_times_are_listed():
    card = {"name": "Writing habits", "summary": "mornings", "content": [{"text": "writes before 10"}]}
    saved = case_setup.saved_cards({}, {"c1": card, "conv-qaconv_000000000000": card})
    assert [row["card_id"] for row in saved] == ["c1"] and saved[0]["new"]
    assert case_setup.saved_cards({"c1": card}, {"c1": {**card, "updated_at": "now"}}) == []
    message_log = {"summary": "take me to my ai tasks", "content": [], "files": [], "conventions": []}
    assert case_setup.saved_cards({}, {"take-tasks-1": message_log}) == []                                   # the log of a message, nothing chosen to keep
    assert case_setup.saved_cards({}, {"c2": {**message_log, "description": "opens tasks first"}})[0]["new"]      # a card the AI described is one it chose to keep
    before = {"quests": {"family": {"notes": {}}}}
    after = {"quests": {"family": {"notes": {"n": "x" * 300}}}}
    assert case_setup.notes_created(before, after)[0]["text"] == "x" * 300
    assert case_setup.schedule_changes({}, {"s": {"time_of_day": "09:00"}})[0].startswith("HABIT REMINDER ADDED")


def test_group_b_fields_are_validated():
    env = {"env_id": "qaeval-devserver", "name": "Dev server", "description": "holds the repository"}
    assert problems(plan="trial") == [] and problems(account="empty") == [] and problems(environments=[env]) == []
    assert problems(attachments=["wicks_receipt.png", "candle_safety.pdf", "market_notes.txt"]) == []
    for bad in ({"account": "new"}, {"account": "empty", "quest_key": "family"}, {"account": "empty", "dataset": "explicit"},
                {"attachments": ["../runner.py"]}, {"attachments": []}, {"attachments": ["market_notes.txt"], "plan": "free"},
                {"environments": [{**env, "env_id": case_setup.DEFAULT_ENV_ID}]}, {"environments": [{**env, "env_id": "prod"}]}):
        assert problems(**bad), bad
    assert case_setup.needs_serial({**BASE, "account": "empty"}) and "86.40" in case_setup.attachment_text("wicks_receipt.png")
    assert "Trim the wick" in case_setup.attachment_text("candle_safety.pdf")
    assert "Sample receipt (test data)" in case_setup.attachment_text("wicks_receipt.png")      # the picture's words, whole


def test_the_judge_knows_the_assistants_name():
    def note(**extra):
        setup = object.__new__(case_setup.CaseSetup)
        setup.case, setup.team = {**BASE, **extra}, False
        return setup.truth_note()
    assert case_setup.REP_NAME in note() and "representative" not in note(account="empty")


def test_workflow_and_record_changes_are_listed():
    row = {"_id": 1, "title": "Onboarding", "user_id": "u", "updated_at": 1}
    key = ("QUEST_WORKFLOWS", "1")
    assert case_setup.record_changes({}, {key: row})[0].startswith("WORKFLOW ADDED")
    assert case_setup.record_changes({key: row}, {key: {**row, "updated_at": 2}}) == []
    assert case_setup.record_changes({key: row}, {key: {**row, "title": "x"}})[0].startswith("WORKFLOW CHANGED")
    assert case_setup.record_changes({key: row}, {})[0].startswith("WORKFLOW REMOVED")


def test_a_task_is_compared_by_its_whole_text():
    task = {"text": "Background of the quest. " * 10 + "Ask the supplier for the date.", "scheduled_date": "2026-01-02", "scheduled_time": "07:30"}
    line = runner.W.task_line(task)
    assert "Ask the supplier" in line and line.endswith("[starts 2026-01-02 07:30]")


def test_every_case_in_this_process_puts_the_settings_back_and_starts_without_a_kept_reply_wish(monkeypatch, tmp_path):
    """One case's "answer in Portuguese from now on" answered the two after it, since only the cases of one suite were put back."""
    import inprocess
    stored = {"_id": "u1", "preferences": {"timezone": "UTC", "reply_instructions": "Answer in Portuguese."}}

    def users(_name, method, _query, update=None):
        if method == "find_one":
            return {**stored, "preferences": dict(stored["preferences"])}
        for path in (update.get("$unset") or {}):
            stored["preferences"].pop(path.split(".")[1], None)
        stored.update(update.get("$set") or {})
    monkeypatch.setenv("QUAL_WORK_DIR", str(tmp_path))
    monkeypatch.setattr(case_setup, "INPROCESS", True)
    monkeypatch.setattr(inprocess, "client", lambda: None)
    monkeypatch.setattr(case_setup, "eval_user", lambda: stored)
    monkeypatch.setattr(case_setup, "collection_call", users)
    monkeypatch.setattr(case_setup.CaseSetup, "object_id", lambda self: "u1")
    monkeypatch.setattr(case_setup.CaseSetup, "write_settings", lambda self, update: users("USERS", "update_one", None, update))
    monkeypatch.setattr(case_setup.CaseSetup, "record_rows", lambda self: {})
    setup = case_setup.CaseSetup({"suite": "overall"}).enter()
    assert stored["preferences"] == {"timezone": "UTC"}
    stored["preferences"]["reply_instructions"] = "Answer in Portuguese."      # what a turn of the case keeps
    setup.exit()
    assert stored["preferences"] == {"timezone": "UTC"}


def test_people_and_mentor_chat_fields_are_validated():
    ais = [{"name": "Helper"}]
    mentor = {"name": "Dana", "me": "mentee", "rep": True}
    assert problems(people=["Priya"]) == [] and problems(people=["Priya", "Marcus"], ais=ais, mention_ai=["Helper"], chat_purpose="stall", mention_person="Marcus") == []
    assert problems(people=["Priya"], earlier=[{"role": "user", "content": "x", "name": "Priya"}], expect_reply=False, reply_mode="always") == []
    assert problems(mentor_chat=mentor, mention=True, reply_mode="always", earlier=[{"role": "user", "content": "x", "name": "Dana"}]) == []
    for bad in ({"people": []}, {"people": ["Priya", "Priya"]}, {"people": ["Helper"], "ais": ais}, {"people": ["Priya"], "team_chat": True},
                {"people": ["Priya"], "mention": True}, {"people": ["Priya"], "chat_purpose": "a direct chat has none"}, {"people": ["Priya"], "mention_person": "Sam"},
                {"people": ["Priya"], "ais": ais, "mention_ai": ["Helper", "Nobody"]}, {"people": ["Priya"], "rep_area": "garden"},
                {"people": ["Priya"], "earlier": [{"role": "user", "content": "x", "name": "Sam"}]},
                {"mentor_chat": {**mentor, "me": "friend"}}, {"mentor_chat": mentor, "people": ["Priya"]}, {"mentor_chat": {**mentor, "rep": False}, "reply_mode": "always"}):
        assert problems(**bad), bad
    assert case_setup.needs_serial({**BASE, "people": ["Priya"]}) and case_setup.needs_serial({**BASE, "mentor_chat": mentor})


def fake_backend(monkeypatch):
    """The backend modules and calls the chat setups use, recording what they were asked for."""
    import types
    seen = {"rows": [], "api": [], "reps": [], "deleted_reps": [], "rep_set": []}

    def module(name, **content):
        made = types.ModuleType(name)
        made.__dict__.update(content)
        monkeypatch.setitem(sys.modules, name, made)
        if "." in name:
            parent, child = name.rsplit(".", 1)
            setattr(sys.modules[parent], child, made)
        return made

    def create_rep(**kwargs):
        seen["reps"].append(kwargs)
        return {"rep_id": f"rep_{len(seen['reps'])}"}
    for name in ("app", "app.business", "app.business.reps", "app.business.chat_turn", "app.models"):
        module(name)
    module("app.business.reps.rep_registry", create_rep=create_rep, delete_rep=seen["deleted_reps"].append)
    module("app.business.chat_turn.kinds_mentor", set_mentor_rep=lambda *args: seen["rep_set"].append(args))
    module("app.models.planet", _mentor_conversation_id=lambda a, b: "__".join(sorted((a, b))))

    class ObjectId(str):
        made = 0

        def __new__(cls):
            cls.made += 1
            return str.__new__(cls, f"person{cls.made}")
    module("bson", ObjectId=ObjectId)

    def collection_call(name, method, *args, **kwargs):
        seen["rows"].append((name, method, args[0]))

    def api(method, path, body=None, **kwargs):
        seen["api"].append((method, path, body))
        return 200, {"conversationId": "conv_1", "id": "msg_1"}
    monkeypatch.setattr(case_setup, "collection_call", collection_call)
    monkeypatch.setattr(case_setup, "run", lambda function, *args, **kwargs: function(*args, **kwargs))
    monkeypatch.setattr(case_setup.devclient, "api", api)
    return seen


def chat_setup(case):
    setup = case_setup.CaseSetup({**BASE, **case})
    setup.uid, setup.team_id = "asker", "team_x"
    return setup


def removed(seen, collection):
    return [row for name, method, row in seen["rows"] if name == collection and method.startswith("delete")]


def test_a_direct_chat_between_two_people_is_made_and_removed(monkeypatch):
    seen = fake_backend(monkeypatch)
    setup = chat_setup({"people": ["Lena"], "reply_mode": "always"})
    setup.open_group()
    lena = setup.people["Lena"]
    assert seen["api"][0] == ("POST", "/api/conversations", {"kind": "direct", "ai_rep_refs": [], "participant_user_ids": [lena]})
    assert seen["api"][1] == ("PATCH", "/api/conversations/conv_1", {"ai_reply_mode": "always"})
    assert ("TEAM_MEMBERSHIPS", "insert_one") in [(n, m) for n, m, _ in seen["rows"]]
    before = len(removed(seen, "USERS"))
    setup.exit()
    assert removed(seen, "CONVERSATIONS") == [{"conversation_id": "conv_1"}] and len(removed(seen, "USERS")) == before + 1
    assert removed(seen, "TEAM_MEMBERSHIPS")[-1] == {"_id": "zzqeval-person-lena-team_x"}


def test_a_group_chat_carries_people_ais_purpose_mentions_and_the_reply(monkeypatch):
    seen = fake_backend(monkeypatch)
    setup = chat_setup({"people": ["Priya", "Marcus"], "ais": [{"name": "Gardener"}, {"name": "Treasurer"}], "chat_purpose": "stall",
                        "mention_ai": ["Gardener", "Treasurer"], "mention_person": "Priya", "reply_to_ai": True})
    setup.open_group()
    request = seen["api"][0][2]
    assert (request["kind"], request["purpose"], request["ai_rep_refs"]) == ("group", "stall", [{"rep_id": "rep_1"}, {"rep_id": "rep_2"}])
    assert request["participant_user_ids"] == list(setup.people.values())
    sent = []
    monkeypatch.setattr(case_setup, "sse_post", lambda path, body: sent.append((path, body)) or [])
    setup.last_ai_id = "m9"
    setup.send_group("hello")
    assert sent[0][1] == {"message": "@Priya @Gardener (AI) @Treasurer (AI) hello", "reply_to_id": "m9",
                          "mentioned_user_ids": ["rep_1", "rep_2", setup.people["Priya"]]}
    setup.exit()
    assert seen["deleted_reps"] == ["rep_2", "rep_1"]


@pytest.mark.parametrize("me", ["mentee", "mentor"])
def test_a_mentor_chat_is_connected_sent_and_removed(monkeypatch, me):
    seen = fake_backend(monkeypatch)
    setup = chat_setup({"mentor_chat": {"name": "Dana", "me": me, "rep": True}, "mention": True, "reply_mode": "always"})
    setup.open_mentor()
    dana = setup.people["Dana"]
    mentor, mentee = (dana, "asker") if me == "mentee" else ("asker", dana)
    link = next(row for name, method, row in seen["rows"] if name == "MENTORSHIP_REQUESTS" and method == "insert_one")
    assert (link["mentorId"], link["menteeId"], link["status"]) == (mentor, mentee, "approved")
    if me == "mentee":          # the other person is the mentor: their own AI, made for the case
        assert seen["reps"][0]["owner_user_id"] == dana and seen["rep_set"] == [(dana, "asker", True, "always")]
    else:          # the signed-in mentor uses the app's own request
        assert ("PUT", f"/api/mentors/asker/mentees/{dana}/chat/ai-rep", {"enabled": True, "reply_mode": "always"}) in seen["api"]
    replies = iter([[], [("QA Eval", "sure")]])
    monkeypatch.setattr(setup, "ai_replies", lambda: next(replies))
    waited = []
    monkeypatch.setattr(setup, "wait_for_replies", waited.append)
    assert setup.send_mentor("hi") == [{"type": "done", "content": "sure"}] and waited == ["msg_1"]
    method, path, body = seen["api"][-1]
    assert (method, path) == ("POST", f"/api/mentors/{mentor}/mentees/{mentee}/chat")
    assert body["userId"] == "asker" and body["mentionedUserIds"] and "(AI) hi" in body["message"]
    setup.exit()
    for name in ("MENTORSHIP_REQUESTS", "MENTOR_CHAT", "CONVERSATIONS", "USERS"):
        assert removed(seen, name), name


def test_the_judge_is_told_who_is_in_a_shared_chat():
    def note(**extra):
        setup = chat_setup(extra)
        return setup.truth_note()
    assert "Priya" in note(people=["Priya"]) and case_setup.REP_NAME not in note(people=["Priya"])
    assert "Gardener" in note(ais=[{"name": "Gardener"}])
    assert "The asker is the mentee" in note(mentor_chat={"name": "Dana", "me": "mentee", "rep": False})


def test_the_team_chat_suite_loads():
    cases = runner.load_cases("team_chat")
    assert len(cases) == 124 and [c["id"] for c in cases] == [f"TC-{n:03d}" for n in range(1, 125)]


def test_who_writes_comes_goes_and_presses_is_checked():
    chat = {"people": ["Priya", "Noor"], "ais": [{"name": "Coach"}], "messages": ["a", "b"]}
    good = {**chat, "from": [None, "Priya"], "joins": ["Noor"], "leaves": ["Priya"], "presses": [{"after": 1, "by": "Priya", "expect": "refused"}]}
    good_problems = case_setup.case_problems({**BASE, **good})
    assert not good_problems, good_problems
    assert not problems(place_chat="planet", people=["Priya"], mention=False)
    for bad in ({"from": ["Priya"]}, {"from": [None, "Theo"]}, {"joins": ["Theo"]}, {"presses": [{"after": 2, "expect": "done"}]},
                {"presses": [{"after": 0, "expect": "ran"}]}):
        assert case_setup.case_problems({**BASE, **chat, **bad}), bad
    assert problems(place_chat="galaxy") and problems(place_chat="town", ais=[{"name": "Coach"}])


@pytest.mark.parametrize("names, ok", [([], False), (["Photograph the jars"], True), (["Photograph the jars", "Photograph the jars"], False)])
def test_a_counted_write_must_be_stored_that_many_times(names, ok):
    after = {"quests": {"business": {"goals": {str(n): {"name": name} for n, name in enumerate(names)}}}}
    spec = {"entity": "goal", "match": {"quest_key": "business"}, "field": "name", "expected": "Photograph the jars", "count": 1}
    changes = [f"quest[business] GOAL ADDED: {{'name': '{name}'}}" for name in names]
    assert J.check_expect_write(spec, {}, after, changes)[0] is ok

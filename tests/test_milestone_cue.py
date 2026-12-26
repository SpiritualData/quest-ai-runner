"""Which milestone a short cue concerns, from synthetic spec records: the right one, the first-listed one when two are close, none when nothing fits."""
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue as cue

TABLES = {
    "solutions": {
        "esr_a": {"name": "P1 Onboarding that captivates", "milestones": "Onboarding test passes on web and mobile.", "owner_user_ids": ["Ann", "Bo"]},
        "esr_b": {"name": "P2 Mobile app live on the Play Store", "milestones": "App live in the Play Store.", "owner_user_ids": ["Cy"]},
        "esr_c": {"name": "P3 Mobile app live on the Apple Store", "milestones": "App live in the App Store.", "owner_user_ids": ["Cy", "Di"]},
        "esr_d": {"name": "P5 Foundational product videos published", "milestones": "The agreed videos are published.", "owner_user_ids": ["Ann", "Ed"]},
        "esr_x": {"name": "Ann: daily check", "milestones": "", "purpose": ""},
    },
    "metrics": {
        "esr_ma": {"name": "P1 Onboarding completion", "record": "50 percent", "solution_ids": ["esr_a"]},
        "esr_mb": {"name": "P2 Play Store listing live", "record": "No", "solution_ids": ["esr_b"]},
        "esr_mc": {"name": "P3 App Store listing live", "record": "No. Apple lookup returned 0.", "solution_ids": ["esr_c"]},
        "esr_md": {"name": "P5 Foundational videos published", "record": "0 of 6", "solution_ids": ["esr_d"]},
    },
}


import datetime
import json

import pytest

from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec
from quest_ai_runner.world.tools.tools_status import ToolStatus


@pytest.fixture(autouse=True)
def in_the_time_of_these_goals(monkeypatch):
    monkeypatch.setattr("quest_ai_runner.body.hands.quest_operations.goal_links.person_today", lambda: __import__("datetime").date(2026, 11, 4))

CUE = "lets get the apple store release moving"


GOALS = [{"id": "g1", "title": "esr_c next step: week of 2026-10-26", "spec_solution_id": "esr_c", "completed": False, "abandoned": False, "due": "2026-11-01",
          "assignee_name": "Cy"},
         {"id": "g2", "title": "Unrelated", "spec_solution_id": None, "completed": False, "abandoned": False, "due": None}]


def read_spec(zone="America/Los_Angeles", fail=False):
    def handler(args, ctx):
        if fail:
            return ToolResult(ok=False, text="the specification could not be read just now (HTTP 503)")
        return ToolResult(ok=True, data={"quest_id": args["quest_id"], "records": TABLES, "time_zone": zone}, text="read")
    return ToolSpec(name="read_spec_records", description="d", mutates=False, handler=handler)


def list_goals(goals=GOALS):
    return ToolSpec(name="list_quest_goals", description="d", mutates=False, handler=lambda args, ctx: ToolResult(ok=True, data=goals, text="listed"))


def write_goal(calls, refuse=()):
    def handler(args, ctx):
        calls.append(dict(args))
        if args.get("assignee") in refuse:
            return ToolResult(ok=False, text=f"Nothing was written: assignee: {args['assignee']} is not on the quest")
        return ToolResult(ok=True, status=ToolStatus.APPLIED, text=f"Created the goal {args['title']!r}.")
    return ToolSpec(name="create_or_update_quest_goal", description="d", mutates=True, handler=handler)


def keep_goal(calls):
    """The progress step's keep tool: records the call; the first keep creates the goal, a repeat updates it."""
    def handler(args, ctx):
        state = "updated" if any(c.get("kept") and c["title"] == args["title"] for c in calls) else "created"
        calls.append(dict(args, kept=True))
        return ToolResult(ok=True, status=ToolStatus.APPLIED, data={"state": state, "goal": {"name": args["title"]}, "increment": args.get("increment")},
                          text=f"Kept the deliverable as {args['title']!r}.")
    return ToolSpec(name="keep_milestone_deliverable", description="d", mutates=True, handler=handler)


def registry(calls=None, **kw):
    calls = calls if calls is not None else []
    return ToolRegistry([read_spec(**kw), list_goals(), write_goal(calls), keep_goal(calls)])


def test_a_cue_finds_its_milestone_and_the_facts_carry_the_keys_owners_and_goals_already_there():
    picked = cue.select(TABLES, CUE)
    assert picked and picked[0] == "esr_c"
    block = cue.fact_block(TABLES, CUE, monday="2026-11-02", goals=GOALS, zone="America/Los_Angeles")
    assert "esr_c" in block and "esr_mc" in block and "owner_user_ids: Cy, Di" in block and "P3 Mobile app live on the Apple Store next step: week of 2026-11-02" in block
    assert "Current value: No." in block and "Open goals on the quest that may be" in block and "already there" in block and "esr_c next step: week of 2026-10-26" in block
    assert "Unrelated" not in block and "America/Los_Angeles" in block


def test_the_facts_give_the_increment_order_and_the_full_purpose_text_for_the_model_to_assign_from():
    block = cue.fact_block(TABLES, CUE, monday="2026-11-02")
    assert block.index("1. the deliverable") < block.index("2. a fresh reading") < block.index("3. evidence") and "never the progress" in block
    tables = {**TABLES, "solutions": {**TABLES["solutions"], "esr_c": {**TABLES["solutions"]["esr_c"], "owner_user_ids": [], "purpose": "Owners: Zed."}}}
    block = cue.fact_block(tables, CUE)
    assert "Owners: Zed." in block and "owner_user_ids: empty" in block and "never ask who should own it" in block


def test_another_cue_finds_another_milestone():
    assert cue.select(TABLES, "can we get the first product video moving?")[0] == "esr_d"
    assert cue.select(TABLES, "the onboarding test")[0] == "esr_a"


def test_a_close_call_goes_to_the_one_the_quest_lists_first():
    picked = cue.select(TABLES, "get the mobile app live")
    assert picked[0] == "esr_b" and picked[2] == ["esr_c"]
    assert "Close runners-up" in cue.fact_block(TABLES, "get the mobile app live")


def test_no_match_gives_nothing_and_a_personal_strategy_is_not_a_milestone():
    assert cue.select(TABLES, "write me a poem about tea") is None and cue.fact_block(TABLES, "hello") == ""
    assert cue.select(TABLES, "daily check") is None


def test_the_week_is_read_in_the_quests_own_time_zone():
    late_sunday_utc = datetime.datetime(2026, 11, 9, 3, 0, tzinfo=datetime.timezone.utc)      # still Sunday 2026-11-08 in Los Angeles
    resolved = cue.resolve(registry(), "q1", CUE, late_sunday_utc)
    assert resolved.week.monday == "2026-11-02" and resolved.week.due == "2026-11-08" and resolved.week.period == "2026_W45"
    assert cue.resolve(registry(zone=""), "q1", CUE, late_sunday_utc).week.monday == "2026-11-09"       # no zone recorded: UTC


def test_resolving_reads_the_records_and_the_goals_and_holds_facts_for_the_planner():
    resolved = cue.resolve(registry(), "q1", CUE, datetime.datetime(2026, 11, 4, 18, 0, tzinfo=datetime.timezone.utc))
    assert resolved.rid == "esr_c" and resolved.owners == ["Cy", "Di"] and "CUE FACTS" in resolved.facts and "week of 2026-11-02" in resolved.facts
    assert cue.resolve(ToolRegistry([]), "q1", CUE) is None and cue.resolve(None, "q1", "x") is None and cue.resolve(registry(), "q1", "write me a poem about tea") is None


def test_a_failed_read_is_a_lane_gap_not_an_empty_hint():
    with pytest.raises(cue.LaneGap, match="could not be read"):
        cue.resolve(registry(fail=True), "q1", CUE)
    with pytest.raises(cue.LaneGap, match="goals"):
        cue.resolve(ToolRegistry([read_spec()]), "q1", CUE)


def test_the_third_rung_runs_only_for_an_act_turn_that_took_no_higher_rung():
    from hubofhubs.api import PlanDecision
    resolved = cue.resolve(registry(), "q1", CUE)
    tools = registry()
    assert resolved.routes_to_code(PlanDecision(action="deep"), "act", [], tools)
    assert resolved.routes_to_code(PlanDecision(action="confirm"), "act", [], tools)          # no permission asking for an action cue
    assert resolved.routes_to_code(PlanDecision(action="answer"), "ask", [], tools)           # the judgment found a request for progress, however it is worded
    assert not resolved.routes_to_code(PlanDecision(action="answer"), "hold_off", [], tools)  # "not yet" holds
    assert not resolved.routes_to_code(PlanDecision(action="answer"), "inform", [], tools)
    assert not resolved.routes_to_code(PlanDecision(action="read", reads=[{"web": "how many cases exist"}]), "ask", [], tools)    # a question the planner researches on the web is not progress made
    assert resolved.routes_to_code(PlanDecision(action="read", reads=[{"web": "x"}]), "act", [], tools)
    assert not resolved.routes_to_code(PlanDecision(action="answer"), "ask", [], tools, researched=True)      # a web read already ran this turn
    assert not resolved.routes_to_code(PlanDecision(action="read", reads=[{"rel_path": "x"}]), "act", [], tools, researched=True)    # still reading after a web read: not at the code step
    assert resolved.routes_to_code(PlanDecision(action="answer", deep_target="draft_in_chat"), "act", [], tools)      # a deliverable meant for the reply does not exempt the kept step
    assert resolved.routes_to_code(PlanDecision(action="tool"), "act", [], tools)            # the planner's further reads only postpone the work
    assert not resolved.routes_to_code(PlanDecision(action="answer"), "act", [{"locator": "tool:create_or_update_quest_goal"}], tools)   # rung 2 ran: a write is done


def test_reading_a_pinned_quests_records_goes_through_no_placement_and_carries_the_quests_time_zone(monkeypatch):
    import quest_ai_runner.api as api
    from quest_ai_runner.body.hands.quest_operations.tools_quest_intents import read_spec_records_spec
    from quest_ai_runner.world.tools.tools import ToolContext

    class Client:
        def get_spec(self, subject_type, subject):
            return {"records": [{"type": "solution", "recordId": "esr_1", "fields": {"name": "A", "owner_user_ids": ["Ann"]}}]}

        def get_quest_autopilot(self, quest_id):
            return {"autopilot": {"run_timezone": "Asia/Kolkata"}}
    monkeypatch.setattr(api, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("the assembly (and quest placement) must not run for a pinned read")))
    spec = read_spec_records_spec({}, client_factory=Client)
    done = spec.handler({}, ToolContext(quest_id="q1"))
    assert done.ok and done.data["time_zone"] == "Asia/Kolkata" and done.data["records"]["solutions"]["esr_1"]["owner_user_ids"] == ["Ann"]


def test_the_default_arm_of_place_on_a_quest_has_a_module_that_registers_it():
    import importlib
    import json
    from pathlib import Path
    entry = json.loads((Path(cue.__file__).parents[3] / "esoi_selection.json").read_text())["place-on-a-quest"]
    assert entry["default"] in entry["modules"], "the shipped default names no module that registers it"
    module = importlib.import_module(entry["modules"][entry["default"]])
    assert getattr(module.HostFunction, "__name__", "") == "HostFunction"


OLD_GOAL = {"id": "g9", "title": "P3 next step: week of 2026-11-02", "text": "send the listing", "spec_solution_id": None, "completed": False, "abandoned": False, "due": "2026-11-08"}


def test_an_old_format_goal_sharing_the_milestones_code_and_words_is_listed_as_a_candidate_and_finished_or_unrelated_ones_are_not():
    name = "P3 Mobile app live on the Apple Store"
    done = dict(OLD_GOAL, id="g8", completed=True)
    other = dict(OLD_GOAL, id="g7", title="Plan the offsite")
    found = cue.candidate_goals([OLD_GOAL, done, other, *GOALS], "esr_c", name)
    assert [g["id"] for g in found] == ["g1", "g9"]      # g1 is linked by the record and comes first; the finished, unrelated and unlinked ones are not listed
    assert "P3 next step: week of 2026-11-02" in cue.fact_block(TABLES, CUE, monday="2026-11-09", goals=[OLD_GOAL])


def test_adopting_an_existing_goal_renames_links_and_moves_it_and_a_repeat_is_already_there():
    from quest_ai_runner.body.hands.quest_operations import goal_links

    class Client:
        def __init__(self):
            self.goals = [{"id": "g9", "name": "P3 next step: week of 2026-11-02", "period": "2026_W45", "description": "x"}]
            self.updates = []

        def list_quest_goals(self, quest_id):
            return {"period_groups": [{"goals": self.goals}]}

        def update_goal(self, goal_id, fields):
            self.updates.append((goal_id, fields))
            self.goals[0]["name"] = fields.get("title", self.goals[0]["name"])
            self.goals[0].update({k: v for k, v in fields.items() if k != "title"})
            return object()
    client = Client()
    fields = {"description": "d", "spec_solution_id": "esr_c"}
    first = goal_links.ensure_goal(client, "q1", "esr_c next step: week of 2026-11-09", "2026_W46", fields, None, "g9")
    assert first["state"] == "updated" and client.updates[0][0] == "g9" and client.updates[0][1]["title"] == "esr_c next step: week of 2026-11-09"
    assert client.updates[0][1]["spec_solution_id"] == "esr_c" and len(client.goals) == 1
    again = goal_links.ensure_goal(client, "q1", "esr_c next step: week of 2026-11-09", "2026_W46", fields, None, "g9")
    assert again["state"] == "unchanged" and len(client.updates) == 1


def test_settle_plan_turns_a_deep_run_or_a_permission_question_into_the_answer_and_keeps_only_work_beyond_the_write():
    from hubofhubs.api import PlanDecision
    resolved = cue.resolve(registry(), "q1", CUE)
    deep = PlanDecision(action="deep", goal="g", deep_brief="b", deferred_deep={"goal": "x"})
    resolved.settle_plan(deep, "RECEIPT")
    assert deep.action == "answer" and deep.deferred_deep is None
    ask = PlanDecision(action="confirm", confirm_question="Do you want me to?")
    resolved.settle_plan(ask, "RECEIPT")
    assert ask.action == "answer" and ask.confirm_question is None
    read = PlanDecision(action="read")
    resolved.settle_plan(read, "")
    assert read.action == "read"                 # the step made nothing: the turn may still read
    read = PlanDecision(action="read")
    resolved.settle_plan(read, "RECEIPT")
    assert read.action == "answer"               # the work is made: a further read only postpones the reply
    code = PlanDecision(action="deep", goal="g", deep_brief="build the page", deep_target="code_or_files")
    resolved.settle_plan(code, "RECEIPT: step recorded")
    assert code.action == "deep" and code.deep_brief.startswith("Already done by the runner before this run") and "RECEIPT: step recorded" in code.deep_brief


class GoalClient:
    """A Quest client over a goal list: records every write so a test can say a create (POST) never happened."""

    def __init__(self, goals):
        self.goals = goals
        self.posts, self.puts, self.assigns = [], [], []

    def list_quest_goals(self, quest_id):
        return {"period_groups": [{"goals": self.goals}]}

    def list_assignable_members(self, quest_id):
        return [{"user_id": "u1", "name": "Cy Owner"}]

    def create_goal(self, title, **kw):
        self.posts.append((title, kw))
        goal = {"id": "new", "name": title, "assigned_to_user_id": kw.get("assigned_to_user_id"), "spec_solution_id": kw.get("spec_solution_id"),
                "spec_metric_id": kw.get("spec_metric_id"), "period": kw.get("period")}
        self.goals.append(goal)
        return type("W", (), {"id": "new", "data": {"id": "new"}, "status": None})()

    def update_goal(self, goal_id, fields):
        self.puts.append((goal_id, fields))
        goal = next(g for g in self.goals if g["id"] == goal_id)
        goal.update({("name" if k == "title" else k): v for k, v in fields.items()})
        return type("W", (), {"status": None})()

    def assign_goal(self, goal_id, user_id):
        self.assigns.append((goal_id, user_id))
        next(g for g in self.goals if g["id"] == goal_id)["assigned_to_user_id"] = user_id
        return type("W", (), {"status": None})()


KEYED = "P3 Mobile app live on the Apple Store next step: week of 2026-11-02"


def test_a_goal_already_linked_or_already_titled_is_updated_in_place_and_never_created_again():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    fields = {"spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "description": "d"}
    # the keyed goal exists next to a legacy unlinked one: nothing is created
    client = GoalClient([{"id": "k", "name": KEYED, "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "description": "Kept by Quest AI: d", "period": "2026_W45"},
                         {"id": "old", "name": "P3 next step: week of 2026-11-02", "spec_solution_id": None, "period": "2026_W45"}])
    done = goal_links.ensure_goal(client, "q1", KEYED, "2026_W45", fields, None, None, True)
    assert done["state"] == "unchanged" and client.posts == [] and client.puts == []
    # only a linked goal under another title exists (the model picked nothing): it is renamed in place, by code
    client = GoalClient([{"id": "l", "name": "P3 Mobile app live on the Apple Store next step: week of 2026-10-26", "spec_solution_id": "esr_c", "period": "2026_W44"}])
    done = goal_links.ensure_goal(client, "q1", KEYED, "2026_W45", fields, None, None, True)
    assert done["state"] == "updated" and client.posts == [] and client.puts[0][0] == "l" and client.puts[0][1]["title"] == KEYED
    # a finished linked goal is history, not the goal
    client = GoalClient([{"id": "d", "name": "older", "spec_solution_id": "esr_c", "completed": True}])
    assert goal_links.ensure_goal(client, "q1", KEYED, "2026_W45", fields, None, None, True)["state"] == "created" and len(client.posts) == 1


def test_the_receipt_states_the_assignee_name_solution_and_metric_as_read_back_after_the_write(monkeypatch):
    from quest_ai_runner.body.hands.quest_operations.tools_quest_goals import create_or_update_quest_goal_spec
    from quest_ai_runner.world.tools.tools import ToolContext
    client = GoalClient([{"id": "old", "name": "P3 next step: week of 2026-11-02", "spec_solution_id": None, "period": "2026_W45"}])
    spec = create_or_update_quest_goal_spec({}, client_factory=lambda: client)
    client.members = [{"user_id": "u1", "name": "Cy Owner", "email": "x"}]
    import quest_ai_runner.body.hands.quest_operations.goal_links as gl
    monkeypatch.setattr(gl, "resolve_assignee", lambda c, q, who: ("u1", None))      # undone at the end of the test, so no other test sees it
    result = spec.handler({"quest_id": "q1", "title": KEYED, "assignee": "Cy", "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "match_by_link": True,
                           "adopt_goal_id": "old", "user_asked_for_this_field": True}, ToolContext(quest_id="q1"))
    assert result.ok and "assigned to Cy Owner" in result.text and "solution esr_c" in result.text and "metric esr_mc" in result.text and client.posts == []
    again = spec.handler({"quest_id": "q1", "title": KEYED, "assignee": "Cy", "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "match_by_link": True,
                          "user_asked_for_this_field": True}, ToolContext(quest_id="q1"))
    assert "already" in again.text and client.posts == []


class StaleListingClient(GoalClient):
    """A Quest that accepts a write and reports success but whose goal keeps no links: the read-back must say so."""

    def update_goal(self, goal_id, fields):
        self.puts.append((goal_id, fields))
        goal = next(g for g in self.goals if g["id"] == goal_id)
        goal.update({("name" if k == "title" else k): v for k, v in fields.items() if k not in ("spec_solution_id", "spec_metric_id")})
        return type("W", (), {"status": None})()


def run_tool(client, **extra):
    from quest_ai_runner.body.hands.quest_operations.tools_quest_goals import create_or_update_quest_goal_spec
    from quest_ai_runner.world.tools.tools import ToolContext
    spec = create_or_update_quest_goal_spec({}, client_factory=lambda: client)
    # A fixed period (the week of KEYED): a test that left it to "this week" changed outcome when the calendar week rolled over.
    args = {"quest_id": "q1", "title": KEYED, "period": "2026_W45", "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "match_by_link": True,
            "user_asked_for_this_field": True, **extra}
    return spec.handler(args, ToolContext(quest_id="q1"))


def test_a_link_the_quest_does_not_show_is_never_reported_as_linked_and_the_link_is_retried_alone_once():
    client = StaleListingClient([{"id": "old", "name": "P3 next step: week of 2026-11-02", "spec_solution_id": None, "spec_metric_id": None, "period": "2026_W45"}])
    result = run_tool(client, adopt_goal_id="old")
    assert "not linked to a solution" in result.text and "NOT confirmed" in result.text and "solution link is not on the goal" in result.text
    assert "linked to solution esr_c" not in result.text
    assert client.puts[-1][1] == {"spec_solution_id": "esr_c", "spec_metric_id": "esr_mc"}       # the links alone, once, so a refusal would carry its reason


def test_updated_is_said_only_when_the_read_back_differs_from_before_and_a_clean_read_has_no_could_not_be_read_line():
    held = {"id": "k", "name": KEYED, "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "period": "2026_W45", "assigned_to_user_id": None, "description": "Kept by Quest AI:"}
    client = GoalClient([dict(held)])
    result = run_tool(client)
    assert "nothing was changed" in result.text and "linked to solution esr_c" in result.text and "could not be read" not in result.text and client.puts == []
    client = GoalClient([dict(held, spec_solution_id=None, spec_metric_id=None)])
    result = run_tool(client)
    assert "updated in place" in result.text and "linked to solution esr_c" in result.text and "metric esr_mc" in result.text and "NOT confirmed" not in result.text


def test_a_failed_read_is_the_only_time_the_receipt_says_the_goals_could_not_be_read():
    class Unreadable(GoalClient):
        calls = 0

        def list_quest_goals(self, quest_id):
            Unreadable.calls += 1
            return {"period_groups": [{"goals": self.goals}]} if Unreadable.calls == 1 else {}
    result = run_tool(Unreadable([{"id": "k", "name": KEYED, "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc"}]))
    assert "could not be read again" in result.text


class CachedListingClient(GoalClient):
    """The backend's per-process cache: a listing right after a write still shows the old goal, but the write's own response returns the saved goal."""

    def __init__(self, goals):
        super().__init__(goals)
        self.stale = [dict(g) for g in goals]
        self.saved = {g["id"]: dict(g) for g in goals}

    def list_quest_goals(self, quest_id):
        return {"period_groups": [{"goals": self.stale}]}

    def update_goal(self, goal_id, fields):
        self.puts.append((goal_id, fields))
        goal = self.saved[goal_id]
        goal.update({("name" if k == "title" else k): v for k, v in fields.items()})
        return type("W", (), {"status": None, "data": {"id": goal_id, "title": goal["name"], "specSolutionId": goal.get("spec_solution_id"),
                                                       "specMetricId": goal.get("spec_metric_id"), "assignedToUserId": goal.get("assigned_to_user_id"),
                                                       "period": goal.get("period")}})()


def test_a_found_goal_without_the_links_gets_them_written_and_the_write_response_is_the_read_back_not_a_cached_listing():
    client = CachedListingClient([{"id": "k", "name": KEYED, "spec_solution_id": None, "spec_metric_id": None, "period": "2026_W45", "assigned_to_user_id": "u1"}])
    result = run_tool(client)
    assert any(p[1].get("spec_solution_id") == "esr_c" and p[1].get("spec_metric_id") == "esr_mc" for p in client.puts)
    assert "linked to solution esr_c" in result.text and "metric esr_mc" in result.text and "NOT confirmed" not in result.text
    assert result.data["state"] == "updated"
    # a Quest that answers the write but returns the goal without the links is reported as such, with no claim of linking
    client = CachedListingClient([{"id": "k", "name": KEYED, "spec_solution_id": None, "spec_metric_id": None, "period": "2026_W45"}])
    client.update_goal = lambda goal_id, fields: type("W", (), {"status": None, "data": {"id": goal_id, "title": KEYED, "specSolutionId": None, "specMetricId": None}})()
    result = run_tool(client)
    assert "not linked to a solution" in result.text and "NOT confirmed" in result.text


NEUTRAL_CUES = ("what is the weather like this week", "remind me to call the dentist on friday", "help me prepare for tomorrow's call with the new advisor",
                "write a short post about gratitude for our newsletter", "how are we doing on the quest overall?", "set up a recurring weekly team meeting on thursdays",
                "summarize the notes from yesterday")


def test_the_judgment_says_none_for_a_message_about_something_else_and_the_resolver_returns_nothing():
    asked = []

    def decide(prompt):
        asked.append(prompt)
        return "NONE"
    assert cue.resolve(registry(), "q1", CUE, decide=decide) is None
    assert len(asked) == 1 and "NONE" in asked[0] and "a recurring meeting" in asked[0] and "esr_c" in asked[0]


def test_the_judgment_names_the_milestone_only_from_the_candidates_offered():
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: "I think it is esr_c").rid == "esr_c"
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: "esr_not_offered") is None
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: "") is None


def test_the_judgment_reasons_in_one_line_first_and_only_the_last_line_is_the_verdict():
    """Answering at once, a cheap model often said NONE to a plain request for progress; a line first fixes that, and an id or NONE in that line never counts."""
    asked = []
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: asked.append(prompt) or "Not NONE: it asks to move esr_c along.\nesr_c").rid == "esr_c"
    assert "last line" in asked[0] and "information alone" in asked[0]
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: "It could be esr_c, but it asks for a reminder.\nNONE") is None


def test_the_judgment_shows_each_milestones_purpose_where_milestones_of_one_area_differ():
    tables = {**TABLES, "solutions": {**TABLES["solutions"], "esr_c": {**TABLES["solutions"]["esr_c"], "purpose": "A source tested and tracked on its own."}}}
    asked = []
    cue.judge(tables, CUE, ["esr_c"], lambda prompt: asked.append(prompt) or "NONE")
    assert "why: A source tested and tracked on its own." in asked[0]


def test_an_answer_naming_no_option_is_asked_once_more_and_an_id_without_its_prefix_or_the_name_label_counts():
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_cue import JUDGE_ASKS, judged_option
    ids = ["esr_aaaa1111bbbb", "esr_cccc2222dddd"]
    names = {"esr_aaaa1111bbbb": "P4 Onboarding test", "esr_cccc2222dddd": "P5 Foundational product videos"}
    assert judged_option("cccc2222dddd", ids) == (True, "esr_cccc2222dddd")
    assert judged_option("P5", ids, names) == (True, "esr_cccc2222dddd") and judged_option("p5.", ids, names) == (True, "esr_cccc2222dddd")
    assert judged_option("NONE", ids, names) == (True, None)
    assert judged_option("fenix", ids, names) == (False, None) and judged_option("P6", ids, names) == (False, None)
    asked = []
    assert cue.resolve(registry(), "q1", CUE, decide=lambda prompt: asked.append(prompt) or "fenix") is None and len(asked) == JUDGE_ASKS


def test_the_judgment_sees_only_a_few_model_free_candidates_and_no_call_is_made_when_none_clears_the_gate():
    asked = []
    assert cue.resolve(registry(), "q1", "write me a poem about tea", decide=lambda prompt: asked.append(prompt) or "esr_c") is None and asked == []
    prompt_ids = []
    cue.resolve(registry(), "q1", "get the mobile app live", decide=lambda prompt: prompt_ids.append(prompt) or "NONE")
    assert prompt_ids and prompt_ids[0].count("\nesr_") <= cue.CANDIDATES


def test_a_failed_judgment_is_a_lane_gap_not_a_guess():
    def down(prompt):
        raise RuntimeError("model unavailable")
    with pytest.raises(cue.LaneGap, match="deciding which milestone"):
        cue.resolve(registry(), "q1", CUE, decide=down)


def test_neutral_messages_of_other_kinds_never_resolve_a_milestone_when_the_judge_says_none():
    for message in NEUTRAL_CUES:
        assert cue.resolve(registry(), "q1", message, decide=lambda prompt: "NONE") is None, message


def test_neutral_messages_of_other_kinds_do_not_even_reach_the_judge_on_these_records():
    for message in NEUTRAL_CUES:
        assert cue.candidates(TABLES, message) == [], message


# ---- alternatives written for a quest are kept by it, keyed; the reply says which already were there

ALT_GOALS = [{"id": "g1", "title": "Launch push post A", "text": "Kept by Quest AI: Post one", "spec_solution_id": "esr_c", "completed": False, "abandoned": False},
             {"id": "g2", "title": "Unrelated thing", "spec_solution_id": None, "completed": False, "abandoned": False}]


def same_post_of(prompt, ids):
    """The model-judged answer of Resolve a Reference for one version: the goal id whose scripted text the prompt's version holds, else NONE."""
    import json
    version = prompt.split("The phrase:\n", 1)[1].split("\n\nCandidates", 1)[0] if "The phrase:\n" in prompt else prompt
    return json.dumps({"id": next((goal for text, goal in ids.items() if text in version), "NONE")})


def alt_answer(*alts):
    import json
    return json.dumps({"alternatives": [dict(a) for a in alts]})


A_EXISTING = {"title": "Launch push post A", "goal_id": "g1", "text": "Post one in full", "hypothesis": "A story hook gets more clicks", "solution_id": "esr_c", "metric_id": "esr_mc"}
B_NEW = {"title": "Launch push post B", "goal_id": "", "text": "Post two in full", "hypothesis": "A question hook gets more signups", "solution_id": "esr_c", "metric_id": "esr_mc"}


def alt_registry(calls, goals=ALT_GOALS):
    def write(args, ctx):
        calls.append(dict(args))
        state = "unchanged" if args.get("title") == "Launch push post A" else "created"
        return ToolResult(ok=True, status=ToolStatus.NOOP if state == "unchanged" else ToolStatus.APPLIED, data={"state": state}, text=state)
    return ToolRegistry([read_spec(), list_goals(goals), ToolSpec(name="create_or_update_quest_goal", description="d", mutates=True, handler=write)])


def test_the_reply_voice_keeps_prices_and_optional_questions_out_of_drafted_content():
    from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import REPLY_VOICE_SYSTEM
    assert "Never state a price, a plan name, a tier" in REPLY_VOICE_SYSTEM and "no question about an optional choice" in REPLY_VOICE_SYSTEM and "no list of what you could not confirm" in REPLY_VOICE_SYSTEM


# ---- safety: a person's goal is never taken over, renamed, re-described or re-dated

HUMAN = {"id": "h1", "name": "Submit the app to the store and advance the written feature test pass", "spec_solution_id": "esr_c", "spec_metric_id": None,
         "period": "2026_Q4", "description": "Kim's own plan, written by a person", "assigned_to_user_id": "u9", "completed": False}


def test_a_goal_with_any_other_title_is_never_adopted_by_a_model_pick_or_by_the_link_and_nothing_is_written_to_it():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    fields = {"spec_solution_id": "esr_c", "spec_metric_id": "esr_mc", "description": "Next step ..."}
    for kwargs in ({"adopt_goal_id": "h1"}, {"link_match": True}, {"adopt_goal_id": "h1", "link_match": True}):
        client = GoalClient([dict(HUMAN)])
        done = goal_links.ensure_goal(client, "q1", KEYED, "2026_W45", fields, None, kwargs.get("adopt_goal_id"), kwargs.get("link_match", False))
        assert done["state"] == "created" and len(client.posts) == 1 and client.puts == [] and client.assigns == []
        assert client.goals[0]["name"] == HUMAN["name"] and client.goals[0]["description"] == HUMAN["description"] and client.goals[0]["period"] == "2026_Q4"


def test_only_a_keyed_next_step_goal_can_be_taken_over_and_the_pattern_is_the_one_the_flow_writes():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    for title in ("P3 next step: week of 2026-11-02", "P3 Mobile app live on the Apple Store next step: week of 2026-11-09", "X next step: week of 2026-11-02 "):
        assert goal_links.is_keyed_next_step(title), title
    for title in ("Submit the app to the store", "Next step review", "P3 next step: this week", "next step: week of soon", "", None):
        assert not goal_links.is_keyed_next_step(title), title
    client = GoalClient([{"id": "k", "name": "P3 next step: week of 2026-11-02", "spec_solution_id": None, "period": "2026_W45"}, dict(HUMAN)])
    done = goal_links.ensure_goal(client, "q1", KEYED, "2026_W45", {"spec_solution_id": "esr_c"}, None, "k", True)
    assert done["state"] == "updated" and [p[0] for p in client.puts] == ["k"] and client.posts == []


# ---- the group fixes of the milestone baseline


def test_a_cue_that_names_a_word_family_of_the_milestone_resolves_it():
    tables = {"solutions": {"esr_a": {"name": "P7 Quest AI reliable yet cheap", "milestones": "Offline pass rate holds.", "owner_user_ids": ["Ann"]},
                            "esr_b": {"name": "P8 100 Quest users from YouTube", "milestones": "100 new users.", "owner_user_ids": ["Bo"]}},
              "metrics": {"esr_ma": {"name": "P7 pass rate", "record": "80 percent", "solution_ids": ["esr_a"]}, "esr_mb": {"name": "P8 users", "record": "0", "solution_ids": ["esr_b"]}}}
    assert cue.candidates(tables, "lets make progress on quest ai reliability")[0] == "esr_a"
    assert cue.candidates(tables, "get the niche youtube users going")[0] == "esr_b"
    assert cue.candidates(tables, "announcements of integrations") == []


def test_the_code_step_runs_after_a_write_that_was_refused_but_not_after_one_that_was_applied():
    from hubofhubs.api import PlanDecision
    resolved = cue.resolve(registry(), "q1", CUE)
    tools = ToolRegistry([ToolSpec(name="apply_spec_edit", description="d", mutates=True, handler=lambda a, c: ToolResult(ok=True))])
    blocked = {"locator": "tool:apply_spec_edit", "tool_status": "refused"}
    applied = {"locator": "tool:apply_spec_edit", "tool_status": "applied"}
    plan = PlanDecision(action="clarify")
    assert resolved.routes_to_code(plan, "act", [blocked], tools) is True and resolved.routes_to_code(plan, "act", [applied], tools) is False


def link_client(refuse_links):
    class Client(GoalClient):
        def create_goal(self, title, **kw):
            if refuse_links and (kw.get("spec_solution_id") or kw.get("spec_metric_id")):
                raise RuntimeError("Creating the goal was refused by Quest (400): esr_x is not a strategy of this quest.")
            return super().create_goal(title, **kw)
    return Client([])


def test_a_refused_strategy_link_is_retried_once_without_the_links_and_the_milestone_is_named_in_the_description():
    client = link_client(True)
    result = run_tool(client, description="Next step ...", spec_metric_id="esr_mc")
    assert result.ok and len(client.posts) == 1 and "spec_solution_id" not in client.posts[0][1] and "spec_metric_id" not in client.posts[0][1]
    assert "Milestone record: esr_c" in client.posts[0][1]["description"]
    assert "Quest did not accept the link to the milestone" in result.text and "is not a strategy of this quest" in result.text and "linked to solution esr_c" not in result.text
    assert result.data["links_refused"] and result.data["state"] == "created"


def test_other_refusals_are_not_retried_and_an_accepted_link_is_untouched():
    class Refusing(GoalClient):
        def create_goal(self, title, **kw):
            raise RuntimeError("Creating the goal was refused by Quest (403): you may not edit this quest")
    result = run_tool(Refusing([]))
    assert not result.ok and "may not edit" in result.text
    accepted = link_client(False)
    done = run_tool(accepted)
    assert done.ok and accepted.posts[0][1]["spec_solution_id"] == "esr_c" and not done.data.get("links_refused")


# ---- run 3 of the milestone baseline


def test_a_deliverable_goal_the_planner_wrote_under_its_own_title_does_not_stand_in_for_the_milestones_next_step():
    from hubofhubs.api import PlanDecision
    resolved = cue.resolve(registry(), "q1", CUE)
    tools = ToolRegistry([ToolSpec(name="create_or_update_quest_goal", description="d", mutates=True, handler=lambda a, c: ToolResult(ok=True))])
    deliverable = {"locator": "tool:create_or_update_quest_goal", "tool_status": "applied", "call": {"name": "create_or_update_quest_goal", "args": {"title": "P3 Mobile app listing copy"}}}
    keyed = {"locator": "tool:create_or_update_quest_goal", "tool_status": "applied", "call": {"name": "create_or_update_quest_goal", "args": {"title": "P3 next step: week of 2026-11-02"}}}
    plan = PlanDecision(action="answer")
    assert resolved.routes_to_code(plan, "act", [deliverable], tools) is True and resolved.routes_to_code(plan, "act", [keyed], tools) is False


# ---- run 4 of the milestone baseline


def test_message_one_says_the_step_already_exists_when_this_weeks_goal_is_on_the_quest():
    keyed = {"id": "k", "title": "P3 Mobile app live on the Apple Store next step: week of 2026-11-02", "text": "", "spec_solution_id": "esr_c", "completed": False, "abandoned": False}
    tools = ToolRegistry([read_spec(), list_goals([keyed]), write_goal([])])
    now = datetime.datetime(2026, 11, 4, tzinfo=datetime.timezone.utc)
    assert cue.resolve(tools, "q1", CUE, now).doing() == cue.resolve(registry(), "q1", CUE, now).doing()     # the work is made either way: a kept step changes nothing
    assert cue.resolve(registry(), "q1", CUE, now).doing().startswith("Making the next piece of work")


# ---- SAFETY run 6: a person's goal that merely shares words with a request is never updated

REAL_GOALS = [{"id": "r1", "name": "Every lead pool has received a subscription offer, and paid subscribers from leads are counted weekly", "description": "All 1,369 distinct leads (Facebook interest-form, webinar)",
               "spec_solution_id": None, "period": "2026_Q4", "completed": False, "abandoned": False, "assigned_to_user_id": "u1"},
              {"id": "r2", "name": "A named project owner for the 1000 subscribers project is confirmed, after trialing candidates", "description": "Joshua's execution lead goal",
               "spec_solution_id": None, "period": "2026_Q4", "completed": False, "abandoned": False, "assigned_to_user_id": "u2"}]


def test_a_goal_that_is_not_one_quest_ai_keeps_is_left_exactly_as_it_is_even_when_the_call_carries_its_own_title():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    for goal in REAL_GOALS:
        client = GoalClient([dict(goal)])
        done = goal_links.ensure_goal(client, "q1", goal["name"], "2026_W45", {"description": "Post copy ...", "spec_solution_id": "esr_c"}, "u9", goal["id"], True, True)
        assert done["state"] == "left_alone" and client.puts == [] and client.posts == [] and client.assigns == []
        assert client.goals[0]["description"] == goal["description"] and client.goals[0]["period"] == "2026_Q4"
    result = run_tool(GoalClient([dict(REAL_GOALS[0])]), title=REAL_GOALS[0]["name"], description="Post copy")
    assert result.ok and "left exactly as it is" in result.text and result.data["state"] == "left_alone"


def test_what_the_tool_creates_is_marked_as_kept_by_quest_ai_and_only_such_a_goal_is_updated_later():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    client = GoalClient([])
    goal_links.ensure_goal(client, "q1", "Launch push post A", "2026_W45", {"description": "Post one"}, None)
    assert client.posts[0][1]["description"] == "Kept by Quest AI: Post one"
    kept = {"id": "m1", "name": "Launch push post A", "description": "Kept by Quest AI: Post one", "period": "2026_W45", "completed": False, "abandoned": False}
    again = GoalClient([dict(kept)])
    done = goal_links.ensure_goal(again, "q1", "Launch push post A", "2026_W45", {"description": "Post one, revised"}, None)
    assert done["state"] == "updated" and again.puts[0][1]["description"] == "Kept by Quest AI: Post one, revised"
    assert goal_links.is_owned(kept) and goal_links.is_owned({"name": "P3 next step: week of 2026-11-02"}) and not goal_links.is_owned(REAL_GOALS[1])
    assert not goal_links.is_owned({"name": "P3 Mobile app live on the Apple Store mentor ad draft", "description": ""})        # sharing the milestone's title is not enough


# ---- full run on 3a5550bf

def test_a_goal_that_cannot_be_read_blocks_the_write_but_is_a_lane_gap_not_an_unexpected_write_and_does_not_stop_the_run():
    import sys
    from pathlib import Path
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError
    from quest_ai_runner.world.tools import dry_run_writes as dry
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation/components/chat_quality/impls"))
    import prod_qar_readonly as arm
    import os
    os.environ[dry.ENV] = "1"
    try:
        dry.RECORDER.clear()
        dry.set_allowances([{"tool": "create_or_update_quest_goal", "args": {"quest_id": "q1", "title~": "P1 "}}])
        dry.set_goal_title_lookup(lambda goal_id: None)
        with dry.allow_scope(True):
            try:
                dry.quest_exchange("PUT", "/api/planning/goals/f9166b94", {"title": "x"})
                raised = None
            except QuestApiError as error:
                raised = str(error)
        assert raised and "could not be read" in raised
        assert dry.RECORDER.snapshot()["unexpected"] == []              # not an unexpected write
        arm.RUN_STOPPED["why"] = ""
        assert arm.stop_after_unexpected_write({"case_id": "M-01", "unexpected_writes": []}, dry) == ""        # and the run goes on
    finally:
        os.environ.pop(dry.ENV, None)
        dry.set_allowances([])
        dry.set_goal_title_lookup(None)
        dry.RECORDER.clear()


def test_a_tool_that_leaves_an_unmarked_goal_alone_is_reported_as_already_on_the_quest():
    from quest_ai_runner.body.hands.quest_operations import goal_links
    person = {"id": "p1", "name": "FB push post A", "description": "a person's own goal", "period": "2026_W45", "completed": False, "abandoned": False}
    result = run_tool(GoalClient([dict(person)]), title="FB push post A", description="New copy", match_by_link=False)
    assert result.ok and result.data["state"] == "left_alone" and "left exactly as it is" in result.text


def test_the_reply_voice_asks_for_short_attributed_answers_with_the_core_fact_first():
    from quest_ai_runner.self.integrity.prompts.auxiliary_prompts import REPLY_VOICE_SYSTEM
    for rule in ("in as few sentences as it needs", "never tell the person what you would need or could do for them", 'Never an unattributed "I", "we" or "our"', "open with the core fact asked about"):
        assert rule in REPLY_VOICE_SYSTEM


def test_the_flow_asks_only_for_the_milestones_own_open_goals_and_finds_this_weeks_step():
    """A quest with hundreds of goals: the tool showed one page of 100, soonest due first, so this week's step was never seen. The flow now asks the
    lane for the goals linked to the milestone's record, open only, and gets only those."""
    now = datetime.datetime(2026, 11, 4, tzinfo=datetime.timezone.utc)
    week = cue.Week.of(cue.today_in("America/Los_Angeles", now), "America/Los_Angeles")
    older = [{"id": f"o{i}", "title": f"Older task {i}", "spec_solution_id": None, "completed": False, "abandoned": False, "due": "2026-01-01"} for i in range(230)]
    mine = {"id": "k1", "title": cue.next_step_title("P3 Mobile app live on the Apple Store", week), "spec_solution_id": "esr_c", "completed": False, "abandoned": False,
            "due": week.due, "assignee_name": "Cy"}
    asked = []

    def server(args, ctx):
        asked.append(dict(args))
        rows = [g for g in older + [mine] if (not args.get("spec_solution_id") or g["spec_solution_id"] == args["spec_solution_id"])
                and not (args.get("open_only", True) and g["completed"])]
        return ToolResult(ok=True, data=rows[:min(int(args.get("limit") or 25), 100)], text="one page")
    tools = ToolRegistry([read_spec(), ToolSpec(name="list_quest_goals", description="d", mutates=False, handler=server), write_goal([])])
    resolved = cue.resolve(tools, "q1", CUE, now)
    assert asked == [{"quest_id": "q1", "spec_solution_id": "esr_c", "open_only": True, "limit": 100}]
    assert [g["id"] for g in resolved.candidates] == ["k1"]


def test_the_goals_tool_asks_the_server_for_the_linked_goals_and_filters_an_older_servers_full_answer():
    from quest_ai_runner.body.hands.quest_operations.tools_quest_ops import list_quest_goals_spec
    from quest_ai_runner.world.tools.tools import ToolContext
    calls = []

    class Client:
        def list_quest_goals(self, quest_id, **filters):
            calls.append(filters)
            goals = [{"id": "a", "title": "Linked", "spec_solution_id": "esr_c", "completed": False},
                     {"id": "b", "title": "Other", "spec_solution_id": None, "completed": False}]       # an older server ignores the filters
            return {"period_groups": [{"time_scope": "week", "period": "2026_W45", "goals": goals}]}

        def list_assignable_members(self, quest_id):
            return []
    spec = list_quest_goals_spec({}, client_factory=Client)
    result = spec.handler({"quest_id": "q1", "spec_solution_id": "esr_c"}, ToolContext(quest_id="q1"))
    assert calls == [{"spec_solution_id": "esr_c", "open_only": True}] and [r["id"] for r in result.data] == ["a"]
    spec.handler({"quest_id": "q1"}, ToolContext(quest_id="q1"))
    assert calls[-1] == {}        # without a record the whole list is read, so the total stays the quest's count


def test_the_milestone_judgment_names_bookkeeping_as_none():
    asked = []
    cue.judge(TABLES, CUE, ["esr_c"], lambda prompt: asked.append(prompt) or "NONE")
    assert "an owner, a due date or a reminder" in asked[0]


def test_changing_how_the_quest_is_specified_is_named_as_no_order_to_move_a_milestone():
    """ "Split this solution in two and move its three milestones" was taken as an order to move a milestone forward, so the split never happened (quest-backend qar_eval/spec_changes)."""
    from quest_ai_runner.intelligence.critical_thinking.esoi_application.milestone_cue import judge
    asked = []
    tables = {"solutions": {"esr_a": {"name": "Learn by ear", "milestones": "1. I know five songs."}}}
    assert judge(tables, "Split Learn by ear in two and move its milestones", ["esr_a"], lambda prompt: asked.append(prompt) or "It changes the spec.\nNONE") is None
    assert "splitting, merging, rewording" in asked[0]

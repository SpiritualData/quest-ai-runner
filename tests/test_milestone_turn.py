"""A milestone turn's messages and reads: message 1 says the work is made, never a step recorded for someone; the planner's own source read is taken out so the
source is read once by code; no planner fact text reaches message 1; record text is never cut inside a word; and no blocked ask is filed once the turn's work is
kept. Synthetic records and a fake tool registry stand in for Quest."""
import datetime
import json
import re
from types import SimpleNamespace

import pytest

from quest_ai_runner.consciousness.judgment_calls import blocked_ask
from quest_ai_runner.intelligence.critical_thinking.esoi_application import milestone_cue as cue
from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec
from quest_ai_runner.world.tools.tools_status import ToolStatus


TABLES = {
    "solutions": {"esr_c": {"name": "P3 Partner users", "milestones": "100 new users come through a partner.", "owner_user_ids": ["u_ops"],
                            "purpose": "Travis runs partner outreach.", "outputs": "A partner pitch."}},
    "metrics": {"esr_mc": {"name": "P3 users via partner", "record": "0 of 100", "solution_ids": ["esr_c"]}},
}
NOW = datetime.datetime(2026, 11, 4, tzinfo=datetime.timezone.utc)


def tools(calls, goals=(), member="SpiritOps"):
    def write(args, ctx):
        calls.append(dict(args))
        goal = {"id": "g1", "name": args["title"], "assigned_to_user_id": "u_ops", "assignee_name": member, "spec_solution_id": "esr_c", "spec_metric_id": "esr_mc",
                "period": args["period"], "scheduled_date": args["due_date"]}
        return ToolResult(ok=True, status=ToolStatus.APPLIED, data={"state": "created", "goal": goal}, text="Created.")
    return ToolRegistry([
        ToolSpec(name="read_spec_records", description="d", mutates=False, handler=lambda a, c: ToolResult(ok=True, data={"records": TABLES, "time_zone": "UTC"}, text="r")),
        ToolSpec(name="list_quest_goals", description="d", mutates=False, handler=lambda a, c: ToolResult(ok=True, data=list(goals), text="l")),
        ToolSpec(name="create_or_update_quest_goal", description="d", mutates=True, handler=write)])


def resolved(registry):
    return cue.resolve(registry, "q1", "get the partner users moving", NOW, decide=None)


def test_the_first_message_says_the_work_is_made_not_a_step_recorded():
    doing = resolved(tools([])).doing()
    assert doing.startswith("Making the next piece of work") and "Readiness" not in doing and "of 5" not in doing


def test_a_blocked_ask_is_not_filed_once_the_step_is_recorded_in_the_goal():
    res = SimpleNamespace(output="the reply")
    verdict = {"blocker": "needs_person"}
    assert blocked_ask.file_blocked_ask(None, str, None, {"milestone_step_recorded": True}, res, verdict, question="Which source?") is False
    assert res.output == "the reply"


SOURCED = {"solutions": TABLES["solutions"],
           "metrics": {"esr_mc": dict(TABLES["metrics"]["esr_mc"], record="Provisional 83.3 percent", source="cov_source", measured_through="2026-10-31")}}


def sourced_tools(calls, reads, goals=(), value="73.8 percent", label="the coverage report"):
    base = tools(calls, goals)
    def read(args, ctx):
        reads.append(dict(args))
        return ToolResult(ok=True, data={"value": value, "as_of": "2026-11-07", "source": label, "detail": ""}, text="read")
    registry = ToolRegistry([base.get("read_spec_records"), base.get("list_quest_goals"), base.get("create_or_update_quest_goal"),
                             ToolSpec(name="read_metric_source", description="d", mutates=False, handler=read),
                             ToolSpec(name="keep_milestone_deliverable", description="d", mutates=True, handler=lambda a, c: ToolResult(ok=True, data={}, text="kept"))])      # the lane's own keep tool (a lane that lacks it is a LaneGap)
    registry.get("read_spec_records").handler = lambda a, c: ToolResult(ok=True, data={"records": SOURCED, "time_zone": "UTC"}, text="r")
    return registry


def answer_for(prompt):
    return json.dumps({"draft": "Pitch.", "human_step": "Send it."})


def test_record_text_is_never_cut_inside_a_word_or_an_identifier():
    text = "none 344, botswana 14 (existing pool, not the new source), mentee-launch 0, and more words after that"
    for limit in range(20, len(text)):
        cut = cue.clip(text, limit)
        assert len(cut) <= limit and all(token in text.replace(",", " ").replace("(", " ").replace(")", " ").split() or token.rstrip(",)") in text for token in cut.split())
        assert not text.startswith(cut) or text[len(cut):len(cut) + 1] in ("", " ", ",", ";", ".", ":", "(")
    assert cue.first_sentence(text, 60) == "none 344, botswana 14 (existing pool"
    assert cue.first_sentence("Short value. More.") == "Short value"
    assert cue.clip("fits", 10) == "fits"

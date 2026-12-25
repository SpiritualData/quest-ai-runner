"""One verdict call after an answer: each judgment keeps its question, the reply is read strictly, a field that does not read is asked the old way, and the views' spans still go to the confirmations."""
import json
from types import SimpleNamespace

from quest_ai_runner.intelligence.critical_thinking.decision_check import merged_verdicts as M
from quest_ai_runner.intelligence.critical_thinking.decision_check import reply_views as V

REPLY = "I read the plan. I added the weekly task to the quest. The deadline is on the plan."
VIEWS = ("reads", "facts", "actions", "asks")


class Provider:
    """A model that answers the merged prompt with ``merged`` (any text), the confirmations with a failing verdict, and counts every call it is asked."""

    def __init__(self, merged):
        self.merged, self.prompts = merged, []

    def answer(self, messages, *, model, system=None):
        prompt = messages[0]["content"]
        self.prompts.append(prompt)
        if "Several separate judgments" in prompt:
            return self.merged
        if "Decide, for each claim, whether it fails the task on this evidence." in prompt:
            return json.dumps({"verdicts": [{"n": 1, "fails": True, "quote": ""}]})
        if "Rewrite only the failing part" in prompt:
            return json.dumps({"action": "remove", "text": ""})
        if "WHAT THE REQUEST ASKS FOR" in prompt:
            return json.dumps({"answers_request": True, "missing": ""})
        return json.dumps({"findings": []})


def merged_reply(**fields):
    body = {"reply_views": {name: [] for name in VIEWS}, "answers_request": {"asked_for": "a deadline", "answers_request": True, "missing": ""}}
    body.update(fields)
    return json.dumps(body)


def turn(provider, merged_on=True):
    cfg = SimpleNamespace(reply_check=True, reply_check_tier="fast", reply_check_max_calls=12, merged_verdicts=merged_on, verify_tier="fast", reply_standards=True)
    orch = SimpleNamespace(cfg=cfg, registry=SimpleNamespace(resolve_role=lambda call, tier=None: "model"), get_provider_for_model=lambda model: provider,
                           found_constraint_prompt=lambda request, records, reply: f"FOUND {request} | {records} | {reply}", provider=provider)
    rs = SimpleNamespace(text=REPLY, plan=SimpleNamespace(action="answer"), gathered=[{"locator": "doc", "text": "The plan: deadline is Friday."}], exec_record=None, user_message="when is it due",
                         goal_condition="the due date of the plan", message_is_user_turn=True, _ctx_meta={"participants": []}, context_view="", _sources=[])
    return orch, rs


def test_a_reply_that_reads_in_every_part_gives_each_judgment_its_own_verdict():
    due = {**M.found_due(SimpleNamespace(found_constraint_prompt=lambda *a: "FOUND"), "ask", "records", REPLY), **M.asked_due("the due date", REPLY),
           **M.views_due(V.reply_binding("reads", "none", "us"))}
    raw = json.dumps({"found_constraint": {"conflict": True, "fact": "Fridays are closed", "consequence": "Friday will not work", "states_it_first": False, "leaves_request_open": False},
                      "answers_request": {"answers_request": False, "missing": "the due date", "asked_for": "x"},
                      "reply_views": {name: ([{"span": "I added the weekly task to the quest.", "quote": ""}] if name == "actions" else []) for name in VIEWS}})
    got = M.read_verdicts("noise " + raw + " noise", due)
    assert got[M.FOUND]["conflict"] is True and got[M.FOUND]["states_it_first"] is False and got[M.ASKED] == {"answers_request": False, "missing": "the due date"}
    assert got[M.VIEWS]["actions"] == [{"span": "I added the weekly task to the quest.", "quote": ""}] and got[M.VIEWS]["reads"] == []
    prompt = M.merged_prompt(REPLY, due)
    assert "FOUND" in prompt and "WHAT THE REQUEST ASKS FOR" in prompt and "=== TASK [asks] ===" in prompt and "\u2014" not in prompt


def test_a_field_that_is_missing_or_reads_another_way_is_not_trusted_and_nothing_unreadable_passes():
    due = {**M.asked_due("the due date", REPLY), **M.views_due(V.reply_binding("reads", "none", "us")), **M.found_due(SimpleNamespace(found_constraint_prompt=lambda *a: "F"), "r", "recs", REPLY)}
    assert M.read_verdicts("not json", due) == {} and M.read_verdicts("[1]", due) == {}
    got = M.read_verdicts(json.dumps({"answers_request": {"answers_request": "yes"}, "reply_views": {"reads": []},
                                      "found_constraint": {"conflict": True, "states_it_first": True}}), due)
    assert got == {}                              # a flag that is not true or false, a view left out, a conflict with no answer on whether the request is left open
    assert M.read_found({"conflict": False}) == {"conflict": False, "fact": "", "consequence": ""}
    assert M.read_asked({"answers_request": True, "missing": "x"}) == {"answers_request": True, "missing": ""}


def test_the_views_one_call_replaces_the_four_and_a_failing_span_still_goes_through_confirmation_and_repair():
    provider = Provider(merged_reply(reply_views={**{name: [] for name in VIEWS}, "actions": [{"span": "I added the weekly task to the quest.", "quote": ""}]}))
    orch, rs = turn(provider)
    M.start(orch, rs, REPLY, {**M.views_due(V.reply_check_inputs(orch, rs)), **M.asked_due(V.answer_request_of(rs), REPLY)})
    out = V.checked_reply(orch, rs, REPLY)
    assert out == "I read the plan. The deadline is on the plan." and rs.reply_check["outcome"] == "repaired"
    asked_views = [p for p in provider.prompts if "List each part of the reply" in p]
    assert asked_views == [] and sum("Several separate judgments" in p for p in provider.prompts) == 1
    # the answer judgment finds its verdict made on the same text and request, so it makes no call of its own
    before = len(provider.prompts)
    critical = SimpleNamespace(text=REPLY, user_message="when is it due", goal_condition="the due date of the plan", critical_data=[], gathered=[])
    critical.verdict_memo = rs.verdict_memo
    assert M.take(orch, critical, M.ASKED, REPLY, "the due date of the plan") == (True, {"answers_request": True, "missing": ""})
    assert len(provider.prompts) == before


def test_an_unreadable_merged_reply_leaves_every_judgment_asked_one_by_one():
    provider = Provider("I cannot say")
    orch, rs = turn(provider)
    out = V.checked_reply(orch, rs, REPLY)
    assert out == REPLY and sum("Several separate judgments" in p for p in provider.prompts) == 1      # one try, then the four views were asked as they always were
    assert sum("List each part of the reply" in p for p in provider.prompts) == 4


def test_a_reply_rewritten_since_is_judged_again_and_with_the_option_off_no_merged_call_is_made():
    provider = Provider(merged_reply())
    orch, rs = turn(provider)
    M.start(orch, rs, REPLY, M.views_due(V.reply_check_inputs(orch, rs)))
    rewritten = REPLY + " Anything else?"
    V.checked_reply(orch, rs, rewritten)
    assert sum("Several separate judgments" in p for p in provider.prompts) == 2           # the rewritten text is not the text a verdict was made on
    provider = Provider(merged_reply())
    orch, rs = turn(provider, merged_on=False)
    assert M.start(orch, rs, REPLY, M.views_due(V.reply_check_inputs(orch, rs))) is None
    V.checked_reply(orch, rs, REPLY)
    assert not any("Several separate judgments" in p for p in provider.prompts) and sum("List each part of the reply" in p for p in provider.prompts) == 4


def test_the_kick_asks_only_the_judgments_the_turn_would_ask_alone():
    provider = Provider(merged_reply())
    orch, rs = turn(provider)
    V.start_merged_verdicts(orch, rs, "evidence")
    memo = rs.verdict_memo
    assert {name for name, _ in memo} == {M.FOUND, M.VIEWS, M.ASKED}          # the turn read records, so the found-constraint judgment is asked too, in the same call
    orch3, rs3 = turn(provider)
    rs3.gathered = []
    V.start_merged_verdicts(orch3, rs3, "evidence")
    assert {name for name, _ in rs3.verdict_memo} == {M.VIEWS, M.ASKED}      # no records were read: it is not asked
    assert M.take(orch, rs, M.VIEWS, REPLY, M.views_due(V.reply_check_inputs(orch, rs))[M.VIEWS]["inputs"])[0] is True
    orch.cfg.merged_verdicts = False
    orch2, rs2 = turn(provider, merged_on=False)
    V.start_merged_verdicts(orch2, rs2, "evidence")
    assert not hasattr(rs2, "verdict_memo")

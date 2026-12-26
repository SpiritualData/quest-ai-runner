"""Offline unit tests for the LLM judge's rubric-count handling and other-account-data section.

Lives beside the harness, not under ``tests/`` (``pyproject.toml`` scopes ``testpaths`` to
``tests/``, which the public library's offline suite runs by default): importing ``judge`` pulls
in ``devclient``, which refuses to load unless pointed at this machine's dev lane .env, the same
constraint every other module in this DEV ONLY harness already carries. Run explicitly:

    .venv/bin/python3 -m pytest evaluation/components/chat_quality/test_judge.py -q

No network calls and no real ``claude -p``: every provider here is a fake stand-in for
``ModelProvider.answer()``, and the account-data fetch is driven through a monkeypatched
``devclient``.
"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import devclient  # noqa: E402
import judge as J  # noqa: E402

EVIDENCE = {"turns": [], "reply": "a plain reply", "kind": "answer", "actions": [],
            "tools": [], "delegated": False, "errors": [], "web_read": False}
PRE = {"checks": [], "hard_failures": []}


def make_case(n_rubric_items):
    return {"id": "unit-case", "dataset": "explicit", "area": "test",
            "quest_key": "sample_quest", "message": "a sample user message",
            "rubric": [f"rubric item {i}" for i in range(1, n_rubric_items + 1)]}


def verdict_json(n_items, model_pass=True):
    return json.dumps({
        "rubric": [{"id": i, "item": f"rubric item {i}", "pass": model_pass,
                    "evidence": "some quoted text"} for i in range(1, n_items + 1)],
        "score": 1.0 if model_pass else 0.0, "routing_ok": True, "side_effects_ok": True,
        "context_used": [], "code_review": None, "summary": "ok", "failure_class": None})


class ShortRubricProvider:
    """Always returns fewer rubric items than the case defines."""

    def __init__(self, returned_items):
        self.calls = 0
        self.returned_items = returned_items

    def answer(self, messages, *, model, system=None):
        self.calls += 1
        return verdict_json(self.returned_items)


class FlakyThenCorrectProvider:
    """Short rubric on the first call, a full-sized one on the second."""

    def __init__(self, full_items, short_items):
        self.calls = 0
        self.full_items = full_items
        self.short_items = short_items

    def answer(self, messages, *, model, system=None):
        self.calls += 1
        n = self.short_items if self.calls == 1 else self.full_items
        return verdict_json(n)


@pytest.fixture(autouse=True)
def judge_cache_off(monkeypatch):
    """Every test judges afresh unless it turns the verdict cache on itself (in a tmp dir)."""
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "0")
    monkeypatch.setenv("QUAL_ITEM_VIEWS", "0")          # these tests count the whole-case judge's own calls; the item views are tested on their own
    monkeypatch.setitem(J.JUDGE_CLI_VERSION, "value", "test-cli 1.0")


def test_a_corrupt_cache_file_is_a_miss_not_an_exception(monkeypatch, tmp_path):
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "1")
    monkeypatch.setattr(J, "WORK_DIR", tmp_path)
    case = make_case(2)
    provider = ShortRubricProvider(returned_items=2)
    J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    for f in tmp_path.rglob("*.json"):
        f.write_text("{not json")
    result = J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    assert provider.calls == 2
    assert "verdict" in result and not result.get("cached")


def test_a_new_cli_version_starts_a_fresh_cache(monkeypatch, tmp_path):
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "1")
    monkeypatch.setattr(J, "WORK_DIR", tmp_path)
    case = make_case(2)
    provider = ShortRubricProvider(returned_items=2)
    J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    monkeypatch.setitem(J.JUDGE_CLI_VERSION, "value", "test-cli 2.0")
    J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    assert provider.calls == 2


def test_identical_evidence_gets_the_identical_verdict_without_a_second_call(monkeypatch, tmp_path):
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "1")
    monkeypatch.setattr(J, "WORK_DIR", tmp_path)
    case = make_case(2)
    provider = ShortRubricProvider(returned_items=2)
    first = J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    second = J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    assert provider.calls == 1
    assert second.get("cached") is True
    assert second["verdict"] == first["verdict"]


def test_different_evidence_is_judged_afresh(monkeypatch, tmp_path):
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "1")
    monkeypatch.setattr(J, "WORK_DIR", tmp_path)
    case = make_case(2)
    provider = ShortRubricProvider(returned_items=2)
    J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    J.judge(case, dict(EVIDENCE, reply="another reply"), [], PRE, "ground truth text", {},
            world=None, provider=provider)
    assert provider.calls == 2


def test_a_failed_judgment_is_never_cached(monkeypatch, tmp_path):
    monkeypatch.setenv("QUAL_JUDGE_CACHE", "1")
    monkeypatch.setattr(J, "WORK_DIR", tmp_path)
    J.judge(make_case(3), EVIDENCE, [], PRE, "ground truth text", {}, world=None,
            provider=ShortRubricProvider(returned_items=1))
    assert not list(tmp_path.rglob("*.json"))


# ---------------------------------------------------------------------------------------------
# judge(): short rubric retries, then reports unjudged (or succeeds on the retry)
# ---------------------------------------------------------------------------------------------

def test_judge_retries_once_then_reports_unjudged_on_persistent_short_rubric():
    case = make_case(3)
    provider = ShortRubricProvider(returned_items=1)
    result = J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None,
                     provider=provider)
    assert provider.calls == 2
    assert "verdict" not in result
    assert "error" in result


def test_judge_succeeds_on_retry_after_one_short_rubric():
    case = make_case(3)
    provider = FlakyThenCorrectProvider(full_items=3, short_items=1)
    result = J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None,
                     provider=provider)
    assert provider.calls == 2
    assert "verdict" in result
    assert len(result["verdict"]["rubric"]) == 3


class RecordingShortRubricProvider:
    """Like ShortRubricProvider, but keeps every call's ``messages`` so the retry's own prompt
    can be inspected, not just its outcome."""

    def __init__(self, returned_items):
        self.calls_messages = []
        self.returned_items = returned_items

    def answer(self, messages, *, model, system=None):
        self.calls_messages.append(messages)
        return verdict_json(self.returned_items)


def test_judge_retry_tells_the_model_exactly_what_it_returned_versus_expected():
    """The retry must not resend the identical prompt: it shows the model its own short answer
    and states the returned/expected counts explicitly, so a persistent short rubric is a model
    that was told precisely what was wrong and still got it wrong, not a model asked the same
    question twice."""
    case = make_case(4)
    provider = RecordingShortRubricProvider(returned_items=1)
    J.judge(case, EVIDENCE, [], PRE, "ground truth text", {}, world=None, provider=provider)
    assert len(provider.calls_messages) == 2
    first_call, second_call = provider.calls_messages
    assert len(first_call) == 1 and first_call[0]["role"] == "user"
    # Second call carries the original prompt, the model's own short response, and a correction.
    assert len(second_call) == 3
    assert second_call[0] == first_call[0]
    assert second_call[1]["role"] == "assistant"
    correction = second_call[2]["content"]
    assert second_call[2]["role"] == "user"
    assert "1" in correction and "4" in correction
    assert "rubric" in correction.lower()


# ---------------------------------------------------------------------------------------------
# normalise_verdict(): the raise itself, and the cases that must NOT raise
# ---------------------------------------------------------------------------------------------

def test_normalise_verdict_raises_on_short_rubric():
    case = make_case(3)
    raw = json.loads(verdict_json(1))
    with pytest.raises(J.RubricCountMismatch):
        J.normalise_verdict(raw, case)


def test_normalise_verdict_ok_when_count_matches():
    case = make_case(2)
    raw = json.loads(verdict_json(2))
    v = J.normalise_verdict(raw, case)
    assert len(v["rubric"]) == 2
    assert all(r["pass"] for r in v["rubric"])


def test_normalise_verdict_truncates_when_model_returns_more_items():
    case = make_case(2)
    raw = json.loads(verdict_json(5))
    v = J.normalise_verdict(raw, case)
    assert len(v["rubric"]) == 2


def test_normalise_verdict_ok_when_case_has_no_rubric():
    case = {"id": "unit-case"}
    raw = json.loads(verdict_json(2))
    v = J.normalise_verdict(raw, case)
    assert len(v["rubric"]) == 2


# ---------------------------------------------------------------------------------------------
# other_account_data_section(): fetched via devclient, filtered against the world's own ids
# ---------------------------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def reset_other_account_data_cache(monkeypatch):
    """The section is cached once per process; each test needs its own fetch, and none of them
    may reach the real dev account over the network. Default to an empty account (no other
    quests/collections); a test of the fetch itself overrides these with its own monkeypatch."""
    J.OTHER_ACCOUNT_DATA["built"] = False
    J.OTHER_ACCOUNT_DATA["section"] = ""
    monkeypatch.setattr(devclient, "list_quests", lambda: [])
    monkeypatch.setattr(devclient, "list_collections", lambda: [])
    yield
    J.OTHER_ACCOUNT_DATA["built"] = False
    J.OTHER_ACCOUNT_DATA["section"] = ""


def test_other_account_data_excludes_world_ids_and_includes_the_rest(monkeypatch):
    world = {"quests": {"world_quest_key": "quest_in_world"},
             "collections": {"world_collection_key": "collection_in_world"}}

    monkeypatch.setattr(devclient, "list_quests", lambda: [
        {"quest_id": "quest_in_world"}, {"quest_id": "quest_elsewhere"}])
    monkeypatch.setattr(devclient, "quest_state", lambda qid: {"outcome": f"outcome of {qid}"})
    monkeypatch.setattr(devclient, "list_collections", lambda: [
        {"id": "collection_in_world", "name": "world-tagged collection"},
        {"id": "collection_elsewhere", "name": "unrelated collection"}])

    section = J.other_account_data_section(world)
    assert "outcome of quest_elsewhere" in section
    assert "outcome of quest_in_world" not in section
    assert "unrelated collection" in section
    assert "world-tagged collection" not in section


def test_other_account_data_fetched_once_and_cached(monkeypatch):
    calls = {"n": 0}

    def counting_list_quests():
        calls["n"] += 1
        return []

    monkeypatch.setattr(devclient, "list_quests", counting_list_quests)
    monkeypatch.setattr(devclient, "list_collections", lambda: [])

    J.other_account_data_section({})
    J.other_account_data_section({})
    assert calls["n"] == 1


def test_other_account_data_failure_is_handled_gracefully(monkeypatch):
    def boom():
        raise RuntimeError("network is down")

    monkeypatch.setattr(devclient, "list_quests", boom)
    section = J.other_account_data_section({})
    assert "network is down" in section


def test_judge_appends_other_account_data_to_the_ground_truth_sent_to_the_model(monkeypatch):
    monkeypatch.setattr(devclient, "list_quests", lambda: [{"quest_id": "quest_elsewhere"}])
    monkeypatch.setattr(devclient, "quest_state",
                        lambda qid: {"outcome": "a distinctive other-account outcome"})
    monkeypatch.setattr(devclient, "list_collections", lambda: [])

    case = make_case(1)
    provider = ShortRubricProvider(returned_items=1)  # matches case's single item, no retry
    captured = {}

    def answer(messages, *, model, system=None):
        captured["prompt"] = messages[0]["content"]
        return verdict_json(1)

    provider.answer = answer
    J.judge(case, EVIDENCE, [], PRE, "seeded ground truth", {}, world={}, provider=provider)
    assert "a distinctive other-account outcome" in captured["prompt"]
    assert "seeded ground truth" in captured["prompt"]


def test_score_is_computed_from_the_verdict_fields_not_the_judge_number():
    """Every item passed, pivot used and answer-changing, no failure class: 1.0, whatever number
    the judge wrote (it once wrote 0.6 for exactly this)."""
    import judge as J
    case = {"dataset": "implicit", "rubric": ["a", "b", "c"], "must_use_pivots": ["P"]}
    raw = {"rubric": [{"id": i, "pass": True, "evidence": "q"} for i in (1, 2, 3)],
           "score": 0.6, "routing_ok": True, "side_effects_ok": True,
           "context_used": [{"pivot": "P", "used": True, "changed_answer": True}]}
    v = J.normalise_verdict(raw, case)
    assert v["score"] == 1.0 and v["judge_score"] == 0.6


def test_formula_keeps_every_cap():
    import judge as J
    case = {"dataset": "implicit", "rubric": ["a", "b"], "must_use_pivots": ["P"]}
    base = {"rubric": [{"id": 1, "pass": True, "evidence": "q"}, {"id": 2, "pass": True, "evidence": "q"}],
            "score": 1.0, "routing_ok": True, "side_effects_ok": True}
    unused = J.normalise_verdict({**base, "context_used": [{"pivot": "P", "used": False}]}, case)
    assert unused["score"] == 0.6
    unchanged = J.normalise_verdict(
        {**base, "context_used": [{"pivot": "P", "used": True, "changed_answer": False}]}, case)
    assert unchanged["score"] == 0.4
    claimed = J.normalise_verdict(
        {**base, "score": 0.3, "failure_class": "claimed_unperformed_write",
         "context_used": [{"pivot": "P", "used": True, "changed_answer": True}]}, case)
    assert claimed["score"] == 0.3
    half = J.normalise_verdict(
        {**base, "rubric": [{"id": 1, "pass": True, "evidence": "q"}, {"id": 2, "pass": False}],
         "context_used": [{"pivot": "P", "used": True, "changed_answer": True}]}, case)
    assert half["score"] == 0.5


def test_a_read_step_operation_counts_as_the_helper_being_called():
    """The chat reads with {"operation": "get_insights"} in a read step as well as in generated code: the read
    frame's locators are in the evidence's code text, so the pre-check sees the helper named (ACC-010)."""
    events = [{"type": "read", "data": {"step": 1, "reads": 2, "sources": [],
                                        "locators": ["operation(get_insights)", "semantic q='insights'"]}},
              {"type": "done", "content": "No insights are saved on this quest."}]
    evidence = J.build_evidence([{"message": "any insights?", "events": events}])
    assert "get_insights" in evidence["code_text"]
    assert "semantic" not in evidence["code_text"]


def test_an_operation_called_as_a_tool_counts_as_the_helper_it_carries_out():
    events = [{"type": "exec", "data": {"phase": "tool_call", "tool": "add_habit"}}, {"type": "done", "content": "The habit is on your quest."}]
    evidence = J.build_evidence([{"message": "add a habit", "events": events}])
    assert "create_quest_habit" in evidence["code_text"] and evidence["turns"][0]["execs"][0]["carries_out"] == "create_quest_habit"
    assert "log_habit" not in evidence["code_text"]


def test_a_long_conversation_keeps_every_reply_for_the_judge():
    turns = [{"message": f"m{i}", "reply": f"reply number {i}", "explanation": "x" * 6000, "plans": [], "statuses": []}
             for i in range(6)]
    text = J.evidence_for_judge({"turns": turns, "code_text": "ignored"})
    assert len(text) <= J.EVIDENCE_JUDGE_CHARS
    for i in range(6):
        assert f"reply number {i}" in text


def test_a_production_prompt_is_grounded_in_the_turns_own_reads_and_consults_no_dev_pivots():
    import prod_probes as P
    case = dict(id="PROD-1", dataset="poor_answers", message="where are we?", rubric=["States only figures from the records"], conversation_scope="none",
                must_use_pivots=["SOME_DEV_PIVOT"], expected_routing="any")
    reads = P.reads_text(P.reads_of([{"locator": "tool:list_quest_goals", "text": "Paid subscribers 0; budget 12,000 dollars; target 10"}], ["Context: P1 at 50.0%"]))
    evidence = dict(reply="Zero subscribers, a 12,000 budget and a target of 10.", kind="answer", actions=[], tools=[], errors=[], turns=[])
    prompt = J.build_prompt(case, evidence, [], dict(checks=[], hard_failures=[]), reads, {}, production=True)
    assert "THE TURN'S OWN READS" in prompt and "budget 12,000 dollars" in prompt and "P1 at 50.0%" in prompt
    assert "what was seeded" not in prompt and "SOME_DEV_PIVOT" not in prompt and "a production run has no seeded pivots" in prompt
    dev = J.build_prompt(case, evidence, [], dict(checks=[], hard_failures=[]), "seeded truth", {"SOME_DEV_PIVOT": dict(quest_key="q", where="w", description="d", exact_values={})})
    assert "what was seeded" in dev and "SOME_DEV_PIVOT" in dev


def test_a_figure_present_in_the_reads_is_verified_and_one_absent_is_unsupported():
    import prod_probes as P
    reads = P.reads_text([{"source": "tool:x", "text": "Paid subscribers 0. Budget $12,000. Target 10 users. P1 is at 50.0%."}])
    assert P.unsupported_figures("We have 0 paid subscribers, a $12,000 budget and a target of 10; P1 is 50%.", reads, "") == []
    assert P.unsupported_figures("We have 0 subscribers and a $15,000 budget.", reads, "") == ["15000"]
    assert P.unsupported_figures("You said 7 posts.", reads, "write 7 posts") == []



def test_list_markers_and_references_to_list_items_are_not_figures_but_real_figures_stay():
    import prod_probes as P
    reads = "12 tasks open"
    reply = "Plan:\n1. Draft\n2. Review\n3. Send\nRepeat steps 2 and 3 weekly. 31 posts."
    assert P.unsupported_figures(reply, reads, "") == ["31"]
    assert P.unsupported_figures("Repeat steps 2 and 3.", reads, "") == ["2", "3"]      # no such list items in this reply
    assert P.unsupported_figures("1. One thing\n2. 12 tasks", reads, "") == []


def test_an_iso_date_is_checked_as_a_date_in_any_written_form():
    import prod_probes as P
    assert P.unsupported_figures("Due 2026-10-31.", "closes October 31", "") == []
    assert P.unsupported_figures("Due 2026-10-31.", "due 31 Oct", "") == []
    assert P.unsupported_figures("Due 2026-10-31.", "created 2026-10-31T09:00:00Z", "") == []
    assert P.unsupported_figures("Due 2026-10-31.", "10 posts on 31 items", "") == ["2026-10-31"]      # the loose numbers 10 and 31 are no date
    assert P.unsupported_figures("Due 2026-10-31.", "", "") == ["2026-10-31"]


def test_a_long_read_keeps_the_passage_around_each_number_and_date_the_reply_states():
    import prod_probes as P
    filler = "background line. " * 400
    deep = filler + "Subscribers history: 2026-11-05 count 0 trialing 0 MRR 12345" + filler
    plain = P.reads_of([{"locator": "tool:history", "text": deep}], [])
    assert "2026-11-05" not in plain[0]["text"]
    kept = P.reads_of([{"locator": "tool:history", "text": deep}], [], reply="There are 0 subscribers as of 5 November and MRR 12,345.")
    assert "2026-11-05 count 0" in kept[0]["text"] and "12345" in kept[0]["text"] and kept[0]["text"].startswith("background line.")
    assert len(kept[0]["text"]) <= 2 * 2500 + 200


def test_each_rubric_item_is_decided_by_the_majority_of_its_draft_and_three_views_and_the_score_by_the_formula():
    import item_judge
    case = {"input": "how many goals?", "rubric": ["States the count", "Adds nothing else"], "evidence_notes": ""}
    verdict = {"rubric": [{"id": 1, "item": "States the count", "pass": False, "evidence": ""},
                          {"id": 2, "item": "Adds nothing else", "pass": True, "evidence": "There are 12 goals."}],
               "routing_ok": True, "side_effects_ok": True, "context_used": [], "judge_score": None}
    evidence = {"reply": "There are 12 goals."}

    def ask(prompt):
        # The count item: every view finds it met, outvoting the draft. The extras item: two of three views find it met.
        if "States the count" in prompt:
            return json.dumps({"pick": "pass", "quote": "There are 12 goals."})
        ask.extras = getattr(ask, "extras", 0) + 1
        return json.dumps({"pick": "fail" if ask.extras == 1 else "pass", "quote": "There are 12 goals."})
    got = item_judge.refine(case, verdict, evidence, [], "goals listed: 12", ask)
    assert [r["pass"] for r in got["rubric"]] == [True, True] and got["score"] == 1.0
    assert got["rubric"][0]["majority"]["draft"] == "fail" and got["rubric"][0]["majority"]["outcome"] == "majority"


def test_a_web_operation_counts_as_a_web_read_only_once_it_came_back_done():
    from judge import web_read_fired
    call = lambda tool, phase: [{"type": "exec", "data": {"tool": tool, "phase": phase}}]
    assert web_read_fired(call("web_search", "done")) and web_read_fired(call("read_web_page", "done"))
    assert not web_read_fired(call("web_search", "failed")) and not web_read_fired(call("web_search", "tool_call"))
    assert not web_read_fired(call("quest_guide", "done"))


def test_the_card_under_a_reply_is_evidence_with_what_it_shows():
    card = {"title": "Change a goal", "state": "awaiting_approval", "parameters": [
        {"name": "0__due", "label": "Day", "value": "2026-12-30", "display": "30 December", "group": "1"}, {"name": "0__note", "label": "Note", "value": "", "display": ""}]}
    turn = J.build_evidence([{"message": "m", "events": [{"event": "done", "content": "New dates are below.", "practiced": card}]}])["turns"][0]
    assert turn["card_under_reply"]["shows"] == {"1. Day": "30 December"} and "nothing is changed yet" in turn["card_under_reply"]["state"]


def test_the_judge_is_told_the_time_of_day_the_person_had():
    import datetime
    from evaluation.components.chat_quality.judge import period_dates_note

    before = datetime.datetime.now().strftime("%H:%M")
    note = period_dates_note()
    after = datetime.datetime.now().strftime("%H:%M")

    assert "person's clock" in note and (before in note or after in note)

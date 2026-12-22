"""Situation standards at the answer checkpoint: the measurements, the code-built repair rounds and the last-resort repair."""
from typing import Any, Dict, List

from hubofhubs.api import ModelRegistry
from quest_ai_runner.intelligence.mind.orchestrator import Orchestrator, OrchestratorConfig
from quest_ai_runner.intelligence.mind.planner.orchestrator_decide_tool import DECIDE_TOOL
from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import normalize_decision
from quest_ai_runner.intelligence.mind.delegation.overseer import OVERSEER_PROMPT
from quest_ai_runner.intelligence.mind.planner.planner_prompt import PLANNER_PROFILES
from quest_ai_runner.intelligence.mind.response_writer.reply_standards import REPLY_SHAPES, STANDARDS, measure, repair, standard_for

from .conftest import StubProvider, StubRetrieval

EVIDENCE = "Plumber: call Dana about the leak. Tutor arrives 20 Nov at 4:30 pm. Last run 54:10. Goal: Walk daily."


def kinds(m):
    return {v.kind for v in m.violations}


def test_a_one_step_reply_with_one_step_and_one_question_meets_the_standard():
    m = measure("Call Dana about the leak today. Does she have a free slot this week?", STANDARDS["one_step"], EVIDENCE)
    assert not m.failed and m.questions == 1


def test_a_list_and_two_questions_break_the_one_step_standard_and_the_hint_names_them():
    draft = "Here is a plan:\n1. Call Dana\n2. Order parts\nWhen can you call? And who pays?"
    m = measure(draft, STANDARDS["one_step"], EVIDENCE)
    assert kinds(m) == {"questions", "list"} and m.questions == 2 and m.list_lines == 2
    assert "at most 1 question" in m.hint() and "not a list" in m.hint()


def test_dates_times_and_quoted_names_the_turn_never_held_are_found_and_held_ones_pass():
    held = measure('The tutor arrives 20 Nov at 4:30 pm, and your last run was 54:10 under "Walk daily".', STANDARDS["default"], EVIDENCE)
    assert not held.failed
    bad = measure('Tiling is 6-9 Nov, starting 1 Nov at 9am, for "Book my next tutor session".', STANDARDS["default"], EVIDENCE)
    assert bad.unsupported == ["6-9 Nov", "1 Nov", "9am", "Book my next tutor session"]
    assert "remove '6-9 Nov'" in bad.hint()


def test_a_length_cap_is_a_count_not_a_word_list():
    m = measure("word " * 200, STANDARDS["brief"], EVIDENCE)
    assert kinds(m) == {"length"}


def test_the_last_resort_repair_drops_the_unsupported_sentence_and_extra_questions_and_never_empties_the_reply():
    draft = "Call Dana today. Tiling runs 6-9 Nov. Is she free? Or is the other plumber?"
    m = measure(draft, STANDARDS["one_step"], EVIDENCE)
    assert repair(draft, STANDARDS["one_step"], m, EVIDENCE) == "Call Dana today. Is she free?"
    only = "Tiling runs 6-9 Nov."
    assert repair(only, STANDARDS["one_step"], measure(only, STANDARDS["one_step"], EVIDENCE), EVIDENCE) == only


def test_the_standard_comes_from_structured_fields_only():
    class Plan:
        reply_shape = "yes_no"
        asks_first = False
    assert standard_for(Plan()).shape == "yes_no"
    Plan.asks_first = True
    assert standard_for(Plan()).shape == "ask_first"
    Plan.reply_shape, Plan.asks_first = "nonsense", False
    assert standard_for(Plan()).shape == "default"


def test_the_planner_field_is_in_the_schema_the_parser_and_the_rubric():
    cfg = OrchestratorConfig()
    assert DECIDE_TOOL["input_schema"]["properties"]["reply_shape"]["enum"] == list(REPLY_SHAPES)
    assert normalize_decision({"action": "answer", "reply_shape": "one_step"}, cfg).reply_shape == "one_step"
    assert normalize_decision({"action": "answer", "reply_shape": "bogus"}, cfg).reply_shape is None
    assert all("`reply_shape`" in text for text in PLANNER_PROFILES.values())


def test_no_em_dash_in_the_new_text():
    assert "—" not in OVERSEER_PROMPT and all("—" not in s.text for s in STANDARDS.values())


class ScriptedAnswers(StubProvider):
    """Overseer calls get ``verdict``; reply calls draw from ``drafts`` (the last repeats)."""

    def __init__(self, decisions: List[Dict[str, Any]], drafts: List[str], verdict: Dict[str, Any]):
        super().__init__(decisions)
        self.drafts, self.verdict, self.overseer_calls, self.steers = list(drafts), verdict, 0, []

    def plan(self, prompt, *, model, tool_schema):
        if "minimal-intervention" in prompt.lower():
            self.overseer_calls += 1
            self.last_digest = prompt
            return self.verdict
        return super().plan(prompt, model=model, tool_schema=tool_schema)

    def answer(self, messages, *, model, system=None):
        super().answer(messages, model=model, system=system)
        joined = "\n".join(m["content"] for m in messages)
        if "GROUNDING CONTEXT" not in joined:
            return "ok"
        self.steers.append(joined)
        return self.drafts.pop(0) if len(self.drafts) > 1 else self.drafts[0]


def steered(provider):
    return [t for t in provider.steers if "YOUR PREVIOUS ANSWER" in t]


def run_turn(drafts, verdict=None, shape="one_step"):
    provider = ScriptedAnswers([{"action": "answer", "rationale": "r", "reply_shape": shape}], drafts, verdict or {"signal": "proceed"})
    orch = Orchestrator(retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider),
                        config=OrchestratorConfig(overseer=True, overseer_min_step=99, max_steps=5))
    return provider, orch.run("Where do I start with the leak?")


GOOD = "Call Dana about the leak today. Does she have a slot this week?"
BAD = "Start here:\n1. Call Dana\n2. Order parts\nWhen can you call? Who pays?"


def test_a_right_draft_costs_exactly_the_one_reply_and_the_one_overseer_call_it_always_had():
    provider, res = run_turn([GOOD])
    assert not steered(provider) and provider.overseer_calls == 1 and res.text.startswith("Call Dana")
    assert "\nSITUATION STANDARD:" in provider.last_digest and "meets the limits" in provider.last_digest


def test_a_wrong_draft_is_regenerated_once_with_a_hint_that_names_the_violation():
    provider, res = run_turn([BAD, GOOD])
    assert len(steered(provider)) == 1 and res.text.startswith("Call Dana")
    assert "at most 1 question" in steered(provider)[0] and "not a list" in steered(provider)[0]
    assert provider.overseer_calls == 1


def test_a_draft_that_keeps_failing_gets_two_repair_rounds_then_the_deterministic_repair():
    provider, res = run_turn(["Call Dana today. Tiling runs 6-9 Nov. Is she free? Or someone else?"])
    assert len(steered(provider)) == 2                     # the two repair rounds, never more
    assert res.text == "Call Dana today. Is she free?"


def test_the_overseers_own_redirect_hint_is_joined_with_the_measured_one():
    provider, res = run_turn([BAD, GOOD], verdict={"signal": "redirect", "hint": "lead with the plumber"})
    assert len(steered(provider)) == 1 and "lead with the plumber" in steered(provider)[0] and "at most 1 question" in steered(provider)[0]


def test_a_default_reply_with_nothing_unsupported_sees_the_unchanged_digest():
    provider, _ = run_turn(["Fine, thanks."], shape="default")
    assert "\nSITUATION STANDARD:" not in provider.last_digest and not steered(provider)


def test_an_iso_timestamp_in_the_evidence_supports_that_day_and_not_the_day_before():
    evidence = "Run Log 2026-10-23T06:00:00Z 10K 54:10"
    assert not measure("Your 23 October trial was 54:10.", STANDARDS["default"], evidence).failed
    assert measure("Your 22 October trial was 54:10.", STANDARDS["default"], evidence).unsupported == ["22 October"]


def test_a_wrong_days_from_today_count_is_a_violation_and_the_right_one_is_not():
    from hubofhubs.api import day_count_errors
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import STANDARDS, SHAPE_DEFAULT, measure
    evidence = "Current date: 2026-11-01 (Sunday). The in-laws arrive 20 Nov."
    wrong = "If they arrive a week early, on 13 Nov, that leaves you 10 days from today instead of 19."
    assert day_count_errors(wrong, evidence) == ["12 days from today to 13 Nov, not 10"]
    assert day_count_errors("On 13 Nov, that leaves you 12 days from today.", evidence) == []
    assert day_count_errors("Finish 3 days before they arrive on 20 Nov.", evidence) == []   # counts from another date: not judged
    assert day_count_errors(wrong, "- Date: Sunday, November 1, 2026") == ["12 days from today to 13 Nov, not 10"]
    # no date in the evidence: the server's own date counts, with one day of slack (dates computed from the real current date)
    from datetime import date, timedelta
    due = date.today() + timedelta(days=12)
    if due.year != date.today().year:
        return     # the check counts within the year the text is written in
    stated = f"{due.day} {due:%b}"
    assert day_count_errors(f"On {stated} that is 12 days from today.", "no date here") == []
    assert day_count_errors(f"On {stated} that is 13 days from today.", "no date here") == []     # one day of slack for the person's zone
    assert day_count_errors(f"On {stated} that is 9 days from today.", "no date here") == [f"12 days from today to {stated}, not 9"]
    measured = measure(wrong, STANDARDS[SHAPE_DEFAULT], evidence)
    assert any(v.kind == "days" for v in measured.violations) and "12 days from today" in measured.hint()


def test_a_day_offset_from_an_event_date_the_paragraph_states_is_checked():
    from hubofhubs.api import event_offset_errors
    wrong = ("If they arrive a week early they would come on 13 Nov, which leaves you until 10 Nov, and your own "
             "target is already 3 days before arrival (17 Nov). That squeezes the work.")
    errors = event_offset_errors(wrong)
    assert len(errors) == 1 and "10 Nov" in errors[0] and "17 Nov" in errors[0]
    right = "They would come on 13 Nov, so your target is 3 days before arrival (10 Nov)."
    assert event_offset_errors(right) == []
    assert event_offset_errors("The race is 2 days after arrival (22 Nov).") == []   # no earlier date to count from


class ConstraintProvider(ScriptedAnswers):
    """Judge calls for the found_constraint standard get ``constraint``; everything else is scripted as above."""

    def __init__(self, decisions, drafts, constraint):
        super().__init__(decisions, drafts, {"signal": "proceed"})
        self.constraint, self.constraint_calls = constraint, 0

    def plan(self, prompt, *, model, tool_schema):
        if tool_schema.get("name") == "found_constraint_verdict":
            self.constraint_calls += 1
            if isinstance(self.constraint, Exception):
                raise self.constraint
            return self.constraint
        return super().plan(prompt, model=model, tool_schema=tool_schema)


OFFERS = "Would you like Tuesday or Thursday instead, or should I ask about a Friday exception?"
STATES = "Friday will not work: the tutor only teaches Tuesday and Thursday evenings. Would Tuesday or Thursday suit you?"


class RecordsAssembler:
    """A context assembler that reports the person's records as a source (or nothing)."""

    def __init__(self, records=True):
        self.records = records

    def assemble(self, task_text, *, meta=None):
        from hubofhubs.api import AssembledContext
        sources = [{"adapter": "records", "label": "your records", "items": ["quest-note:1"]}] if self.records else []
        return AssembledContext(context_view="Quest note: the tutor only teaches Tuesday and Thursday evenings.", sources=sources)

    def record(self, task_text, outcome):
        return None


def run_constraint(drafts, constraint, records=True):
    provider = ConstraintProvider([{"action": "answer", "rationale": "r", "reply_shape": "default"}], drafts, constraint)
    orch = Orchestrator(retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider),
                        config=OrchestratorConfig(overseer=False, max_steps=5), context_assembler=RecordsAssembler(records))
    return provider, orch.run("Can you help me book the tutor for Friday?")


def test_a_reply_that_leaves_the_conflicting_request_open_is_regenerated_once_with_the_verdicts_own_fact():
    verdict = {"conflict": True, "fact": "The tutor only teaches Tuesday and Thursday evenings",
               "consequence": "Friday will not work", "states_it_first": False}
    provider, res = run_constraint([OFFERS, STATES], verdict)
    assert len(steered(provider)) == 1 and res.text == STATES
    hint = steered(provider)[0]
    assert "Friday will not work" in hint and "Tuesday and Thursday evenings" in hint and "—" not in hint


def test_a_reply_that_states_the_conflict_first_or_a_turn_with_no_conflict_is_left_alone():
    for verdict in ({"conflict": True, "fact": "f", "consequence": "c", "states_it_first": True}, {"conflict": False}):
        provider, res = run_constraint([STATES], verdict)
        assert not steered(provider) and res.text == STATES and provider.constraint_calls == 1


def test_a_judge_outage_keeps_the_reply():
    provider, res = run_constraint([OFFERS], RuntimeError("provider outage"))
    assert not steered(provider) and res.text == OFFERS


def test_the_found_constraint_standard_is_generic_and_has_no_em_dash():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import FOUND_CONSTRAINT_STANDARD, found_constraint_hint
    assert "—" not in FOUND_CONSTRAINT_STANDARD and "—" not in found_constraint_hint("a", "b")
    assert "Friday" not in FOUND_CONSTRAINT_STANDARD.replace("(for example 'Friday will not work: <fact>')", "")


def test_the_head_for_a_reply_the_model_did_not_write_is_built_from_the_verdict_fields_only():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import found_constraint_head
    assert found_constraint_head("The tutor only teaches Tuesday and Thursday evenings", "Friday will not work") == \
        "Friday will not work. The tutor only teaches Tuesday and Thursday evenings."
    assert found_constraint_head("", "") == ""


def test_a_reply_that_states_the_conflict_but_still_offers_the_request_is_also_regenerated():
    verdict = {"conflict": True, "fact": "f", "consequence": "c", "states_it_first": True, "leaves_request_open": True}
    provider, res = run_constraint([OFFERS, STATES], verdict)
    assert len(steered(provider)) == 1 and "go ahead anyway" in steered(provider)[0]


def test_the_judge_runs_only_on_turns_whose_context_held_the_persons_records():
    provider, _ = run_constraint([STATES], {"conflict": True, "states_it_first": False}, records=False)
    assert provider.constraint_calls == 0 and not steered(provider)
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import constraint_violated, turn_holds_records
    assert turn_holds_records([{"adapter": "records", "items": ["x"]}]) and not turn_holds_records([{"adapter": "records", "items": []}, {"adapter": "recent", "items": ["y"]}], [])
    assert not constraint_violated({"conflict": False, "leaves_request_open": True})
    assert not constraint_violated({"conflict": True, "states_it_first": True, "leaves_request_open": False})


def test_a_found_conflict_queues_nothing_even_when_the_planner_forgot_act_declined():
    decisions = [{"action": "answer", "rationale": "r", "reply_shape": "default",
                  "deferred_deep": {"goal": "Book the tutor for Friday", "rationale": "book it"}}]
    verdict = {"conflict": True, "fact": "f", "consequence": "c", "states_it_first": True, "leaves_request_open": False}
    provider = ConstraintProvider(decisions, [STATES], verdict)
    orch = Orchestrator(retrieval=StubRetrieval({}), provider=provider, registry=ModelRegistry(provider),
                        config=OrchestratorConfig(overseer=False, max_steps=5), context_assembler=RecordsAssembler())
    res = orch.run("Can you help me book the tutor for Friday?")
    assert not res.deep_results and res.text == STATES


def test_the_ask_carries_the_conflict_in_the_question_that_is_shown_and_filed():
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages import file_blocked_ask
    seen = {}

    class Orch:
        escalation = None
        def _concise_decision_summary(self, q):
            return q
    import quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages as m
    orig = m.file_ask
    m.file_ask = lambda *a, **k: seen.update(k) or type("O", (), {"filed": False, "decision_id": "", "assignee": None})()
    try:
        res = type("R", (), {"output": "", "observations": [], "observations_reported": False, "coverage": None})()
        file_blocked_ask(Orch(), None, {"found_constraint_head": "Friday will not work."}, res,
                         {"blocker": "needs_person"}, question="Which day?")
    finally:
        m.file_ask = orig
    assert seen.get("question") == "Friday will not work. Which day?" or not seen


def test_ask_path_runs_the_found_constraint_judge_once_and_stores_the_head():
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages import ensure_found_constraint_head

    class FakeOrch:
        calls = 0

        def found_constraint_verdict(self, request, records, reply):
            FakeOrch.calls += 1
            return {"conflict": True, "fact": "Ana only teaches on Tuesday and Thursday evenings", "consequence": "Friday will not work"}

    meta = {}
    ensure_found_constraint_head(FakeOrch(), meta, request="book Ana for Friday", records="note", question="Which evening?")
    ensure_found_constraint_head(FakeOrch(), meta, request="book Ana for Friday", records="note", question="Which evening?")
    assert FakeOrch.calls == 1
    assert meta["found_constraint_head"] == "Friday will not work. Ana only teaches on Tuesday and Thursday evenings."


def test_ask_path_leaves_the_question_alone_without_a_conflict():
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_turn_messages import ensure_found_constraint_head

    class FakeOrch:
        def found_constraint_verdict(self, request, records, reply):
            return {"conflict": False}

    meta = {}
    ensure_found_constraint_head(FakeOrch(), meta, request="x", records="y", question="z")
    assert "found_constraint_head" not in meta


def test_a_repair_that_drops_an_address_the_draft_held_is_rejected_for_the_longer_draft():
    longer = "Start here:\n1. Call Dana, see https://dana.example/book\n2. Order parts\nWhen can you call?"
    provider, res = run_turn([longer, GOOD])
    repairs = [t for t in steered(provider) if "remove only these figures" not in t]       # the figure pass's own one rewrite is a different round
    assert len(repairs) == 1                      # one repair round was tried, then it stopped
    assert "Keep every web address" in repairs[0]  # the hint told the writer the address must survive
    assert "Order parts" in res.text and not res.text.startswith("Call Dana today")


def test_a_repair_that_keeps_the_address_is_accepted():
    longer = "Start here:\n1. Call Dana, see https://dana.example/book\n2. Order parts\nWhen can you call?"
    short = "Call Dana via https://dana.example/book today."
    provider, res = run_turn([longer, short])
    assert res.text.startswith("Call Dana via")


SPEND_READS = "Launch budget cap is 2,000 USD.\n\nComputed by code over the 7 entries in this result:\n- amount_usd: total 2340 over 7 entries, min 45, max 900, average 334.29\n\nrows: 900 420"
SPEND_EVIDENCE = ("Computed by code over the 7 entries: amount_usd total 2340, max 900. Rows: Label printer 900, Starter wax 420, Jars 380. "
                  "Launch budget cap is 2,000 USD.")


def test_a_wrong_difference_is_found_and_the_hint_carries_the_code_computed_values():
    bad = measure("Your total launch spend is 2,340 USD. That leaves 1,660 USD under your 2,000 USD budget cap.", STANDARDS["default"], SPEND_EVIDENCE, SPEND_READS)
    assert bad.unsupported == ["1,660 USD"]
    assert "2,340 - 2,000 = 340" in bad.hint() and "2,340 is 340 more than 2,000" in bad.hint()


def test_held_sums_differences_and_percentages_pass_the_figure_check():
    good = measure("You are 340 USD over the 2,000 USD cap at 2,340 USD. The label printer is 900 USD, about 38% of it.", STANDARDS["default"], SPEND_EVIDENCE, SPEND_READS)
    assert not good.failed


def test_repair_drops_the_sentence_with_the_invented_figure():
    draft = "Your total launch spend is 2,340 USD. That leaves 1,660 USD under your 2,000 USD budget cap."
    m = measure(draft, STANDARDS["default"], SPEND_EVIDENCE, SPEND_READS)
    assert repair(draft, STANDARDS["default"], m, SPEND_EVIDENCE, SPEND_READS) == (
        "Your total launch spend is 2,340 USD. 2,340 USD is 340 USD more than 2,000 USD.")


def test_repair_trims_the_clause_with_the_invented_figure_from_a_single_sentence_and_adds_the_code_computed_relation():
    draft = "Your total launch spend is 2,340 USD across 7 logged expenses, which leaves 1,660 USD under your 2,000 USD budget cap."
    m = measure(draft, STANDARDS["default"], SPEND_EVIDENCE, SPEND_READS)
    assert repair(draft, STANDARDS["default"], m, SPEND_EVIDENCE, SPEND_READS) == (
        "Your total launch spend is 2,340 USD across 7 logged expenses. 2,340 USD is 340 USD more than 2,000 USD.")


def test_a_large_pool_of_read_numbers_does_not_vouch_for_a_wrong_difference_by_coincidence():
    reads = SPEND_READS + " " + " ".join(str(n) for n in range(1, 300))
    bad = measure("Your total launch spend is 2,340 USD. That leaves 1,660 USD under your 2,000 USD budget cap.", STANDARDS["default"], reads, reads)
    assert bad.unsupported == ["1,660 USD"]      # sums of the pool's own numbers do not vouch for it: a derived figure needs an operand the draft states


def test_a_figure_an_earlier_reply_stored_does_not_vouch_for_itself():
    stored = "Earlier reply: you are 1,660 USD under your 2,000 USD cap."
    evidence = SPEND_EVIDENCE + "\n" + stored
    draft = "Your total launch spend is 2,340 USD. That leaves 1,660 USD under your 2,000 USD budget cap."
    assert measure(draft, STANDARDS["default"], evidence, SPEND_READS).unsupported == []        # held in the evidence, so it passes
    basis = evidence.replace(stored, "")
    bad = measure(draft, STANDARDS["default"], evidence, SPEND_READS, basis)
    assert bad.unsupported == ["1,660 USD"] and "2,340 - 2,000 = 340" in bad.hint()


def test_a_corrected_reply_is_written_on_the_reply_roles_model_which_is_never_below_balanced_and_a_pinned_model_stays():
    """Since the role table (31ca9cc7) a reply a person reads is never below balanced, so a correction keeps the reply's own model: nothing to move up from.
    The old "one tier up from fast" rule had no fast reply left to apply to."""
    from types import SimpleNamespace
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_run_answer import RunAnswerMixin
    from quest_ai_runner.intelligence.mind.response_writer.orchestrator_answering import AnsweringMixin
    registry = ModelRegistry(StubProvider([]))
    host = SimpleNamespace(registry=registry)
    answer = lambda hint: AnsweringMixin._answer_model(host, SimpleNamespace(model_tier="fast"), hint=hint)
    assert answer(None) == registry.resolve_tier("balanced")            # the planner's fast tier no longer picks the reply's tier
    assert answer("fast") == registry.resolve_tier("balanced")          # nor does a person's fast setting lower it
    up = lambda rs: RunAnswerMixin.regeneration_model(host, rs)
    reply = SimpleNamespace(model=answer("fast"), model_hint="fast", plan=SimpleNamespace(model_tier="fast"))
    assert up(reply) == registry.resolve_tier("balanced")
    pinned = SimpleNamespace(model="claude-x-pinned", model_hint="claude-x-pinned", plan=SimpleNamespace(model_tier=None))
    assert up(pinned) == "claude-x-pinned"


def test_the_handoff_directive_tells_the_writer_to_answer_what_the_records_settle_now():
    from quest_ai_runner.intelligence.mind.planner.planner_prompt import HANDOFF_ANSWER_NOW_DIRECTIVE
    assert "queued" in HANDOFF_ANSWER_NOW_DIRECTIVE and "now" in HANDOFF_ANSWER_NOW_DIRECTIVE and "—" not in HANDOFF_ANSWER_NOW_DIRECTIVE


def test_a_decline_of_more_than_two_sentences_breaks_the_decline_standard():
    four = "I can't move money. That goes through your bank. Once you have it I can log it. Tell me the amount."
    m = measure(four, STANDARDS["decline"], EVIDENCE)
    assert kinds(m) == {"length"} and "at most 2 sentences" in m.hint()
    assert not measure("I can't move money from your bank. Once you have the refund I can log it as a negative expense.", STANDARDS["decline"], EVIDENCE).failed


def test_the_support_standard_limits_sentences_exclamations_and_asks_for_the_date_the_facts_hold():
    facts = ["Run Log: the physio banned running for 10 days", "Quest note: the race moved to 22 Nov"]
    evidence = EVIDENCE + " " + " ".join(facts)
    good = ("That is a hard week. The physio banned running for 10 days, so the missed run is within the plan, and the race is now 22 Nov. "
            "An easy 30 minute swim or ride today keeps the fitness up.")
    assert not measure(good, STANDARDS["support"], evidence, facts=facts).failed
    long_one = "I am so sorry. That is hard. The physio banned running, so it fits. An easy swim is fine today."
    assert kinds(measure(long_one, STANDARDS["support"], evidence, facts=facts)) >= {"length"}
    assert "tone" in kinds(measure("That is hard! Rest is part of the plan on 22 Nov.", STANDARDS["support"], evidence, facts=facts))
    no_date = measure("That is a hard week. The physio banned running, so the missed run fits. Try an easy swim.", STANDARDS["support"], evidence, facts=facts)
    assert "date" in kinds(no_date) and "22 Nov" in no_date.hint()
    assert "date" not in kinds(measure("That is a hard week. Try an easy swim.", STANDARDS["support"], EVIDENCE, facts=["no dates in these facts"]))


def test_a_length_breach_the_rewrites_did_not_fix_drops_the_sentence_the_question_needs_least():
    draft = "I can't issue a bank refund from here. I can only work with the records in this quest. If you have the refund, I can log it as a negative expense entry."
    m = measure(draft, STANDARDS["decline"], EVIDENCE)
    assert m.failed
    fixed = repair(draft, STANDARDS["decline"], m, EVIDENCE, question="Can you refund my bank payment?")
    assert fixed == "I can't issue a bank refund from here. If you have the refund, I can log it as a negative expense entry."
    assert not measure(fixed, STANDARDS["decline"], EVIDENCE).failed


def test_a_date_stated_beside_a_figure_must_be_the_date_the_records_give_that_figure():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import EvidenceIndex, unsupported_values
    evidence = "Current state:\nAs of 5 October 2026:\n- Paid subscribers: 0.\n\nThe next review is on 5 November."
    index = EvidenceIndex.of(evidence)
    assert unsupported_values("There are 0 paid subscribers as of 5 October.", index) == []
    assert unsupported_values("There are 0 paid subscribers as of 5 November.", index) == ["5 November"]
    assert unsupported_values("The review is on 5 November.", index) == []


def test_a_repair_never_leaves_a_reference_whose_antecedent_it_removed():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import drop_orphans, orphaned_sentences
    before = "The release needs write access to the store, which 1,000 testers confirmed. I have no record of that access being added since. The next review is Monday."
    after = "I have no record of that access being added since. The next review is Monday."
    assert orphaned_sentences(before, after) == ["I have no record of that access being added since."]
    assert drop_orphans(before, after) == "The next review is Monday."
    assert orphaned_sentences(before, after, "is the access added?") == []          # the question itself anchors the noun
    assert orphaned_sentences(before, before) == []
    assert drop_orphans("Only that access. Nothing else.", "Only that access.") == "Only that access."      # nothing removed is nothing orphaned


def test_an_unsupported_figure_is_rewritten_once_by_the_writer_and_only_cut_when_the_rewrite_still_states_it():
    from types import SimpleNamespace
    from hubofhubs.api import evidence_of
    from quest_ai_runner.intelligence.mind.response_writer.unsupported_rewrite import without_unsupported
    evidence = evidence_of([{"text": "The release is blocked on store access."}], "", "status?")
    text = "Store access was confirmed by 1,000 testers in a survey of the team. I have no record of that access being added since. The next review is Monday."
    seen = []
    clean = SimpleNamespace(user_message="status?", _gen_answer=lambda steer: seen.append(steer) or "I have no figure for the survey. I have no record of that access being added since. The next review is Monday.")
    fixed, dropped = without_unsupported(clean, text, evidence)
    assert dropped and "that access" in fixed and len(seen) == 1 and "1,000" in seen[0]
    stubborn = SimpleNamespace(user_message="status?", _gen_answer=lambda steer: text)
    cut, _ = without_unsupported(stubborn, text, evidence)
    assert "1,000" not in cut and "that access" not in cut and "next review" in cut        # the cut took the antecedent, so the sentence pointing at it went too
    assert without_unsupported(clean, "No figures here.", evidence) == ("No figures here.", [])


def test_a_listener_counts_figures_not_the_years_of_dates_ratios_or_breakdowns():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import figures_said, without_dates
    assert "2026" not in without_dates("Sales stood at 4 as of 7 November 2026, and 5 as of March 3, 2026.")
    assert figures_said("Sales stood at 4 as of 7 November 2026.") == 1
    assert figures_said("Sign-ups are at 50% (5 of 10, read 6 November), against a target of 100.") == 2
    assert figures_said("3 of 12 people replied.") == 1


def test_a_length_repair_that_loses_a_quoted_name_or_an_address_is_caught():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import lost_pointers, pointed_items
    draft = 'It is already set. The "Weekly check-in: Friday review" workflow is on the quest, see https://example.org/q/1.'
    held = pointed_items(draft)
    assert "Weekly check-in: Friday review" in held and len(held) == 2
    assert lost_pointers("It is already set.", held) == held
    assert not lost_pointers('The "Weekly check-in: Friday review" workflow is already set: https://example.org/q/1', held)


def test_a_length_repair_keeps_the_answer_and_never_keeps_only_the_last_sentence():
    """The live shape: an information reply of four sentences, the answer first and a hedge last; the repair used to keep the hedge alone."""
    draft = ("The store release is still not out. The latest record is a note asking for a signing key, so that blocker is open. "
             "The store track is internal only, with 0 public installs. I can't see anything newer than that, so this may have changed.")
    std = STANDARDS["information"]
    m = measure(draft, std, draft)
    assert "length" in kinds(m)
    fixed = repair(draft, std, m, draft, question="What's the status of the store release?")
    assert fixed.startswith("The store release is still not out.") and "anything newer" not in fixed and len(fixed.split(". ")) == 3


def test_a_drafted_text_the_reply_hands_over_is_not_counted_or_cut_by_a_length_repair():
    from types import SimpleNamespace
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import deliverable_texts, drafted_blocks, prose_count
    letter = "Subject: Sign-up is open\n\nHi,\n\nWe are opening sign-ups in December. Please pass this on.\n\nThank you,\nThe team"
    draft = "I updated the next step in place. Joey owns it. The step is due Sunday.\n\n" + letter + "\n\nThe metric is unchanged until the step is done."
    assert drafted_blocks(draft) == [letter]
    drafted = deliverable_texts(SimpleNamespace(draft_in_chat=True, plan=None), draft)
    assert prose_count(draft, drafted) == 4 and deliverable_texts(SimpleNamespace(plan=None), draft) == []      # no deliverable in the plan: nothing is set aside
    std = STANDARDS["settled"]
    m = measure(draft, std, draft, drafted=drafted)
    fixed = repair(draft, std, m, draft, question="can you push the ads forward?", drafted=drafted)
    assert letter in fixed and fixed.startswith("I updated the next step in place.") and prose_count(fixed, drafted) <= 2


def test_a_kept_drafts_own_questions_are_not_the_replys_questions_and_survive_the_repair():
    """The live shape: a milestone step kept a list of neutral interview questions; they were counted as the reply asking four questions and cut."""
    from types import SimpleNamespace
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import deliverable_texts
    kept = "1) What problem would you want a mentor program to solve?\n2) What would make you commit time to it?\n3) What would you need from us first?"
    reply = "I updated the next step in place. Sam owns it. The step is due Sunday.\n\n" + kept + "\n\nThe count is unchanged until an interview is filed."
    rs = SimpleNamespace(cue_resolved=SimpleNamespace(draft=kept), plan=None)
    drafted = deliverable_texts(rs, reply)
    std = STANDARDS["settled"]
    m = measure(reply, std, reply, drafted=drafted)
    assert m.questions == 0 and m.list_lines == 0
    fixed = repair(reply, std, m, reply, question="can you get the interviews moving?", drafted=drafted)
    assert all(q in fixed for q in kept.splitlines()) and fixed.startswith("I updated the next step in place.")


def test_a_sentence_left_pointing_at_a_removed_one_goes_with_it_but_a_definite_description_stays():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import drop_orphans
    before = "The store release is not out. A signing key is missing. The quest's own check shows the same figure. Nothing newer is recorded."
    after = "The store release is not out. The quest's own check shows the same figure. Nothing newer is recorded."
    assert drop_orphans(before, after) == "The store release is not out. Nothing newer is recorded."


def test_the_figure_pass_holds_a_reply_to_everything_the_writer_was_shown_not_a_cut_of_it():
    """A figure deep in a long read or far into the context is still a figure the turn held: the cut evidence once took whole true sentences out."""
    from types import SimpleNamespace
    from quest_ai_runner.intelligence.mind.response_writer.unsupported_rewrite import figure_evidence, without_unsupported
    long_read = "filler " * 1000 + "Sign-ups created a first quest: 5 of 10."
    rs = SimpleNamespace(user_message="status?", transcript="", context_view="context " * 1500 + "Paid users: 0 as of 7 November.",
                         gathered=[{"locator": "quest details", "text": long_read}], _gen_answer=lambda steer: "")
    text = "Paid users are at 0 as of 7 November. Sign-ups are at 5 of 10."
    assert without_unsupported(rs, text, figure_evidence(rs)) == (text, [])


def test_a_number_inside_a_listed_goals_own_name_is_not_a_reading_dated_by_the_plan_day_but_a_bare_reading_still_is():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import EvidenceIndex, misdated_figures
    ev = EvidenceIndex.of("- Run 10 customer interviews (due 2026-11-08; 3 days overdue)\nThe days of this period: Wednesday 2026-11-11, Thursday 2026-11-12.\n\n"
                          "Paid subscribers: 4 (as of 2026-11-07)")
    assert misdated_figures("Thursday 12 November: Run 10 customer interviews (3 days overdue).", ev) == []
    assert misdated_figures("You had 4 subscribers on 12 November.", ev) == ["12 November"]


def test_first_person_words_inside_quotation_marks_are_a_name_not_the_assistants_voice():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import copied_first_person
    evidence = ["The quest: i want to become self reliant. Note: i want to sell the car."]
    assert copied_first_person('Your quest "i want to become self reliant" has 8 overdue goals.', evidence) == []
    assert copied_first_person("Next, i want to sell the car.", evidence) == ["i want to"]


def test_a_general_advice_question_is_not_held_to_the_information_limits():
    class Plan:
        reply_shape = "advice"
        asks_first = False
        user_intent = "ask"
    assert "advice" in REPLY_SHAPES
    standard = standard_for(Plan())
    assert standard.shape == "advice"
    assert standard.max_sentences is None and standard.max_list_lines is None
    Plan.reply_shape = "default"      # a plain question on the default shape still reads as an information reply
    assert standard_for(Plan()).shape == "information"


def test_a_reply_that_names_no_alternative_is_regenerated_with_a_steer_to_name_one():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import constraint_violated, found_constraint_hint
    assert constraint_violated({"conflict": True, "states_it_first": True, "leaves_request_open": False, "offers_alternative": False})
    assert not constraint_violated({"conflict": True, "states_it_first": True, "leaves_request_open": False, "offers_alternative": True})
    assert "concrete alternatives" in found_constraint_hint("f", "c")


def test_the_draft_directive_keeps_the_stated_length_rule():
    from quest_ai_runner.intelligence.mind.planner.planner_prompt import DRAFT_ANSWER_DIRECTIVE
    flat = " ".join(DRAFT_ANSWER_DIRECTIVE.split())
    assert "states a length (a number of sentences or words)" in flat
    assert "the piece is exactly that long" in flat
    for part in ("no subject line", "greeting or sign-off", "no placeholder for a fact they gave you", "no date they did not state"):
        assert part in flat


class _Rs:
    def __init__(self, message, draft_in_chat=True):
        self.user_message, self.draft_in_chat, self.plan = message, draft_in_chat, None


def test_a_stated_length_is_read_only_when_the_reply_is_the_draft():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import stated_length_of
    assert stated_length_of(_Rs("Write a post in 3 sentences")) == (3, "sentence")
    assert stated_length_of(_Rs("write it in forty words")) is None  # not a listed number word
    assert stated_length_of(_Rs("an email, twelve words long")) == (12, "word")
    assert stated_length_of(_Rs("Write a post in 3 sentences", draft_in_chat=False)) is None
    assert stated_length_of(_Rs("Write a post")) is None


def test_a_draft_off_the_stated_length_is_flagged_and_an_exact_one_passes():
    std = STANDARDS["default"]
    three = "Quest helps you plan. It keeps your goals in view. Try it today."
    assert not kinds(measure(three, std, EVIDENCE, stated_length=(3, "sentence"))) & {"stated_length"}
    m = measure(three + " Join us.", std, EVIDENCE, stated_length=(3, "sentence"))
    assert "stated_length" in kinds(m) and "exactly 3 sentences and it has 4" in m.hint()
    assert "stated_length" in kinds(measure("Plan well today.", std, EVIDENCE, stated_length=(5, "word")))
    assert "stated_length" not in kinds(measure("Plan well today.", std, EVIDENCE))


def test_a_qualified_stated_length_is_a_bound_or_an_estimate_not_an_exact_count():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import stated_length_of
    for msg in ("write a post in under 50 words", "keep it less than 50 words", "fewer than 50 words please", "a post, 50 words or fewer"):
        assert stated_length_of(_Rs(msg)) == (50, "word", "max"), msg
    assert stated_length_of(_Rs("at most 3 sentences")) == (3, "sentence", "max")
    assert stated_length_of(_Rs("no more than two sentences")) == (2, "sentence", "max")
    assert stated_length_of(_Rs("up to 3 sentences")) == (3, "sentence", "max")
    assert stated_length_of(_Rs("a maximum of 3 sentences")) == (3, "sentence", "max")
    for msg in ("at least 20 words", "over 20 words", "more than 20 words", "a minimum of 20 words", "20 words or more"):
        assert stated_length_of(_Rs(msg)) == (20, "word", "min"), msg
    for msg in ("around 50 words", "about 3 sentences", "roughly 50 words"):
        assert stated_length_of(_Rs(msg)) is None, msg
    assert stated_length_of(_Rs("in exactly 3 sentences")) == (3, "sentence")


def test_a_bounded_length_is_enforced_as_a_bound():
    std = STANDARDS["default"]
    thirty = " ".join(["word"] * 29) + " end."
    assert "stated_length" not in kinds(measure(thirty, std, EVIDENCE, stated_length=(50, "word", "max")))
    long = " ".join(["word"] * 60) + "."
    m = measure(long, std, EVIDENCE, stated_length=(50, "word", "max"))
    assert "stated_length" in kinds(m) and "at most 50 words" in m.hint()
    assert "stated_length" not in kinds(measure(long, std, EVIDENCE, stated_length=(50, "word", "min")))
    assert "stated_length" in kinds(measure(thirty, std, EVIDENCE, stated_length=(50, "word", "min")))
    three = "Quest helps you plan. It keeps your goals in view. Try it today."
    assert "stated_length" not in kinds(measure(three, std, EVIDENCE, stated_length=(3, "sentence", "max")))
    assert "stated_length" in kinds(measure(three + " Join us.", std, EVIDENCE, stated_length=(3, "sentence", "max")))


def test_one_short_lead_in_line_does_not_count_against_the_stated_length():
    std = STANDARDS["default"]
    three = "Quest helps you plan. It keeps your goals in view. Try it today."
    assert "stated_length" not in kinds(measure("Here is your post:\n\n" + three, std, EVIDENCE, stated_length=(3, "sentence")))
    assert "stated_length" not in kinds(measure(three + "\n\nWant a shorter version too?", std, EVIDENCE, stated_length=(3, "sentence")))
    assert "stated_length" not in kinds(measure("Here is your post:\n\n" + three, std, EVIDENCE, drafted=["Here is your post:\n\n" + three], stated_length=(3, "sentence")))
    wrong = "Quest helps you plan. It keeps goals in view. Try it today. Join us now."
    m = measure("Here is your post:\n\n" + wrong, std, EVIDENCE, stated_length=(3, "sentence"))
    assert "stated_length" in kinds(m) and "one short line outside the piece is allowed" in m.hint()
    assert "no lead-in" not in m.hint()


def test_a_stated_range_or_trailing_max_is_not_read_as_an_exact_count():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import stated_length_of
    for msg in ("write 2-3 sentences", "between 2 and 3 sentences", "two to three sentences"):
        assert stated_length_of(_Rs(msg)) == (2, "sentence", "range", 3), msg
    assert stated_length_of(_Rs("3 sentences, no more")) == (3, "sentence", "max")
    assert stated_length_of(_Rs("3 sentences or less")) == (3, "sentence", "max")
    std = STANDARDS["default"]
    two = "Quest helps you plan. It keeps your goals in view."
    five = "One is here. Two is here. Three is here. Four is here. Five is here."
    for length in ((2, "sentence", "range", 3),):
        assert "stated_length" not in kinds(measure(two, std, EVIDENCE, stated_length=length))
        m = measure(five, std, EVIDENCE, stated_length=length)
        assert "stated_length" in kinds(m) and "between 2 and 3 sentences" in m.hint()


def test_a_clock_time_the_evidence_holds_is_the_same_time_whatever_the_format_either_one_uses():
    for held, said in (("Team call at 14:00.", "The team call is at 2:00 PM."), ("Team call at 14:00.", "The team call is at 2 PM."), ("Team call at 14:00.", "The team call is at 2pm."),
                       ("Team call at 2:00 PM.", "The team call is at 14:00."), ("Team call 07:00-08:30.", "Your run starts at 7:00 AM and ends at 8:30 AM.")):
        assert not measure(said, STANDARDS["default"], held).unsupported, (held, said)
    assert measure("The team call is at 3:00 PM.", STANDARDS["default"], "Team call at 14:00.").unsupported[0].startswith("3:00 PM")


SCHEDULE_READ = [{"kind": "tool", "locator": "get_schedule", "text": (
    "Tuesday, March 3, 2026 (tomorrow), America/Los_Angeles:\n07:00-08:30 Long run 14k (Half marathon)\n12:00-13:00 Write the March issue outline (Newsletter)\n"
    "15:00-16:00 Conversation class (Spanish)\nFree between items: 08:30-12:00 (210 min)\nUnscheduled:\nReview verb list (Spanish)\nOverlaps: none")}]
GOALS_READ = [{"kind": "tool", "locator": "list_quest_goals", "text": "- g1 [open] due 2026-03-03 (day) for Ana: Draft the intro\n- g2 [open] due 2026-03-04 (day) for Ana: Send the issue\n- g3 [open] due 2026-03-05 (day) for Ana: Review replies"}]
LISTED_REPLY = ("Here is what is on your schedule tomorrow:\n- 07:00-08:30 Long run 14k (Half marathon)\n- 12:00-13:00 Write the March issue outline (Newsletter)\n"
                "- 15:00-16:00 Conversation class (Spanish)\n- Review verb list (Spanish), unscheduled\nYou are free between 08:30 and 12:00.")


def test_an_answer_whose_content_is_several_items_the_reads_hold_may_be_a_list_and_a_status_question_may_not():
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import held_items, listing_for
    info = STANDARDS["information"]
    assert held_items(SCHEDULE_READ) == 3 and held_items(GOALS_READ) == 3
    assert listing_for(info, SCHEDULE_READ).shape == "listing" and listing_for(info, GOALS_READ).shape == "listing"
    assert listing_for(info, [{"kind": "tool", "locator": "get_schedule", "text": "Tuesday:\n07:00-08:30 Long run\n12:00-13:00 Outline"}]) is info      # two items: said in a sentence
    assert listing_for(info, [{"kind": "tool", "locator": "m", "text": "Subscribers: 412 as of 2 March"}]) is info                                       # a status reads one value
    assert listing_for(info, [{"kind": "query", "locator": "practiced_operations", "text": "- a\n- b\n- c\n- d", "planner_only": True}]) is info   # a note for the planner is not a read
    assert listing_for(STANDARDS["brief"], SCHEDULE_READ) is STANDARDS["brief"] and listing_for(STANDARDS["spoken"], SCHEDULE_READ).shape == "spoken"   # a person who asked for brevity keeps it
    evidence = SCHEDULE_READ[0]["text"]
    assert not measure(LISTED_REPLY, listing_for(info, SCHEDULE_READ), evidence).failed
    assert {"list", "length"} <= kinds(measure(LISTED_REPLY, info, evidence))              # the same reply against the three-sentence standard: the failure the listing standard removes


def test_the_listing_standard_still_holds_the_prose_around_the_list_to_the_sentence_limit_and_the_values_to_the_reads():
    standard = STANDARDS["listing"]
    evidence = SCHEDULE_READ[0]["text"]
    long_prose = "You have a full day. It starts early. It ends mid afternoon. There is a break.\n- 07:00-08:30 Long run 14k (Half marathon)\n- 12:00-13:00 Write the March issue outline"
    assert kinds(measure(long_prose, standard, evidence)) == {"length"}
    invented = "Your day:\n- 07:00-08:30 Long run 14k\n- 09:45 Dentist"
    assert "unsupported" in kinds(measure(invented, standard, evidence))


def test_a_time_of_day_inside_the_drafted_text_is_not_an_unsupported_figure_but_another_figure_is():
    plan = "Here is a plan.\n\n| When | Block |\n|---|---|\n| 6:30 | Wake |\n| 7:45 | Commute |\n| Revenue 4,812 | Review |"
    held = measure(plan, STANDARDS["default"], EVIDENCE, drafted=[plan])
    assert "6:30" not in held.unsupported and "7:45" not in held.unsupported
    assert "6:30" in measure(plan, STANDARDS["default"], EVIDENCE).unsupported


def test_a_number_inside_a_name_the_evidence_holds_does_not_cut_a_true_due_date():
    from quest_ai_runner.intelligence.mind.response_writer import reply_standards as rs
    evidence = ("Quest: Sub-50 10K (Run a sub-50 10K on 8 Jan 2027.)\n- Long easy ride (due 18 December)\n\n"
                "Quest: Bathroom renovation (Finish by 5 Feb 2027.)\n- Book the plumber (due 22 December)")
    index = rs.EvidenceIndex.of(evidence)
    draft = "Next is the ride for Sub-50 10K, due 18 December, then the plumber for Bathroom renovation, due 22 December."
    assert rs.misdated_figures(draft, index) == []
    assert rs.misdated_figures("The plumber is due 22 December and costs 99 USD.", index) == ["22 December"]


def test_an_order_answered_on_a_brief_or_readback_shape_is_still_reported_as_settled_and_a_plan_clock_time_needs_no_source():
    class Plan:
        action, user_intent, asks_first, deep_target, deferred_deep = "answer", "act", False, None, None
        reply_shape = "brief"
    assert standard_for(Plan()).shape == "settled"
    Plan.reply_shape = "readback"
    assert standard_for(Plan()).shape == "settled"
    Plan.user_intent = "ask"
    assert standard_for(Plan()).shape == "readback"
    plan_draft = "- 8:00 am: Commute\n- 9:00 am to 6:00 pm: Work"
    assert measure(plan_draft, STANDARDS["plan"], "Today is 2026-12-15.").unsupported == []


DOC_EVIDENCE = ("Documentation excerpt: Deleting a goal is irreversible and permanent. Open the goal, tap Delete. Push reminders are on by default; "
                "turn them off in Settings, Notifications, which also silences habit alarms.")


def test_a_documentation_question_gets_the_documentation_standard_and_a_record_question_keeps_three_sentences():
    from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import PlanDecision
    plan = PlanDecision(action="answer", user_intent="ask")
    doc = standard_for(plan, documentation=True)
    assert doc.shape == "documentation" and doc.max_sentences is None and doc.max_list_lines is None and doc.keeps_items
    record = standard_for(plan)
    assert record.shape == "information" and record.max_sentences == 3 and record.max_list_lines == 0
    five = "One. Two. Three. Four. Five."
    assert "length" in kinds(measure(five, record, EVIDENCE))
    assert not measure(five, doc, EVIDENCE).failed
    assert "Current state:" in record.text


def test_a_documentation_reply_keeps_its_warning_and_announced_items_through_repair():
    doc = STANDARDS["documentation"]
    draft = ("Deleting a goal is irreversible and permanent. There are two other ways to stop the reminders:\n"
             "- Turn off push in Settings, Notifications, which also silences habit alarms.\n"
             "- Pause the goal instead of deleting it.\n"
             "Is it the reminders or the goal you want gone? Or both? Or neither?")
    m = measure(draft, doc, DOC_EVIDENCE)
    fixed = repair(draft, doc, m, DOC_EVIDENCE)
    assert "irreversible and permanent" in fixed and "- Turn off push" in fixed and "- Pause the goal" in fixed
    # an announced count is kept even on a standard that trims sentences
    short = STANDARDS["information"]
    many = "Deleting is permanent. Here are two ways. Note one. Note two.\n- Way one.\n- Way two."
    trimmed = repair(many, short, measure(many, short, EVIDENCE), EVIDENCE)
    assert "- Way one." in trimmed and "- Way two." in trimmed


def test_the_ask_first_selection_fires_for_a_vague_wish_on_both_paths():
    from quest_ai_runner.intelligence.mind.planner.orchestrator_decisions import PlanDecision
    from quest_ai_runner.intelligence.mind.response_writer.reply_coverage import ask_first_for_wish
    routed = PlanDecision(action="answer", user_intent="ask", rationale="A question about how the product works: answered from the documentation read for this turn.")
    planned = PlanDecision(action="answer", user_intent="ask", rationale="planner's own")
    for plan in (routed, planned):
        assert ask_first_for_wish(plan, True) and plan.asks_first
        assert standard_for(plan, documentation=True).shape == "ask_first"
    specific = PlanDecision(action="answer", user_intent="ask")
    assert not ask_first_for_wish(specific, False)
    assert standard_for(specific, documentation=True).shape == "documentation"
    act = PlanDecision(action="answer", user_intent="act")
    assert not ask_first_for_wish(act, True)


def test_a_range_written_with_to_and_the_day_after_a_stated_date_are_supported():
    """The repair cut "27 December" from "tiling starts the day after, 27 December" and left half a sentence."""
    from quest_ai_runner.intelligence.mind.response_writer.reply_standards import EvidenceIndex, unsupported_values
    held = EvidenceIndex.of("The plumber can only come 24-26 Dec. Sam is away 3-7 Jan.")
    for said in ("Plumbing runs 24 to 26 December.", "Tiling starts the day after, 27 December.", "Sam is away from 3 to 7 January."):
        assert unsupported_values(said, held) == [], said
    assert unsupported_values("Tiling starts on 12 January.", held) == ["12 January"]

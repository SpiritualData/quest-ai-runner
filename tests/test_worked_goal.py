"""A goal is worked until it is met, or until a stated rule says stop. The worker and the verifier are scripted; nothing calls a model."""
from hubofhubs.api import DeepResult

from quest_ai_runner.body.internal_context.run_store.end_facts import end_facts
from quest_ai_runner.intelligence.critical_thinking.goal_completion.worked_goal import Asks, Measure, WorkPorts, WorkRules, work_until_met

MET = {"met": True}
MISSING = {"met": False, "reason": "the report is missing", "blocker": "more_work", "next_action": "write it"}


class Worker:
    def __init__(self, *results):
        self.results, self.calls = list(results), []

    def run_goal(self, *, goal, brief, model="", max_turns=None, resume_session_id=None, **kw):
        self.calls.append({"goal": goal, "brief": brief, "model": model, "max_turns": max_turns, "resume": resume_session_id})
        result = self.results.pop(0) if len(self.results) > 1 else self.results[0]
        if isinstance(result, Exception):
            raise result
        return DeepResult(**vars(result))


def done(output="did it", **kw):
    return DeepResult(met=True, output=output, **kw)


def work(worker, verdicts, rules=WorkRules(models=("fast", "strong")), asks=None, session="", **ports):
    queue = list(verdicts)

    def verify(goal, brief, result):
        verdict = queue.pop(0) if len(queue) > 1 else queue[0]
        if isinstance(verdict, Exception):
            raise verdict
        return verdict

    said = []
    result = work_until_met("write the report", "about goals", WorkPorts(
        runners=(worker,), verify=verify, say=said.append, asks=asks or Asks(), **ports), rules, session)
    return result, said


def test_a_met_verdict_ends_the_work():
    worker = Worker(done())
    result, _ = work(worker, [MET])
    assert result.met and len(worker.calls) == 1 and worker.calls[0]["model"] == "fast"


def test_a_verifier_that_cannot_run_never_leaves_the_work_done():
    for verdict in (None, RuntimeError("down")):
        result, _ = work(Worker(done()), [verdict])
        assert not result.met and result.error.startswith("Unverified:")


def test_a_worker_that_never_started_is_never_done_and_never_verified():
    worker = Worker(DeepResult(met=False, output="bad flag", error="x", launch_failed=True))
    result, _ = work(worker, [AssertionError("verified")])
    assert not result.met and result.launch_failed and len(worker.calls) == 1


def test_a_worker_that_raises_is_a_failure_and_is_not_done():
    result, _ = work(Worker(RuntimeError("boom")), [MET])
    assert not result.met and "RuntimeError" in result.error


def test_not_met_moves_up_a_model_tier_and_tells_what_was_missing():
    worker = Worker(done("half"), done("all"))
    result, _ = work(worker, [MISSING, MET])
    assert result.met and [c["model"] for c in worker.calls] == ["fast", "strong"]
    assert "the report is missing" in worker.calls[1]["brief"] and "half" in worker.calls[1]["brief"]


def test_two_attempts_stuck_at_the_same_point_stop():
    worker = Worker(done("same"))
    result, _ = work(worker, [MISSING])
    assert not result.met and result.stalled and len(worker.calls) == 2


def test_the_token_budget_stops_the_retries():
    worker = Worker(done("one", tokens=200), done("two", tokens=200), done("three", tokens=200))
    result, said = work(worker, [dict(MISSING, reason="a"), dict(MISSING, reason="completely other gap")], WorkRules(models=("fast",), token_budget=300))
    assert not result.met and len(worker.calls) == 2 and any("budget" in line for line in said)


def test_no_goal_is_tried_more_often_than_the_backstop():
    class Fresh(Worker):
        def run_goal(self, **kw):
            self.calls.append(kw)
            n = len(self.calls)
            return DeepResult(met=True, output=f"part {n} " + "x" * n * 50, tokens=1, has_write_receipt=True)

    worker = Fresh()
    result, _ = work(worker, [MISSING], WorkRules(models=("fast",), token_budget=10**9))
    assert not result.met and len(worker.calls) == 40


def test_a_worker_out_of_turns_continues_its_session_with_more_turns():
    worker = Worker(DeepResult(met=False, error="max turns", limit_hit=True, session_id="s1"), done())
    result, _ = work(worker, [MET], WorkRules(models=("fast",), max_turns=10))
    assert result.met and worker.calls[1]["resume"] == "s1" and worker.calls[1]["max_turns"] == 20


def test_a_gap_only_a_tool_failure_explains_stops_after_the_set_attempts():
    worker = Worker(done("a"), done("b"), done("c"))
    result, _ = work(worker, [dict(MISSING, blocker="tool_failure", question="the read answers 500")])
    assert result.tool_failure and len(worker.calls) == 2 and worker.calls[1]["model"] == "fast"


def test_proof_beyond_the_ask_is_accepted_and_said():
    result, _ = work(Worker(done()), [dict(MISSING, blocker="evidence_only", question="the delivery was not seen")])
    assert result.met and result.unconfirmed_note == "the delivery was not seen"


def test_part_of_a_set_is_never_done():
    worker = Worker(done(coverage={"total": 10, "processed": 2, "unit": "files"}))
    result, _ = work(worker, [MET])
    assert not result.met and "Partial" in result.error


class Filed(Asks):
    def __init__(self, filed="", needed=""):
        self._filed, self._needed, self.asked = filed, needed, []

    def filed(self, result):
        return self._filed

    def needed(self, output, brief):
        return self._needed

    def file(self, question, result, blocker):
        self.asked.append(question)
        return "d9"


def test_the_workers_own_ask_stops_the_work_as_waiting():
    worker = Worker(done())
    result, _ = work(worker, [AssertionError("verified")], asks=Filed(filed="d1"))
    assert result.decision_id == "d1" and not result.met and len(worker.calls) == 1


def test_a_need_for_a_person_is_asked_once_and_ends_the_work():
    asks = Filed(needed="Which date?")
    result, _ = work(Worker(done()), [MET], asks=asks)
    assert result.decision_id == "d9" and asks.asked == ["Which date?"] and not result.met


def test_an_answer_the_check_gave_up_on_files_no_ask():
    asks = Filed(needed="Do you approve the listing?")
    gave_up = DeepResult(met=False, output="The oldest open ask is the listing approval.", end_reason="unmet_stopped:answer_stalled")
    result, _ = work(Worker(gave_up), [MET], asks=asks)
    assert asks.asked == [] and not result.decision_id


def test_stop_and_pause_end_the_work_at_once():
    for flag in ("paused", "cancelled"):
        worker = Worker(DeepResult(met=False, output="half", session_id="s", **{flag: True}))
        result, _ = work(worker, [AssertionError("verified")])
        assert getattr(result, flag) and len(worker.calls) == 1
    worker = Worker(done())
    result, _ = work(worker, [MET], cancelled=lambda: True)
    assert result.cancelled and not worker.calls


def test_what_the_person_added_mid_run_reaches_the_next_attempt():
    waiting = [[], ["use the March numbers"]]
    worker = Worker(done("a"), done("b"))
    work(worker, [MISSING, MET], added=lambda: waiting.pop(0) if waiting else [])
    assert "use the March numbers" not in worker.calls[0]["brief"] and "use the March numbers" in worker.calls[1]["brief"]


def test_a_queued_run_is_handed_on_and_not_verified():
    result, _ = work(Worker(done("task #2 launched", deferred=True)), [AssertionError("verified")])
    assert result.deferred


def test_a_usage_limit_on_one_model_moves_to_another():
    worker = Worker(DeepResult(met=False, usage_limited=True, output="limit"), done())
    limited = {"fast"}
    result, _ = work(worker, [MET], limited=lambda model: model in limited and len(worker.calls) > 0,
                     fallback=lambda models: tuple(m for m in models if m != "fast"))
    assert result.met and worker.calls[1]["model"] == "strong"


def test_a_stored_session_is_resumed_on_the_first_attempt():
    worker = Worker(done())
    work(worker, [MET], session="earlier")
    assert worker.calls[0]["resume"] == "earlier"


def test_a_change_with_no_metric_record_is_asked_for_once_in_its_session():
    class Record(Measure):
        asked = 0

        def nudge(self, result, attempt, most, resumable):
            if self.asked or not resumable:
                return ""
            self.asked += 1
            return "record the metric"

    worker = Worker(done(session_id="s1"), done("recorded", session_id="s1"))
    result, _ = work(worker, [MET], measure=Record())
    assert result.met and [c["brief"] for c in worker.calls][1] == "record the metric" and worker.calls[1]["resume"] == "s1"


def test_why_the_model_tier_was_raised_is_on_the_result_and_a_refused_raise_keeps_the_model():
    result, _ = work(Worker(done("half"), done("all")), [MISSING, MET])
    assert result.tier_raises == [{"reason": "write it", "attempt": 1, "model": "strong"}]
    assert end_facts([result])["tier_raised"] == ["write it"]
    worker = Worker(done("half"), done("all"))
    result, _ = work(worker, [MISSING, MET], raise_tier=lambda model, finding: None)
    assert [c["model"] for c in worker.calls] == ["fast", "fast"] and result.tier_raises == []


def test_words_a_worker_took_and_never_read_go_to_the_next_attempt_and_else_stay_on_the_result():
    unread = done("half", unseen_inputs=["use the blue one"])
    worker = Worker(unread, done("all"))
    result, _ = work(worker, [MISSING, MET])
    assert "use the blue one" in worker.calls[1]["brief"] and result.unseen_inputs == []
    result, _ = work(Worker(unread), [MET])
    assert result.unseen_inputs == ["use the blue one"]

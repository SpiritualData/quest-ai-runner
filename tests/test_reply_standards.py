"""Situation standards at the answer checkpoint: the measurements, the code-built repair rounds and the last-resort repair."""
from typing import Any, Dict, List

from hubofhubs.api import ModelRegistry
from quest_ai_runner.body.configuration.orchestrator_types import OrchestratorConfig

from .conftest import StubProvider, StubRetrieval

EVIDENCE = "Plumber: call Dana about the leak. Tutor arrives 20 Nov at 4:30 pm. Last run 54:10. Goal: Walk daily."


def kinds(m):
    return {v.kind for v in m.violations}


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


GOOD = "Call Dana about the leak today. Does she have a slot this week?"
BAD = "Start here:\n1. Call Dana\n2. Order parts\nWhen can you call? Who pays?"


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


def test_the_ask_carries_the_conflict_in_the_question_that_is_shown_and_filed():
    from quest_ai_runner.consciousness.judgment_calls.blocked_ask import file_blocked_ask
    seen = {}

    class Orch:
        escalation = None
        def _concise_decision_summary(self, q):
            return q
    import quest_ai_runner.consciousness.judgment_calls.blocked_ask as m
    orig = m.file_ask
    m.file_ask = lambda *a, **k: seen.update(k) or type("O", (), {"filed": False, "decision_id": "", "assignee": None})()
    try:
        res = type("R", (), {"output": "", "observations": [], "observations_reported": False, "coverage": None})()
        file_blocked_ask(Orch().escalation, Orch()._concise_decision_summary, None, {"found_constraint_head": "Friday will not work."}, res,
                         {"blocker": "needs_person"}, question="Which day?")
    finally:
        m.file_ask = orig
    assert seen.get("question") == "Friday will not work. Which day?" or not seen


SPEND_READS = "Launch budget cap is 2,000 USD.\n\nComputed by code over the 7 entries in this result:\n- amount_usd: total 2340 over 7 entries, min 45, max 900, average 334.29\n\nrows: 900 420"
SPEND_EVIDENCE = ("Computed by code over the 7 entries: amount_usd total 2340, max 900. Rows: Label printer 900, Starter wax 420, Jars 380. "
                  "Launch budget cap is 2,000 USD.")


class _Rs:
    def __init__(self, message, draft_in_chat=True):
        self.user_message, self.draft_in_chat, self.plan = message, draft_in_chat, None


SCHEDULE_READ = [{"kind": "tool", "locator": "get_schedule", "text": (
    "Tuesday, March 3, 2026 (tomorrow), America/Los_Angeles:\n07:00-08:30 Long run 14k (Half marathon)\n12:00-13:00 Write the March issue outline (Newsletter)\n"
    "15:00-16:00 Conversation class (Spanish)\nFree between items: 08:30-12:00 (210 min)\nUnscheduled:\nReview verb list (Spanish)\nOverlaps: none")}]
GOALS_READ = [{"kind": "tool", "locator": "list_quest_goals", "text": "- g1 [open] due 2026-03-03 (day) for Ana: Draft the intro\n- g2 [open] due 2026-03-04 (day) for Ana: Send the issue\n- g3 [open] due 2026-03-05 (day) for Ana: Review replies"}]
LISTED_REPLY = ("Here is what is on your schedule tomorrow:\n- 07:00-08:30 Long run 14k (Half marathon)\n- 12:00-13:00 Write the March issue outline (Newsletter)\n"
                "- 15:00-16:00 Conversation class (Spanish)\n- Review verb list (Spanish), unscheduled\nYou are free between 08:30 and 12:00.")


DOC_EVIDENCE = ("Documentation excerpt: Deleting a goal is irreversible and permanent. Open the goal, tap Delete. Push reminders are on by default; "
                "turn them off in Settings, Notifications, which also silences habit alarms.")

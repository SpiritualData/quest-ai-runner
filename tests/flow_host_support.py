"""Scripted models and fakes for the terminal and channels on the hub's request flow. No model is called and Quest is in memory."""
from types import SimpleNamespace

from hubofhubs.world.tools.deep import DeepResult

from quest_ai_runner.body.hands.system_operations.entries import Means
from quest_ai_runner.consciousness.request_intake.host_means import Wired
from quest_ai_runner.consciousness.request_intake.host_turn import FlowBrain
from tests.test_chat_turn import Vendor, calls, says
from tests.services_support import services_for
from tests.test_quest_operations import HOME, Quest, registry_for


class Runner:
    """A worker that keeps what it was given. ``result`` is what it reports."""

    def __init__(self, result=None, during=None):
        self.result, self.during, self.given = result or DeepResult(met=True, output="The gutter is fixed.", session_id="sess-1"), during, []

    def run_goal(self, *, goal, brief, context_preamble=None, emit=None, run_id=None, cancel_check=None, control=None, resume_session_id=None):
        self.given.append({"goal": goal, "brief": brief, "preamble": context_preamble, "cancel_check": cancel_check, "control": control,
                           "resume_session_id": resume_session_id})
        if self.during:
            self.during(self.given[-1])
        return self.result


class Assembler:
    def __init__(self):
        self.recorded = []

    def record(self, query, outcome):
        self.recorded.append((query, outcome))


class Judged(Vendor):
    """The scripted vendor, which also judges a worker's run: ``verdicts`` in turn, then met."""

    def __init__(self, *turns, verdicts=()):
        super().__init__(*turns)
        self.verdicts, self.judged, self.offered, self.shown = list(verdicts), [], [], []

    def tool_turn(self, transcript, *, model, system="", tools=None):
        self.offered.append(" ".join(str(tool.get("name") if isinstance(tool, dict) else getattr(tool, "name", tool)) for tool in tools or ()))
        self.shown.append(f"{system} {transcript} {tools}")
        return super().tool_turn(transcript, model=model, system=system, tools=tools)

    def plan(self, prompt, *, model, tool_schema):
        self.judged.append(prompt)
        return self.verdicts.pop(0) if self.verdicts else {"met": True, "reason": "the report says it is fixed"}


def brain_with(*turns, runner=None, quest=None, assembler=None, person="u1", verdicts=()):
    """A brain over a scripted vendor, plus the vendor and the in-memory Quest."""
    quest, vendor = quest or Quest(), Judged(*turns, verdicts=verdicts)
    registry = SimpleNamespace(resolve_tier=lambda tier: tier, explicit_model=lambda name: None, resolve_role=lambda call, tier: tier)
    means = Means(registry=registry_for(quest), client_factory=lambda: quest, deep_worker=runner, assembler=assembler)
    services = services_for(provider=vendor, registry=registry, context_assembler=assembler)
    return FlowBrain(Wired(services, means, person)), vendor, quest


ADD_NOTE = ("add_note", {"text": "gutter fixed", "their_words": "note that the gutter is fixed", "else_said": ""})
REMOVE_EXPERIMENT = ("delete_experiment", {"research_question_id": "rq_1", "confirm_delete": True, "their_words": "delete the experiment", "else_said": ""})


def hand(words, goal="fix the gutter"):
    return calls(("hand_to_deep_worker", {"goal": goal, "their_words": words}))


__all__ = ["ADD_NOTE", "REMOVE_EXPERIMENT", "Assembler", "HOME", "Quest", "Runner", "Vendor", "brain_with", "calls", "hand", "says"]

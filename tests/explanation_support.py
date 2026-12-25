"""Fakes the run tests share."""


from typing import Any, Dict, List
from quest_ai_runner.consciousness.terminal.adapters_sinks import StreamSink
from .conftest import StubProvider


class RecordingSink(StreamSink):
    """A real StreamSink that keeps every event in order, so ORDERING can be asserted.

    Subclasses the library's own sink rather than duck-typing one, so the run's emission POLICY
    (which events a LIVE run forwards at all) is exercised for real.
    """

    def __init__(self) -> None:
        self.events: List[Any] = []
        super().__init__(self.events.append)

    def types(self) -> List[str]:
        return [e.get("type") for e in self.events]

    def of_type(self, event_type: str) -> List[Dict[str, Any]]:
        return [e for e in self.events if e.get("type") == event_type]


class ExplainingProvider(StubProvider):
    """A provider whose plan() returns the explanation object when handed the explain schema."""

    def __init__(self, decisions: List[Dict[str, Any]], explanation: Dict[str, Any]):
        super().__init__(decisions=decisions)
        self.explanation = explanation
        self.explain_prompts: List[str] = []

    def plan(self, prompt: str, *, model: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        if (tool_schema or {}).get("name") == "answer_explanation":
            self.explain_prompts.append(prompt)
            return dict(self.explanation)
        return super().plan(prompt, model=model, tool_schema=tool_schema)


SAMPLE_EXPLANATION = {
    "understood": "You wanted to know what the readme says about metrics.",
    "approach": "Read the one document that covers it and summarized the relevant part.",
    "assumptions": ["That the readme is current."],
    "confidence": "High for what the document states, since it was read directly.",
    "limitations": ["Only one document was checked."],
    "what_would_change": ["A newer version of the document saying something different."],
    "evolvable_structure": {"ideal": "You can act on the metrics policy without guessing.",
                            "metric": "The figures you report match the weekly count.",
                            "structure": ""},
}

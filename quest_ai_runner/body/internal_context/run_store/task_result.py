"""What one queued task's run came to, as the executor's reports and pauses read it.

Role: it is built once from the flow's record and the worker's results and never changed. The reports read the same names the request loop's result had."""
from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass, replace
from typing import Any, Dict, Mapping, Optional, Tuple

from quest_ai_runner.body.internal_context.run_store.end_facts import LEFT_CHARS, end_facts, usage_facts

ANSWER, DEEP, CONFIRM, CANCELLED = "answer", "deep", "confirm", "cancelled"


@dataclass(frozen=True)
class TaskResult:
    """``kind`` says which report it is. ``reply_written``: ``text`` was already written and checked from the record, so no report is composed over it."""
    kind: str
    text: str = ""
    question: str = ""
    decision_id: str = ""
    deep_results: Tuple[Any, ...] = ()
    goals: Tuple[str, ...] = ()
    rationale: str = ""
    exit_reason: str = ""
    goal_verdict: Optional[Mapping[str, Any]] = None
    claim_corrected: bool = False
    metric_results: Tuple[Mapping[str, Any], ...] = ()
    metric_missing: bool = False
    execution_record: Any = None
    reply_written: bool = False
    worked: Optional[bool] = None             # whether anything was changed or run; None where the run keeps no such record
    tokens_in: int = 0                        # the run's own model calls, apart from the workers'
    tokens_out: int = 0
    llm_calls: int = 0
    record: Any = None                        # the flow's record of the request, for the write-back

    def end_data(self) -> Dict[str, Any]:
        """The end facts for the terminal report: the workers' own, else what was left when the run ran out of tries."""
        facts = end_facts(self.deep_results)
        usage = usage_facts(self, self.deep_results)
        if usage:
            if not self.llm_calls:      # a figure nobody counted is left out, never given as 0
                usage.get("qar_llm", {}).pop("calls", None)
            facts = {**facts, "usage": usage}
        if "end_reason" in facts or self.deep_results or self.exit_reason != "max_turns":
            return facts
        verdict = self.goal_verdict or {}
        left = " ".join(str(verdict.get("next_action") or verdict.get("reason") or "").split())[:LEFT_CHARS]
        return {**facts, "end_reason": "attempt_cap", **({"left": left} if left else {})}


def with_text(result: Any, text: str) -> Any:
    """``result`` saying ``text``: a copy where the result can't be changed, else the same one changed."""
    try:
        result.text = text
    except FrozenInstanceError:
        return replace(result, text=text)
    return result

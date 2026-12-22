"""Quest's arm of the hub's SystemOperating: the runner's tools as one list of operations, and a receipt for every call.

Role: it declares what a Quest tool does to Quest and states what became of a call. The tool and Quest's own routes decide who may do what; nothing is added here."""
from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence

from esoi import implementation
from hubofhubs.api import Operation, Passage, Receipt, SystemOperating

from quest_ai_runner.world.tools.tools import ToolContext, ToolRegistry, ToolResult, ToolSpec
from quest_ai_runner.world.tools.tools_status import ToolStatus

#: What a tool that writes does, by the first word of its name. A writing tool that fits none changes something.
EFFECT_OF_VERB = {"add": "adds", "create": "adds", "record": "adds", "file": "adds", "delete": "removes", "send": "sends"}
#: The tools that give the work to another worker, where the verb alone would not say so.
HANDED_ON_TOOLS = frozenset({"create_task"})
STATE_OF_STATUS = {ToolStatus.APPLIED: "done", ToolStatus.NOOP: "already_so", ToolStatus.HELD: "waiting",
                   ToolStatus.REFUSED: "refused", ToolStatus.FAILED: "failed", ToolStatus.UNKNOWN: "failed"}


def effect_of(spec: ToolSpec) -> str:
    if not spec.mutates:
        return "reads"
    if spec.name in HANDED_ON_TOOLS:
        return "hands_on"
    return EFFECT_OF_VERB.get(spec.name.split("_", 1)[0], "changes")


def operation_of(spec: ToolSpec) -> Operation:
    return Operation(name=spec.name, does=spec.description, serves=spec.when_to_use, not_for=spec.when_not_to_use,
                     inputs=spec.parameters, effect=effect_of(spec))


@implementation("declare-what-quest-can-do", "operations_over_tools")
class ToolOperations(SystemOperating):
    """The registry's tools for one turn. ``closed`` holds the operations a deployment cannot carry out now, as ``{name: (does, why)}``: they stay listed."""

    def __init__(self, registry: ToolRegistry, closed: Optional[Mapping[str, tuple]] = None):
        self.registry = registry
        self.closed = dict(closed or {})

    def offered(self, request: str = "", person: str = "", subject: str = "") -> Sequence[Operation]:
        operations = [operation_of(spec) for spec in self.registry.offered() if spec.name not in self.closed]
        return operations + [Operation(name=name, does=does, effect="hands_on", open=False, closed_because=why) for name, (does, why) in self.closed.items()]

    def carry_out(self, name: str, inputs: Mapping[str, Any], person: str = "", subject: str = "") -> Receipt:
        if name in self.closed:
            return Receipt(name, "refused", "hands_on", why=self.closed[name][1])
        spec = self.registry.get(name)
        if spec is None:
            return Receipt(name, "refused", why=f"there is no operation called {name}")
        effect = effect_of(spec)
        context = ToolContext(user_id=person or None, quest_id=subject or None)
        given = self.registry.effective_args(spec, inputs or {}, context)
        missing = operation_of(spec).missing(given)
        if missing:
            return Receipt(name, "refused", effect, missing=missing, why="required inputs were not given")
        return receipt_of(name, effect, self.registry.invoke(name, inputs or {}, context))


def receipt_of(name: str, effect: str, result: ToolResult) -> Receipt:
    state = STATE_OF_STATUS[result.status]
    text = (result.text or "").strip()
    if effect == "reads":
        if state != "done":
            return Receipt(name, "failed" if state != "refused" else state, effect, why=text or "the read gave no answer")
        return Receipt(name, "done", effect, passages=(Passage(text, where=name),) if text else ())
    if state == "done" and effect == "hands_on":
        state = "handed_on"
    if state in ("refused", "failed", "waiting"):
        why = text or "no reason was given"
        if result.status == ToolStatus.UNKNOWN:
            why = f"sent and not answered, so it may have happened. {why}"
        return Receipt(name, state, effect, why=why)
    return Receipt(name, state, effect, said=text or f"{name} was carried out")

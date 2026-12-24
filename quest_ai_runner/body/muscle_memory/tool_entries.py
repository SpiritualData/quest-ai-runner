"""Muscle Memory, QAR's generator: one practiced-operation entry per standard tool, built from the tool's own ToolSpec.

Role: a ToolSpec is the source of a tool's name, parameters, required arguments, mutating flag and description, so an entry's ``tools``, ``parameters``,
``response``, ``read_only``, ``call`` and the request-filled arguments of its steps are READ from the spec here and cannot drift from it. What a spec
cannot say (what a person asks, the example requests, and which writes a person states) is in ``operation_catalog.py``, and a composite (an operation
that uses several tools in a fixed order) is hand-declared in ``standard_operations.py``. The ``property`` of a tool is derived: a tool whose spec says
it changes nothing is a ``read`` unless the catalog declares otherwise (with its reason); a mutating tool takes the catalog's declaration, and a mutating
tool with none is an error that fails the catalog test, so a new standard tool cannot ship unclassified.

The direct path (the hub's ``carry_out``) reads ``steps``, ``repeat`` and ``reply``. An entry that is not carried out directly (``ask_first``,
``composed``) has the one step ``ROUTE_STEP``, which the direct path answers itself with "not direct, recognised": the request goes on to the normal path
with the entry offered to the planner, whose ``call`` text names the deep path (``composed``) or the confirmation (``ask_first``).
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from quest_ai_runner.body.muscle_memory.operation_catalog import (
    ASK_FIRST, COMPOSED, DECLARED, NOT_A_READ_THOUGH_UNMUTATING, READ, TEXT, WRITE_STATED)

#: The call prefix of the one step of an entry that is never carried out directly; ``standard_operations.carry_out_request`` answers it without running anything.
ROUTE_STEP = "route_to_mind"


def route_call(name: str) -> str:
    """The route step's call for entry ``name``: the entry's name rides in it, so the direct path knows which entry it recognised."""
    return f"{ROUTE_STEP} {name}"
#: The tool that lists a person's quests; the first step of a write that names its quest.
FIND_QUEST = "find_quest"
#: Environment under which every standard builder returns its spec, so the entries are generated the same way in every process. Not a credential.
CATALOG_ENV: Mapping[str, str] = {
    "QUEST_BASE_URL": "http://localhost", "QUEST_API_KEY": "catalog-only", "QAR_SPEC_ROOT": ".",
    "QAR_METRIC_SOURCES": '{"funnel": {"command": ["true"]}}', "OPENALEX_API_KEY": "catalog-only",
}
#: Arguments a governed quest-field write needs besides its value: the person's own request is the authority.
GOVERNED_ARGUMENTS = {"user_asked_for_this_field": "true, because the person asked for this change", "human_statement": "the person's own words asking for it"}


def first_sentence(text: str, limit: int = 170) -> str:
    """The first sentence of a description, cut at ``limit`` characters."""
    head = " ".join(str(text or "").split("\n\n")[0].split())
    cut = head.find(". ")
    sentence = head if cut < 0 else head[:cut + 1]
    return sentence if len(sentence) <= limit else sentence[:limit - 3].rstrip() + "..."


def standard_specs() -> Dict[str, Any]:
    """Every standard tool's ToolSpec, built under ``CATALOG_ENV``; a name whose builder returns nothing is missing from the result (the test fails on it)."""
    from quest_ai_runner.world.tools.tools import STANDARD_TOOL_BUILDERS
    specs: Dict[str, Any] = {}
    for name, build in STANDARD_TOOL_BUILDERS.items():
        spec = build(dict(CATALOG_ENV))
        if spec is not None:
            specs[name] = spec
    return specs


def property_of(name: str, spec: Any) -> Dict[str, str]:
    """The property of a tool and why. Raises ``KeyError`` for a mutating tool the catalog does not declare."""
    if name in DECLARED:
        prop, reason = DECLARED[name]
        return {"property": prop, "reason": reason}
    if spec.mutates:
        raise KeyError(f"{name} changes something and has no declared property in operation_catalog.DECLARED")
    return {"property": READ, "reason": "its spec says it changes nothing"}


def request_arguments(spec: Any, text: Mapping[str, Any], prop: str) -> Dict[str, str]:
    """The arguments a request itself supplies: the catalog's own list when it gives one, else the spec's required parameters that the turn does not
    fill from its own context, each with the spec's first sentence about it (a governed write also takes the person's own statement)."""
    properties = (spec.parameters or {}).get("properties", {})
    governed = {name: description for name, description in GOVERNED_ARGUMENTS.items() if name in properties} if prop == WRITE_STATED else {}
    if text.get("args"):
        return {**text["args"], **{name: value for name, value in governed.items() if name not in text["args"]}}
    out: Dict[str, str] = {}
    for required in (spec.parameters or {}).get("required", []):
        if required in (spec.context_args or {}):
            continue
        out[required] = first_sentence(str(properties.get(required, {}).get("description") or ""), 110) or required
    return {**out, **governed}


def call_text(name: str, prop: str, arguments: Mapping[str, str], two_step: bool) -> str:
    """The planner's own words for how to use the entry, in its vocabulary."""
    shown = ", ".join(f'"{key}": "<{description}>"' for key, description in arguments.items())
    if prop == COMPOSED:
        return (f'action "deep" at once, never a quick answer: the goal is to do this request with {name}, whose content must be written or researched '
                f'(arguments such as {{{shown}}})')
    if prop == ASK_FIRST:
        return f'action "confirm": tell the person exactly what {name} will do and who it reaches, and call it only after they say yes (arguments such as {{{shown}}})'
    if two_step:
        return (f'two tool steps, never as a background task: first action "tool", tool_calls [{{"name": "{FIND_QUEST}", "args": {{"name": "<words from the '
                f'quest\'s name>"}}}}]; then action "tool", tool_calls [{{"name": "{name}", "args": {{"quest_id": "<found quest id>", {shown}}}}}]')
    return f'action "tool", tool_calls [{{"name": "{name}", "args": {{{shown}}}}}]'


#: What a request cannot name by itself: the person's quests. A quest-scoped entry carries ``needs: ["quests"]``; the direct path reads the list of quests once
#: (``find_quest``, no model call) before its one confirming call and hands it over as what is already known, so naming a quest takes no further model call.
NEEDS_QUESTS = "quests"
QUEST_ID_FROM_KNOWN = "the id of the quest the person named, or of this chat's own quest when none is named, from the quests listed as already known"
QUEST_IDS_FOR_READ = ("the id of the quest the person named; when none is named, one call for each quest listed as already known "
                      "(just this chat's own quest when the person means it)")


NEEDS_GOALS = "goals"
#: The person's collections with their field names, read once (``read_collection`` with no name) so a request's values are placed in the right fields.
NEEDS_COLLECTIONS = "collections"
GOAL_ID_FROM_KNOWN = ("the id (the first word of its line) of the one goal listed as already known that the person named; leave it empty when none or several match. "
                      "Also put in the same arguments whatever change the person stated (due_date as YYYY-MM-DD, description, criteria)")


def steps_for(name: str, spec: Any, prop: str, arguments: Mapping[str, str], text: Mapping[str, Any]) -> Dict[str, Any]:
    """``steps``, ``repeat`` (a read per quest), ``reply``, ``needs`` and whether the planner's own call is two tool steps, for one tool."""
    if prop in (ASK_FIRST, COMPOSED):
        return {"steps": [{"call": route_call(name), "arguments": {}, "from": "request"}], "reply": "result", "scoped": False}
    if prop == WRITE_STATED and text.get("goal_lookup"):
        step = {"call": name, "arguments": {**arguments, "goal_id": GOAL_ID_FROM_KNOWN}, "from": "request"}
        return {"steps": [step], "reply": "result", "needs": [NEEDS_QUESTS, NEEDS_GOALS], "scoped": True}
    if prop in (READ, WRITE_STATED) and "quest_id" in (spec.context_args or {}):
        if prop == READ:        # no quest named: one read per quest the person has, as current_goals does
            step = {"call": name, "arguments": {"quest_id": QUEST_IDS_FOR_READ, **arguments}, "from": "request"}
            return {"steps": [step], "repeat": True, "reply": "say", "needs": [NEEDS_QUESTS], "scoped": True}
        step = {"call": name, "arguments": {"quest_id": QUEST_ID_FROM_KNOWN, **arguments}, "from": "request"}
        return {"steps": [step], "reply": "result", "needs": [NEEDS_QUESTS], "scoped": True}
    return {"steps": [{"call": name, "arguments": dict(arguments), "from": "request"}], "reply": "result", "scoped": False}


def entry_for_tool(name: str, spec: Any, text: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    """One tool's entry. ``text`` is its catalog row (``operation_catalog.TEXT``)."""
    text = TEXT.get(name, {}) if text is None else text
    declared = property_of(name, spec)
    prop = declared["property"]
    arguments = request_arguments(spec, text, prop)
    made = steps_for(name, spec, prop, arguments, text)
    parameters = {key: description for key, description in arguments.items()}
    return {
        "name": name, "tools": [name], "property": prop, "reason": declared["reason"],
        "when": text.get("when") or first_sentence(spec.description),
        "examples": list(text.get("examples") or ()),
        "call": call_text(name, prop, arguments, made["scoped"]),
        "parameters": parameters,
        "response": first_sentence(spec.description, 150),
        "read_only": prop == READ,
        "steps": made["steps"], "reply": text.get("reply") or made["reply"],
        **({"template": text["template"]} if text.get("template") else {}),
        **({"repeat": True} if made.get("repeat") or text.get("repeat") else {}),
        **({"needs": list(made.get("needs") or text.get("needs") or ())} if made.get("needs") or text.get("needs") else {}),
    }


def generated_entries(skip: Optional[Mapping[str, Any]] = None) -> List[Dict[str, Any]]:
    """The entry of every standard tool in registry order, except the names in ``skip`` (tools whose entry is hand-declared)."""
    skip = skip or {}
    return [entry_for_tool(name, spec) for name, spec in standard_specs().items() if name not in skip]


def contradictions(operations: List[Mapping[str, Any]], specs: Mapping[str, Any]) -> List[str]:
    """What an entry's declared property says that its tools' specs contradict: a read that uses a mutating tool, a mutating tool whose own entry says
    ``read``, a non-read that is not carried out routes to nothing, or a direct entry with no request-filled step. Empty when the catalog is consistent."""
    problems: List[str] = []
    for operation in operations:
        name, prop = str(operation.get("name", "")), str(operation.get("property", ""))
        tools = list(operation.get("tools") or ())
        mutating = [tool for tool in tools if tool in specs and specs[tool].mutates]
        if prop == READ and mutating:
            problems.append(f"{name} is a read but uses {mutating}, which change something")
        if prop == READ and operation.get("read_only") is not True:
            problems.append(f"{name} is a read but is not read_only")
        if prop != READ and operation.get("read_only") is True:
            problems.append(f"{name} is {prop} but is read_only")
        if prop in (ASK_FIRST, COMPOSED):
            if [step.get("call") for step in operation.get("steps") or ()] != [route_call(name)]:
                problems.append(f"{name} is {prop} but is not routed to the Mind")
        elif not any(step.get("from", "request") == "request" for step in operation.get("steps") or ()):
            problems.append(f"{name} is {prop} but has no step the request fills")
        if prop == WRITE_STATED and not mutating and not set(tools) & set(NOT_A_READ_THOUGH_UNMUTATING):
            problems.append(f"{name} is write_stated but none of its tools changes anything")
    return problems


def is_direct(operation: Mapping[str, Any]) -> bool:
    """Whether the direct path may carry the entry out: a read or a stated write."""
    return str(operation.get("property", "")) in (READ, WRITE_STATED)

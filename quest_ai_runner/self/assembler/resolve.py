"""Selection by name: turn ``(solution_id, name)`` into the implementation the code declares.

    cls = resolve("call-a-vendors-model", "gemini")                    # an explicit name
    cls = resolve("delegate-work-to-agent-sessions", overrides=cfg.selections)   # a per-solution override dict, else the default
    cls = resolve("search-the-web")                            # the project default

Every implementation is declared beside its code with ``@implementation("<solution id>", "<name>")`` (``esoi``), and
the ``implementations.csv`` of the folder that holds the code lists the same implementations with the file of each, so there is no table to keep in step.
This module is the library's thin entry point over ``esoi.runtime`` under the scope ``quest_ai_runner``: a consumer that
also uses esoi for its own solutions (the same ids can appear in two projects) never meets ours.

Which implementation runs is one cascade, innermost first: the explicit ``name`` or ``overrides[solution_id]``, an
``esoi.override(...)`` block, ``ESOI_SELECT_QUEST_AI_RUNNER_<SOLUTION_ID>`` (or the plain ``ESOI_SELECT_<SOLUTION_ID>``),
``[selection]`` in ``esoi.toml``, and the project default: the solution's ``selected`` in the ``solutions.csv`` of the records tree, written
once (an installed copy, which ships without those records, reads ``esoi_selection.json``, written by
``esoi select --snapshot quest_ai_runner/esoi_selection.json``). An unknown solution or name raises ``ValueError`` listing
the choices, so a typo in config fails loudly instead of falling through an ``else``. Implementations are imported lazily,
from the file their record names, so ``core`` never imports an adapter at import time and an optional dependency is only
needed when its implementation is chosen.

The only environment read here is esoi's own ``ESOI_SELECT_`` family; the other names (``QAR_MODEL_BACKEND`` and the
rest) are decided by the config layer and passed in. ``register`` adds an implementation of the consumer's own at run
time, so a new implementation is a data change, not an edit to a call site.
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List, Mapping, Optional, Tuple

from esoi import selection

SCOPE = "quest_ai_runner"

CONFIG_REFS: Dict[Tuple[str, str], str] = {}   # run-time registrations that name a config class: (solution, name) -> "module:Attr"


# Names a lane's own configuration (``[selections]`` in a ``qar.toml``, ``ESOI_SELECT_*``) may still carry from before the hub's arm names were taken.
ARM_ALIASES = {("delegate-work-to-agent-sessions", "subprocess"): "subprocess_goal_runner",
               ("delegate-work-to-agent-sessions", "stream_json"): "stream_json_goal_runner"}


def asked_name(solution_id: str, name: Optional[str], overrides: Optional[Mapping[str, str]]) -> Optional[str]:
    """The name the caller asks for: the explicit one, else the override for this solution, else none (an old arm name is its hub name)."""
    asked = name or (overrides or {}).get(solution_id) or None
    return ARM_ALIASES.get((solution_id, asked.strip().lower()), asked) if asked else asked


def explain_unknown_solution(solution_id: str, error: ValueError) -> ValueError:
    """``error`` unchanged when the solution exists. For a solution id nothing declares, esoi says ``choices: none``; say instead which
    solutions can be chosen (its own message for a call with no name lists them), so a typo in the id points at the right one."""
    if selection.names(solution_id, scope=SCOPE) or "choices: none" not in str(error):
        return error
    try:
        selection.choose(solution_id, scope=SCOPE)
    except selection.SelectionError as listing:
        text = str(listing)
        marker = "solutions that have implementations: "
        if marker in text:
            return selection.SelectionError(f"unknown solution {solution_id!r}; {marker}{text.split(marker, 1)[1]}")
    return error


def hub_names(solution_id: str) -> List[str]:
    """The arm names the hub declares for ``solution_id``; none for a solution the hub does not know."""
    import hubofhubs.api as hub
    try:
        return list(hub.names(solution_id))
    except Exception:  # noqa: BLE001 - the hub raises its own error type for an unknown solution
        return []


def in_hub(solution_id: str, name: Optional[str] = None) -> bool:
    """True when this scope declares nothing for ``solution_id`` (or ``name``) and the hub declares it: the hub's arm is used as it is."""
    if selection.names(solution_id, scope=SCOPE) and (name is None or name.strip().lower() in selection.names(solution_id, scope=SCOPE)):
        return False
    return name is None and bool(hub_names(solution_id)) or bool(name) and name.strip().lower() in hub_names(solution_id)


def default_name(solution_id: str) -> str:
    """The implementation used when nothing asks for another."""
    try:
        return selection.choose(solution_id, scope=SCOPE).name
    except ValueError as error:
        return hub_default(solution_id, error)


def hub_default(solution_id: str, error: ValueError) -> str:
    """The hub's default arm of ``solution_id`` when this scope selects none; ``error`` (made readable) when the hub has none either."""
    if hub_names(solution_id):
        import hubofhubs.api as hub
        try:
            return hub.choice(solution_id).name
        except ValueError:
            pass
    raise explain_unknown_solution(solution_id, error) from error


def names(solution_id: str) -> List[str]:
    """Every selectable implementation name for a solution, sorted: this scope's, else the hub's own arms of that solution."""
    return sorted(set(selection.names(solution_id, scope=SCOPE)) | set(hub_names(solution_id)))


def chosen_name(solution_id: str, name: Optional[str] = None, overrides: Optional[Mapping[str, str]] = None) -> str:
    """The implementation name that ``resolve`` would use (explicit, then override, then default)."""
    asked = asked_name(solution_id, name, overrides)
    if asked and in_hub(solution_id, asked):
        return asked.strip().lower()
    try:
        return selection.choose(solution_id, asked, scope=SCOPE).name
    except ValueError as error:
        return hub_default(solution_id, error)


def resolve(solution_id: str, name: Optional[str] = None, *, overrides: Optional[Mapping[str, str]] = None) -> Any:
    """The class or factory for the chosen implementation of ``solution_id`` (not an instance). An arm this scope does not declare is the hub's."""
    asked = asked_name(solution_id, name, overrides)
    if not asked and not selection.names(solution_id, scope=SCOPE) is None:
        try:
            selection.choose(solution_id, scope=SCOPE)
        except ValueError as error:
            asked = hub_default(solution_id, error)
    if asked and in_hub(solution_id, asked):
        import hubofhubs.api as hub
        return hub.resolve(solution_id, asked)
    try:
        return selection.resolve(solution_id, asked, scope=SCOPE)
    except ValueError as error:
        raise explain_unknown_solution(solution_id, error) from error


def resolve_config(solution_id: str, name: Optional[str] = None, *, overrides: Optional[Mapping[str, str]] = None) -> Any:
    """The config dataclass the chosen implementation is built from, or ``None`` when it takes none."""
    picked = chosen_name(solution_id, name, overrides)
    ref = CONFIG_REFS.get((solution_id, picked))
    if ref:
        module, _, attr = ref.partition(":")
        return getattr(importlib.import_module(module), attr)
    return getattr(resolve(solution_id, picked), "config_class", None)


def register(solution_id: str, name: str, target: str, *, config: Optional[str] = None) -> None:
    """Add an implementation (``"pkg.module:Attr"``) of the consumer's own to a solution of this library, replacing the
    library's under the same name if there is one. To make it the default, name it in a ``selections`` entry,
    ``ESOI_SELECT_`` or ``[selection]`` in ``esoi.toml``."""
    selection.register(solution_id, name, target, scope=SCOPE, replace=True)
    if config:
        CONFIG_REFS[(solution_id, name.strip().lower())] = config

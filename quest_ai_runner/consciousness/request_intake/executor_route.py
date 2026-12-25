"""Whether a queued task goes to the worker before anything is decided: a choice the person made when they created it needs no model call to rediscover.

A mixin of ``TaskExecutor`` (see ``executor.py``): methods only, state lives on the instance.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple


class RouteMixin:
    """The goal a task's run is handed to the worker with at once."""

    _WORK_TYPE_LABELS = {"web_search": "web search", "quest_ops": "Quest operations",
                         "quest_docs_ops": "Quest docs operations"}
    # The task's classified kind of work (``capability``, set once by quest-backend when the task is made) names the
    # work when the task lists no ``work_types``. A label only: it never skips the planner on its own, and "none"
    # (generic deep work) adds nothing.
    _CAPABILITY_LABELS = {"web": "web search", "corpus": "the team's own docs and data", "code": "code"}

    @classmethod
    def _declared_route(cls, task: Optional[Dict[str, Any]]) -> Tuple[bool, List[str]]:
        """``(known, work type labels)`` from what the task itself declares. A task is "known" when
        the person chose an environment (``env_id``), listed its work types (``work_types``, any
        mix of web_search, quest_ops, quest_docs_ops, code), wrote what done means (``done_when``),
        or quest-backend routed it to the team's environment (``route == "env"``, stamped when a
        person's task sits on a team with a live runner). The planner would only rediscover that."""
        task = task if isinstance(task, dict) else {}
        raw = task.get("work_types")
        types = [str(t) for t in raw if isinstance(t, str) and t] if isinstance(raw, (list, tuple)) else []
        labels = [cls._WORK_TYPE_LABELS.get(t, t.replace("_", " ")) for t in types]
        if not labels and cls._CAPABILITY_LABELS.get(str(task.get("capability") or "")):
            labels = [cls._CAPABILITY_LABELS[str(task["capability"])]]
        declared = bool(types or task.get("env_id") or str(task.get("done_when") or "").strip()
                        or task.get("route") == "env")
        return declared, labels

    def _direct_deep_goal(self, ask: str, task: Optional[Dict[str, Any]] = None) -> str:
        """The goal to hand the worker at once, or "". That is when the lane sends queued tasks straight to the worker (``task_direct_deep``), or when the
        task already declares its environment or work types (``_declared_route``). The person's own "done when" is the goal the run is checked
        against (the ask stays the brief); without one, the whole ask is the goal, never cut at a fixed length, which dropped its "done when"."""
        cfg = self._services.config
        known, labels = self._declared_route(task)
        enabled = getattr(cfg, "task_direct_deep", False) is True
        if not (enabled or (known and getattr(cfg, "task_route_declared", True) is not False)):
            return ""
        done_when = " ".join(str((task or {}).get("done_when") or "").split()) if isinstance(task, dict) else ""
        goal = done_when or " ".join((ask or "").split())
        if not goal:
            return ""
        prefix = "Complete this task"
        if labels:
            prefix += " (work: " + ", ".join(labels) + ")"
        return prefix + ": " + goal

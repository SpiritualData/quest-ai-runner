"""What the recorded solutions say about a goal, added to its worker's brief.

Role: where the folder holds ESOI records, the worker is told what each solution the goal concerns already holds, so it is used or extended and nothing is built
twice; where none does, one of the person's other projects may hold it. The solutions named are kept, so the request is related to them in Quest."""
from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple

from quest_ai_runner.intelligence.critical_thinking.esoi_application import solution_consideration
from quest_ai_runner.intelligence.higher_mind.objectives import local_solutions


def records_brief(request: str, goal: str, folder: Optional[str], services: Any, *, status: Optional[Callable[[str], None]] = None,
                  path: str = "") -> Tuple[str, List[str]]:
    """``(the text to add to the brief, the ids of the solutions the goal concerns)``. ``request`` is the person's own request, so a task taken up again is
    asked about it and answered from what was kept (``path``). Never raises."""
    config, provider, found = services.config, services.provider, []
    considered = solution_consideration.brief_block(f"{request}\n{goal}", folder, provider, status=status, on_specs=found.extend,
                                                    kept=getattr(config, "kept_outputs", None), path=path)
    elsewhere = ""
    source = getattr(config, "local_solutions", None)
    if not found and source is not None:
        elsewhere = local_solutions.brief_block(local_solutions.local_solution(request, source, solution_consideration.ask_for(provider)))
    # A worker in a folder with no records of its own can still have to choose between designs, so it is told how; a run with no folder writes no design.
    return elsewhere + (considered or (solution_consideration.DECISIONS if folder else "")), list(dict.fromkeys(found))

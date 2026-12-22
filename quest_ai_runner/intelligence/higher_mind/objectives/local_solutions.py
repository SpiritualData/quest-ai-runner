"""Choosing one of the person's own local solutions for a request: what already exists in their projects comes before anything new is proposed.

A project's specifications stay in its files; Quest holds a read-only index of each project's solutions and ranks them for a request (``GET /api/intents/local-solutions``), so only a short list ever
leaves it. One fast call then says which of the list the request is for, or that none is. ``source`` is that ranked read, given by the host (``OrchestratorConfig.local_solutions``): a Quest client's for a
lane, the server's own for the app. No source, an empty list or a failed call is "none", never a failed turn."""
from __future__ import annotations

import json
import logging
from typing import Any, Callable, List, Mapping, Optional

log = logging.getLogger("quest-ai-runner.local-solutions")
REQUEST_CHARS = 2000
CHOOSE = """A person's projects already hold the solutions below. Say which one this request is for, so it is used or extended and nothing is built twice.

REQUEST: {request}

SOLUTIONS:
{lines}

A solution fits only when doing what the request asks IS doing what the solution is for. Sharing a word or a topic is not enough, and most everyday requests fit none.
Reply with JSON only: {{"number": <the number of the one that fits, or 0 for none>}}"""


def chosen(reply: str, candidates: List[Mapping[str, Any]]) -> Optional[Mapping[str, Any]]:
    try:
        number = json.loads(reply[reply.index("{"):reply.rindex("}") + 1]).get("number")
    except (ValueError, AttributeError):
        return None
    return candidates[number - 1] if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= len(candidates) else None


def local_solution(request: str, source: Optional[Callable[[str], List[Mapping[str, Any]]]], ask: Optional[Callable[[str], str]]) -> Optional[Mapping[str, Any]]:
    """The one local solution the request is for (as ``local-solutions`` returns it), or None. With no candidates no model is called."""
    words = " ".join(str(request or "").split())[:REQUEST_CHARS]
    if source is None or ask is None or not words:
        return None
    try:
        candidates = list(source(words) or [])
        if not candidates:
            return None
        lines = "\n".join(f"{n}. {c.get('name')} (project {c.get('projectName') or c.get('projectId')}): {c.get('purpose') or ''}" for n, c in enumerate(candidates, 1))
        return chosen(ask(CHOOSE.format(request=words, lines=lines)) or "", candidates)
    except Exception as error:  # noqa: BLE001 -- a failed look is "none", never a failed turn
        log.warning("local solutions not looked up: %s: %s", type(error).__name__, str(error)[:200])
        return None


def sentence(found: Mapping[str, Any]) -> str:
    """What is said of it to whoever writes the reply or does the work."""
    read = str(found.get("readAt") or "")[:10]
    return (f"{found.get('name')} ({found.get('solutionId')}), in their project {found.get('projectName') or found.get('projectId')}: {found.get('purpose') or 'no purpose written'}"
            + (f" Its metric is {found['metricId']}." if found.get("metricId") else "") + (f" Its files are at {found['home']}." if found.get("home") else "") + (f" Read from the project on {read}." if read else ""))


def brief_block(found: Optional[Mapping[str, Any]]) -> str:
    """The lines for a worker's brief when the work is for a solution of another of the person's projects; "" for none."""
    if not found:
        return ""
    return ("\n\n## A solution of the person's own that this work is for\n" + sentence(found) + "\nUse it or extend it in its own project instead of building another. Its full record is in that "
            "project's files; if you cannot open them from here, say so and name it.\n")

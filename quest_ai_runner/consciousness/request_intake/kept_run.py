"""A long run from a terminal or a channel is kept in Quest as an AI task that has already ended, so that it can be found again on a phone or another computer.

Role: the host edge, after a turn whose worker ran. Which run is kept is decided by facts, with no model call: it ended short of its goal, took longer than
``LONG_SECONDS`` or changed a file in the worker's folder. Quest stores it as done or incomplete, never as waiting, so no runner starts it a second time.
An older Quest does not know the call, and nothing happens."""
from __future__ import annotations

import logging
import os
import socket
import threading
from typing import Any, Callable, Dict, Optional, Sequence

log = logging.getLogger("quest_ai_runner")

PATH = "/api/assistant-tasks/ran"
LONG_SECONDS = 120.0
#: Files looked at before the search for a change gives up: a whole home folder is not walked through.
FILES_LOOKED_AT = 20000
SKIPPED_FOLDERS = frozenset({"node_modules", "__pycache__", "venv"})
TEXT_CHARS = 8000
CALL_SECONDS = 10.0


def a_file_changed(folder: str, since: float) -> bool:  # standards-waive: logic-in-its-layer only decides what Quest keeps
    """Whether a file under ``folder`` was written after ``since``. Hidden folders and installed packages are left out."""
    if not folder:
        return False
    looked = 0
    for path, folders, files in os.walk(os.path.expanduser(folder)):
        folders[:] = [name for name in folders if name not in SKIPPED_FOLDERS and not name.startswith(".")]
        for name in files:
            looked += 1
            if looked > FILES_LOOKED_AT:
                return False
            try:
                if os.stat(os.path.join(path, name)).st_mtime > since:
                    return True
            except OSError:
                continue
    return False


def record_of(words: str, results: Sequence[Any], session_id: str, folder: str, started: float, ended: float) -> Optional[Dict[str, Any]]:
    """What Quest is told of a turn's runs, or None where they are not worth keeping. ``started`` and ``ended`` are epoch seconds."""
    ran = [result for result in results if not getattr(result, "launch_failed", False) and not getattr(result, "deferred", False)]
    if not ran or not session_id or not words.strip():
        return None
    done = bool(getattr(ran[-1], "met", False))
    if done and ended - started <= LONG_SECONDS and not a_file_changed(folder, started):
        return None
    said = "\n\n".join(str(result.output or result.error or "") for result in ran).strip()
    return {"session_id": session_id[:120], "text": words.strip()[:TEXT_CHARS], "result": said[-TEXT_CHARS:], "ended": "done" if done else "incomplete",
            "ran_on": socket.gethostname()[:80]}


def send(client_factory: Callable[[], Any], record: Dict[str, Any]) -> None:
    """One call to Quest. Never raises: a run that could not be kept is still shown where it ran."""
    try:
        client_factory().send_request("POST", PATH, body=record, timeout_override=CALL_SECONDS)
    except Exception as error:      # noqa: BLE001  an older Quest answers 404 or 405
        log.info("This run was not kept in Quest: %s", error)


def keep(client_factory: Optional[Callable[[], Any]], record: Optional[Dict[str, Any]]) -> Optional[threading.Thread]:
    """Send ``record`` beside the screen, on a thread the process waits for, so that quitting at once does not lose it."""
    if client_factory is None or record is None:
        return None
    thread = threading.Thread(target=send, args=(client_factory, record), name="keep-run")
    thread.start()
    return thread

"""``FilePathwayLog``: the runner lane's pathway log, one JSON-lines file per scope.

Role: the file arm of ``PathwayLog``. Layout ``<directory>/<sha1(scope)[:16]>.jsonl``, one entry per line carrying a stored ``at`` timestamp; the newest
``KEEP_NEWEST`` entries are kept; a write is atomic (tempfile, ``match_umask``, ``os.replace``). ``age_days`` is computed when an entry is loaded. Every
method swallows storage errors: a failing disk loads nothing and records nothing, and never reaches a turn.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping

from esoi import implementation
from hubofhubs.api import match_umask

log = logging.getLogger("quest_ai_runner.pathways")

#: The newest entries kept per scope.
KEEP_NEWEST = 300


def parse_stamp(stamp: Any) -> datetime:
    when = datetime.fromisoformat(str(stamp))
    return when if when.tzinfo else when.replace(tzinfo=timezone.utc)


@implementation("neural-pathways", "file")
class FilePathwayLog:
    """One JSON-lines file per scope key hash under a directory."""

    def __init__(self, directory: str):
        self.directory = directory

    def path_for(self, scope: str) -> str:
        return os.path.join(self.directory, hashlib.sha1(str(scope).encode("utf-8")).hexdigest()[:16] + ".jsonl")

    def read_lines(self, scope: str) -> List[Dict[str, Any]]:
        entries: List[Dict[str, Any]] = []
        with open(self.path_for(scope), "r", encoding="utf-8") as handle:
            for line in handle:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if isinstance(entry, dict) and entry.get("request") and entry.get("at"):
                    entries.append(entry)
        return entries

    def load(self, scope: str) -> List[Mapping[str, Any]]:
        try:
            now = datetime.now(timezone.utc)
            loaded: List[Mapping[str, Any]] = []
            for entry in self.read_lines(scope)[-KEEP_NEWEST:]:
                try:
                    age = max((now - parse_stamp(entry["at"])).total_seconds() / 86400.0, 0.0)
                except (ValueError, TypeError):
                    continue
                loaded.append({"request": entry["request"], "steps": list(entry.get("steps") or []), "met": bool(entry.get("met")),
                               "age_days": age, "scope_tags": list(entry.get("scope_tags") or [])})
            return loaded
        except FileNotFoundError:
            return []
        except Exception:  # noqa: BLE001 -- a pathway log never breaks a turn
            log.debug("pathway log load failed", exc_info=True)
            return []

    def record(self, scope: str, entry: Mapping[str, Any]) -> None:
        try:
            os.makedirs(self.directory, exist_ok=True)
            try:
                kept = self.read_lines(scope)
            except FileNotFoundError:
                kept = []
            kept.append({"request": str(entry.get("request") or ""), "steps": list(entry.get("steps") or []), "met": bool(entry.get("met")),
                         "at": datetime.now(timezone.utc).isoformat(), "scope_tags": list(entry.get("scope_tags") or [])})
            kept = kept[-KEEP_NEWEST:]
            fd, tmp = tempfile.mkstemp(dir=self.directory, suffix=".tmp")
            try:
                match_umask(fd)  # mkstemp makes 0600; another account sharing the corpus must read it
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    for item in kept:
                        handle.write(json.dumps(item, default=str) + "\n")
                os.replace(tmp, self.path_for(scope))
            except Exception:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
                raise
        except Exception:  # noqa: BLE001 -- a pathway log never breaks a turn
            log.debug("pathway log record failed", exc_info=True)

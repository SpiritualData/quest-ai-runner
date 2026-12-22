"""Each local project under its owner's intent in Quest: what Quest is told about a project, and which projects it does not know yet.

A project's specifications stay in its own files, beside what they describe. Quest is given two things: which intent the project serves (the intent's own ``repoId``), and a read-only index
of its solutions with the version it was read from, so a request can name one while this machine is off. The index is read with the esoi library and replaced whole; an unchanged version
only moves its date. Nothing is written unless the caller says so (``push``)."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence

SOLUTIONS_MAX = 600
NAME_CHARS, PURPOSE_CHARS = 200, 400


def home_of(root: Path) -> str:
    """The repository's address as a person opens it, with no credential in it; "" for a folder with none. Never a path on this machine."""
    try:
        told = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001 - no git is not an error
        return ""
    ssh = re.match(r"^(?:ssh://)?[^@/]+@([^:/]+)[:/](.+)$", told)
    url = f"https://{ssh.group(1)}/{ssh.group(2)}" if ssh else re.sub(r"^(https?://)[^@/]+@", r"\1", told)
    return re.sub(r"\.git$", "", url) if url.startswith("http") else ""


def project_index(root: Any) -> Optional[Dict[str, Any]]:
    """What Quest is told about the project at ``root`` (a folder with an ``esoi.toml``); None when its top intent has no id."""
    from esoi import config as esoi_config, read_tree, spec_index
    from esoi.structure.intent_registry.tables import read_csv
    base = Path(root).expanduser().resolve()
    top = next(iter(read_csv(base / "esoi" / "intent.csv")), {})
    project_id = str(top.get("intent_id") or "").strip()
    if not project_id:
        return None
    index = spec_index.build(esoi_config.load(base))
    metric_of = {str(row.get("solution_id")): str(row.get("authoritative_metric_id") or "").strip() for row in read_tree(base, "solutions.csv")}
    solutions = [{"id": e["id"], "name": str(e.get("title") or e["id"])[:NAME_CHARS], "purpose": " ".join(str(e.get("purpose") or "").split())[:PURPOSE_CHARS], "intent": str(e.get("intent") or ""),
                  "metricId": metric_of.get(e["id"], "")} for e in index["entries"] if e.get("kind") == "solution"]
    return {"projectId": project_id, "home": home_of(base), "version": str(index["digest"]), "solutions": solutions[:SOLUTIONS_MAX],
            "name": str(top.get("name") or project_id), "serves": str(top.get("implements") or "").strip()}


def slug(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")


def project_links(indexes: Sequence[Mapping[str, Any]], intents: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """For each project, how it stands with the owner's intents in Quest: ``linked`` (an intent carries its id), ``one_candidate`` (one intent of the same name, not taken by another project:
    proposed, never linked by itself) or ``unlinked``."""
    by_project = {str(i["repoId"]): i for i in intents if i.get("repoId")}
    out = []
    for index in indexes:
        row = {"project_id": index["projectId"], "serves": index.get("serves") or "", "solutions": len(index["solutions"]), "state": "unlinked", "intent_id": "", "intent_name": ""}
        named = [i for i in intents if not i.get("repoId") and slug(i.get("name")) in (slug(index["projectId"]), slug(index.get("name")))]
        found = by_project.get(index["projectId"]) or (named[0] if len(named) == 1 else None)
        if found:
            row.update(state="linked" if found.get("repoId") else "one_candidate", intent_id=str(found.get("intentId") or ""), intent_name=str(found.get("name") or ""))
        out.append(row)
    return out


def push(client: Any, intent_id: str, index: Mapping[str, Any]) -> Any:
    """Link the project to ``intent_id`` and send its index; the client's own ``WriteResult``."""
    return client.put_project_index(intent_id, {name: index[name] for name in ("projectId", "home", "version", "solutions")})

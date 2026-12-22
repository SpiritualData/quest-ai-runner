"""Choices between designs, kept so what happened can correct them (the hub's Choose approaches by likelihood, over this lane's models).

Two raters of different tiers read each candidate; the hub gates, rates and chooses. The question, the facts, every rating and the choice are kept as one JSON file. When the design has run,
the metric of the solution it was for says whether it did what it was chosen for, and ``record_outcome`` writes that beside the choice. The next choice reads those outcomes, so a level of
likelihood that promised too much is believed less. One file each on this machine, under ``~/.quest-ai-runner/decisions``."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from hubofhubs.api import ForecastChoice

RATER_TIERS = ("balanced", "fast")


def directory() -> Path:
    return Path.home() / ".quest-ai-runner" / "decisions"


def kept(folder: Path) -> List[Dict[str, Any]]:
    out = []
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return out


def outcomes_by_level(rows: Sequence[Mapping[str, Any]]) -> Dict[str, List[int]]:
    """``{level: [fulfilled, tried]}`` of the choices whose outcome is recorded, by the level the chosen design reached."""
    out: Dict[str, List[int]] = {}
    for row in rows:
        ranked = (row.get("answer") or {}).get("ranked") or []
        if ranked and isinstance(row.get("fulfilled"), bool):
            count = out.setdefault(str(float(ranked[0]["level"])), [0, 0])
            count[0] += row["fulfilled"]
            count[1] += 1
    return out


def decide(decision: Mapping[str, Any], raters: Sequence[Callable[[str], str]], folder: Optional[Path] = None) -> Dict[str, Any]:
    """The hub's answer with the ``id`` it is kept under."""
    folder = folder or directory()
    asked = dict(decision, outcomes=outcomes_by_level(kept(folder)))
    answer = ForecastChoice(raters).choose(asked)
    now = datetime.now(timezone.utc)
    ident = now.strftime("%Y%m%d-") + hashlib.sha256(json.dumps([dict(decision), now.isoformat()], sort_keys=True, default=str).encode("utf-8")).hexdigest()[:8]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{ident}.json").write_text(json.dumps({"id": ident, "at": now.isoformat(timespec="seconds"), "decision": dict(decision), "answer": answer, "fulfilled": None}, indent=1, ensure_ascii=False),
                                          encoding="utf-8")
    return dict(answer, id=ident)


def record_outcome(ident: str, fulfilled: bool, folder: Optional[Path] = None) -> bool:
    path = (folder or directory()) / f"{Path(ident).name}.json"
    if not path.is_file():
        return False
    row = json.loads(path.read_text(encoding="utf-8"))
    row.update(fulfilled=bool(fulfilled), outcome_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    path.write_text(json.dumps(row, indent=1, ensure_ascii=False), encoding="utf-8")
    return True


def in_words(answer: Mapping[str, Any]) -> str:
    """The answer as a person reads it: the choice, how it was settled, each candidate with its likelihood and reasons, and what was ruled out."""
    lines = []
    if answer.get("chosen"):
        how = {"tied": " It is a tie: nothing separates the best few but trying them, so prefer the one that is easier to undo.",
               "head to head": " The ratings were close, and put side by side it brings about more of the ideals."}.get(str(answer.get("settled_by")), "")
        lines.append(f"Chosen: {answer['chosen']}.{how}")
    else:
        lines.append("No design was chosen: none could be rated, or each breaks a settled rule.")
    for row in answer.get("ranked") or []:
        won = f"; {row['ideals_won']} ideal(s) won side by side" if "ideals_won" in row else ""
        lines.append(f"- {row['name']}: likelihood {row['likelihood']:.2f} ({row['basis']}){won}" + (f"; the raters dispute {', '.join(row['disputed'])}" if row.get("disputed") else ""))
        lines += [f"    {area}: {said['level']}. {said['reason']}" for area, all_said in row["parts"].items() for said in all_said]
    lines += [f"- Ruled out, {row['name']}: breaks \"{b['rule']}\". {b.get('why') or ''}".rstrip() for row in answer.get("out") or [] for b in row["breaks"]]
    lines += [f"- Not rated: {name}" for name in answer.get("unrated") or []]
    return "\n".join(lines + ([f"Kept as {answer['id']}. When the design has run: quest-ai-runner decide --outcome {answer['id']}=yes (or no)."] if answer.get("id") else []))

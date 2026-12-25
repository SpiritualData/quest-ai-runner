"""How a finished run ended, from its own results: the facts a terminal report and a result event carry.

Role: only what is known is present; what is not reported is never turned into 0. Read by the report of a task and by the relay of a run's ticks."""
from __future__ import annotations

import math
import re
from typing import Any, Dict, Iterable, List, Optional


MAX_OUTSIDE, LEFT_CHARS = 10, 300
CODE = re.compile(r"^[A-Za-z0-9_.\-]{1,48}(?::[A-Za-z0-9_.\-]{1,48})?$")
HARD_LIMIT_REASONS = {"spend": "ceiling_spend", "time": "ceiling_time"}
CLAUDE_USAGE_FIELDS = (("input", "input_tokens"), ("cache_write", "cache_creation_input_tokens"), ("cache_read", "cache_read_input_tokens"), ("output", "output_tokens"))


def amount(value: Any) -> Optional[float]:  # standards-waive: logic-in-its-layer reads the result fields Quest stores
    """A finite number not below zero, or None: what is not reported is never turned into 0."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        return None
    return float(value)


def stop_decision_of(end_reason: str, left: str = "") -> Optional[Dict[str, Any]]:
    """The hub's own decision to stop, as Quest stores it, read from how the run ended; None when the end reason names no decision (a finished run, a
    cancel, a soft-limit wrap-up that does not say which ceiling)."""
    head, _, tail = str(end_reason or "").partition(":")
    # ``resume_stopped``: the hub's own iteration was refused; ``unmet_stopped``: the goal is not met and its rounds stopped on a budget or a blocker (the answer check gave up)
    reason = tail if head in ("resume_stopped", "unmet_stopped") else HARD_LIMIT_REASONS.get(tail) if head == "stopped_at_hard_limit" else ""
    if not reason or not CODE.match(reason):
        return None
    out: Dict[str, Any] = {"continue": False, "reason": reason}
    if left:
        out["left"] = left[:LEFT_CHARS]
    return out


def end_facts(results: Iterable[Any]) -> Dict[str, Any]:
    """How a run ended, from its deep results, for the terminal report of a task and the result event of a chat turn. Only what is known is present:
    ``end_reason``, ``resume_handle`` (only for a run that did not finish and is not parked on a person's answer), ``spend_usd``, ``elapsed_seconds``,
    ``ceiling_usd`` and ``ceiling_seconds`` (set by ``RunFacts.finish``), ``outside_folder``, ``tier_raised``, ``left`` and ``stop_decision``."""
    done = [r for r in results or [] if r is not None]
    if not done:
        return {}
    out: Dict[str, Any] = {}
    reason = next((str(getattr(r, "end_reason", "") or "") for r in reversed(done) if getattr(r, "end_reason", "")), "")
    if reason and CODE.match(reason):
        out["end_reason"] = reason
    unfinished = [r for r in done if not getattr(r, "met", False)]
    if unfinished and not any(getattr(r, "decision_id", None) for r in done):
        handle = next((str(getattr(r, "resume_handle", None) or getattr(r, "session_id", None) or "") for r in reversed(done)
                       if (getattr(r, "resume_handle", None) or getattr(r, "session_id", None))), "")
        if handle:
            out["resume_handle"] = handle
    spent = [v for v in (amount(getattr(r, "spend_usd", None)) for r in done) if v is not None]
    if not spent:
        spent = [v for v in (amount(getattr(r, "cost_usd", None)) for r in done) if v]       # a reported 0.0 default says nothing
    if spent:
        out["spend_usd"] = round(sum(spent), 6)
    elapsed = [v for v in (amount(getattr(r, "elapsed_seconds", None)) for r in done) if v is not None]
    if elapsed:
        out["elapsed_seconds"] = round(max(elapsed), 3)
    for key in ("ceiling_usd", "ceiling_seconds"):
        value = next((v for v in (amount(getattr(r, key, None)) for r in done) if v is not None), None)
        if value is not None:
            out[key] = value
    outside: List[str] = []
    for r in done:
        for item in getattr(r, "outside_folder", None) or []:
            line = " ".join(str(item).split())[:200]
            if line and line not in outside and len(outside) < MAX_OUTSIDE:
                outside.append(line)
    if outside:
        out["outside_folder"] = outside
    raised = [" ".join(str(move.get("tier_reason") or move.get("reason") or "").split())[:LEFT_CHARS]
              for r in done for move in getattr(r, "tier_raises", None) or []]
    if raised:
        out["tier_raised"] = raised
    left = ""
    for r in unfinished:
        left = " ".join(str(getattr(r, "verdict_next_action", "") or getattr(r, "verdict_reason", "") or "").split())[:LEFT_CHARS]
        if left:
            break
    if left:
        out["left"] = left
    decision = stop_decision_of(out.get("end_reason", ""), left)
    if decision:
        out["stop_decision"] = decision
    usage = usage_facts(None, done)
    if usage:
        out["usage"] = usage
    return out


def count(value: Any) -> int:
    """A token figure: a whole number not below zero; anything else is 0."""
    return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0 else 0


def usage_facts(turn: Any, results: Iterable[Any]) -> Optional[Dict[str, Any]]:
    """The tokens of a finished run in two kinds, for ``result_data['usage']``: ``claude_code`` (the deep Claude Code session(s): ``input``, ``cache_write``,
    ``cache_read``, ``output``, ``calls``, put on the results by ``RunFacts.finish``) and ``qar_llm`` (the runner's own planner, answer and check calls: ``input``,
    ``output``, ``calls``, from the turn result), with ``total_tokens`` their sum, the cache read counted as reported. A kind the run does not know is left out;
    None when neither is known."""
    out: Dict[str, Any] = {}
    parts = [getattr(r, "claude_code_usage", None) for r in results or [] if r is not None]
    parts = [p for p in parts if isinstance(p, dict)]
    if parts:
        out["claude_code"] = {key: sum(count(p.get(key)) for p in parts) for key in ("input", "cache_write", "cache_read", "output", "calls")}
    own = {"input": count(getattr(turn, "tokens_in", 0)), "output": count(getattr(turn, "tokens_out", 0)), "calls": count(getattr(turn, "llm_calls", 0))}
    if any(own.values()):
        out["qar_llm"] = own
    if not out:
        return None
    out["total_tokens"] = sum(out.get("claude_code", {}).get(k, 0) for k in ("input", "cache_write", "cache_read", "output")) + own["input"] + own["output"]
    return out


def end_data_of(result: Any) -> Dict[str, Any]:
    """The end facts of a finished run for its terminal report, ``{}`` when it has none. A result that words its own end (``end_data()``) is asked; else
    they are read from its ``deep_results``."""
    own = getattr(result, "end_data", None)
    if callable(own):
        return own()
    done = getattr(result, "deep_results", None) or []
    facts, usage = end_facts(done), usage_facts(result, done)
    return {**facts, "usage": usage} if usage else facts

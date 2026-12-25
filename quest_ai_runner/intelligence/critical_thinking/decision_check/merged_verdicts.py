"""One verdict call after an answer, in place of the separate judgments of the same reply.

Three judgments are made about one answer and the evidence of one turn: whether the person's records conflict with the request and the reply says so first
(``found_constraint``), whether the reply gives what the request asks for (``answers_request``, the critical data check), and the reply check's views (what the reply says it read, what
it says it changed, whom it asks). Asked one by one they cost a call, a call, and four calls plus a confirmation call each time a view raises a span, one after another.

Here they are asked in ONE call that returns one named field per judgment, each with the exact question, evidence and pass rule it has when asked alone (the prompt is each judgment's own
text, one after the other). The reply is read strictly: a field that is missing or reads another way is not trusted, and that judgment is asked the way it always was, so an unreadable reply
never passes anything (fail safe). Nothing after the verdicts changes: a failing view's span still goes to the hub's confirmations and repair (``CheckBinding.findings``), a found
conflict still rewrites the reply, a reply that does not answer the request still rewrites it.

The call is started where the draft is first checked, so it runs beside the code-built checks that come first, and each judgment takes its field where it used to make its call. A verdict
holds only for the exact text and evidence it was made on: a reply that was rewritten since is judged again (the views and the answer judgment together). Off unless
``OrchestratorConfig.merged_verdicts``.
"""
from __future__ import annotations

import hashlib
import json
from concurrent.futures import Future
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from hubofhubs.api import ANSWER_JUDGE_PROMPT, STEP_JUDGE, View, answer_with_reasoning, merged_findings_block, read_merged_findings
from hubofhubs.api import ScopedThreadPoolExecutor as ThreadPoolExecutor
from quest_ai_runner.body.configuration.orchestrator_constants import log

FOUND = "found_constraint"
ASKED = "answers_request"
VIEWS = "reply_views"
CALL = "verify-answer.verdicts"
WAIT_SECONDS = 90.0

OUTPUT_SHAPES = {
    FOUND: '"found_constraint": {"conflict": true or false, "fact": "<one short sentence, or empty>", "consequence": "<one short sentence, or empty>", '
           '"states_it_first": true or false, "leaves_request_open": true or false, "offers_alternative": true or false}',
    ASKED: '"answers_request": {"asked_for": "<a few words>", "answers_request": true or false, "missing": "<when false: what is not given, one short sentence; else empty>"}',
    VIEWS: '"reply_views": {"<task id>": [{"span": "<words copied exactly from the reply>", "quote": "<words copied exactly from that task\'s evidence that contradict it, or empty>"}], ...} '
           'with one entry for every task id above (an empty list when nothing fails that task)',
}


def digest(*parts: Any) -> str:
    return hashlib.sha1("\x00".join(str(p) for p in parts).encode("utf-8", "replace")).hexdigest()


def read_object(raw: Any) -> Optional[Dict[str, Any]]:
    """The JSON object in a model's reply, or None."""
    text = str(raw or "")
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start:end + 1])
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def read_found(data: Any) -> Optional[Dict[str, Any]]:
    """The found-constraint verdict as the judge alone returns it, or None unless every field a verdict needs is there and of its kind."""
    if not isinstance(data, Mapping) or not isinstance(data.get("conflict"), bool):
        return None
    out: Dict[str, Any] = {"conflict": data["conflict"], "fact": str(data.get("fact") or ""), "consequence": str(data.get("consequence") or "")}
    for flag in ("states_it_first", "leaves_request_open", "offers_alternative"):
        value = data.get(flag)
        if value is not None and not isinstance(value, bool):
            return None
        if value is None and data["conflict"] and flag != "offers_alternative":
            return None             # a found conflict is judged on whether the reply says it first and leaves the request open: both must be answered
        if value is not None:
            out[flag] = value
    return out


def read_asked(data: Any) -> Optional[Dict[str, Any]]:
    """The answer judgment as ``judge_answer`` returns it, or None unless the flag is a true or false."""
    if not isinstance(data, Mapping) or not isinstance(data.get("answers_request"), bool):
        return None
    flag = data["answers_request"]
    return {"answers_request": flag, "missing": str(data.get("missing") or "").strip()[:300] if flag is False else ""}


def merged_prompt(text: str, due: Mapping[str, Mapping[str, Any]]) -> str:
    """The one prompt: the reply, then each judgment's own text, then the one JSON shape the answer takes."""
    parts = ["Several separate judgments about ONE reply follow. Answer each as if it were the only one: use only its own task and its own evidence, and keep its own rule. "
             "Never use em dashes.", "THE REPLY (the reply every judgment is about):\n" + text.strip()]
    if FOUND in due:
        parts.append("=== JUDGMENT found_constraint ===\n" + due[FOUND]["prompt"])
    if ASKED in due:
        parts.append("=== JUDGMENT answers_request ===\n" + due[ASKED]["prompt"])
    if VIEWS in due:
        parts.append("=== JUDGMENT reply_views ===\n" + merged_findings_block(due[VIEWS]["views"]))
    shape = ", ".join(OUTPUT_SHAPES[name] for name in (FOUND, ASKED, VIEWS) if name in due)
    parts.append("Reply with one JSON object and nothing else, with exactly these fields: {" + shape + "}. Never use em dashes.")
    return "\n\n".join(parts)


def read_verdicts(raw: Any, due: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """Each judgment's verdict from the reply, by name: only those that read strictly."""
    data = read_object(raw)
    if data is None:
        return {}
    out: Dict[str, Any] = {}
    if FOUND in due:
        got = read_found(data.get(FOUND))
        if got is not None:
            out[FOUND] = got
    if ASKED in due:
        got = read_asked(data.get(ASKED))
        if got is not None:
            out[ASKED] = got
    if VIEWS in due:
        got = read_merged_findings(data.get(VIEWS), due[VIEWS]["views"])
        if got is not None:
            out[VIEWS] = got
    return out


def memo_of(rs: Any) -> Dict[Tuple[str, str], Future]:
    memo = getattr(rs, "verdict_memo", None)
    if memo is None:
        memo = rs.verdict_memo = {}
    return memo


def make_call(orch: Any, text: str, due: Mapping[str, Mapping[str, Any]]) -> Dict[str, Any]:
    """The one model call and its strict reading: ``{}`` when it failed or nothing in it read. Never raises."""
    try:
        model = orch.registry.resolve_role(CALL, orch.cfg.verify_tier)
        if not model:
            return {}
        provider = orch.get_provider_for_model(model)
        raw = answer_with_reasoning(provider, [{"role": "user", "content": merged_prompt(text, due)}], model=model, step=STEP_JUDGE,
                                    system="Answer exactly what is asked and nothing else. Never use em dashes.") or ""
        got = read_verdicts(raw, due)
        log.info("Merged verdicts: asked %s, read %s", sorted(due), sorted(got))
        if not got:
            log.info("Merged verdicts unread, the reply began: %r", str(raw)[:600])
        return got
    except Exception:  # noqa: BLE001 -- every judgment is then asked the way it always was
        log.warning("merged verdict call failed; the judgments are asked one by one", exc_info=True)
        return {}


def start(orch: Any, rs: Any, text: str, due: Mapping[str, Mapping[str, Any]]) -> Optional[Future]:
    """Start the one call for the judgments in ``due`` (name to its ``prompt``, ``views`` and ``inputs``) on ``text`` and remember it under each judgment's own key. None when the option
    is off or nothing is due. The worker bills to the turn: a call whose answer ends up unused was still spent."""
    if not getattr(orch.cfg, "merged_verdicts", False) or not due or not (text or "").strip():
        return None
    pool = ThreadPoolExecutor(max_workers=1)
    try:
        future = pool.submit(make_call, orch, text, dict(due))
    finally:
        pool.shutdown(wait=False)
    memo = memo_of(rs)
    for name, item in due.items():
        memo[(name, digest(text, item["inputs"]))] = future
    return future


def take(orch: Any, rs: Any, name: str, text: str, inputs: str) -> Tuple[bool, Optional[Any]]:
    """``(asked, verdict)``: whether a merged call was made for judgment ``name`` on exactly this ``text`` and ``inputs``, and its verdict (waiting for the call), which is None when
    that call failed or this field did not read. Not asked, or asked on other text or evidence, is ``(False, None)``; the caller then asks the judgment the way it always did."""
    future = memo_of(rs).get((name, digest(text, inputs)))
    if future is None:
        return False, None
    try:
        return True, (future.result(timeout=WAIT_SECONDS) or {}).get(name)
    except Exception:  # noqa: BLE001 -- the judgment is asked the way it always was
        return True, None


def found_prompt(orch: Any, request: str, records: str, reply: str) -> str:
    return orch.found_constraint_prompt(request, records, reply)


def found_due(orch: Any, request: str, records: str, reply: str) -> Dict[str, Any]:
    """The found-constraint judgment as one due item, or an empty mapping when it would not be asked alone (no reply or no records)."""
    if not (reply or "").strip() or not (records or "").strip():
        return {}
    return {FOUND: {"prompt": found_prompt(orch, request, records, reply), "inputs": json.dumps([request, records])}}


def asked_due(request: str, text: str) -> Dict[str, Any]:
    if not (text or "").strip() or not (request or "").strip():
        return {}
    return {ASKED: {"prompt": ANSWER_JUDGE_PROMPT.format(request=str(request).strip()[:1500], answer=str(text).strip()[:3000]), "inputs": str(request).strip()}}


def views_due(binding: Mapping[str, Any]) -> Dict[str, Any]:
    views = [v if isinstance(v, View) else View(**v) for v in binding.get("views") or ()]
    if not views:
        return {}
    return {VIEWS: {"views": views, "inputs": json.dumps([[v.id, v.instruction, v.evidence] for v in views])}}

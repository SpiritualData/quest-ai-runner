"""Quest ranking and selection: the ONE semantic ranker for every quest-selection use case.

One LLM call ranks the candidate quests for one or more messages. For each message it returns the
quest the message is clearly about (or none) and the relevance order of the candidates. A single
message is a batch of one, so the prompt, the tool schema, the validation and the fallbacks are the
same code in every case (chat turns, reflection tasks, the AI task form, reflection batches).

Priority is NOT the ranking. It is only the fallback order used when the call fails or its answer is
not usable for a message. The consumer supplies that fallback order and the candidate list; this
module never reads a database.
"""

import json
import logging
from typing import Any, Callable, Dict, List, Optional, Tuple

from hubofhubs.api import STEP_JUDGE, ScopedThreadPoolExecutor, plan_with_step

from quest_ai_runner.intelligence.subconscious.context_retriever.card_filter import _extract_json
from quest_ai_runner.self.integrity.prompts.prompt_specs import declare, render_prompt
from quest_ai_runner.world.model_plumbing.vendor_model_caller.provider_call import provider_for_model

log = logging.getLogger("quest-ai-runner.quest_judge")

JUDGE_WINDOW = 25

QUEST_RANKING_TOOL: Dict[str, Any] = {
    "name": "quest_ranking",
    "description": "For each numbered message, pick the quest it is about (or none) and rank the "
                   "listed quests by relevance to that message.",
    "input_schema": {
        "type": "object",
        "properties": {
            "results": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "item": {"type": "integer",
                                 "description": "The number of the message this answers."},
                        "quest_id": {"type": "string",
                                     "description": "The one quest the message is clearly about, "
                                                    "copied exactly from the list, or the empty "
                                                    "string when no listed quest is clearly it "
                                                    "(a message that names no quest or quest "
                                                    "subject is about none)."},
                        "ranking": {"type": "array", "items": {"type": "string"},
                                    "description": "Every listed quest_id, once each, most relevant "
                                                   "to this message first."},
                    },
                    "required": ["item", "quest_id", "ranking"],
                },
            },
        },
        "required": ["results"],
    },
}

QUEST_RANKING_PROMPT = """\
For each numbered message below, decide which ONE quest it is about (or none), and rank the listed
quests by how relevant each one is to that message.

Rules:
  * Judge by what each message is actually asking about, not by shared words. A word that happens to
    appear in a quest's state ("registration", "grant", "deadline") does not make the message about
    that quest.
  * The quest marked HOME is the one the user is working inside right now. It is the default: choose
    another quest only when the message clearly concerns that other quest's subject.
  * A short follow-up that names nothing ("and what is next for it?") continues the PREVIOUS message's
    quest, when a PREVIOUS message is given.
  * First ask what the message is about. A message that names no quest and no subject that belongs to
    one ("what should I work on now?", "how are things going?", a greeting with a question about
    priorities) is about all of the person's quests together, not about any one of them: answer with
    an empty quest_id and rank every quest. Only a message that mentions something of a quest, or a
    PREVIOUS message or the HOME quest that makes the subject plain, is about that quest.
  * When no listed quest is clearly the subject, answer with an empty quest_id. A wrong quest puts
    unrelated state into the answer, which is worse than none.
  * Copy quest_id exactly from the list. Each ranking lists every quest id shown, once each.

Do NOT use em dashes.

--- QUESTS ---
{quests}

--- MESSAGES ---
{messages}
"""


def clip_text(text: str, limit: int) -> str:
    """``text`` cut to about ``limit`` chars keeping its START and its END (the newest words of a
    message matter as much as its opening)."""
    if len(text) <= limit:
        return text
    head = limit * 2 // 5
    tail = limit - head
    return text[:head].rstrip() + "\n[...]\n" + text[-tail:].lstrip()


STATE_LIMIT = 320


def tail_clip(text: str, limit: int) -> str:
    """The LAST ``limit`` chars of ``text``, with a leading marker when cut. The newest words of a
    quest's state are the ones that say where it stands now, so the start is what gets dropped."""
    if len(text) <= limit:
        return text
    return "[...] " + text[-limit:].lstrip()


def _quest_lines(shown: List[Dict[str, str]], home_quest_id: Optional[str]) -> str:
    lines = []
    for q in shown:
        tag = " [HOME]" if q["quest_id"] == home_quest_id else ""
        state = tail_clip(" ".join((q.get("state") or "").split()), STATE_LIMIT)
        lines.append(f"- {q['quest_id']}{tag}: {q.get('title') or '(untitled)'}"
                     + (f" | state: {state}" if state else ""))
    return "\n".join(lines)


def _message_blocks(items: List[Dict[str, str]]) -> str:
    blocks = []
    for n, item in enumerate(items, start=1):
        previous = clip_text(item.get("previous") or "", 400) or "(none)"
        message = clip_text(item.get("text") or "", 1000)
        blocks.append(f"[{n}] PREVIOUS: {previous}\nMESSAGE: {message}")
    return "\n\n".join(blocks)


def _parse_results(raw: Any, count: int) -> Dict[int, Dict[str, Any]]:
    """The verdict rows keyed by 0-based message index. Anything malformed is simply absent."""
    if isinstance(raw, str):
        raw = json.loads(_extract_json(raw) or "{}")
    if not isinstance(raw, dict):
        return {}
    rows: Dict[int, Dict[str, Any]] = {}
    for row in raw.get("results") or []:
        if not isinstance(row, dict):
            continue
        try:
            index = int(row.get("item")) - 1
        except (TypeError, ValueError):
            continue
        if 0 <= index < count:
            rows[index] = row
    return rows


def rank_quests(
    items: List[Dict[str, str]],
    quests: List[Dict[str, str]],
    call_judge: Callable[[str, Dict[str, Any]], Any],
    *,
    home_quest_id: Optional[str] = None,
    judge_limit: int = JUDGE_WINDOW,
    fallback_order: Optional[List[str]] = None,
) -> List[Tuple[Optional[str], List[str]]]:
    """Rank ``quests`` for every message in ``items`` in ONE call. Never raises.

    ``items`` is ``[{"text": str, "previous": str}, ...]``; the result is aligned with it, one
    ``(chosen, ranked)`` per message. ``quests`` is ``[{"quest_id", "title", "state"}, ...]`` in the
    order the caller wants the judge window filled from (recency, for example).

    ``chosen`` is the quest the message is clearly about, or None. ``ranked`` lists EVERY quest id,
    most relevant first. The judge is shown only the first ``judge_limit`` quests (plus the home
    quest when it falls outside that window); anything it did not rank is appended in
    ``fallback_order``. ``fallback_order`` (priority, for example) is also used whole when a message
    gets no usable answer; by default it is the given order.

    ``call_judge(prompt, tool_schema)`` makes the one LLM call and returns its verdict as a dict, or
    as a JSON string. It may raise; a failure counts as no verdict for every message.
    """
    known = [q["quest_id"] for q in quests if q.get("quest_id")]
    if not items or not known:
        return [(None, []) for _ in items]
    home = home_quest_id if home_quest_id in known else None
    base = [qid for qid in (fallback_order or known) if qid in known]
    base += [qid for qid in known if qid not in base]

    def fallback_for() -> Tuple[Optional[str], List[str]]:
        return home, ([home] if home else []) + [qid for qid in base if qid != home]

    shown = [q for q in quests if q.get("quest_id")][:max(judge_limit, 1)]
    if home is not None and home not in {q["quest_id"] for q in shown}:
        shown.append(next(q for q in quests if q.get("quest_id") == home))
    shown_ids = {q["quest_id"] for q in shown}

    prompt = render_prompt("judge-a-decision.quest-ranking", 
        quests=_quest_lines(shown, home_quest_id),
        messages=_message_blocks(items))
    try:
        rows = _parse_results(call_judge(prompt, QUEST_RANKING_TOOL), len(items))
    except Exception as exc:  # noqa: BLE001 - ranking must never break the caller
        log.warning("quest ranking failed for %d message(s), using fallback order: %s", len(items), exc)
        return [fallback_for() for _ in range(len(items))]

    results: List[Tuple[Optional[str], List[str]]] = []
    for index in range(len(items)):
        row = rows.get(index)
        if row is None:
            results.append(fallback_for())
            continue
        ranked: List[str] = []
        for qid in row.get("ranking") or []:
            qid = str(qid).strip()
            if qid in shown_ids and qid not in ranked:
                ranked.append(qid)
        ranked += [qid for qid in base if qid not in ranked]
        chosen_raw = str(row.get("quest_id") or "").strip()
        if not chosen_raw:
            chosen: Optional[str] = None
        elif chosen_raw in shown_ids:
            chosen = chosen_raw
        else:
            results.append(fallback_for())
            continue
        if chosen is not None:
            ranked = [chosen] + [qid for qid in ranked if qid != chosen]
        results.append((chosen, ranked))
    return results


def select_and_rank_quests(
    quests: List[Dict[str, str]],
    message: str,
    call_judge: Callable[[str, Dict[str, Any]], Any],
    *,
    previous_message: str = "",
    home_quest_id: Optional[str] = None,
    judge_limit: int = JUDGE_WINDOW,
    fallback_order: Optional[List[str]] = None,
) -> Tuple[Optional[str], List[str]]:
    """One message: the batch of one. Returns ``(chosen, ranked)``. Never raises."""
    return rank_quests(
        [{"text": message, "previous": previous_message}], quests, call_judge,
        home_quest_id=home_quest_id, judge_limit=judge_limit, fallback_order=fallback_order)[0]


def select_quest(
    quests: List[Dict[str, str]],
    message: str,
    call_judge: Callable[[str, Dict[str, Any]], Any],
    *,
    previous_message: str = "",
    home_quest_id: Optional[str] = None,
) -> Optional[str]:
    """Only the pick of :func:`select_and_rank_quests`."""
    chosen, _ranked = select_and_rank_quests(
        quests, message, call_judge,
        previous_message=previous_message, home_quest_id=home_quest_id)
    return chosen


QUEST_RANKING_SPEC = declare(
    "judge-a-decision.quest-ranking", solution="check-goal-completion",
    metric="metric-judge-a-decision", tier="caller", cache_layer="none",
    template=QUEST_RANKING_PROMPT, output_schema=QUEST_RANKING_TOOL)


def judge_quest_for_turn(registry: Any, provider: Any, tier: str, user_message: str, previous_message: str, quests: List[Dict[str, str]],
                         home_quest_id: Optional[str] = None, *, timeout: float = 20.0) -> Optional[str]:
    """Which quest id of ``quests`` this message is about, from one structured model judgment at ``tier``, or None.

    On any failure, a timeout or an id that is not in the list it is the home quest when there is one, else None: never a guess by shared words."""
    known = {q["quest_id"] for q in quests if q.get("quest_id")}
    fallback = home_quest_id if home_quest_id in known else None
    if not known:
        return None

    def call_judge(prompt: str, tool_schema: Dict[str, Any]) -> Dict[str, Any]:
        raw = plan_with_step(provider_for_model(registry, provider, model), prompt, model=model, tool_schema=tool_schema, step=STEP_JUDGE)
        if isinstance(raw, str):
            raw = json.loads(_extract_json(raw) or "{}")
        return raw if isinstance(raw, dict) else {}

    pool = ScopedThreadPoolExecutor(max_workers=1)
    try:
        model = registry.resolve_role("judge-a-decision.quest-ranking", tier)
        if not model:
            return fallback
        return pool.submit(select_quest, quests, user_message, call_judge, previous_message=previous_message,
                           home_quest_id=home_quest_id).result(timeout=timeout)
    except Exception as error:      # noqa: BLE001  the choice of a quest never breaks a turn
        log.warning("quest selection failed (%s: %s); using the home quest", type(error).__name__, error)
        return fallback
    finally:
        pool.shutdown(wait=False)

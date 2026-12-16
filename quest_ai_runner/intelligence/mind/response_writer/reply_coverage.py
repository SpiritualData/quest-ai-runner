"""A reply covers every part of the request, checked by code against facts the turn already holds.

Two lists of things the reply owes, neither read from the reply's own words:

* the parts of the request, as the planner declared them on its decision (``request_parts``, one short phrase per thing asked, empty or one for a single ask);
* the changes this turn's tool calls made (the execution record's landed facts, each with the receipt the tool returned).

A thing is covered when the reply shares at least one distinctive word with it. What no word of the reply touches is named to the writer once, in a steered
rewrite; the rewrite is kept only when it covers more than the draft did. Comparing words is not reading meaning: a reply that covers a part in other words costs one
extra call and is kept as it was if the rewrite does no better.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List, Sequence, Tuple

#: Most parts the planner's list is held to, and the fewest that make a request more than one ask.
MAX_PARTS = 6
MIN_PARTS = 2

STOPWORDS = frozenset((
    "about also and are can could does for from have into just like make more must need only other should some than that the their them then there these they this "
    "what when where which while will with would your you not but all any how its may per one two via yes"
).split())

#: Words every receipt of a change shares (the verb and the kind of record), which say nothing of which change it was.
RECEIPT_WORDS = frozenset(("created", "added", "updated", "saved", "raised", "goal", "quest", "task", "note", "workflow", "habit", "period", "done", "week", "day", "month"))

QUOTED = re.compile(r"""['"‘“]([^'"’”]{3,160})['"’”]""")


def words(text: str, skip: Iterable[str] = ()) -> frozenset:
    """The distinctive words of ``text`` as 5 letter stems (lower case, letters and digits, 4 or more characters, no filler)."""
    skipped = frozenset(skip)
    found = set()
    for word in re.findall(r"[a-z0-9]+", str(text or "").lower()):
        if len(word) >= 4 and word not in STOPWORDS and word not in skipped and not re.fullmatch(r"[0-9a-f]{6,}", word):
            found.add(word[:5])
    return frozenset(found)


def clean_parts(raw: Any) -> List[str]:
    """The planner's ``request_parts``: short non-empty strings, at most ``MAX_PARTS``; anything else is dropped."""
    if not isinstance(raw, (list, tuple)):
        return []
    return [str(p).strip()[:200] for p in raw if isinstance(p, str) and p.strip()][:MAX_PARTS]


PARTS_PROMPT = (
    "Read the message below. Reply with only a JSON object with two keys. \"parts\": an array of strings, one for every separate thing it asks for or asks about, a few words "
    "each, in the order asked ([] when it asks one thing). One sentence that names several items (two things to track, two people, two options) is one part per item, "
    "each with its own distinguishing words, never one part for the whole sentence. \"wish_only\": true only when it states a wish or a situation with no goal in it that a plan could be built "
    "toward (an aspiration put in general terms, such as being healthier or more organised, or getting one's life in order; so a good reply asks which goal first), and false when it names a goal, a target or a task, or asks something answerable as it stands. Write no em dashes.\n\n"
    "MESSAGE:\n{message}")


def ask_parts_and_wish(ask: Any, message: str) -> Tuple[List[str], bool]:
    """``(the parts of a request, whether it is a wish with no goal named)`` from one cheap call (``ask(prompt)`` returns text), for a turn whose path never went
    through the planner (a documentation answer). Anything unreadable is no parts and no wish. Never raises."""
    try:
        import json
        raw = str(ask(PARTS_PROMPT.format(message=str(message)[:1500])) or "")
        start, end = raw.find("{"), raw.rfind("}")
        if 0 <= start < end:
            data = json.loads(raw[start:end + 1])
            return clean_parts(data.get("parts")), data.get("wish_only") is True
        start, end = raw.find("["), raw.rfind("]")      # an array alone is the parts, as before
        return (clean_parts(json.loads(raw[start:end + 1])), False) if 0 <= start < end else ([], False)
    except Exception:  # noqa: BLE001 -- parts only add a check; the turn goes on without them
        return [], False


WISH_ASK_FIRST_RATIONALE = ("A wish with no goal named, put to the product: the reply asks the one question that names the goal, with at most one sentence on what the "
                            "product is for.")


def ask_first_for_wish(plan: Any, wish_only: bool) -> bool:
    """Make a documentation-grounded answer to a wish with no goal named ask first (``asks_first``), whichever path planned the turn: the documentation route
    (``route_to_documentation``) and the planner path (the answer stage) both call this with the one ``wish_only`` signal ``ask_parts_and_wish`` reports, so the two agree.
    Only a plan that answers a question (``user_intent`` ask) is changed; returns whether it now asks first."""
    if not wish_only or getattr(plan, "action", None) != "answer" or getattr(plan, "user_intent", None) != "ask":
        return bool(getattr(plan, "asks_first", False))
    plan.asks_first = True
    if not getattr(plan, "rationale", None) or getattr(plan, "rationale", "").startswith("A question about how the product works"):
        plan.rationale = WISH_ASK_FIRST_RATIONALE
    return True


def ask_parts(ask: Any, message: str) -> List[str]:
    """The parts of a request (see ``ask_parts_and_wish``)."""
    return ask_parts_and_wish(ask, message)[0]


def uncovered_parts(reply: str, parts: Sequence[str]) -> List[str]:
    """The parts no distinctive word of which the reply uses. A word shared by every part names none of them, so a part is tested on the words only it has."""
    if len(parts) < MIN_PARTS:
        return []
    said = words(reply)
    stems = [words(p) for p in parts]
    missing = []
    for i, own in enumerate(stems):
        others = frozenset().union(*(s for j, s in enumerate(stems) if j != i))
        mine = (own - others) or own
        if mine and not (mine & said):
            missing.append(parts[i])
    return missing


def landed_receipts(exec_record: Any) -> List[str]:
    """What each succeeded change of this turn's tools says it did: the receipt after ``tool <name>:``, for changes made (not raised for approval)."""
    out = []
    for fact in getattr(exec_record, "facts", None) or []:
        goal = str(getattr(fact, "goal", "") or "")
        if getattr(fact, "succeeded", False) and goal.startswith("tool ") and ":" in goal:
            out.append(goal.split(":", 1)[1].strip())
    return out


def uncovered_receipts(reply: str, exec_record: Any) -> List[str]:
    """The landed changes the reply never touches. A receipt names its record in quotes (a goal's title); without quotes its own words stand for it."""
    said = words(reply)
    missing = []
    for receipt in landed_receipts(exec_record):
        quoted = QUOTED.search(receipt)
        mine = words(quoted.group(1) if quoted else receipt, RECEIPT_WORDS)
        if mine and not (mine & said):
            missing.append(receipt[:200])
    return missing


def coverage_hint(parts_missing: Sequence[str], receipts_missing: Sequence[str]) -> str:
    """The one correction a rewrite is steered with: what the reply left out, as the person asked it and as the tools receipted it."""
    lines = []
    if parts_missing:
        lines.append("The person asked for these and the reply does not address them: " + "; ".join(parts_missing) + ".")
    if receipts_missing:
        lines.append("These changes were made this turn and the reply does not say so: " + "; ".join(receipts_missing) + ".")
    return (" ".join(lines) + " Rewrite the reply so it covers every part, each in a sentence of its own with its own facts, without dropping what it already says. "
            "Do not use em dashes.")


def coverage_directive(parts: Sequence[str]) -> str:
    """The reply directive for a request of several parts: the parts as the planner listed them, to be covered one by one. Empty for a single ask."""
    if len(parts) < MIN_PARTS:
        return ""
    return ("THE PERSON ASKED FOR " + str(len(parts)) + " THINGS. The reply covers each, so none is left out: "
            + "; ".join(f"({i}) {p}" for i, p in enumerate(parts, 1)) + ".")


def cover_every_part(rs: Any, text: str, steer: Any) -> str:
    """``text`` or one rewrite of it that covers more of what the turn owes. ``steer(hint, previous)`` builds the steering text for ``rs._gen_answer``. Once per turn; never raises."""
    try:
        if not text or rs.plan is None or rs.plan.action != "answer" or getattr(rs, "coverage_checked", False) or not getattr(rs, "message_is_user_turn", True):
            return text
        rs.coverage_checked = True
        parts = clean_parts(getattr(rs.plan, "request_parts", None))
        parts_missing = uncovered_parts(text, parts)
        receipts_missing = uncovered_receipts(text, getattr(rs, "exec_record", None))
        owed = len(parts_missing) + len(receipts_missing)
        if not owed:
            return text
        candidate = rs._gen_answer(steer(coverage_hint(parts_missing, receipts_missing), text))
        left = len(uncovered_parts(candidate, parts)) + len(uncovered_receipts(candidate, getattr(rs, "exec_record", None)))
        return candidate if candidate and left < owed else text
    except Exception:  # noqa: BLE001 -- a coverage check must never break the turn
        return text

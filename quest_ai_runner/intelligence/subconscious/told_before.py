"""What a person wrote at any time that bears on their message now, found by the Subconscious and told in their own words.

Everything they ever wrote is a candidate: what they said in any chat, their notes and their logs. Age decides nothing (context by relevance, with no age limit on where it comes from); it is only
told with each line, so that a newer one can stand above an older. A body small enough is read whole. A larger one is read in groups, side by side, by ``digest-records-for-a-need``, which gives the
records that bear on the message, and what the reply gets is those records as they were written, never the model's account of them. A body beyond what one turn may read is narrowed first by the
hub's ``shortlist``: half of what is read is what shares rare words with the message, half what stands for the rest, since a limit on money shares no word with a wish to enter a race.

The host gives the records (``get_told`` of its client: ``id``, ``day``, ``where``, ``said`` and, in a chat, ``reply``); a read that fails costs the reply nothing."""
from __future__ import annotations

import logging
from typing import Any, List, Mapping, Sequence

from hubofhubs.api import Note, answer_with_reasoning, shortlist
from hubofhubs.api import digest_by_need as hub

from quest_ai_runner.intelligence.subconscious.digest_by_need import DigestByNeed

log = logging.getLogger("quest-ai-runner.told-before")

READ_WHOLE = 5000            # characters of records handed on as they are: a model that chooses among so few saves nothing
WINDOW, WINDOWS = 6000, 6    # characters one reader takes in, and how many read side by side in one turn
SAID, REPLIED = 420, 260     # characters of what they wrote and of the reply to it that are told
MOST = 14                    # records told
NEED = ("They now write: \u201c{}\u201d Which of these records must somebody know who answers that well, whatever they are about and however old they are? Above all: what they said of their money, time, health, "
        "fears, wishes and limits that this answer has to respect; whom it touches; what was tried, advised or planned for the same thing and what came of it; where they corrected something. "
        "Leave out what only shares a word with it, and what a newer record has replaced.")
FOR_A_LOOK = ("Somebody looks over all their coming days, to say what deserves to be raised with them unasked. Which of these records must they know, however old they are? Above all: what they said of their money, time, health, "
              "fears, wishes, limits and people that still holds; what was offered or planned and never came of it; a day or a date that comes back. Leave out what a newer record has replaced.")
GUIDE = ("WHAT THEY WROTE BEFORE THAT BEARS ON THIS, from all their chats, notes and logs, whatever its age, in their own words, oldest first. What they said of their limits and wishes still holds unless something newer says "
         "otherwise: nothing you advise goes against it, and they never have to say it again. What was advised before and not taken up is not given again.")


#: The last line of the reading while somebody waits for the answer: it takes the reading from 4.8 seconds to 2.9, with findings as good, and so within the time it is waited for (2026-12-26).
AT_ONCE = "They wait for the answer: do not think this through first, write the findings straight away."


class AtOnce:
    """A model caller whose every prompt ends with ``AT_ONCE``."""

    def __init__(self, caller: Any):
        self.caller = caller

    def __getattr__(self, name: str) -> Any:
        return getattr(self.caller, name)

    def answer(self, messages: Sequence[Mapping[str, Any]], **options: Any) -> str:
        *before, last = messages
        if isinstance(last.get("content"), str):
            messages = [*before, {**last, "content": f"{last['content']}\n\n{AT_ONCE}"}]
        return answer_with_reasoning(self.caller, list(messages), **options)      # a hint the caller does not take is left out; this signature alone says it takes any


def told(row: Mapping[str, Any]) -> str:
    """One record in words: the day, where it was written, what they wrote and, from a chat, what they were answered."""
    reply = f" You answered: \u201c{hub.clip(row['reply'], REPLIED)}\u201d" if row.get("reply") else ""
    return f"{row.get('day') or 'earlier'}, {row.get('where') or 'a note'}: \u201c{hub.clip(row.get('said'), SAID)}\u201d{reply}"


def narrowed(rows: Sequence[Mapping[str, Any]], words: str, most: int) -> List[Mapping[str, Any]]:
    """``rows`` within ``most`` characters: half by the rare words they share with the message, half as representatives of all the rest."""
    if sum(len(told(row)) for row in rows) <= most:
        return list(rows)
    notes = [Note(id=str(row["id"]), title="", text=told(row), timestamp=str(row.get("at") or "")) for row in rows]
    budget = most // 8      # tokens, at about four characters each, for each half
    near = {note.id for note in shortlist(notes, request=words, budget_tokens=budget).notes}
    rest = {note.id for note in shortlist([note for note in notes if note.id not in near], budget_tokens=budget).notes}
    return [row for row in rows if str(row["id"]) in near | rest]


def told_before(words: str, rows: Sequence[Mapping[str, Any]], provider: Any, model: str) -> str:
    """The records of ``rows`` (oldest first) that bear on ``words``, or on a look over their days where there are none, as text for the one who answers. Empty when there is none or they can't be read."""
    rows = [row for row in rows if str(row.get("said") or "").strip()]
    if not rows:
        return ""
    chosen = rows
    if sum(len(told(row)) for row in rows) > READ_WHOLE:
        read = narrowed(rows, words, WINDOW * WINDOWS)
        names = {str(place): row for place, row in enumerate(read, 1)}      # a short number is copied without a slip where a long id is not
        found = DigestByNeed(AtOnce(provider) if words.strip() else provider, model).digest(NEED.format(hub.clip(words, 900)) if words.strip() else FOR_A_LOOK, [hub.SourceGroup("told", "what they wrote, oldest first", [hub.Unit(name, "", told(row)) for name, row in names.items()])],
                                                     unit_chars=SAID + REPLIED + 80, window_chars=WINDOW, max_units_per_group=len(names), max_analyses=WINDOWS, concurrency=WINDOWS, max_findings=5, finding_chars=80,
                                                     quote_chars=0, direct_chars=0)
        for group in found.groups:
            if group.status in hub.UNREAD_STATUSES:
                log.warning("what they wrote before was not read whole: %s", group.reason)
        cited = {source for group in found.groups for finding in group.findings for source in finding["source_ids"]}
        chosen = [row for name, row in names.items() if name in cited][-MOST:]
    log.info("%s of %s records of what they wrote bear on this", len(chosen), len(rows))
    return f"{GUIDE}\n" + "\n".join(f"- {told(row)}" for row in chosen) if chosen else ""

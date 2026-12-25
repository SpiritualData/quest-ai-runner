"""The words of a status, next-step or plan reply that code settles: what a writer's text repeats of the code-written lead is taken out, and the goal that follows and
the quest's aim are said from the records.

Role: punctuation, figures, dates and the lead's own words are compared; no wording is read against a list. ``status_snapshot`` reads Quest and composes the snapshot and
the lead that these check a reply against.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import List, Optional

from hubofhubs.api import AFTER_END

AIM_HEAD = "The quest works toward"
AIM_OUTCOME = re.compile(AIM_HEAD + r" \"([^\"]+)\"")


def aim_outcome(aim: str) -> str:      # standards-waive: logic-in-its-layer checks a reply against the Quest status lead that status_snapshot writes
    """The outcome an ``aim_sentence`` quotes, or ""."""
    m = AIM_OUTCOME.search(aim or "")
    return m.group(1) if m else ""


def without_closing_question(text: str) -> str:
    """A status reply's writer text (the code-written lead not in it) without the questions it ends on: the status directive says end on the last fact,
    and "Would you like me to add the proposed first goal to the quest?" ended one (measured live 2026-11-11). Punctuation only, no wording read."""
    out = (text or "").strip()
    while out.endswith("?"):
        parts = LEAD_SENTENCE_SPLIT.split(out)
        out = " ".join(parts[:-1]).strip() if len(parts) > 1 else ""
    return out


FACT_PREFIX = 4       # words are matched on their first letters ("entries" holds the "entr" of "Book the race entry")


def record_words(names: List[str]) -> List[str]:
    """The word stems of the quest's own records (its name, outcome and goal names) that a sentence must share to hold a fact about them: every word of
    five letters or more, cut to ``FACT_PREFIX`` letters."""
    return sorted({w[:FACT_PREFIX] for n in names for w in LEAD_WORD.findall(str(n or "").lower()) if len(w) >= 5})


QUOTED_NAME = re.compile(r"[\"\u201c]([^\"\u201c\u201d]{3,})[\"\u201d]")


def without_said_names(sentence: str, lead: str = "") -> str:
    """The sentence without the names the lead already quotes (quoted or bare), so what is left is what the sentence adds. Measured live 2026-11-11
    at 13:56: "Your quest "Run my first half marathon" is just getting started." passed as a fact on the quest name the lead had quoted, and took the
    place of the next goal. Compares with the lead's own text, never a list of words."""
    out = sentence or ""
    for name in sorted({m.strip() for m in QUOTED_NAME.findall(lead or "")}, key=len, reverse=True):
        out = re.sub(r"[\"\u201c]?" + re.escape(name) + r"[\"\u201d]?", " ", out, flags=re.IGNORECASE)
    return out


def holds_a_fact(sentence: str, stems: List[str], lead: str = "") -> bool:
    """True when a sentence states something from the records: a number, a quoted or bolded name, or a word of the quest's own records (``record_words``).
    Measured live 2026-11-11 (run 19): "The opening line covers the goal counts and the overdue goal, so here is what stands between the quest and its
    outcome." holds none, and said nothing about the quest. With ``lead``, a name the lead already quotes is no new fact (``without_said_names``), so a
    sentence that only adds a judgement or a made-up reason to it holds none. Compares against the quest's records, never a list of words."""
    sentence = without_said_names(sentence, lead) if lead else sentence
    if lead and LEAD_COUNTS.search(lead):
        # A lead with goal counts says the quest's figures, dates and the names it quotes: a figure or a word of those names said again is no new fact.
        # Measured live 2026-11-11 (final pass): "The race is 14 March, so every other step depends on having a confirmed entry." (an invented dependency)
        # and "Your quest ... has 2 goals open, none done yet, and 1 is overdue." held only the lead's 14, 2 and 1 and the words of "Book the race entry".
        # A no-goals lead is left out: there every record is in the lead, and a writer's first-goal proposal uses those words.
        figures = set(LEAD_NUMBER.findall(lead))
        sentence = LEAD_NUMBER.sub(lambda m: m.group(0) if m.group(0) not in figures else " ", sentence)
        said = set(record_words([m for m in QUOTED_NAME.findall(lead)]))
        stems = [s for s in stems if s not in said]
    if re.search(r"\d|[\"\u201c]|\*\*", sentence):
        return True
    return any(w[:FACT_PREFIX] in stems for w in LEAD_WORD.findall(sentence.lower()) if len(w) >= FACT_PREFIX)


SPLICED = re.compile(r",\s+([A-Z][a-z]+)\s+[a-z]")


def is_spliced(sentence: str, stems: List[str]) -> bool:
    """True when a sentence is two pieces joined mid-way: a comma, then a capitalised word that is not a word of the quest's records, then a lower-case word
    ("To build the first goal, Once you tell me which simple piece you want ...", measured live 2026-11-11 on a quest with no goals: a reply-check rewrite
    left a clause that starts a new sentence and never ends it). Letter case and the records only, no wording read."""
    return any(m.group(1).lower()[:FACT_PREFIX] not in stems for m in SPLICED.finditer(QUOTED.sub(" ", sentence or "")))


def status_rest(text: str, follow: str = "", stems: Optional[List[str]] = None, lead: str = "", always_follow: bool = False) -> str:
    """What goes after a status reply's lead: the writer's text without a closing question, a sentence that holds no fact (``holds_a_fact``, when the
    record ``stems`` are given) or a leftover fragment ("Your quest" left where the writer had copied the lead, run 19), or, when that leaves no sentence
    of four or more words, ``follow`` (follow_sentence) so the reply still says what comes next. ``lead`` is the code-written opening: a sentence
    holds a fact only beyond the names it already quotes, and a sentence that says it again is cut here too (``without_restated_lead``): the reply check
    can rewrite the writer's part after the first cut, and measured live 2026-11-11 its rewrite said the goal counts again."""
    if lead and text:
        text = without_restated_lead(text, lead)
    paragraphs = []
    for para in re.split(r"\n\s*\n", text or ""):
        p = para.strip()
        if not p:
            continue
        if not re.search(r"[.!?:][\"\u201d*)]*$", p) and len(p.split()) < 4 and not re.match(r"\s*(?:[-*\u2022]|\d+[.)])", p):
            continue        # a fragment: no end, a few words
        if stems is not None and not re.match(r"\s*(?:[-*\u2022]|\d+[.)]|\|)", p):
            p = " ".join(x for x in LEAD_SENTENCE_SPLIT.split(p) if holds_a_fact(x, stems, lead) and not is_spliced(x, stems))
        if p and follow and not re.match(r"\s*(?:[-*\u2022]|\d+[.)]|\|)", p):
            said: List[str] = []
            for x in LEAD_SENTENCE_SPLIT.split(p):
                x = as_follow(x, follow, lead)
                if x != follow or follow not in said:      # the next goal is said once, however many sentences said it
                    said.append(x)
            p = " ".join(said)
        if p:
            paragraphs.append(p)
    out = without_closing_question("\n\n".join(paragraphs))
    if not any(len(x.split()) >= 4 for x in LEAD_SENTENCE_SPLIT.split(out)):
        return follow
    named = LEAD_TITLE.search(follow or "")
    if always_follow and named and named.group(1).lower() not in out.lower():
        # "What should I do next?" closes on the goal after the one to do now, so the reply says the order, not only the first step.
        out = f"{out} {follow}".strip()
    return out


def as_follow(sentence: str, follow: str, lead: str = "") -> str:
    """``follow`` (follow_sentence) in place of a writer sentence that names the same next goal and adds nothing to it: it holds no number the follow does not,
    and at most ``REPEAT_SPARE_WORDS`` words that neither the follow nor the ``lead`` holds. Measured live 2026-11-11: 'After that, "Set up the shop page" on
    30 November.' (the writer copied the follow's shape and dropped its verb) and 'Start there, and "Choose the illustrator" follows, due 31 December.'
    (its "Start there" read as the quest named just before it). A sentence that gives a reason or a condition ("Once those photos are ready, the next one is
    ...") adds more words and stays. Compares with the code's own sentences, never a list of words."""
    m = LEAD_TITLE.search(follow or "")
    if not m or m.group(1).strip().lower() not in (sentence or "").lower():
        return sentence
    bare = QUOTED.sub(" ", sentence)
    if not set(LEAD_NUMBER.findall(bare)) <= set(LEAD_NUMBER.findall(QUOTED.sub(" ", follow))):
        return sentence
    known = set(LEAD_WORD.findall(QUOTED.sub(" ", follow).lower())) | set(LEAD_WORD.findall(QUOTED.sub(" ", lead or "").lower()))
    return follow if len(set(LEAD_WORD.findall(bare.lower())) - known) <= REPEAT_SPARE_WORDS else sentence


LEAD_SENTENCE_SPLIT = re.compile(r"(?:" + AFTER_END + r"|(?<=[.!?][\"\u201d]))\s+(?=[A-Z\"\u201c])")
LEAD_NUMBER = re.compile(r"\d+")
LEAD_TITLE = re.compile(r"\"([^\"]+)\"")


LEAD_ASOF = re.compile(r"As of (\d{1,2}) ([A-Z][a-z]+)")
LEAD_COUNTS = re.compile(r"(none|all|\d+) of the (?:quest's )?(\d+) goals?")
LEAD_QUEST = re.compile(r"goals? in \"([^\"]+)\"")
LEAD_WORD = re.compile(r"[a-z0-9']+")
# A sentence is a reworded copy of the lead's count sentence when at least this share of its words are the lead's (and all its numbers are)
LEAD_COPY_SHARE = 0.8
LEAD_DUE = re.compile(r"due (\d{1,2}) ([A-Z][a-z]+)")
LEAD_OVERDUE = re.compile(r"(?:The (?:longest overdue|soonest due) is|[Dd]o) \"([^\"]+)\"")
SPELLED_VALUES = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
SPELLED_COUNT = re.compile(r"\b(" + "|".join(SPELLED_VALUES) + r")\b", re.I)
ISO_DATE = re.compile(r"\b\d{4}-(\d{2})-(\d{2})\b")
QUOTED = re.compile(r"[\"\u201c][^\"\u201c\u201d]+[\"\u201d]")
# A sentence that names the lead's goal and holds at most this many words that are not the lead's says nothing but "do it first" (see
# without_restated_lead). A count, never a list of words: this repository does not read the model's wording against a list.
REPEAT_SPARE_WORDS = 4      # 3 kept "The first thing to do is that one." (four new words, none a fact; measured live 2026-11-11)
# A sentence about goals holding this many of the lead's figures restates its counts (see without_restated_lead)
LEAD_COUNT_FIGURES = 3


def lead_days_late(lead: str) -> set:
    """The days-late figure the lead implies (its "As of" day minus the longest-overdue goal's due day), as a set of number strings, so a sentence that only
    says "3 days late" about the goal the lead names is a restatement too. Empty when the lead holds no such pair."""
    asof, due = LEAD_ASOF.search(lead), LEAD_DUE.search(lead)
    if not asof or not due or "longest overdue" not in lead:       # a soonest-due goal is not late
        return set()
    try:
        year = date.today().year
        a = datetime.strptime(f"{asof.group(1)} {asof.group(2)} {year}", "%d %B %Y").date()
        d = datetime.strptime(f"{due.group(1)} {due.group(2)} {year}", "%d %B %Y").date()
    except ValueError:
        return set()
    if d > a:
        d = d.replace(year=year - 1)
    return {str((a - d).days)}


GOAL_STATUS_WORDS = r"\b(done|complete[d]?|overdue|late|finished|open|none)\b"


def restates_goal_counts(sentence: str, held: set) -> bool:
    """A sentence that says the goal counts again in other words ("none of its goals is done, and one is overdue"; "the quest is 0% done"): it talks of goals
    being done, complete or overdue, and every number it holds is one of the lead's (``held``; "none" counts as 0 when the lead says "none"). A percentage of
    goals is never in a snapshot, so it is dropped whatever its numbers (measured 2026-11-11: "Write a children's book is 0% done: none of its 2 goals is
    complete, and 1 is overdue" after a lead saying exactly that)."""
    if not re.search(GOAL_STATUS_WORDS, sentence, re.I):
        return False
    if "%" in sentence:
        return bool(re.search(r"\b(goals?|quest|done)\b", sentence, re.I))
    if not re.search(r"\bgoals?\b", sentence, re.I):
        return False
    numbers = set(LEAD_NUMBER.findall(QUOTED.sub(" ", sentence)))
    if re.search(r"\bnone\b", sentence, re.I):
        numbers.add("0")
    if re.search(r"\bboth\b", sentence, re.I):
        numbers.add("2")      # "Both goals ... are still open" says the total of two again (measured live 2026-11-11)
    return bool(numbers) and numbers <= held


def without_restated_lead(text: str, lead: str) -> str:
    """``text`` without the writer's sentences that only say again what the code-written ``lead`` says: every number in the sentence is one of the lead's,
    and it has two or more of them or names the goal the lead names. List lines are left alone. Measured 2026-11-11: told the first sentence was code-written,
    a writer still wrote "Your quest is at 1 of 43 goals done, with 8 overdue" after it. Pure comparison of numbers and the quoted title; no wording read."""
    held = set(LEAD_NUMBER.findall(QUOTED.sub(" ", lead or "")))      # a number inside a quoted name ("Run 5 km") is not one of the lead's figures
    counts = LEAD_COUNTS.search(lead or "")
    if counts:
        # the lead's open count is said by it too (total minus done): "3 are open" after "1 of the 4 goals is done" says nothing new (measured 2026-11-11)
        total = int(counts.group(2))
        done = 0 if counts.group(1) == "none" else total if counts.group(1) == "all" else int(counts.group(1))
        held.add(str(total - done))
    late_days = lead_days_late(lead or "")
    if re.search(r"\bnone\b", lead or "", re.I):
        held = held | {"0"}
    quest = {q.strip().lower() for q in LEAD_QUEST.findall(lead or "")}
    # the goal the lead names as longest overdue (a done goal it names is not the one "that one" may stand for)
    titles = [t.strip(" ,.").lower() for t in LEAD_OVERDUE.findall(lead or "") if t.strip().lower() not in quest]
    lead_words = set(LEAD_WORD.findall((lead or "").lower()))
    lead_own_words = set(LEAD_WORD.findall(QUOTED.sub(" ", lead or "").lower()))       # the lead's own words, not those of the names it quotes
    if not text:
        return text
    if not held:
        # The claim is the lead's first clause ("has no goals yet"); a name it quotes besides the quest (the outcome) said again goes too (run 22:
        # 'Its outcome is "I play a simple piece on the cello", and nothing has been recorded toward it so far.')
        claim = set(LEAD_WORD.findall(re.split(r"[,.;]", QUOTED.sub(" ", lead or ""))[0].lower()))
        quoted = {q.strip(" ,.").lower() for q in re.findall(r"\"([^\"]{6,})\"", lead or "")} - quest
        out = without_restated_claim(text, claim)
        return "\n".join(" ".join(x for x in LEAD_SENTENCE_SPLIT.split(line) if not any(q in x.lower() for q in quoted))
                         if not re.match(r"\s*(?:[-*\u2022]|\d+[.)]|\|)", line) else line for line in out.split("\n")).strip()
    lead_due = LEAD_DUE.search(lead or "") if titles else None
    outcome = aim_outcome(lead or "").lower()
    outcome_words = {w for w in LEAD_WORD.findall(outcome) if len(w) > 3}
    all_lead_words = set(LEAD_WORD.findall((lead or "").lower()))
    lead_quoted = {q.strip(" ,.").lower() for q in re.findall(r"\"([^\"]{6,})\"", lead or "")} - quest - set(titles)
    seen = False        # a writer sentence was kept already (see the due-day cut below)
    lines = []
    front: List[str] = []       # sentences that say "that one": they refer to the lead's goal, so they go straight after the lead (see below)
    for line in text.split("\n"):
        if re.match(r"\s*(?:[-*\u2022]|\d+[.)]|\*\*|\|)", line):
            lines.append(line)
            continue
        kept = []
        for sentence in LEAD_SENTENCE_SPLIT.split(line):
            # Numbers are read outside quoted names: "Run 5 km without stopping" is a goal's name, not a count (measured 2026-11-11: its 5 kept a sentence
            # that said the lead's counts twice over, "has 4 goals: 1 done, 3 open, and 1 overdue: 1 of its 4 goals is done ...").
            bare = ISO_DATE.sub(lambda m: f" {int(m.group(2))} ", QUOTED.sub(" ", sentence))      # "through 2026-11-18" says the lead's 18
            # A count spelled out is a count ("Three are still open, one of them overdue, and two are due by 18 November", measured live 2026-11-11);
            # "one" is left alone, it is mostly "that one" or "the one due soonest".
            bare = SPELLED_COUNT.sub(lambda m: f" {SPELLED_VALUES[m.group(1).lower()]} ", bare)
            for t in titles:
                bare = re.sub(re.escape(t), " ", bare, flags=re.I)
            numbers = set(LEAD_NUMBER.findall(bare))
            names_goal = any(t and t in sentence.lower() for t in titles)
            spare = len(set(LEAD_WORD.findall(bare.lower())) - lead_own_words)
            said = set(LEAD_WORD.findall(sentence.lower()))
            if any(q in sentence.lower() for q in lead_quoted):
                # A name the lead quotes besides the quest and the goal to start with (a done goal, the outcome, an idle strategy) said again: measured live
                # 2026-11-11 (run 18), 'The quest is at an early stage: 1 of its 4 goals is done ("Run 5 km without stopping") ...' and 'The plan's first
                # strategy, "Build a weekly running base," has no goal linked to it yet' after a lead quoting both.
                continue
            if (outcome_words and len(outcome_words & said) >= 0.6 * len(outcome_words)
                    and set(LEAD_NUMBER.findall(sentence)) <= set(LEAD_NUMBER.findall(outcome)) | held
                    and len(said - all_lead_words) <= REPEAT_SPARE_WORDS):
                # The outcome the lead quotes, said again ("The outcome is to finish a half marathon in under 2:15 by 14 March.", run 17)
                continue
            if names_goal or re.search(r",?\s+then\s+", sentence, re.I):
                # "Book the race entry first, which is 3 days overdue, then "Long run ..." and "Buy ...", both due 15 November." (measured live
                # 2026-11-11): what comes before "then" only says the lead's goal and how late it is again, so what follows it is kept on its own.
                head, then, tail = (re.split(r"(,?\s+then\s+)", sentence, maxsplit=1, flags=re.I) + ["", ""])[:3]
                head_bare = QUOTED.sub(" ", head)
                for t in titles:
                    head_bare = re.sub(re.escape(t), " ", head_bare, flags=re.I)
                # a head that does not name the goal must be the lead's own words ("Start there, then ...", run 20); one naming it may add a few
                if (then and tail.strip() and set(LEAD_NUMBER.findall(head_bare)) <= (held | late_days)
                        and len(set(LEAD_WORD.findall(head_bare.lower())) - lead_own_words) <= (REPEAT_SPARE_WORDS + 2 if names_goal else 1)
                        and not any(t and t in tail.lower() for t in titles)):
                    sentence = "After that, " + tail.strip()
                    names_goal = False
                    bare = ISO_DATE.sub(lambda m: f" {int(m.group(2))} ", QUOTED.sub(" ", sentence))
                    numbers = set(LEAD_NUMBER.findall(bare))
                    spare = len(set(LEAD_WORD.findall(bare.lower())) - lead_own_words)
            if names_goal and numbers <= (held | late_days) and spare <= REPEAT_SPARE_WORDS:
                # The lead's goal named again and nothing more ("Book the race entry first."; "Your next step is \"Book the race entry\"."; "Finish the
                # second draft."): measured live 2026-11-11 on next-step replies. The lead names it and already says to start there.
                continue
            words = set(LEAD_WORD.findall(sentence.lower()))
            restated = ((numbers and numbers <= (held | late_days if names_goal else held) and (len(numbers) >= 2 or names_goal))
                        # Three or more of the lead's figures about the goals: the counts said again, whatever else is tacked on (measured live
                        # 2026-11-11: "the quest has 4 goals: ... 4 goals, 1 done, 3 open, 1 overdue, and 2 due by 18 November, aimed at ... by 14 March").
                        or (len(numbers & held) >= LEAD_COUNT_FIGURES and re.search(r"\bgoals?\b", bare, re.I))
                        or restates_goal_counts(sentence, held)
                        # "None of your 2 goals is done, and none is overdue." after "none of the 2 goals in ... is done yet, and none is overdue." (2026-11-11)
                        or (numbers and numbers <= held and len(words) >= 5 and len(words & lead_words) >= LEAD_COPY_SHARE * len(words)))
            if restated:
                # A clause of it that holds none of the lead's figures is a new fact and stays: "Both goals in ... are still open, with one due by
                # 18 November, and photos are what you need before the shop can go live." keeps the photos (measured live 2026-11-11).
                rescued = "" if names_goal else new_fact_clauses(sentence, held)
                if rescued:
                    kept.append(rescued)
                    seen = True
                continue
            if lead_due and not seen:
                # Only the writer's first sentence: it follows the lead, so its "it" is the lead's goal. A later one may be about another goal due
                # the same day ("The most urgent item is booking the plumber. It was due 1 November ..." is a new fact).
                sentence = without_restated_due(sentence, f"{lead_due.group(1)} {lead_due.group(2)}", held | late_days, lead_own_words)
                if not sentence:
                    continue
            seen = True
            if names_goal:
                front.append(as_that_one(sentence, titles))
                continue
            kept.append(sentence)
        lines.append(" ".join(kept))
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if front:
        # Placed where they were, "that one" read as whatever goal came just before: measured live 2026-11-11, it followed "Done so far: Run 5 km".
        out = " ".join(front) + ("\n\n" + out if out else "")
    return out


# A clause that says the lead's due day again holds at most this many words (numbers aside) that are not the lead's own (see without_restated_due)
CLAUSE_SPARE_WORDS = 4
CLAUSE_SPLIT = re.compile(r",\s+(?=(?:and|but|so)\s)|;\s+")


def without_restated_due(sentence: str, due: str, held: set, lead_words: set) -> str:
    """``sentence`` without a clause that only says the lead's overdue goal's due day again (and how late it is): every number in it is one of the lead's
    (``held``, the days-late figure included), it holds ``due`` ("8 November"), and it adds at most ``CLAUSE_SPARE_WORDS`` words of its own. Measured live
    2026-11-11 after "The longest overdue is \"Book the race entry\", due 8 November, so start there.": "It was due 8 November and is now 3 days overdue,
    and the race is 14 March, so ..." said the date twice running; the race clause stays. "" when every clause was a repeat."""
    if due.lower() not in sentence.lower():
        return sentence
    parts = CLAUSE_SPLIT.split(sentence)
    kept = []
    for part in parts:
        bare = ISO_DATE.sub(lambda m: f" {int(m.group(2))} ", QUOTED.sub(" ", part))
        numbers = set(LEAD_NUMBER.findall(bare))
        spare = {w for w in LEAD_WORD.findall(bare.lower()) if not w.isdigit()} - lead_words
        if due.lower() in part.lower() and numbers <= held and len(spare) <= CLAUSE_SPARE_WORDS:
            continue
        kept.append(part)
    if len(kept) == len(parts):
        return sentence
    if not kept:
        return ""
    out = ", ".join(k.strip() for k in kept)
    out = re.sub(r"^(?:and|but|so)\s+", "", out.strip(), flags=re.I)
    out = out[:1].upper() + out[1:]
    return out if re.search(r"[.!?][\"\u201d]?$", out) else out.rstrip(",;") + "."


NEW_FACT_MIN_WORDS = 4


def new_fact_clauses(sentence: str, held: set) -> str:
    """The clauses of a ``sentence`` the restatement checks dropped that hold none of the lead's figures (``held``, counts spelled out included) and
    at least ``NEW_FACT_MIN_WORDS`` words, joined as a sentence; "" when the sentence is one clause or none qualifies."""
    parts = CLAUSE_SPLIT.split(sentence)
    if len(parts) < 2:
        return ""
    kept = []
    for part in parts:
        bare = SPELLED_COUNT.sub(lambda m: f" {SPELLED_VALUES[m.group(1).lower()]} ", QUOTED.sub(" ", part))
        if re.search(r"\bboth\b", bare, re.I):
            bare += " 2"
        if (set(LEAD_NUMBER.findall(bare)) & held or len(LEAD_WORD.findall(bare.lower())) < NEW_FACT_MIN_WORDS
                or re.search(GOAL_STATUS_WORDS, bare, re.I)):      # a clause about goals being done, open or late is a count fragment ("None is overdue")
            continue
        kept.append(part)
    if not kept:
        return ""
    out = re.sub(r"^(?:and|but|so)\s+", "", ", ".join(k.strip() for k in kept), flags=re.I)
    out = out[:1].upper() + out[1:]
    return out if re.search(r"[.!?][\"\u201d]?$", out) else out.rstrip(",;") + "."


def without_restated_claim(text: str, lead_words: set) -> str:
    """``text`` without the writer's sentences that hold every word of a figure-free lead (the quest has no goals): '"Learn to play the cello" has no
    goals yet.' then "This quest has no goals yet, so there is no next step on the list." (measured live 2026-11-11). The lead's own words, not those of
    the quest's quoted name, and only a lead of three or more of them. List lines are left alone."""
    if len(lead_words) < 3:
        return text
    lines = []
    for line in text.split("\n"):
        if re.match(r"\s*(?:[-*\u2022]|\d+[.)]|\*\*|\|)", line):
            lines.append(line)
            continue
        kept = []
        for sentence in LEAD_SENTENCE_SPLIT.split(line):
            if not lead_words <= set(LEAD_WORD.findall(QUOTED.sub(" ", sentence).lower())):
                kept.append(sentence)
                continue
            # Only the clause that says the claim goes: "Your first step is to pick the simple piece you want to learn first, since \"...\" has no goals
            # yet." keeps its step (measured live 2026-11-11, run 22: the whole sentence went, and with it the only proposal).
            parts = re.split(r",\s+(?=(?:and|but|so|since|because|as)\s)|;\s+", sentence)
            rest = [x for x in parts if not lead_words <= set(LEAD_WORD.findall(QUOTED.sub(" ", x).lower()))]
            # Kept only when the claim is not the sentence's first clause: "This quest has no goals yet, so there is no next step" is the claim and its
            # consequence, and goes whole.
            if rest and len(parts) > 1 and parts[0] in rest and len(" ".join(rest).split()) >= 4:
                joined = re.sub(r"^(?:and|but|so|since|because|as)\s+", "", ", ".join(r.strip() for r in rest), flags=re.I).rstrip(",;")
                kept.append(joined[:1].upper() + joined[1:] + ("" if re.search(r"[.!?][\"\u201d]?$", joined) else "."))
        lines.append(" ".join(kept))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def as_that_one(sentence: str, titles: List[str]) -> str:
    """``sentence`` with the lead's goal name (quoted or not) said as "that one", since the lead has just named it: "Book the race entry first, since
    entries close" becomes "Do that one first, since entries close". A comma or full stop the writer put inside the quotes is kept. Measured 2026-11-11:
    a next-step reply opened on the goal the lead had just named, so the same name was read in two sentences running."""
    out = sentence
    for t in titles:
        if not t:
            continue
        pattern = re.compile(r"[\"“]?" + re.escape(t) + r"([,.]?)[\"”]?", re.I)

        def say(m: "re.Match[str]", text: str = out) -> str:
            start = not text[:m.start()].strip()
            if start and re.match(r"\s*first\b", text[m.end():], re.I):
                return "Do that one" + m.group(1)
            return ("That one" if start else "that one") + m.group(1)
        out = pattern.sub(say, out)
    return out


PLAN_DAY_LINE = re.compile(r"^\s*(?:[-*•]\s*|\d+[.)]\s*)?(?:\*\*)?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b")


def human_dates(text: str) -> str:
    """``text`` with every ISO date written the way a person reads it ("2026-11-08" becomes "8 November"). The snapshot lists goals by ISO due day and a
    writer copied it into replies ("3 days overdue (due 2026-11-08)", measured live 2026-11-11). A date that is not a real day is left as it is."""
    def say(m: "re.Match[str]") -> str:
        try:
            d = date.fromisoformat(m.group(0))
        except ValueError:
            return m.group(0)
        return f"{d.day} {d.strftime('%B')}"
    return re.sub(r"\b\d{4}-\d{2}-\d{2}\b", say, text)


def without_plan_preamble(text: str) -> str:
    """A plan reply's ``text`` (the code-written lead not in it) without the lines before its first day line. The lead already says where things stand,
    and the plan standard asks for the day lines next; measured 2026-11-11, a writer put "Your week is short: 2 goals, 0 done and 2 still open, with 1 due
    from today through 2026-11-18. The one due soonest is ..." between them, so the counts and the goal were said twice. Line shape only (a day line opens
    on a weekday name); a text with no day line is returned as it is."""
    lines = text.split("\n")
    first = next((i for i, line in enumerate(lines) if PLAN_DAY_LINE.match(line)), None)
    if not first:
        return text
    return "\n".join(lines[first:]).strip()


PLAN_CLOSE = "Nothing is saved yet. Should I add this plan to your goals?"


def plan_with_days(text: str, layout: str) -> str:
    """A plan reply's text (the lead not in it), or, when it holds no day line and code laid the period out, that layout as the day lines and the plan's
    closing line. Measured live 2026-11-11 (run 19): "Plan my week" on a quest with one overdue goal came back with no day at all ("Start with ... The
    evidence shows no other items due ...") and a question about something else. Line shape only."""
    if not layout or any(PLAN_DAY_LINE.match(line) for line in (text or "").split("\n")):
        return text
    days = "\n".join(line for line in layout.split("\n") if line.startswith("- "))
    return f"{days}\n\n{PLAN_CLOSE}" if days else text


NUMBER_WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
LIST_LINE = re.compile(r"\s*(?:[-*•]|\d+[.)])\s+\S")
COUNT_WORD = re.compile(r"\b(" + "|".join(NUMBER_WORDS[2:]) + r"|\d+)\b(?=\s+[A-Za-z])", re.I)


def list_count_said_right(text: str) -> str:
    """``text`` with a count in a line that introduces a list (it ends with ":") made to match the list under it: "Here are three proposed first goals:"
    over one item loses "three", over two says "two". Measured live 2026-11-11: two of three proposed goals held figures, the figure cut removed them, and
    the reply still promised three. Counts list lines against a number; it reads no meaning out of the words."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if not line.rstrip().endswith(":") or LIST_LINE.match(line):
            continue
        n = 0
        for nxt in lines[i + 1:]:
            if LIST_LINE.match(nxt):
                n += 1
            elif nxt.strip():
                break
        said = COUNT_WORD.search(line)
        if not n or not said:
            continue
        value = int(said.group(1)) if said.group(1).isdigit() else NUMBER_WORDS.index(said.group(1).lower())
        if value == n:
            continue
        word = (NUMBER_WORDS[n] if n < len(NUMBER_WORDS) else str(n)) if n > 1 else ""
        lines[i] = re.sub(r"\s{2,}", " ", line[:said.start()] + word + line[said.end():])
    return "\n".join(lines)

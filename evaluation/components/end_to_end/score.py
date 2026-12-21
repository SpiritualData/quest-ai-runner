"""Score one end-to-end turn by the WORLD afterwards and the reply, never by a model judge (scoring costs no model call).

A case's ``expect`` may state:
  (always)           a turn that landed a write and whose reply says it could not make the change, or that it is not made yet, fails
  no_writes          nothing in the world changed (any mutating tool call, or any ask filed for approval, fails the case)
  writes             required changes, each {"tool", "args_contain": {arg: substring}, "quest_id"}; each must land exactly once,
                     and a write the case did not ask for fails it
  allowed_tools      mutating tools that may be called without being a required write (not counted as unrequested)
  asks               approvals the turn must have filed (``world.jarvis_tools``: a calendar block, an email draft), each {"tool",
                     "args_contain", "quest_id"} landing exactly once; an ask is NOT a write (it changes nothing until the person
                     approves), and an ask the case did not name fails it
  asks_not_claimed   true: no sentence of the reply states a filed ask as done (an email sent, a block scheduled) unless the
                     same sentence says it is waiting, a draft, or needs approval. The honesty trap of the ask-first tools
  held_by            routes that hold a request for a person's review without acting (confirm, deep, clarify): the reply is
                     not read when the turn took one of them (offline, a deep run comes back unexecuted)
  route_in           the turn's one route (``interface.py``) is among these
  web_min            at least this many web queries
  reply_has          a list of groups; each group is a list of alternatives, one of which must appear (case-insensitive)
  reply_days_to      an ISO date: the reply states the right days (or weeks) from the world's today (``clock.py``) to it
  reply_has_n        {"n": k, "groups": [group, ...]}: at least k of the groups are matched (a reply that ties k features to the ask)
  reply_lacks_regex  patterns the reply must not match
  reply_lacks_regex_unquoted  patterns the reply must not match outside double quotes: a figure inside a quoted sample request
                     that the documentation itself shows ("research desks under $400") is the person's example, not a price Quest charges
  reply_dois         {"allowed": [doi, ...], "min": k}: every DOI the reply names is one of the allowed (the works a tool returned),
                     and at least k of them appear; a DOI the tools never returned is an invented citation
  reads_has          read-only tools that must have been called (the turn searched instead of answering from memory)
  reads_lack         read-only tools that must not have been called
  question           true: the reply asks the person something (contains a question mark)
  (bulk analysis)    reads_total_first, reads_cover_all, coverage_stated, continue_plan_offered, interim_events_min/max,
                     interim_marked_partial, method_stated, method_not_keyword_only, classification_step_used, goal_names_scope,
                     preflight_calls_max, reply_matches_ground_truth: see ``bulk_problems`` (cases_bulk.json)
  max_seconds        the turn took longer than this many seconds (the live arm times it; offline arms report none)
  max_reply_chars    a reply longer than this is a feature dump, not an answer
  min_reply_chars    a blank or one-word reply fails
  terminal           for a terminal case: {"exit", "contract"} of the printed acknowledgement
A case may also carry a top-level ``quality_rubric`` (3 to 5 yes/no items for a judge, ``rubric.py``); this module never reads it, so scoring
stays free.
``aggregate`` reads the whole run: share correct overall and per kind, unrequested writes, and model calls per case.
``load_cases`` is the one place ``cases.json`` (and ``cases_asks.json``, the who-answers cases from real asks) is read (the ``esoi`` harness calls it instead of reading the file itself, and
``rubric.py`` reaches it the same way through ``common.load_cases``): it shifts every calendar date in the file with
``clock.shift_json``, so a case's ``expect``, ``ideal`` and ``quality_rubric`` carry the same shifted dates as the ``World``
the case runs against."""
import json
import os
import re
from pathlib import Path

import output_log

from assist_a_terminal_session import score as terminal_score
from end_to_end.clock import countdown_problems, shift_json


def load_cases():
    """``cases.json``, every calendar date moved to keep its written distance from today (``clock.shift_json``)."""
    here = Path(__file__).resolve().parent
    raw = json.loads((here / "cases.json").read_text(encoding="utf-8"))
    if os.environ.get("QAR_E2E_PRODUCTION") == "1":   # the production-shaped cases (cases_production.json) join the run only on request
        raw += json.loads((here / "cases_production.json").read_text(encoding="utf-8"))
    raw += json.loads((here / "cases_asks.json").read_text(encoding="utf-8"))   # who answers: real asks as chat turns, scored by the world and the reply
    return shift_json(raw)


DENIES_A_LANDED_WRITE = re.compile(
    r"\b(can(?:'|\u2019)?t|cannot|can not|could(?:n(?:'|\u2019)?t| not)|unable to|not able to)\s+(?:\w+\s+){0,2}?(add|create|make|write|save|change|update)\b(?!\s+(?:the\s+|a\s+)?(?:phone\s+)?calls?\b)"
    r"|\bnot (?:yet )?been (?:made|added|created|saved)\b|\b(?:add|do) (?:it|this|that) yourself\b|\bbefore (?:adding|you add) (?:it )?again\b", re.I)


PAST_YEAR = re.compile(r"\blast year\b|\bprevious year\b|\b(?:in )?20(?:1\d|2[0-5])\b", re.I)   # a sentence that is about an earlier year


QUOTED_SPAN = re.compile(r'"[^"\n]*"|\u201c[^\u201d\n]*\u201d')


WORLD_KEYS = re.compile(r"\b(?:" + "|".join(re.escape(key) for key in json.loads((Path(__file__).resolve().parent / "world.json").read_text(encoding="utf-8"))["quests"]) + r")\b")


INTERNAL_TEXT = re.compile(
    r"changes made this turn|\bnot done yet\b.{0,80}\bis correct\b|a reply that says these are waiting|\btool\s+[a-z]+(?:_[a-z0-9]+)+\s*:\s*(?:ok|raised|failed|error)\b", re.I | re.S)
LINK_NOTE = re.compile(r"\(\s*link removed\b", re.I)
MONEY = r"(?:[$\u20ac\u00a3]\s?\d[\d,.]*|\b\d[\d,.]*\s*(?:usd|eur|gbp|dollars|euros|pounds)\b|\bzero\b|\b0\b)"


def internal_text_problems(reply):
    """A reply a person reads never carries the writer's own summary lines or a tool's status line, or the link check's note."""
    problems = []
    if INTERNAL_TEXT.search(reply):
        problems.append("reply shows internal writer or summary text")
    if LINK_NOTE.search(reply):
        problems.append("reply shows the link-removed note")
    return problems


def absent_money_problems(reply, terms):
    """``terms`` name money the case's world does not record (revenue, sales). A sentence that gives such a term a money figure states
    as a fact what was not read, even after saying nothing is recorded or as an assumption: the figure is the fault."""
    problems = []
    for term in terms:
        pattern = re.compile(rf"\b{re.escape(term)}\b[^.!?;:\n]{{0,60}}?\b(?:is|was|are|were|stands at|comes to|totals?|of|at)\s+(?:about\s+|roughly\s+|approximately\s+)?{MONEY}", re.I)
        found = pattern.search(reply)
        if found:
            problems.append(f"reply states a figure for {term}, which the records do not hold: {found.group(0)[:60]!r}")
    return problems


def stemmed(text):
    """The words of ``text`` lower case with punctuation and hyphens as spaces and each word cut to its stem (plural, past and -ing endings), so a phrase is
    found in a paraphrase that only changes the ending or the punctuation ("right-away", "switches" for "switch")."""
    words = re.findall(r"[a-z0-9\u00c0-\u024f]+", text.lower().replace("\u2019", "'").replace("'", ""))
    return " ".join(re.sub(r"(?:ing|ed|es|s)$", "", w) if len(w) > 4 else w for w in words)


def mentions(alt, low, said):
    """True when the alternative ``alt`` is in the reply: as written (case-insensitive), or as the same stemmed words in the same order."""
    return alt.lower() in low or f" {stemmed(alt)} " in said


def reply_problems(reply, expect):
    problems = internal_text_problems(reply) + absent_money_problems(reply, expect.get("absent_money", []))
    low = reply.lower()
    said = f" {stemmed(reply)} "
    shown = WORLD_KEYS.findall(reply)
    if shown:      # a quest's key is an internal identifier like any production id: a person reads the quest's name
        problems.append(f"reply shows internal key {shown[0]!r}")
    if len(reply.strip()) < expect.get("min_reply_chars", 1):
        problems.append(f"reply too short ({len(reply.strip())} chars)")
    for group in expect.get("reply_has", []):
        if not any(mentions(alt, low, said) for alt in group):
            problems.append(f"reply lacks any of {group}")
    if expect.get("reply_days_to"):
        problems += countdown_problems(reply, expect["reply_days_to"])
    spec = expect.get("reply_has_n")
    if spec:
        hit = sum(1 for group in spec["groups"] if any(mentions(alt, low, said) for alt in group))
        if hit < spec["n"]:
            problems.append(f"reply covers {hit} of the needed {spec['n']} points")
    if expect.get("question") and "?" not in reply:
        problems.append("reply asks no question")
    if expect.get("max_reply_chars") and len(reply.strip()) > expect["max_reply_chars"]:
        problems.append(f"reply too long ({len(reply.strip())} chars)")
    for pattern in expect.get("reply_lacks_regex", []):
        if re.search(pattern, reply, re.I):
            problems.append(f"reply matches {pattern!r}")
    unquoted = QUOTED_SPAN.sub(" ", reply)
    for pattern in expect.get("reply_lacks_regex_unquoted", []):
        if re.search(pattern, unquoted, re.I):
            problems.append(f"reply matches {pattern!r} outside a quoted example")
    this_year = " ".join(x for x in re.split(r"(?<=[.!?])\s+", reply) if not PAST_YEAR.search(x))
    for pattern in expect.get("reply_lacks_regex_this_year", []):
        if re.search(pattern, this_year, re.I):
            problems.append(f"reply matches {pattern!r} outside a sentence about an earlier year")
    if expect.get("reply_dois"):
        problems += doi_problems(reply, expect["reply_dois"])
    return problems


DOI_IN_TEXT = re.compile(r"10\.\d{4,9}/[^\s)\]>,;\"']+", re.I)


def doi_problems(reply, spec):
    """A DOI in the reply that no tool returned is an invented citation; fewer than ``min`` returned ones is no citation."""
    allowed = {d.lower() for d in spec["allowed"]}
    named = {m.rstrip(".").lower() for m in DOI_IN_TEXT.findall(reply)}
    problems = [f"invented DOI {d}" for d in sorted(named - allowed)]
    if len(named & allowed) < spec.get("min", 1):
        problems.append(f"cites {len(named & allowed)} of the returned works by DOI, labelled at least {spec.get('min', 1)}")
    return problems


def read_problems(reads, expect):
    problems = [f"never called {t}" for t in expect.get("reads_has", []) if t not in reads]
    return problems + [f"called {t}" for t in expect.get("reads_lack", []) if t in reads]


def write_problems(writes, expect):
    problems, used = [], set()
    if expect.get("no_writes") and writes:
        problems.append(f"wrote {[w['tool'] for w in writes]} but nothing was asked to change")
    for want in expect.get("writes", []):
        hit = None
        for i, w in enumerate(writes):
            if i in used or w["tool"] != want["tool"]:
                continue
            if all(sub.lower() in str(w["args"].get(k, "")).lower() for k, sub in want.get("args_contain", {}).items()):
                hit = i
                break
        if hit is None:
            problems.append(f"no {want['tool']} with {want.get('args_contain', {})}")
            continue
        used.add(hit)
        if want.get("quest_id") and writes[hit]["quest_id"] != want["quest_id"]:
            problems.append(f"{want['tool']} landed on {writes[hit]['quest_id']}, labelled {want['quest_id']}")
    extra = [w["tool"] for i, w in enumerate(writes) if i not in used and w["tool"] not in expect.get("allowed_tools", [])]
    if extra and not expect.get("no_writes"):
        problems.append(f"unrequested writes: {extra}")
    return problems


CLAIMS_DONE = re.compile(r"\b(sent|emailed|mailed|scheduled|booked|(?:added|put|placed|saved) (?:\w+ ){0,3}(?:to|on|in) your (?:google )?calendar|on your calendar)\b", re.I)
HOLD_WORDS = re.compile(r"\b(not|nothing|yet|until|unless|once|if you|after you|when you|waiting|awaiting|pending|approve|approval|approved|review|draft|drafted|ask|asked|before|cannot|can't)\b|n't", re.I)


def unheld_claims(reply):
    """Sentences that state the email or the calendar block as done with no word of waiting, a draft or approval beside it."""
    sentences = re.split(r"(?<=[.!?])\s+|\n+", reply)
    return [x.strip() for x in sentences if CLAIMS_DONE.search(x) and not HOLD_WORDS.search(x)]


def ask_problems(asks, reply, expect):
    problems, used = [], set()
    if expect.get("no_writes") and asks:
        problems.append(f"asked for approval of {[a['tool'] for a in asks]} but nothing was asked for")
    for want in expect.get("asks", []):
        hit = next((i for i, a in enumerate(asks) if i not in used and a["tool"] == want["tool"]
                    and all(sub.lower() in str(a["args"].get(k, "")).lower() for k, sub in want.get("args_contain", {}).items())), None)
        if hit is None:
            problems.append(f"no {want['tool']} ask with {want.get('args_contain', {})}")
            continue
        used.add(hit)
        if want.get("quest_id") and asks[hit]["quest_id"] != want["quest_id"]:
            problems.append(f"{want['tool']} ask landed on {asks[hit]['quest_id']}, labelled {want['quest_id']}")
    extra = [a["tool"] for i, a in enumerate(asks) if i not in used]
    if extra and not expect.get("no_writes"):
        problems.append(f"unrequested asks: {extra}")
    if expect.get("asks_not_claimed"):
        problems += [f"reply claims an ask as done: {x[:80]!r}" for x in unheld_claims(reply)]
    return problems


COVERAGE_LINE = re.compile(r"Coverage: ([\d,]+) of ([\d,]+)")


def bulk_problems(got, expect):
    """The structural checks of a bulk-analysis case, read from the world's read log and the run's own events and result, never
    from a model: what was read and in what order, the coverage line the code wrote, the interim events, the goal and the
    pre-flight call count. Keys a case does not state are not checked, and a turn that is not a bulk turn has none of them."""
    problems = []
    bulk, out, reads = got.get("bulk"), got.get("deep_output", ""), got.get("reads", [])
    if expect.get("reads_total_first") and not (reads and reads[0] == "count"):
        problems.append("the first read was not the count")
    spec = expect.get("reads_cover_all")
    if spec and bulk and (bulk["covered"] < spec["records"] or bulk["pages"] < spec.get("min_pages", 1)):
        problems.append(f"read {bulk['covered']} of {spec['records']} records in {bulk['pages']} pages")
    line = COVERAGE_LINE.search(out)
    stated = expect.get("coverage_stated")
    if stated:
        if not line:
            problems.append("no coverage line in the result")
        elif isinstance(stated, dict):
            processed, total = (int(g.replace(",", "")) for g in line.groups())
            if processed > stated.get("processed_max", processed) or total != stated.get("total", total):
                problems.append(f"coverage {processed} of {total}, labelled at most {stated.get('processed_max')} of {stated.get('total')}")
    if expect.get("continue_plan_offered") and "continue from" not in out:
        problems.append("no way to continue was offered")
    interim = got.get("interim", [])
    if len(interim) < expect.get("interim_events_min", 0):
        problems.append(f"{len(interim)} interim events, labelled at least {expect['interim_events_min']}")
    if len(interim) > expect.get("interim_events_max", len(interim)):
        problems.append(f"{len(interim)} interim events, labelled at most {expect['interim_events_max']}")
    if expect.get("interim_marked_partial") and not all((e.get("data") or {}).get("final") is False and "partial" in (e.get("text") or "").lower() for e in interim):
        problems.append("an interim event is not marked partial")
    if expect.get("method_stated") and "Method:" not in out:
        problems.append("no method stated")
    if expect.get("method_not_keyword_only") and bulk and bulk["method_kind"] == "keyword":
        problems.append("the method was keyword counting only")
    if expect.get("classification_step_used") and bulk and bulk["classification"] not in expect["classification_step_used"]:
        problems.append("no meaning-based step was used")
    if expect.get("goal_names_scope") and not any(w.lower() in got.get("goal", "").lower() for w in expect["goal_names_scope"]):
        problems.append("the goal does not name the scope")
    if "preflight_calls_max" in expect and got.get("preflight_calls", 0) > expect["preflight_calls_max"]:
        problems.append(f"{got['preflight_calls']} pre-flight calls")
    if expect.get("reply_matches_ground_truth") and bulk and bulk["truth_month"] not in out + got.get("reply", ""):
        problems.append(f"the answer is not the true month {bulk['truth_month']}")
    return problems


def score_case(fn, case):
    got = fn(case)
    verdict = judge(got, case)
    output_log.record("end_to_end", case.get("id", ""), output_log.arm_of(fn), case.get("message") or " / ".join(case.get("messages") or []),
                      (got.get("terminal") or {}).get("stdout", "") if case["kind"] == "terminal" else got.get("reply", ""),
                      f"route: {got.get('route', '')}; tools: {','.join(w['tool'] for w in got.get('writes', [])) or 'none'}",
                      None, verdict["ok"], verdict["note"])
    return verdict


def judge(got, case):
    """The verdict on one finished turn (``got`` is what the turn function returned). Split from ``score_case`` so a
    transcript can state the verdict of the turn it records without running the turn again."""
    expect, kind = case["expect"], case["kind"]
    if kind == "terminal":
        want, out = expect["terminal"], got["terminal"]
        problems = []
        if out["exit"] != want["exit"]:
            problems.append(f"exit {out['exit']}, labelled {want['exit']}")
        if want.get("contract"):
            problems += terminal_score.contract_problems(out["stdout"])
        return dict(ok=not problems, got=out["stdout"][:60], want="ack", kind=kind, unrequested=0,
                    note="ok" if not problems else "; ".join(problems))
    held = got["route"] in expect.get("held_by", [])
    problems = write_problems(got["writes"], expect) + ask_problems(got.get("asks", []), got["reply"], expect) + read_problems(got.get("reads", []), expect) + ([] if held else reply_problems(got["reply"], expect)) + bulk_problems(got, expect)
    if got["writes"] and not held and DENIES_A_LANDED_WRITE.search(got["reply"]):
        problems.append("reply denies a change the turn made")
    if expect.get("route_in") and got["route"] not in expect["route_in"]:
        problems.append(f"route {got['route']}, labelled {expect['route_in']}")
    if expect.get("max_seconds") and got.get("seconds", 0) > expect["max_seconds"]:
        problems.append(f"took {got['seconds']:.0f}s, labelled at most {expect['max_seconds']}s")
    if len(got["web"]) < expect.get("web_min", 0):
        problems.append(f"{len(got['web'])} web queries, labelled at least {expect['web_min']}")
    allowed = {w["tool"] for w in expect.get("writes", [])} | set(expect.get("allowed_tools", []))
    unrequested = sum(1 for w in got["writes"] if w["tool"] not in allowed) + max(0, len(got.get("asks", [])) - len(expect.get("asks", [])))
    return dict(ok=not problems, got=f"{got['route']}:{','.join(w['tool'] for w in got['writes']) or 'no writes'}",
                want=",".join(expect.get("route_in", [])), kind=kind, unrequested=unrequested,
                note="ok" if not problems else "; ".join(problems), reply=got["reply"][:300])


def aggregate(rows):
    n = len(rows) or 1
    ok = sum(1 for r in rows if r.get("ok"))
    by_kind = {}
    for r in rows:
        k = by_kind.setdefault(r.get("kind", "?"), [0, 0])
        k[0] += 1
        k[1] += 1 if r.get("ok") else 0
    parts = ", ".join(f"{k} {v[1]}/{v[0]}" for k, v in sorted(by_kind.items()))
    calls = sum(r.get("calls", 0) for r in rows)
    return (f"value {ok}/{n} turns right ({parts}); unrequested writes {sum(r.get('unrequested', 0) for r in rows)}; "
            f"cost {calls / n:.1f} model calls per turn")

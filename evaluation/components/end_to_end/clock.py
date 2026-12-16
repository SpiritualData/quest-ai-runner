"""The world's calendar. The world's "today" is the real clock (the model under test also sees the real date in its own
system prompt, so a pinned date would contradict it), and every date-dependent expectation is computed from that same
day at scoring time. ``E2E_TODAY`` (YYYY-MM-DD) pins it for a reproducible run.

The fixture itself (``world.json``, ``cases.json``, ``cases_guidance.json``, ``cases_bulk.json``) is written against one
fixed day, the ANCHOR, 2026-10-29: the last commit that touched ``world.json`` before the clock went dynamic
(38591208, 2026-10-31) deleted a literal ``"today": "2026-10-29"`` key from it, and every quest date in the file was
written to be a sensible distance from that day (the race 22 Nov 2026 is 24 days out, the goals due 31 Oct/5 Nov are
days away, 28 Oct is a few days before it). ``shift_json`` moves every calendar date it finds in a loaded object by
``(world_today() - ANCHOR).days``, so the fixture keeps the SAME distances from "today" on any day it runs, instead of
drifting into the past. ``world.py`` applies it to ``world.json``'s quests and docs on every ``World()``; ``load_cases``
below applies it to ``cases.json`` for ``esoi``'s harness (and so for ``rubric.py``, which reads cases the same way);
``cases_guidance.json`` and ``cases_bulk.json`` go through ``shift_json`` too, in ``guidance_live.py`` and the bulk
test. With ``E2E_TODAY`` pinned to the ANCHOR the shift is zero and every file reads byte-for-byte as written.

Shifted: ISO dates (``YYYY-MM-DD``, including the date part of an ISO datetime like a calendar block's ``start``), ISO
week tags (``YYYY_Wnn``), year-month period tags (``YYYY_MM``), and "D Mon[ YYYY]" day-month(-year) text, wherever they
appear in a value (a message, a reply, a tool arg, a web fixture snippet, a doc excerpt, a rubric item): these are the
world's calendar facts. A weekday name immediately beside a shifted date (``Saturday 22 Nov``) is recomputed to match,
never left pointing at the date's old weekday. A bare ordinal with no month ("the 12th") is left alone: it is
ambiguous and, in this fixture, only ever one alternative inside an OR group that also carries a properly shifted
form. NOT shifted: the ``source`` field of a case or a doc (provenance: a meeting date, a "docs checked on" date, a
file path), and anything in ``jarvis_tools.py``'s tool-parameter descriptions (an illustrative "for example 2026-11-02
T09:00:00", not a fact of this world). A bare weekday word in a message with no attached date ("restart from Monday")
is also left alone: the live model resolves it against the real "today" it is given, which this shift does not touch.
"""
import datetime
import os
import re

NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]

ANCHOR = datetime.date(2026, 10, 29)

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]
MONTH_INDEX = {name[:3].lower(): i + 1 for i, name in enumerate(MONTHS)}
MONTH_PATTERN = "|".join(f"{name[:3]}(?:{name[3:]})?" for name in MONTHS)
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAY_PATTERN = "|".join(f"{name[:3]}(?:{name[3:]})?" for name in WEEKDAY_NAMES)

ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
ISO_WEEK = re.compile(r"(?<!\d)(\d{4})_W(\d{1,2})(?!\d)")
YEAR_MONTH = re.compile(r"(?<!\d)(\d{4})_(\d{2})(?!\d)")
DAY_MONTH = re.compile(rf"(?:\b((?:{WEEKDAY_PATTERN})\.?,?)\s+)?\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({MONTH_PATTERN})\.?(?:,?\s*(\d{{4}}))?\b",
                       re.IGNORECASE)
MONTH_DAY = re.compile(rf"\b({MONTH_PATTERN})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s*(\d{{4}}))?\b", re.IGNORECASE)


def shift_days(today=None):
    """Days from the ANCHOR to ``today`` (or the current ``world_today()``): 0 when ``today`` is the ANCHOR itself."""
    return ((today or world_today()) - ANCHOR).days


def _render_like(sample, word):
    """``word`` cased to match how ``sample`` was written: all upper, all lower, or title case (the default)."""
    if sample.isupper():
        return word.upper()
    if sample.islower():
        return word.lower()
    return word.title()


def shift_text(text, delta=None):
    """Every calendar date written into ``text`` (ISO date, ISO week, year-month period, "D Mon[ YYYY]", with an
    adjoining weekday name recomputed) moved by ``delta`` days (the current ``shift_days()`` when omitted). A date
    that cannot be formed (29 Feb in a non-leap shifted year, and so on) is left exactly as written."""
    delta = shift_days() if delta is None else delta
    if not delta or not isinstance(text, str):
        return text

    def iso_date(match):
        year, month, day = (int(g) for g in match.groups())
        try:
            shifted = datetime.date(year, month, day) + datetime.timedelta(days=delta)
        except ValueError:
            return match.group(0)
        return shifted.isoformat()

    def iso_week(match):
        year, week = int(match.group(1)), int(match.group(2))
        try:
            monday = datetime.date.fromisocalendar(year, week, 1)
        except ValueError:
            return match.group(0)
        shifted = monday + datetime.timedelta(days=delta)
        new_year, new_week, _ = shifted.isocalendar()
        return f"{new_year}_W{new_week:02d}"

    def year_month(match):
        year, month = int(match.group(1)), int(match.group(2))
        try:
            first = datetime.date(year, month, 1)
        except ValueError:
            return match.group(0)
        shifted = first + datetime.timedelta(days=delta)
        return f"{shifted.year}_{shifted.month:02d}"

    def day_month(match):
        weekday_word, day, month_word, year = match.groups()
        month = MONTH_INDEX[month_word[:3].lower()]
        try:
            original = datetime.date(int(year) if year else ANCHOR.year, month, int(day))
        except ValueError:
            return match.group(0)
        shifted = original + datetime.timedelta(days=delta)
        month_base = month_word.rstrip(".")
        new_month = MONTHS[shifted.month - 1] if len(month_base) > 3 else MONTHS[shifted.month - 1][:3]
        rendered_month = _render_like(month_base, new_month) + ("." if month_word.endswith(".") else "")
        out = f"{shifted.day} {rendered_month}" + (f" {shifted.year}" if year else "")
        if weekday_word:
            weekday_base = weekday_word.rstrip(".,")
            new_weekday = WEEKDAY_NAMES[shifted.weekday()] if len(weekday_base) > 3 else WEEKDAY_NAMES[shifted.weekday()][:3]
            out = f"{_render_like(weekday_base, new_weekday)} {out}"
        return out

    def month_day(match):
        month_word, day, year = match.groups()
        month = MONTH_INDEX[month_word[:3].lower()]
        try:
            original = datetime.date(int(year) if year else ANCHOR.year, month, int(day))
        except ValueError:
            return match.group(0)
        shifted = original + datetime.timedelta(days=delta)
        month_base = month_word.rstrip(".")
        new_month = MONTHS[shifted.month - 1] if len(month_base) > 3 else MONTHS[shifted.month - 1][:3]
        rendered_month = _render_like(month_base, new_month) + ("." if month_word.endswith(".") else "")
        return f"{rendered_month} {shifted.day}" + (f" {shifted.year}" if year else "")

    text = ISO_DATE.sub(iso_date, text)
    text = ISO_WEEK.sub(iso_week, text)
    text = YEAR_MONTH.sub(year_month, text)
    text = DAY_MONTH.sub(day_month, text)
    return MONTH_DAY.sub(month_day, text)


def shift_json(obj, delta=None, skip_keys=frozenset({"source"})):
    """``obj`` (parsed JSON: dict, list, or string) with every calendar date in its string leaves moved by ``delta``
    days. A dict value under a key in ``skip_keys`` is kept exactly as written (provenance, never a world date)."""
    delta = shift_days() if delta is None else delta
    if isinstance(obj, dict):
        return {k: (v if k in skip_keys else shift_json(v, delta, skip_keys)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [shift_json(v, delta, skip_keys) for v in obj]
    if isinstance(obj, str):
        return shift_text(obj, delta)
    return obj


def world_today():
    """``E2E_TODAY`` when set, else the real date, read once and then held for the rest of the process (written back to ``E2E_TODAY``,
    so a run that crosses midnight scores against the same day its cases and worlds were built for, and any child process agrees)."""
    pinned = os.environ.get("E2E_TODAY")
    if not pinned:
        pinned = os.environ["E2E_TODAY"] = datetime.date.today().isoformat()
    return datetime.date.fromisoformat(pinned)


def days_until(iso_date, today=None):
    return (datetime.date.fromisoformat(iso_date) - (today or world_today())).days


def fill_calendar(text, today=None):
    """Resolve ``{days_until:YYYY-MM-DD}`` and ``{weeks_until:YYYY-MM-DD}`` (one decimal) in a case's ideal reply."""
    def resolve(match):
        days = days_until(match.group(2), today)
        return str(days) if match.group(1) == "days" else f"{days / 7:.1f}"
    return re.sub(r"\{(days|weeks)_until:(\d{4}-\d{2}-\d{2})\}", resolve, text)


def countdown_problems(reply, iso_date, today=None):
    """A reply to 'how long until <date>' must state the right number of days, or the right number of weeks (whole, to one
    decimal, or a half). A wrong day count with no right figure fails."""
    days = days_until(iso_date, today)
    low = reply.lower()
    if re.search(rf"(?<![\d.]){days}\s*(?:more\s+)?days?\b", low):
        return []
    weeks = days / 7
    forms = {f"{weeks:.1f}", f"{int(weeks)}", f"{round(weeks)}"}
    if int(weeks) != weeks and weeks - int(weeks) >= 0.45 and weeks - int(weeks) <= 0.55:
        forms.add(f"{int(weeks)} and a half")
        forms.add(f"{int(weeks)} 1/2")
    for form in forms:
        if re.search(rf"(?<![\d.]){re.escape(form)}\s*weeks?\b", low):
            return []
        if form.isdigit() and int(form) < len(NUMBER_WORDS) and re.search(rf"\b{NUMBER_WORDS[int(form)]}\s+weeks?\b", low):
            return []
    return [f"reply gives no correct countdown to {iso_date} ({days} days, about {weeks:.1f} weeks)"]

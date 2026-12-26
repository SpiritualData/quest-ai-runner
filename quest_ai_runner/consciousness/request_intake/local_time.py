"""local_time — the ONLY place ``zoneinfo`` is touched in this repo.

Autopilot needs to reason about a person's OWN wall clock (a quest's ``run_time`` +
``run_timezone``), not the runner host's. Every place that needs to do so goes through the four
small functions here instead of touching ``zoneinfo``/``datetime`` tz arithmetic directly, so the
degradation rule stays enforced in exactly one place: an unreadable or missing zone name NEVER
raises and NEVER silently substitutes UTC (a runner in, say, US/Pacific would have every existing
schedule move by 7-8 hours). It degrades to the runner's own local clock, which is the same
fallback ``tasks_due_now`` already used before any of this existed.

See ``quest_autopilot_design.md``'s autopilot spec (section A4) for why UTC is never the fallback,
and C1 for this module's exact contract.
"""
from __future__ import annotations

import contextlib
import logging
from contextvars import ContextVar
from datetime import date, datetime, timezone, tzinfo
from typing import Any, Iterator, Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

log = logging.getLogger("quest-ai-runner.local_time")

__all__ = ["resolve_zone", "now_in_zone", "today_in_zone", "scheduled_moment", "person_clock", "person_today", "person_day"]

# Distinct bad zone names already warned about, so a persistently misconfigured quest logs once
# ever (per process) rather than once per scan forever.
_WARNED_BAD_ZONES: set = set()


def resolve_zone(name: Optional[str]) -> Optional[tzinfo]:
    """``ZoneInfo(name)``, or ``None`` for an empty, unknown, or unloadable name.

    Never raises. An empty/absent name is the ordinary "no zone configured" case and logs
    nothing. A name that fails to resolve (a typo, or a minimal host with no tzdata) logs a
    WARNING once per distinct bad name and degrades quietly on every later call, so a standing
    misconfiguration cannot spam the log once per scan.
    """
    text = str(name or "").strip()
    if not text:
        return None
    try:
        return ZoneInfo(text)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        if text not in _WARNED_BAD_ZONES:
            _WARNED_BAD_ZONES.add(text)
            log.warning(
                "autopilot: timezone %r could not be resolved (unknown IANA name, or tzdata is "
                "unavailable on this host) — falling back to the runner's local clock instead",
                text)
        return None


def now_in_zone(name: Optional[str], now: Optional[datetime] = None) -> datetime:
    """The current moment expressed in ``name``, or a local fallback when the zone is unknown.

    ``now`` anchors the computation at a specific instant instead of the wall clock (tests, and a
    single scan comparing every task against one frozen moment). It may be aware (converted with
    ``astimezone``, correct regardless of its own tzinfo) or naive (treated as UTC, matching the
    convention this repo already uses for a naive stored timestamp -- see ``autopilot._parse_dt``).

    Returns an AWARE datetime in ``name`` when the zone resolves. When it does not, the result is
    expressed on the RUNNER'S OWN clock -- the same value ``tasks_due_now`` used everywhere
    before per-quest timezones existed.

    That last part is the whole point of the fallback and it is easy to get wrong: returning an
    aware ``now`` unchanged would hand back a UTC reading, and callers take ``.date()`` off this.
    A runner in US/Pacific asking "what day is it" at 22:05 local got tomorrow's date, so a daily
    pass was scheduled a day late and the person's morning brief simply did not arrive. A naive
    ``now`` is already a local reading by this repo's convention and is passed through untouched.
    """
    zone = resolve_zone(name)
    if zone is None:
        if now is None:
            return datetime.now()
        # Aware -> the runner's local zone (astimezone() with no argument), never UTC.
        return now.astimezone() if now.tzinfo is not None else now
    if now is None:
        return datetime.now(zone)
    if now.tzinfo is not None:
        return now.astimezone(zone)
    return now.replace(tzinfo=timezone.utc).astimezone(zone)


def today_in_zone(name: Optional[str], now: Optional[datetime] = None) -> date:
    """Today's calendar date in ``name`` (or the local fallback date when the zone is unknown)."""
    return now_in_zone(name, now).date()


def scheduled_moment(date_str: str, time_str: Optional[str],
                      name: Optional[str]) -> Optional[datetime]:
    """``'YYYY-MM-DD'`` + ``'HH:MM'`` read as a wall-clock reading in ``name``.

    Returns an AWARE datetime when ``name`` resolves, a NAIVE one when it does not (the local
    fallback -- comparable directly against a naive ``datetime.now()``), or ``None`` when
    ``date_str``/``time_str`` cannot be parsed at all. An empty ``time_str`` means midnight,
    matching ``tasks_due_now``'s existing convention.
    """
    text = str(date_str or "").strip()
    if not text:
        return None
    clock = str(time_str or "00:00").strip()[:5]
    try:
        naive = datetime.strptime(f"{text} {clock}", "%Y-%m-%d %H:%M")
    except ValueError:
        return None
    zone = resolve_zone(name)
    if zone is None:
        return naive
    return naive.replace(tzinfo=zone)


#: The clock of the person a request is for, while it is carried out. Unset, it is this machine's own.
PERSON_ZONE: ContextVar[Optional[tzinfo]] = ContextVar("person_zone", default=None)


@contextlib.contextmanager
def person_clock(now: Any) -> Iterator[None]:
    """Run the block on the clock ``now`` is written in (an aware datetime, or its ISO text): what day it is and what day a record was made are then the person's, wherever
    this runs. A ``now`` without a zone changes nothing."""
    if isinstance(now, str):
        try:
            now = datetime.fromisoformat(now.replace("Z", "+00:00"))
        except ValueError:
            now = None
    zone = getattr(now, "tzinfo", None)
    token = PERSON_ZONE.set(zone or PERSON_ZONE.get())
    try:
        yield
    finally:
        PERSON_ZONE.reset(token)


def person_today() -> date:
    """Today's date for the person the request is for."""
    return datetime.now(PERSON_ZONE.get()).date()


def person_day(moment: Any) -> str:
    """The day ``moment`` (a stored stamp, UTC where it names no zone) falls on for the person, as ``YYYY-MM-DD``. A plain date, and a stamp of exactly midnight, which is how a
    date is stored, is that date. What is no date comes back as its first ten characters."""
    text = moment.isoformat() if isinstance(moment, (date, datetime)) else str(moment or "")
    try:
        made = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return text[:10]
    if (made.hour, made.minute, made.second, made.microsecond) == (0, 0, 0, 0):
        return made.date().isoformat()
    return (made if made.tzinfo else made.replace(tzinfo=timezone.utc)).astimezone(PERSON_ZONE.get()).date().isoformat()

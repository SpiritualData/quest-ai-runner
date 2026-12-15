"""Offline tests for the end_to_end fixture's date shift (``end_to_end/clock.py``: ``ANCHOR``, ``shift_days``, ``shift_text``,
``shift_json``). No model call, no network.
Run: .venv/bin/python3 -m pytest evaluation/components/test_end_to_end_clock_shift.py -q -p no:cacheprovider"""
import datetime
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402,F401
from end_to_end import clock  # noqa: E402


def test_pinning_e2e_today_to_the_anchor_is_a_zero_shift(monkeypatch):
    monkeypatch.setenv("E2E_TODAY", clock.ANCHOR.isoformat())
    assert clock.shift_days() == 0
    assert clock.world_today() == clock.ANCHOR


def test_a_zero_shift_leaves_every_fixture_file_byte_for_byte_as_written():
    for name in ("cases.json", "cases_guidance.json", "cases_bulk.json", "world.json"):
        raw = json.loads((HERE / "end_to_end" / name).read_text(encoding="utf-8"))
        assert clock.shift_json(raw, delta=0) == raw, name


def test_every_shifted_date_keeps_its_written_distance_from_today():
    for delta in (0, 2, 40, 200, -5):
        today = clock.ANCHOR + datetime.timedelta(days=delta)
        iso_target = clock.shift_text("2026-11-22", delta=delta)
        assert clock.days_until(iso_target, today=today) == 24   # the race, 24 days out at the ANCHOR, on any pinned day


def test_a_day_month_form_and_its_iso_equivalent_shift_to_the_same_calendar_date():
    for delta in (0, 2, 40, 200, -5):
        iso = clock.shift_text("2026-10-31", delta=delta)
        day_month = clock.shift_text("31 Oct 2026", delta=delta)
        year, month, day = (int(p) for p in iso.split("-"))
        assert day_month == f"{day} {datetime.date(year, month, 1).strftime('%b')} {year}"


def test_the_whole_run_at_two_pinned_days_a_month_apart_and_a_year_apart_agrees_with_the_anchor(monkeypatch):
    anchor_target = "2026-11-22"
    for pinned in (clock.ANCHOR, clock.ANCHOR + datetime.timedelta(days=40), clock.ANCHOR + datetime.timedelta(days=200)):
        monkeypatch.setenv("E2E_TODAY", pinned.isoformat())
        assert clock.days_until(clock.shift_text(anchor_target)) == 24


def test_a_weekday_name_beside_a_shifted_date_is_recomputed_not_left_stale():
    # 22 Nov 2026 is a Sunday; a 3-day shift lands it on a Wednesday, and a weekday word written beside it must follow
    assert clock.shift_text("Sunday 22 Nov 2026", delta=3) == "Wednesday 25 Nov 2026"
    assert clock.shift_text("Sun 22 Nov 2026", delta=3) == "Wed 25 Nov 2026"


def test_month_day_form_shifts_to_the_same_date_as_day_month_form():
    shifted_day_month = clock.shift_text("22 Nov 2026", delta=10)   # -> "2 Dec 2026"
    day, month, year = shifted_day_month.split()
    assert clock.shift_text("Nov 22 2026", delta=10) == f"{month} {day} {year}"


def test_lowercase_regex_style_day_month_and_month_day_forms_shift_to_the_same_date():
    low_day_month = clock.shift_text("14 nov", delta=46)   # -> "30 dec" (no year: the fixture's own year is assumed)
    day, month = low_day_month.split()
    assert clock.shift_text("nov 14", delta=46) == f"{month} {day}"


def test_iso_week_and_year_month_period_tags_shift_by_calendar_month_and_week():
    assert clock.shift_text("2026_W44", delta=0) == "2026_W44"
    monday_44 = datetime.date.fromisocalendar(2026, 44, 1)
    shifted_week = clock.shift_text("2026_W44", delta=40)
    year, week = (int(p) for p in shifted_week.split("_W"))
    want_year, want_week, _ = (monday_44 + datetime.timedelta(days=40)).isocalendar()
    assert (year, week) == (want_year, want_week)   # the tag names the week the shifted Monday actually falls in
    assert clock.shift_text("2026_11", delta=40) == "2026_12"   # November 1 + 40 days is in December
    assert clock.shift_text("2026_11", delta=0) == "2026_11"


def test_an_iso_datetimes_time_of_day_is_never_touched():
    shifted = clock.shift_text("2026-11-06T17:00:00", delta=46)
    assert shifted.endswith("T17:00:00") and shifted != "2026-11-06T17:00:00"


def test_a_non_date_number_is_untouched():
    text = "2,000 USD cap, 2840 runners, phone 12345, 2026_W44 stays put at delta 0"
    assert clock.shift_text(text, delta=0) == text
    assert clock.shift_text("2,000 USD cap, 2840 runners", delta=46) == "2,000 USD cap, 2840 runners"
    assert clock.shift_text("the 12th floor", delta=46) == "the 12th floor"   # a bare ordinal with no month: ambiguous, left alone


def test_a_source_field_is_never_shifted_while_a_sibling_field_is():
    obj = {"source": "checked 2026-10-30, meeting of 2026-10-27", "reply": "due 2026-10-30"}
    shifted = clock.shift_json(obj, delta=46)
    assert shifted["source"] == obj["source"]
    assert shifted["reply"] != obj["reply"]


def test_shift_json_recurses_into_lists_and_nested_dicts_but_never_into_a_skipped_key():
    obj = {"world": {"pages": ["due 2026-10-30", {"source": "2026-10-27", "note": "22 Nov 2026"}]}, "source": "2026-10-27"}
    shifted = clock.shift_json(obj, delta=46)
    assert shifted["source"] == "2026-10-27"
    assert shifted["world"]["pages"][0] != obj["world"]["pages"][0]
    assert shifted["world"]["pages"][1]["source"] == "2026-10-27"
    assert shifted["world"]["pages"][1]["note"] != obj["world"]["pages"][1]["note"]

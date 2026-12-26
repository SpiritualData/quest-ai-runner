"""A record's day and today are the person's, wherever the code runs."""
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from hubofhubs.api import ScopedThreadPoolExecutor

from quest_ai_runner.body.hands.system_operations.receipts import ReadFrom, note_passage
from quest_ai_runner.consciousness.request_intake.local_time import person_clock, person_day, person_today

LOS_ANGELES = datetime(2026, 12, 25, 18, 40, tzinfo=ZoneInfo("America/Los_Angeles"))
EVENING = "2026-12-26T02:33:10Z"


def test_a_note_written_in_the_evening_is_dated_the_persons_day():
    with person_clock(LOS_ANGELES):
        assert note_passage({"text": "Sam is away", "created_at": EVENING}, ReadFrom("list_quest_notes")).written_on == "2026-12-25"
        assert person_day(datetime(2026, 12, 26, 2, 33)) == "2026-12-25"        # a stored stamp with no zone is UTC
    with person_clock("2026-12-26T11:40:00+09:00"):
        assert person_day(EVENING) == "2026-12-26"


def test_a_date_is_never_moved():
    with person_clock(LOS_ANGELES):
        for stored in ("2026-12-30", "2026-12-30T00:00:00", "2026-12-30T00:00:00Z", date(2026, 12, 30)):
            assert person_day(stored) == "2026-12-30"
        assert person_day("") == "" and person_day(None) == "" and person_day("some day soon") == "some day s"


def test_a_winter_note_read_in_summer_keeps_its_winter_day():
    with person_clock(datetime(2026, 7, 1, 9, 0, tzinfo=ZoneInfo("America/Los_Angeles"))):
        assert person_day("2026-01-10T07:30:00Z") == "2026-01-09"


def test_the_clock_goes_with_the_work_done_side_by_side_and_ends_with_the_request():
    far = timezone(timedelta(hours=14))
    with person_clock(datetime.now(far)), ScopedThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda _: person_today(), range(2))) == [datetime.now(far).date()] * 2
        assert list(pool.map(lambda _: person_day("2026-12-25T11:00:00Z"), range(2))) == ["2026-12-26"] * 2
    assert person_today() == date.today()

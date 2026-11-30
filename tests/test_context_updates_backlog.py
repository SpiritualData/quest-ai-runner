"""A burst bigger than one brief drains over the next runs: nothing past the cap is skipped, nothing is handed twice."""
from datetime import datetime, timedelta, timezone

from quest_ai_runner.body.intake_sources.context_updates import ContextUpdate, UpdateEngine, Watermarks

T0 = datetime(2026, 11, 20, 9, 0, tzinfo=timezone.utc)


class Burst:
    name = "burst"

    def __init__(self, n):
        self.items = [(f"m{i}", T0 + timedelta(minutes=i)) for i in range(n)]

    def collect(self, request):
        return [ContextUpdate(source=self.name, kind="note", item_id=i, body=i, occurred_at=w)
                for i, w in self.items if w > request.since]


def _engine(source, marks, now):
    return UpdateEngine(None, watermarks=marks, sources=[source], always=("burst",), max_updates=5,
                        now_fn=lambda: now[0])


def test_a_burst_past_the_cap_is_handed_over_in_later_runs_exactly_once(tmp_path):
    marks = Watermarks(str(tmp_path / "w.json"))
    source, now = Burst(12), [T0 + timedelta(hours=1)]
    seen = []
    for _ in range(4):
        bundle = _engine(source, Watermarks(str(tmp_path / "w.json")), now).collect({"quest_id": "q1"}, card_id="q1",
                                                                                    consumer="ap1")
        seen.extend(u.item_id for u in bundle.updates)
        bundle.mark_seen()
        now[0] += timedelta(minutes=5)
    assert sorted(seen) == sorted(i for i, _ in source.items)
    assert len(seen) == len(set(seen)) == 12


def test_the_brief_says_how_many_wait_and_a_new_item_joins_the_queue(tmp_path):
    source, now = Burst(7), [T0 + timedelta(hours=1)]
    path = str(tmp_path / "w.json")
    first = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="ap1")
    assert [u.item_id for u in first.updates] == ["m6", "m5", "m4", "m3", "m2"]
    assert "2 more item(s) arrived than fit here" in first.as_prompt_block()
    assert "burst (7, 2 waiting for the next run)" in first.checked_line()
    first.mark_seen()
    source.items.append(("late", T0 + timedelta(minutes=50)))
    second = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="ap1")
    assert [u.item_id for u in second.updates] == ["late", "m1", "m0"]
    assert "arrived than fit here" not in second.as_prompt_block()
    second.mark_seen()
    third = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="ap1")
    assert third.updates == []


def test_each_autopilot_drains_its_own_queue(tmp_path):
    source, now, path = Burst(7), [T0 + timedelta(hours=1)], str(tmp_path / "w.json")
    a = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="apA")
    a.mark_seen()
    b = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="apB")
    assert [u.item_id for u in b.updates] == ["m6", "m5", "m4", "m3", "m2"]


class OpenAndNew(Burst):
    """A source that re-offers items someone waits on whatever the watermark says, like open asks."""

    def collect(self, request):
        return [ContextUpdate(source=self.name, kind="open", item_id=i, body=i, occurred_at=w, needs_response=True)
                for i, w in self.items]


def test_items_someone_waits_on_are_never_hidden_by_the_backlog_record(tmp_path):
    source, now, path = OpenAndNew(7), [T0 + timedelta(hours=1)], str(tmp_path / "w.json")
    for _ in range(3):
        bundle = _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="ap1")
        assert len(bundle.updates) == 5
        bundle.mark_seen()


def test_the_backlog_record_is_cleared_once_caught_up_under_the_cap(tmp_path):
    from quest_ai_runner.body.intake_sources.context_updates import DELIVERED_KEY
    source, now, path = Burst(7), [T0 + timedelta(hours=1)], str(tmp_path / "w.json")
    for _ in range(2):
        _engine(source, Watermarks(path), now).collect({"quest_id": "q1"}, card_id="q1", consumer="ap1").mark_seen()
    assert Watermarks(path).get_snapshot("q1|ap1", "burst", DELIVERED_KEY) == {"ids": {}}

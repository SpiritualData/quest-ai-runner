"""Private examples: a deployment's own wordings are kept in the vector store apart from the declared ones, and neither sync touches the other's points."""
from types import SimpleNamespace

from quest_ai_runner.body.muscle_memory import labeled_examples_store as store


class FakeClient:
    def __init__(self):
        self.points = {}

    def collection_exists(self, collection_name):
        return True

    def scroll(self, collection_name, limit, offset, with_payload, with_vectors):
        return [SimpleNamespace(id=pid, payload=dict(p)) for pid, p in self.points.items()], None

    def delete(self, collection_name, points_selector):
        for pid in points_selector:
            self.points.pop(pid, None)

    def upsert(self, collection_name, points):
        for point in points:
            self.points[point.id] = dict(point.payload)


def install(monkeypatch):
    client = FakeClient()
    monkeypatch.setattr(store, "client_from_env", lambda cards_dir=None: client)
    monkeypatch.setattr(store, "embedder_from_env", lambda: (lambda texts: [[0.1, 0.2] for _ in texts], 2, "fake"))
    return client


def test_private_examples_are_added_removed_and_never_mix_with_declared_or_learned_points(monkeypatch):
    client = install(monkeypatch)
    declared, learned = store.point_id_for("op", "declared wording"), store.point_id_for("op", "learned wording")
    client.points[declared] = {"operation": "op", "example": "declared wording", "source": store.DECLARED}
    client.points[learned] = {"operation": "op", "example": "learned wording", "source": store.LEARNED}
    first = store.sync_private_examples([{"operation": "op", "example": "park the invented errand"}, {"operation": "op2", "example": "  note the invented thing "}])
    assert first["ok"] and first["added"] == 2 and first["removed"] == 0
    private = {pid for pid, p in client.points.items() if p["source"] == store.PRIVATE}
    assert len(private) == 2 and declared in client.points and learned in client.points
    second = store.sync_private_examples([{"operation": "op", "example": "park the invented errand"}])
    assert second["ok"] and second["added"] == 0 and second["removed"] == 1 and second["kept"] == 1
    assert declared in client.points and learned in client.points
    # the declared sync leaves a private point alone
    outcome = store.sync_examples(client, "c", [{"name": "op", "when": "declared wording", "examples": []}], lambda texts: [[0.1, 0.2] for _ in texts], 2)
    assert outcome.ok and any(p["source"] == store.PRIVATE for p in client.points.values())


def test_add_example_marks_the_point_with_the_given_source(monkeypatch):
    client = install(monkeypatch)
    assert store.add_example("op", "an invented wording", source=store.PRIVATE)
    assert [p["source"] for p in client.points.values()] == [store.PRIVATE]


def test_a_sync_with_nothing_declared_refuses_and_deletes_nothing(monkeypatch):
    client = install(monkeypatch)
    client.points[1] = {"operation": "op", "example": "a declared wording", "source": store.DECLARED}
    monkeypatch.setattr("quest_ai_runner.body.muscle_memory.standard_operations.standard_operations", lambda: [])
    result = store.sync_declared_examples()
    assert result["ok"] is False and result["reason"] == "no examples declared" and 1 in client.points

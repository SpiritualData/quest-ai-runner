"""A task that reaches ``done`` says whether it did any work: ``result_data.outcome`` is ``done`` when
the run made a successful mutating call (or a deep goal was verified met) and ``nothing_done`` for an
answer that only talked. Quest Workflows reads it so a step is not recorded done on a reply like
"I can send it if you'd like"."""
from hubofhubs.api import ExecutionFact, ExecutionRecord
from quest_ai_runner.consciousness.request_intake.executor import TaskExecutor


class Client:
    def __init__(self):
        self.done = []

    def report_done(self, task_id, result, session_id=None, result_data=None):
        self.done.append((result, result_data))


def run(result):
    client = Client()
    ex = TaskExecutor(client, None)
    ex._post_conv = lambda *a, **k: None
    ex._report_progress = lambda *a, **k: None
    ex._with_context_receipt = lambda text, *a, **k: text
    ex._report("t1", result)
    return client.done[-1]


def test_a_backend_that_refuses_result_data_still_gets_the_task_reported_done(monkeypatch):
    """A backend older than ``result_data`` answers 422 to the whole PATCH; the report is retried
    without the stamp instead of leaving the finished task in progress."""
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
    from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError

    bodies = []

    def fake_request(self, method, path, body=None, **kw):
        bodies.append(dict(body))
        if "result_data" in body:
            raise QuestApiError("PATCH -> 422: result_data: Extra inputs are not permitted", status=422)
        return {"status": "done"}

    monkeypatch.setattr(QuestClient, "_request", fake_request)
    client = QuestClient(base_url="http://x", api_key="k")
    out = client.report_done("t1", "ok", result_data={"outcome": "done"})
    assert out == {"status": "done"} and "result_data" in bodies[0] and "result_data" not in bodies[1]

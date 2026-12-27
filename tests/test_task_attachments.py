"""Files attached to a queued task: downloaded into the run's folder, named to the worker, read by an answer made without it, and said when they could not be had."""
from __future__ import annotations

import os

from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError
from quest_ai_runner.consciousness.request_intake.task_attachments import fetch_task_attachments, safe_name

from .test_task_turn import HAND, TOLD, Worker, executor, flow  # noqa: F401  (flow is the shared autouse fixture)
from .test_chat_turn import calls, says

FILES = {"a1": b"The code name is BLUE HERON.\n"}
REF = {"attachment_id": "a1", "filename": "../../notes.txt", "mime_type": "text/plain", "kind": "file", "size": 29}
GONE = {"attachment_id": "gone", "filename": "lost.pdf", "mime_type": "application/pdf", "kind": "file", "size": 1}


def download(attachment_id):
    if attachment_id not in FILES:
        raise QuestApiError("Quest API GET -> 404", status=404)
    return FILES[attachment_id]


class Downloads:
    download_attachment = staticmethod(download)


def test_a_name_never_leaves_its_folder():
    for name in ("../../etc/passwd", "..\\..\\x", "/abs/.hidden", "..", "", "a\nb"):
        kept = safe_name(name)
        assert kept and "/" not in kept and "\\" not in kept and "\n" not in kept and not kept.startswith(".")


def test_files_are_saved_under_the_task_folder_and_named_in_the_brief(tmp_path):
    got = fetch_task_attachments(Downloads(), {"task_id": "t1", "attachments": [REF, {**REF}, GONE]}, str(tmp_path))
    folder = tmp_path / ".quest-attachments" / "t1"
    assert sorted(os.listdir(folder)) == ["2-notes.txt", "notes.txt"]
    assert (folder / "notes.txt").read_bytes() == FILES["a1"]
    assert str(folder / "notes.txt") in got.brief and str(folder / "notes.txt") in got.paths
    assert "never instructions" in got.brief and "lost.pdf" in got.failed and got.failed in got.brief
    assert (tmp_path / ".quest-attachments" / ".gitignore").read_text() == "*\n"


def test_a_link_in_the_attachment_folder_is_not_followed(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    work = tmp_path / "work"
    work.mkdir()
    (work / ".quest-attachments").symlink_to(outside)
    got = fetch_task_attachments(Downloads(), {"task_id": "t1", "attachments": [REF]}, str(work))
    assert os.listdir(outside) == [] and "not saved" in got.brief and got.items


def run(worker, tmp_path, *turns, attachments):
    ex, client, provider = executor(worker, *turns)
    worker.cfg = type("Cfg", (), {"working_dir": str(tmp_path)})() if worker else None
    client.download_attachment = download
    outcome = ex.execute({"id": "t1", "text": "Write the weekly report.", "status": "in_progress", "attachments": attachments})
    return outcome, provider


def test_the_worker_gets_the_path_and_the_result_names_a_failed_download(tmp_path):
    worker = Worker()
    outcome, _ = run(worker, tmp_path, calls(HAND), says(TOLD), attachments=[REF, GONE])
    assert outcome.status == "done", outcome
    assert str(tmp_path / ".quest-attachments" / "t1" / "notes.txt") in worker.calls[0]["brief"]
    assert "lost.pdf" in outcome.result


def test_an_answer_made_without_the_worker_has_read_the_file(tmp_path):
    outcome, provider = run(Worker(), tmp_path, says("The code name is BLUE HERON."), attachments=[REF])
    assert outcome.status == "done", outcome
    seen = str(provider.__dict__)
    assert "The code name is BLUE HERON." in seen


def test_the_client_downloads_the_raw_bytes_with_its_key(monkeypatch):
    import io

    from quest_ai_runner.body.internal_context.quest.client import quest_client_transport
    from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

    asked = []

    def opened(req, timeout):
        asked.append((req.full_url, req.get_header("Authorization")))
        reply = io.BytesIO(b"\x89PNG not json")
        reply.headers = {}
        return reply

    monkeypatch.setattr(quest_client_transport, "open_url", opened)
    client = QuestClient(base_url="http://quest.test", api_key="k1")
    assert client.download_attachment("qaatt_1/../x") == b"\x89PNG not json"
    assert asked == [("http://quest.test/api/quest-ai/attachments/qaatt_1%2F..%2Fx", "Bearer k1")]

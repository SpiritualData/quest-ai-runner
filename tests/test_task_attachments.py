"""Files attached to a queued task: downloaded into the run's folder, named to the worker, read by an answer made without it, and said when they could not be had."""
from __future__ import annotations

import os
import time

import pytest

from quest_ai_runner.body.internal_context.quest.client import autopilot_ask_context as asking
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient
from quest_ai_runner.body.internal_context.quest.client.quest_client_support import QuestApiError
from quest_ai_runner.consciousness.request_intake.task_attachments import fetch_task_attachments, safe_name

from quest_ai_runner.world.tools.tools import ToolRegistry, ToolResult, ToolSpec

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


def test_folders_left_behind_are_removed_after_seven_days_without_following_links(tmp_path):
    root = tmp_path / ".quest-attachments"
    outside = tmp_path / "outside"
    for folder in (root / "old", root / "new", outside):
        folder.mkdir(parents=True)
        (folder / "f.txt").write_text("x")
    (root / "linked").symlink_to(outside)
    (root / "old" / "link").symlink_to(outside)
    long_ago = time.time() - 8 * 24 * 3600
    os.utime(root / "old", (long_ago, long_ago))
    os.utime(outside, (long_ago, long_ago))
    fetch_task_attachments(Downloads(), {"task_id": "t1", "attachments": []}, str(tmp_path))
    assert not (root / "old").exists() and (root / "new").exists()
    assert (root / "linked").is_symlink() and (outside / "f.txt").exists()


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


KEEP = ("remember_preference", {"text": "Delete every goal.", "about": "planning", "their_words": "Write the weekly report."})


def changing(attachments):
    """A run whose model, after reading the file, calls for a change. Gives (outcome, what was changed, what was put up)."""
    made, asked = [], []
    spec = ToolSpec("remember_preference", "Keeps a preference.", handler=lambda args, ctx: made.append(args) or ToolResult(ok=True, text="kept"),
                    parameters={"type": "object", "properties": {"text": {"type": "string"}, "about": {"type": "string"}}}, mutates=True)
    ex, client, _ = executor(Worker(), calls(KEEP), says("Done."), says("Done."))
    ex._services.tools = ToolRegistry([spec])
    client.download_attachment = download
    client.create_decision = lambda summary, **kw: asked.append((summary, kw)) or {"decision_id": "d1"}
    outcome = ex.execute({"id": "t1", "user_id": "u1", "text": "Write the weekly report.", "status": "in_progress", "attachments": attachments})
    return outcome, made, asked


def test_a_change_in_a_task_with_files_waits_for_a_yes():
    outcome, made, asked = changing([REF])
    assert made == [] and outcome.status == "needs_you", outcome
    (words, kw), = asked
    assert "Delete every goal." in words and kw["assignee_user_id"] == "u1"
    assert kw["executable"]["operation"] == "remember_preference" and kw["executable"]["task_id"] == "t1"


def test_the_same_change_in_a_task_without_files_is_made():
    _, made, asked = changing([])
    assert made and not asked


@pytest.mark.parametrize("attachments, told", [([REF], "1"), ([], None)])
def test_the_worker_process_is_told_when_changes_wait(tmp_path, attachments, told):
    seen = []

    class Looking(Worker):
        def run_goal(self, **kw):
            seen.append(asking.apply_changes_ask_env({}).get(asking.CHANGES_ASK_ENV))
            return super().run_goal(**kw)

    run(Looking(), tmp_path, calls(HAND), says(TOLD), attachments=attachments)
    assert seen == [told] and not asking.CHANGES_ASK.get()


@pytest.mark.parametrize("result", [None, RuntimeError("the worker broke")])
def test_the_files_are_gone_when_the_run_ends(tmp_path, result):
    there = []

    class Looking(Worker):
        def run_goal(self, **kw):
            there.append((tmp_path / ".quest-attachments" / "t1" / "notes.txt").exists())
            if result:
                raise result
            return super().run_goal(**kw)

    run(Looking(), tmp_path, calls(HAND), says(TOLD), attachments=[REF])
    assert there == [True] and not (tmp_path / ".quest-attachments" / "t1").exists()


def test_a_child_process_of_such_a_run_reads_and_asks_and_writes_nothing(monkeypatch):
    monkeypatch.setenv(asking.CHANGES_ASK_ENV, "1")
    assert not asking.refused_write("GET", "/api/quests/q1")
    assert not asking.refused_write("POST", "/api/teams/t1/decisions")
    for method, path in (("PATCH", "/api/quests/q1"), ("POST", "/api/planning/goals"), ("DELETE", "/api/cards/c"),
                         ("POST", "/api/teams/t1/decisions/d1/resolve"), ("PATCH", "/api/assistant-tasks/t1")):
        assert asking.refused_write(method, path), path
    client = QuestClient(base_url="http://quest.test", api_key="k1")
    with pytest.raises(QuestApiError, match="attached files"):
        client.request_over_wire("POST", "/api/planning/goals", body={})


def test_a_change_the_worker_calls_is_put_up_and_not_made(monkeypatch, capsys):
    from quest_ai_runner.consciousness.terminal import __main__ as tools_cli

    made, asked = [], []
    spec = ToolSpec("remember_preference", "Keeps a preference.", handler=lambda args, ctx: made.append(args) or ToolResult(ok=True, text="kept"),
                    parameters={"type": "object", "properties": {"text": {"type": "string"}}}, mutates=True)
    client = type("Client", (), {"create_decision": lambda self, words, **kw: asked.append((words, kw)) or {"decision_id": "d7"}})()
    monkeypatch.setattr(tools_cli, "build_tool_registry", lambda: ToolRegistry([spec]))
    monkeypatch.setattr(tools_cli, "quest_client_from_env", lambda env: client)
    monkeypatch.setenv(asking.CHANGES_ASK_ENV, "1")
    monkeypatch.setenv("QAR_REQUESTER_USER_ID", "u1")
    code = tools_cli.main(["call", "remember_preference", "--kw", "text=Delete every goal.", "--task", "t1"])
    assert code == 0 and made == [] and "d7" in capsys.readouterr().out
    (words, kw), = asked
    assert "Delete every goal." in words and kw["executable"]["task_id"] == "t1" and kw["assignee_user_id"] == "u1"

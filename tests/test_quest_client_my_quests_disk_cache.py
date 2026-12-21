"""`tools call` is a fresh process per call, so the account's quest list (1.3 MB gzipped, 2026-12-20) is kept on disk for a few minutes."""
import os
import stat

import pytest

from quest_ai_runner.body.internal_context.quest.client import quest_client_read_cache as read_cache
from quest_ai_runner.body.internal_context.quest.client.quest_client import QuestClient

ROWS = [{"quest_id": "quest_aaaaaa", "state": {"name": "One"}}]


@pytest.fixture
def make_client(monkeypatch, tmp_path):
    monkeypatch.setenv("QAR_QUEST_CACHE_DIR", str(tmp_path))
    calls = []

    def make(key="k1"):
        client = QuestClient(base_url="https://quest.test", api_key=key)

        def wire(method, path, **_):
            calls.append((method, path))
            return ROWS if method == "GET" else {}

        client.request_over_wire = wire
        return client

    read_cache.READ_CACHE.clear()
    return make, calls, tmp_path


def reads(calls):
    return calls.count(("GET", "/api/quests/me"))


def test_a_second_process_reads_the_list_from_disk_and_the_file_is_private(make_client):
    make, calls, folder = make_client
    assert make().list_my_quests() == ROWS
    assert make().list_my_quests() == ROWS
    assert reads(calls) == 1
    [file] = folder.glob("my_quests_*")
    assert stat.S_IMODE(os.stat(file).st_mode) == 0o600


def test_a_write_drops_the_copy_but_a_token_read_or_task_patch_does_not(make_client):
    make, calls, _ = make_client
    client = make()
    client.list_my_quests()
    client._request("POST", "/api/quests/sync-tokens", body={})
    client._request("PATCH", "/api/assistant-tasks/atask_1", body={"progress": "x"})
    make().list_my_quests()
    assert reads(calls) == 1
    client._request("POST", "/api/quests/quest_aaaaaa/notes", body={})
    make().list_my_quests()
    assert reads(calls) == 2


def test_an_old_copy_another_key_or_no_cache_folder_asks_again(make_client, monkeypatch):
    make, calls, folder = make_client
    make().list_my_quests()
    make("k2").list_my_quests()
    assert reads(calls) == 2
    for file in folder.glob("my_quests_*"):
        os.utime(file, (1, 1))
    make().list_my_quests()
    assert reads(calls) == 3
    monkeypatch.delenv("QAR_QUEST_CACHE_DIR")
    make().list_my_quests()
    make().list_my_quests()
    assert reads(calls) == 5

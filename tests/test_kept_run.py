from types import SimpleNamespace

from quest_ai_runner.consciousness.request_intake import kept_run


def run(met=True, output="what came of it", **more):
    return SimpleNamespace(met=met, output=output, error=None, **more)


def test_a_short_finished_run_that_changed_nothing_is_not_kept(tmp_path):
    (tmp_path / "old.txt").write_text("x")
    assert kept_run.record_of("look this up", [run()], "s1", str(tmp_path), started=4e9, ended=4e9 + 5) is None


def test_a_run_is_kept_when_it_ends_unfinished_takes_long_or_changes_a_file(tmp_path):
    assert kept_run.record_of("mend it", [run(met=False)], "s1", "", 0, 1)["ended"] == "incomplete"
    assert kept_run.record_of("mend it", [run()], "s1", "", 0, kept_run.LONG_SECONDS + 1)["ended"] == "done"
    (tmp_path / "new.txt").write_text("x")
    record = kept_run.record_of("mend it", [run()], "s1", str(tmp_path), started=0, ended=1)
    assert (record["session_id"], record["text"], record["result"]) == ("s1", "mend it", "what came of it")


def test_what_never_started_or_has_no_session_is_not_kept():
    assert kept_run.record_of("mend it", [run(met=False, launch_failed=True)], "s1", "", 0, 999) is None
    assert kept_run.record_of("mend it", [run(met=False)], "", "", 0, 999) is None


def test_an_older_quest_that_refuses_the_call_changes_nothing():
    def refuses():
        raise RuntimeError("404")

    kept_run.keep(refuses, {"session_id": "s1"}).join(5)
    assert kept_run.keep(None, {"session_id": "s1"}) is None

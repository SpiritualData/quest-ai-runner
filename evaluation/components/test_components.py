"""Offline tests: no model call is made. Run: .venv/bin/python3 -m pytest evaluation/components/test_components.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def test_meter_counts_and_aborts():
    m = common.CallMeter(max_calls=2)
    m.record(); m.record()
    with pytest.raises(common.BudgetExceeded):
        m.record()


def test_wrap_keeps_signature_and_counts():
    import inspect

    class P:
        def plan(self, prompt, *, model, tool_schema, step=None): return {"ok": 1}
        def answer(self, messages, *, model, system=None): return "x"
    m = common.CallMeter()
    p = m.wrap(P())
    assert "step" in inspect.signature(p.plan).parameters
    p.plan("a", model="m", tool_schema={}); p.answer([], model="m")
    assert m.calls == 2


def test_quest_ops_scorer_catches_wrong_and_extra_writes():
    from quest_ops.fake_quest import WORLD
    from quest_ops.score import score_case
    from quest_ai_runner.world.tools.tools import ToolContext

    def do(*calls):
        def fn(msg, world):
            for name, args in calls:
                assert world.registry.invoke(name, args, ToolContext(quest_id="q")).ok
            return {"reply": ""}
        return fn
    goal = {"id": "t", "message": "m", "expect": [{"tool": "create_quest_goal", "args_contain": {"title": "5K"}}]}
    assert score_case(do(("create_quest_goal", {"title": "Run 5K", "period": "2026_W42"})), goal)["ok"]
    assert not score_case(do(), goal)["ok"]
    r = score_case(do(("create_quest_goal", {"title": "Run 5K", "period": "2026_W42"}),
                      ("update_quest_current_state", {"value": "x"})), goal)
    assert not r["ok"] and "unrequested" in r["note"]
    assert not score_case(do(("create_quest_habit", {"name": "a"})),
                          {"id": "n", "message": "m", "expect": [{"no_writes": True}]})["ok"]
    WORLD.reset()
    assert WORLD.state["goals"] == []


def _toy_corpus(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "poller.py").write_text('"""Discovers due tasks and claims them with bounded concurrency."""\n\ndef poll(): pass\n')
    (tmp_path / "pkg" / "mailer.py").write_text('"""Sends outbound email through the relay."""\n\ndef send(): pass\n')
    (tmp_path / "pkg" / "clock.py").write_text('"""Reads the wall clock."""\n\ndef now(): pass\n')
    from context_selection.corpus import build_corpus
    return build_corpus(tmp_path)


def test_context_selection_offline_impls_rank_a_toy_corpus(tmp_path):
    from context_selection.impls import blind_grep, idf_docstrings
    corpus = _toy_corpus(tmp_path)
    task = "which module discovers due tasks and claims them"
    assert blind_grep.build(common.CallMeter())(task, corpus)[0] == "pkg/poller.py"
    assert idf_docstrings.build(common.CallMeter())(task, corpus)[0] == "pkg/poller.py"


def test_context_selection_extra_root_is_prefixed_and_default_is_unchanged(tmp_path):
    from context_selection.corpus import build_corpus
    from context_selection.impls import blind_grep
    primary, sibling = tmp_path / "main", tmp_path / "sibpkg"
    (primary / "pkg").mkdir(parents=True)
    sibling.mkdir()
    (primary / "pkg" / "a.py").write_text('"""Reads the wall clock."""\n\ndef now(): pass\n')
    (sibling / "scorer.py").write_text('"""Scores how specifically a candidate matches a request."""\n\ndef score(): pass\n')
    alone = build_corpus(primary)
    both = build_corpus(primary, [sibling])
    assert alone.files == ["pkg/a.py"] and alone.extra_roots == {}
    assert both.files == ["pkg/a.py", "sibpkg/scorer.py"]
    assert both.path_of("sibpkg/scorer.py") == sibling.resolve() / "scorer.py"
    assert both.key != alone.key
    task = "score how specifically a candidate matches a request"
    assert blind_grep.build(common.CallMeter())(task, both)[0] == "sibpkg/scorer.py"
    assert "sibpkg/scorer.py" not in blind_grep.build(common.CallMeter())(task, alone)
    with pytest.raises(ValueError):
        build_corpus(primary, [primary / "pkg"])


def test_staleness_scorer_separates_sha256_from_mtime_size():
    import json
    from staleness.impls import mtime_size, store_sha256
    from staleness.score import score_case
    cases = {c["id"]: c for c in json.loads((Path(__file__).parent / "staleness" / "cases.json").read_text())}
    sha, stat = store_sha256.build(common.CallMeter()), mtime_size.build(common.CallMeter())
    for cid in ("STL-001", "STL-002", "STL-003", "STL-004"):
        assert score_case(sha, cases[cid])["ok"], cid
    assert not score_case(stat, cases["STL-004"])["ok"]   # a touched file is not stale
    assert not score_case(stat, cases["STL-005"])["ok"]   # a same-size edit with the mtime restored is
    assert score_case(stat, cases["STL-006"])["ok"]


def test_hybrid_union_wraps_the_live_assembler(tmp_path, monkeypatch):
    """The impl drives HybridContextAssembler, FileContextStore and VectorContextAssembler (not a re-implementation).
    A fake bag-of-words embedder stands in for bge-small so this runs offline."""
    import hashlib
    import re

    import numpy as np
    from context_selection.impls import hybrid_union

    def fake_embedder():
        def embed(texts):
            out = np.zeros((len(texts), 64))
            for i, t in enumerate(texts):
                for w in re.findall(r"[a-z]+", t.lower()):
                    out[i, int(hashlib.md5(w.encode()).hexdigest(), 16) % 64] += 1
            return out
        return embed
    monkeypatch.setattr(hybrid_union, "embedder", fake_embedder)
    import quest_ai_runner.intelligence.subconscious.context_retriever.hybrid_context_assembler as live
    calls = []
    original = live.HybridContextAssembler.assemble
    monkeypatch.setattr(live.HybridContextAssembler, "assemble",
                        lambda self, *a, **k: calls.append(1) or original(self, *a, **k))
    corpus = _toy_corpus(tmp_path)
    select = hybrid_union.build(common.CallMeter())
    ranked = select("which module discovers due tasks and claims them", corpus)
    assert calls and ranked and ranked[0] == "pkg/poller.py"
    assert not hasattr(select, "budget")  # strict top 3 is the ideal


BROKEN = sorted(Path(__file__).resolve().parent.glob("*/broken/*.py"))


@pytest.mark.parametrize("path", [b for b in BROKEN if b.name != "__init__.py"], ids=lambda b: f"{b.parts[-3]}/{b.stem}")
def test_a_deliberately_broken_implementation_fails_the_cases(path):
    """The cases of an invariant solution discriminate: a broken implementation (the shortcut a first draft would
    write) must fail some of them. These files are not alternatives and have no leaderboard row; this test is the
    proof the cases are not satisfied by anything."""
    import importlib
    component = path.parts[-3]
    score = importlib.import_module(f"{component}.score")
    fn = common.load_impl(f"{component}.broken.{path.stem}:build", component)(common.CallMeter(max_calls=0))
    failed = 0
    for case in common.load_cases(component):
        try:
            failed += not score.score_case(fn, case)["ok"]
        except Exception:  # noqa: BLE001 - a crash on a case is a failure of that case
            failed += 1
    assert failed, f"{component}/{path.stem} passes every case, so the cases cannot tell it from the live code"

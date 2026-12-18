"""The one-call path arm gives the same request the same neighbours and asks for the same kind of call every time."""
from types import SimpleNamespace as NS

from quest_ai_runner.intelligence.mind.request_router import examples_path
from quest_ai_runner.intelligence.mind.request_router.examples_path import ModelPlumbing, StableEmbedder


def noisy_embedder():
    """Stands for an embedder whose vector for a text changes a little from one call to the next."""
    calls = []

    def embed(texts):
        calls.append(list(texts))
        return [[float(len(t)), float(len(calls))] for t in texts]
    return embed, calls


def test_a_text_keeps_its_first_vector_across_batches():
    embed, calls = noisy_embedder()
    stable = StableEmbedder(embed, "test-embedder")
    first = stable(["alpha", "beta"])
    again = stable(["beta", "gamma", "alpha"])
    assert again[0] == first[1] and again[2] == first[0]
    assert calls == [["alpha", "beta"], ["gamma"]]


def test_vectors_survive_a_new_process_through_the_cache_file(tmp_path):
    embed, calls = noisy_embedder()
    where = tmp_path / "vectors.sqlite"
    first = StableEmbedder(embed, "test-embedder", where)(["alpha"])
    second = StableEmbedder(embed, "test-embedder", where)(["alpha"])
    assert second == first and len(calls) == 1


def test_another_embedder_does_not_reuse_a_vector(tmp_path):
    embed, calls = noisy_embedder()
    where = tmp_path / "vectors.sqlite"
    StableEmbedder(embed, "one", where)(["alpha"])
    StableEmbedder(embed, "two", where)(["alpha"])
    assert len(calls) == 2


def test_the_call_is_a_route_step_with_its_own_system_prompt():
    seen = {}

    class Provider:
        def answer(self, messages, *, model, system=None, step=None):
            seen.update(model=model, system=system, step=step, text=messages[0]["content"])
            return '{"path": "no_action", "reason": "x"}'
    orch = NS(registry=NS(resolve_tier=lambda tier: "m-" + tier), get_provider_for_model=lambda model: Provider())
    assert ModelPlumbing(orch).ask("choose") == '{"path": "no_action", "reason": "x"}'
    assert seen == {"model": "m-fast", "system": examples_path.SYSTEM, "step": "route", "text": "choose"}


def test_a_provider_without_a_step_still_answers():
    class Old:
        def answer(self, messages, *, model, system=None):
            return "ok"
    orch = NS(registry=NS(resolve_tier=lambda tier: "m"), get_provider_for_model=lambda model: Old())
    assert ModelPlumbing(orch).ask("choose") == "ok"

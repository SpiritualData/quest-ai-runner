"""An assistant is still built when only some vendors have a key: a vendor that cannot run is left out, never a reason to refuse the whole.
Found on a live end-to-end run, where a host with no vendor key could not build the orchestrator at all."""
import pytest

from quest_ai_runner.self.assembler.hub import make_provider, providers_that_can_run


def test_only_vendors_with_a_key_are_built():
    built = providers_that_can_run(("anthropic", "gemini", "openai"), environ={"OPENAI_API_KEY": "k-test"})
    assert list(built) == ["openai"]
    assert providers_that_can_run(("anthropic", "gemini", "openai"), environ={}) == {}


def test_naming_one_vendor_with_no_key_still_says_what_to_set():
    from esoi import AssemblyError
    with pytest.raises(AssemblyError) as refused:
        make_provider("anthropic", environ={})
    assert "ANTHROPIC_API_KEY" in str(refused.value)

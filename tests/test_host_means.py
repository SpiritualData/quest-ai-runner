"""The wiring of a terminal or channel lane from a ``RunnerConfig``, with a scripted model and no network."""
import pytest
from hubofhubs.api import ModelProvider

from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.consciousness.request_intake.host_means import TurnVendor, means_and_models, wire_turns
from quest_ai_runner.consciousness.request_intake.host_turn import FlowBrain, HostTurn
from tests.test_chat_turn import Vendor, says


class Scripted(Vendor, ModelProvider):
    """The scripted vendor under the provider interface a config holds."""


@pytest.fixture
def cfg(tmp_path):
    return RunnerConfig(model_provider=Scripted(says("Nothing is due.")), corpus_root=str(tmp_path), deep_runner=None,
                        context_assembler=None, web_research=False)


def test_a_config_without_quest_answers_a_turn(cfg, tmp_path):
    wired = wire_turns(cfg)
    assert str(tmp_path) in wired.private_roots and wired.means.client_factory is None and wired.means.deep_worker is None
    items = list(FlowBrain(wired).stream(HostTurn("what is due?", conv_id="c1")))
    assert items[-1].text == "Nothing is due."


def test_a_model_the_person_picked_answers_the_turn_and_a_tier_stays_a_tier(cfg):
    wired = wire_turns(cfg)
    _, models = means_and_models(wired, model="vendor/model-x")
    assert models.worker == "vendor/model-x" and models.resolve_tier("vendor/model-x") == "vendor/model-x"
    assert models.resolve_tier("fast") == wired.services.registry.resolve_tier("fast")


def test_a_routed_provider_answers_tool_calls_through_its_routing():
    class Routed:
        tokens_in = tokens_out = call_count = 0

        def over_limit(self):
            return False

        def routed(self, model, call):
            vendor = Vendor(says("routed"))
            self.tokens_in += 7
            return call(vendor, "chosen")

    provider = TurnVendor(Routed())
    assert provider.tool_turn([], model="fast").text == "routed" and provider.tokens_in == 7 and provider.provider.call_count == 1

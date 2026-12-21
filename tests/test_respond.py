"""The whole runner as one function: ``quest_ai_runner.run("quest-ai-runner", message)`` and the seats it is built from."""
import pytest
from esoi import Pending
from hubofhubs.api import Card
from hubofhubs.api import LocalCardStore  # noqa: F401 (declares the in-memory store-and-find-cards arm)

import quest_ai_runner
from quest_ai_runner.self.interface import GoalAnswer
from tests.conftest import StubProvider


class ScriptedModel(StubProvider):
    """A scripted model that cannot search the web."""

    supports_web_search = False

    def web_search(self, *args, **kwargs):
        raise NotImplementedError


class QuestStub:
    """The Quest account the runner works in, as a caller passes it."""

    base_url, api_key, team_id = "https://quest.example.org", "key", ""

    def list_quest_goals(self, quest_id, **options):
        return []


def test_without_keys_the_whole_runner_pends_on_keys_only():
    with pytest.raises(Pending) as caught:
        quest_ai_runner.run("quest-ai-runner", "What should I work on first this week?", environ={})
    text = " ".join(caught.value.lines)
    assert "QUEST_API_KEY" in text and "QUEST_BASE_URL" in text
    assert "pass options" not in text.split("store-and-find-cards (qar-card-repository)")[0]


def test_each_seat_has_a_default_that_pends_on_a_key_not_on_an_option():
    for seat in ("store-and-find-cards", "quest-body"):
        with pytest.raises(Pending) as caught:
            quest_ai_runner.run(seat, "x", environ={})
        assert "QUEST_API_KEY" in " ".join(caught.value.lines)


def test_keys_build_every_seat_from_the_environment():
    environ = {"QUEST_BASE_URL": "https://quest.example.org", "QUEST_API_KEY": "key"}
    cards = quest_ai_runner.run("store-and-find-cards", environ=environ)
    assert cards.repository.base_url == "https://quest.example.org"


def test_the_runner_answers_over_the_seats_it_is_given():
    provider = ScriptedModel([{"action": "answer", "rationale": "known", "model_tier": "sonnet"}], answer_text="Start with the outline.")
    cards = quest_ai_runner.run("store-and-find-cards", arms={"store-and-find-cards": "local_card_store"}, environ={})
    cards.add(Card(id="goal-1", text="Finish the book outline by Friday", tags=("book",)))
    answer = quest_ai_runner.run("quest-ai-runner", "What should I work on first this week?", environ={},
                                 provided={"call-a-vendors-model": provider, "store-and-find-cards": cards, "quest-body": QuestStub()})
    assert isinstance(answer, GoalAnswer) and answer.kind == "answer"
    assert "Start with the outline." in answer.text
    assert provider.answer_calls >= 1


def test_the_library_takes_its_model_and_recall_by_the_interfaces_of_their_own_solutions():
    """The edges do-grounded-work -> call-a-vendors-model and -> prepare-information-for-the-mind are typed needs on the composition: the model seat is
    call-a-vendors-model's own interface (a subtype of the hub's, so a plain hub provider still fills it) and the recall seat is
    prepare-information-for-the-mind's own."""
    import typing
    from hubofhubs.api import ModelCalling
    from hubofhubs.api import Remembering
    from quest_ai_runner.intelligence.subconscious.interface import CardRecall
    from quest_ai_runner.self.respond import Respond
    from quest_ai_runner.world.model_plumbing.vendor_model_caller.interface import RoutedModelCalling
    hints = typing.get_type_hints(Respond.__init__)
    assert hints["model"] is RoutedModelCalling and issubclass(RoutedModelCalling, ModelCalling)
    assert hints["memory"] is CardRecall and issubclass(CardRecall, Remembering)


def test_the_step_reasoning_arm_asks_no_model_of_its_own():
    """The model asked at a tier is Model Plumbing's ``ask``; the Mind arm holds the parts of one step of the loop and the tier chooser."""
    import typing
    from quest_ai_runner.intelligence.mind.area_mind import RebuiltPerStep
    hints = typing.get_type_hints(RebuiltPerStep.__init__)
    assert "model" not in hints and "tiers" in hints and not hasattr(RebuiltPerStep, "reason") and hasattr(RebuiltPerStep, "think")


def test_the_flow_names_its_parts_in_the_order_of_the_intent_paragraph():
    """``respond`` is the flow: the parts serve a request in this order, and the answer says where each ran."""
    from quest_ai_runner.self.respond import FLOW, LOOP, OWN, PENDING
    assert [part.solution for part in FLOW] == ["quest-requests", "quest-intents", "retrieve-context-within-a-token-budget", "plan-and-respond-to-a-request", "signal-risks-before-risky-steps", "think-critically-about-a-request", "intent-evolution"]
    assert {part.runs for part in FLOW} == {LOOP, OWN, PENDING}
    provider = ScriptedModel([{"action": "answer", "rationale": "known", "model_tier": "sonnet"}], answer_text="Start with the outline.")
    cards = quest_ai_runner.run("store-and-find-cards", arms={"store-and-find-cards": "local_card_store"}, environ={})
    answer = quest_ai_runner.run("quest-ai-runner", "What should I work on first this week?", environ={},
                                 provided={"call-a-vendors-model": provider, "store-and-find-cards": cards, "quest-body": QuestStub()})
    assert [solution for solution, _ in answer.parts] == [part.solution for part in FLOW]

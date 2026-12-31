from quest_ai_runner.body.hands.quest_operations import tools_quest_records as records


class Client:
    def remember_preference(self, text, **kwargs):
        self.kept = text
        return {"where": "the preferences of Baking"}


def test_the_receipt_does_not_double_the_full_stop_and_the_words_are_kept_whole():
    client = Client()
    spec = records.remember_preference_spec({}, client_factory=lambda: client)
    result = spec.handler({"text": "My oven runs 15 degrees hot.", "about": "schedule"}, None)
    assert result.text == "Saved to the preferences of Baking: \"My oven runs 15 degrees hot\""
    assert client.kept == "My oven runs 15 degrees hot."

"""What a person wrote at any time reaches the reply when it bears on their message, whatever its age, in their own words."""
import json
import re

from quest_ai_runner.intelligence.subconscious.told_before import READ_WHOLE, WINDOW, WINDOWS, told, told_before

MONEY = {"id": "a", "at": "2023-01-02", "day": "2023-01-02", "where": "in a chat", "said": "I live on 900 a month and put nothing on the card", "reply": "Then nothing goes on the card."}


def small_talk(count):
    return [{"id": f"t{n}", "at": f"2025-{n % 12 + 1:02}-01", "day": "2025", "where": "in a chat", "said": f"Move errand number {n} to Friday", "reply": "Done, it stands there now."} for n in range(count)]


class Picks:
    """A model that cites each record holding ``word``, and slips in how sure it is."""
    def __init__(self, word):
        self.word, self.prompts = word, []

    def answer(self, messages, *, model=None, system=None, **_):
        self.prompts.append(messages[0]["content"])
        ids = [i for i, text in re.findall(r"^\[(\w+)\] (.*)$", messages[0]["content"], re.M) if self.word in text]
        return json.dumps({"findings": [{"text": "a limit", "source_ids": ids, "quote": ""}] if ids else [], "reason": "", "sureness": {"findings": "no such level"}})


def test_a_few_records_are_handed_on_whole_and_no_model_is_asked():
    model = Picks("900")
    text = told_before("Shall I enter the race for 140?", [MONEY], model, "fast")
    assert MONEY["said"] in text and MONEY["reply"] in text and "2023-01-02" in text and not model.prompts
    assert told_before("Shall I?", [], model, "fast") == ""


def test_an_old_record_that_bears_on_it_is_told_in_its_own_words_and_the_rest_left_out():
    model, rows = Picks("900"), [MONEY, *small_talk(150)]
    assert sum(len(told(row)) for row in rows) > READ_WHOLE
    text = told_before("Shall I enter the race for 140?", rows, model, "fast")
    assert MONEY["said"] in text and "errand number" not in text
    assert "enter the race" in model.prompts[0]


def test_years_of_records_cost_a_bounded_read():
    model = Picks("900")
    told_before("Shall I enter the race for 140?", [MONEY, *small_talk(5000)], model, "fast")
    assert 0 < len(model.prompts) <= WINDOWS and all(len(prompt) < WINDOW * 2 for prompt in model.prompts)


def test_a_look_over_their_days_asks_for_what_still_holds():
    model = Picks("900")
    assert MONEY["said"] in told_before("", [MONEY, *small_talk(150)], model, "fast")
    assert "all their coming days" in model.prompts[0]


def test_a_hint_the_callers_model_does_not_take_is_left_out():
    class Plain:
        def answer(self, messages, *, model, system=None):
            return messages[-1]["content"]

    from quest_ai_runner.intelligence.subconscious.told_before import AT_ONCE, AtOnce

    said = AtOnce(Plain()).answer([{"role": "user", "content": "x"}], model="m", reasoning="minimal", step="select")
    assert said == f"x\n\n{AT_ONCE}"

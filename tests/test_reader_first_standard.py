"""The reader-first standard is ONE text, said once on each surface a person reads."""
from quest_ai_runner.self.integrity.prompts.reader_first import READER_FIRST_STANDARD
from quest_ai_runner.consciousness.request_intake.executor import RESULT_IS_THE_WORK_CONTRACT


def test_standard_asks_for_the_behaviours_that_cut_reader_cost():
    text = READER_FIRST_STANDARD
    assert "Answer first" in text
    assert "report only what changed" in text      # a recurring pass must not recap itself
    assert "table" in text and "diagram" in text   # format follows the content
    assert "say so and use the next best one" in text


def test_standard_follows_the_copy_conventions():
    assert "—" not in READER_FIRST_STANDARD
    assert "/home/" not in READER_FIRST_STANDARD

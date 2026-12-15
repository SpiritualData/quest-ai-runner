"""The evaluation cases of the practiced-quest-operations metric are sound: none is an example, every entry has enough, and unsupported requests are many.
Also the example sources that come from outside the catalog: the neutral wordings of real asks and the further examples. No model call, no network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluation" / "components" / "practiced_quest_operations"))
import build_cases  # noqa: E402

from quest_ai_runner.body.muscle_memory.operation_examples import EXTRA_EXAMPLES  # noqa: E402
from quest_ai_runner.body.muscle_memory.operation_wordings import REAL_ASK_WORDINGS  # noqa: E402
from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations  # noqa: E402


def test_the_cases_are_sound_against_the_declaration():
    assert build_cases.problems(build_cases.load_cases(), standard_operations()) == []


def test_the_cases_carry_no_em_dash_and_no_machine_path():
    for case in build_cases.load_cases():
        assert chr(0x2014) not in case["request"] and "/home/" not in case["request"] and "@" not in case["request"]


def test_a_copy_is_found_and_a_missing_entry_is_found():
    operations = standard_operations()
    first = operations[0]
    cases = [{"id": "x", "request": first["examples"][0], "expect": first["name"]}]
    assert any("copy" in problem for problem in build_cases.problems(cases, operations))
    assert any("fewer than" in problem for problem in build_cases.problems(cases, operations))


def test_the_extra_example_sources_name_entries_and_hold_clean_text():
    names = {operation["name"] for operation in standard_operations()}
    for source in (EXTRA_EXAMPLES, REAL_ASK_WORDINGS):
        assert set(source) <= names
        for texts in source.values():
            for text in texts:
                assert text.strip() and chr(0x2014) not in text and "/home/" not in text and "@" not in text

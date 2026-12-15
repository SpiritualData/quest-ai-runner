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


def test_no_grown_example_is_a_public_or_held_out_case():
    """The example-growing loop adds wordings from the misses of the public cases; none may be a case it is measured on, nor a held-out request."""
    import json
    from quest_ai_runner.body.muscle_memory.operation_catalog import grown_examples
    grown = grown_examples()
    names = {operation["name"] for operation in standard_operations()}
    assert set(grown) <= names
    tested = {build_cases.plain(case["request"]) for case in build_cases.load_cases() + build_cases.load_heldout()}
    for name, wordings in grown.items():
        for text in wordings:
            assert text.strip() and chr(0x2014) not in text and "/home/" not in text and "@" not in text
            assert build_cases.plain(text) not in tested, f"{name}: a grown example equals a test request"
    rows = json.loads((Path(__file__).resolve().parents[1] / "quest_ai_runner" / "body" / "muscle_memory" / "grown_examples.json").read_text())
    assert all(row["source"] in ("from a miss", "generated") for texts in rows.values() for row in texts)
    assert sum(len(texts) for texts in grown.values()) == sum(len(texts) for texts in rows.values())       # every grown wording reaches the declaration


def test_the_held_out_set_is_sound_and_none_is_an_example():
    held = build_cases.load_heldout()
    assert build_cases.heldout_problems(held, build_cases.load_cases(), standard_operations()) == []
    assert len(held) >= 3 * 60 and all(chr(0x2014) not in case["request"] and "/home/" not in case["request"] and "@" not in case["request"] for case in held)


def test_a_held_out_request_that_is_an_example_is_found():
    operations = standard_operations()
    held = [{"id": "h1", "request": operations[0]["examples"][0].upper(), "expect": operations[0]["name"]}, {"id": "h2", "request": "a request nobody has", "expect": "ghost"}]
    found = build_cases.heldout_problems(held, build_cases.load_cases(), operations)
    assert any("h1 is an example" in problem for problem in found) and any("h2 expects" in problem for problem in found)


def test_a_case_that_accepts_another_entry_names_a_real_entry_and_gives_its_reason():
    operations = standard_operations()
    first, second = operations[0], operations[1]
    base = {"id": "x", "request": "an invented request nobody wrote as an example", "expect": first["name"]}
    assert not any("accepts" in p for p in build_cases.problems([dict(base, also=[second["name"]], reason="both read it")], operations))
    assert any("no reason" in p for p in build_cases.problems([dict(base, also=[second["name"]])], operations))
    assert any("no entry" in p for p in build_cases.problems([dict(base, also=["nothing_here"], reason="x")], operations))
    assert any("expects" in p or "the entry it expects" in p for p in build_cases.problems([dict(base, also=[first["name"]], reason="x")], operations))


def test_the_cases_that_accept_another_entry_carry_their_reason():
    accepted = [case for case in build_cases.load_cases() + build_cases.load_heldout() if case.get("also")]
    pairs = {(case["expect"], tuple(case["also"])) for case in accepted}
    assert pairs == {("show_spec", ("get_spec",)), ("edit_spec_record", ("apply_spec_edit",)), ("apply_spec_edit", ("edit_spec_record",))}
    assert all(case["reason"].strip() and ("record id" in case["reason"] or "same request" in case["reason"]) for case in accepted)


def test_a_sync_of_thousands_of_examples_embeds_in_batches_and_keeps_the_order():
    from quest_ai_runner.body.muscle_memory.labeled_examples_store import EMBED_BATCH, in_batches
    sizes = []

    def embed(texts):
        sizes.append(len(texts))
        return [[float(text)] for text in texts]
    texts = [str(n) for n in range(EMBED_BATCH * 2 + 5)]
    assert in_batches(embed)(texts) == [[float(n)] for n in range(len(texts))]
    assert sizes == [EMBED_BATCH, EMBED_BATCH, 5] and in_batches(embed)(["1"]) == [[1.0]]

"""A case is not blamed for the records the app itself makes on a first read."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def test_the_apps_standard_records_are_not_the_chats_writes():
    from case_setup import record_changes
    after = {("INTENTS", "a"): {"origin": "system", "standard_key": "integrated_self"},
             ("INTENT_RECORDS", "b"): {"subject_id": "int_standard_life_design"},
             ("INTENTS", "c"): {"origin": "user", "name": "Mine"}}
    assert record_changes({}, after) == ['INTENT ADDED: {"origin": "user", "name": "Mine"}']

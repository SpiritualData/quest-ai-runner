"""Scores a quest-reads-ready arm: does each scripted turn hold the structural guarantee its rule states? No model call, no network.
``build_cases.py`` rebuilds ``cases.json``."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_cases():
    return json.loads((HERE / "cases.json").read_text())


def score_case(fn, case):
    ok, note = fn(case["kind"])
    return dict(ok=bool(ok), rule=case["rule"], note=note)


def aggregate(rows):
    passed = sum(bool(r["ok"]) for r in rows)
    return f"scripted turns passed: {passed}/{len(rows)}"

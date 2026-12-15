"""Scores a practiced-quest-operations arm: does a labelled request recall the practiced operation Quest declared for it, however it is worded, and does
an unsupported request recall nothing? No model call, no network. ``cases.json`` is data; ``build_cases.py`` checks it."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_cases():
    return json.loads((HERE / "cases.json").read_text())


def score_case(fn, case):
    got = str(fn(case["request"]) or "")
    want = str(case["expect"] or "")
    ok = got == want or (got != "" and got in case.get("also", ()))      # an entry that serves the same request too, with its reason in the case
    return dict(ok=ok, got=got or "(nothing)", wording=case.get("wording", ""),
                note="ok" if ok else f"got {got or '(nothing)'}, wanted {want or '(nothing)'}")


def aggregate(rows):
    direct = [r for r in rows if r.get("wording") in ("direct", "paraphrase", "fresh")]
    unsupported = [r for r in rows if r.get("wording") == "unsupported"]
    direct_ok = sum(bool(r["ok"]) for r in direct)
    unsupported_ok = sum(bool(r["ok"]) for r in unsupported)
    return (f"labelled requests reaching their practiced operation: {direct_ok}/{len(direct)} | "
            f"unsupported requests recalling nothing: {unsupported_ok}/{len(unsupported)}")

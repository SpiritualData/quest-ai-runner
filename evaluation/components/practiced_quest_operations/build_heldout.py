"""Builds ``heldout_cases.json``: fresh requests for every entry, written by a fast model that is told only the entry's ``when`` text and the first line of its
tool's description, never its examples, so the set is not shaped by what the examples already say. It is measured before the example-growing loop and after
its last round, and the loop never sees it. Three requests per entry, each in a form drawn for that entry from a question, a command, a fragment and casual
phrasing (a fixed seed, so a rebuild draws the same forms); any request equal to an example (or to a grown example) or to a public case is dropped. Invented,
neutral content only; no em dash.

LIVE (one fast-model call per entry, through the Claude Code subscription: no API dollars)::

    env -u ANTHROPIC_API_KEY <python> build_heldout.py

The file is data kept in this folder; ``tests/test_practiced_operation_cases.py`` checks that no request in it equals an example."""
import json
import random
import sys
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FORMS = ("a question", "a command", "a short fragment of a few words", "casual, chatty phrasing")
PER_ENTRY = 3
PROMPT = """People type requests to an assistant inside a goal-and-quest app. One thing the assistant can do is this:

What it is for: {when}
What the underlying tool does: {tool}

Write {count} different requests a person could realistically type to ask for exactly this, each in the form given:
{forms}

Each must be something a real person would type, must ask for this thing and not for something near it, and must use invented, neutral content (no real names,
places, numbers, dates or ids). Use no em dashes.

Reply with JSON only, no markdown: {{"requests": ["<request>", "<request>"]}}"""


def forms_for(name: str) -> List[str]:
    """The ``PER_ENTRY`` forms drawn for an entry (fixed by its name)."""
    return random.Random(name).sample(FORMS, PER_ENTRY)


def first_line(text: Any) -> str:
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()]
    return lines[0][:300] if lines else ""


def build(operations: Sequence[Mapping[str, Any]], specs: Mapping[str, Any], ask, public_cases: Sequence[Mapping[str, Any]], known_examples: Sequence[str]) -> List[Dict[str, Any]]:
    """The held-out cases. ``ask(prompt) -> text`` is the fast model."""
    from build_cases import plain
    blocked = {plain(text) for text in known_examples} | {plain(case["request"]) for case in public_cases}
    out: List[Dict[str, Any]] = []
    for operation in operations:
        name = str(operation["name"])
        forms = forms_for(name)
        tool = first_line(getattr(specs.get(str(operation["tools"][0]) if operation.get("tools") else name), "description", "")) or str(operation.get("reason", ""))
        prompt = PROMPT.format(when=operation["when"], tool=tool, count=PER_ENTRY, forms="\n".join(f"- {form}" for form in forms))
        raw = str(ask(prompt) or "")
        data = json.loads(raw[raw.find("{"):raw.rfind("}") + 1] or "{}")
        kept: List[str] = []
        for text in data.get("requests") or ():
            text = " ".join(str(text).replace(chr(0x2014), ",").split())
            if text and plain(text) not in blocked and plain(text) not in {plain(k) for k in kept}:
                kept.append(text)
        for number, text in enumerate(kept[:PER_ENTRY], 1):
            out.append({"id": f"heldout-{name}-{number}", "request": text, "expect": name, "wording": "heldout", "form": forms[number - 1]})
    return out


def main() -> None:
    import quest_ai_runner  # noqa: F401 -- registers the standard tools
    from matching_run import CountedAsk
    from build_cases import load_cases
    from hubofhubs.api import examples_of
    from quest_ai_runner.body.muscle_memory.standard_operations import standard_operations
    from quest_ai_runner.body.muscle_memory.tool_entries import standard_specs
    from concurrent.futures import ThreadPoolExecutor
    operations = standard_operations()
    ask = CountedAsk()
    known = [row["example"] for row in examples_of(operations)]
    # one model call per entry, in parallel; each entry is built on its own so a failed reply loses only that entry's requests
    def one(operation):
        for attempt in range(2):
            try:
                return build([operation], standard_specs(), ask, load_cases(), known)
            except Exception:  # noqa: BLE001 -- retry once, then the entry is reported short
                continue
        return []
    with ThreadPoolExecutor(6) as pool:
        rows = [row for part in pool.map(one, operations) for row in part]
    (HERE / "heldout_cases.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    short = [str(op["name"]) for op in operations if sum(r["expect"] == op["name"] for r in rows) < PER_ENTRY]
    print(json.dumps({"requests": len(rows), "model_calls": ask.calls, "entries_short_of_three": short}))


if __name__ == "__main__":
    main()

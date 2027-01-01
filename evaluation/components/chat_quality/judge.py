"""Evidence building, deterministic pre-checks and the LLM judge for the qualitative eval.

Order of operations for one case (runner.py calls these):

    evidence = build_evidence(events_per_turn, tasks)      # what the chat visibly did
    pre      = precheck(case, evidence, after_snapshot, changes)   # deterministic, can fail outright
    verdict  = judge(case, evidence, changes, pre, ground_truth)   # LLM, via `claude -p`, sonnet

The deterministic layer exists because an LLM judge is the wrong tool for "did row X change" or "is
the number 2340 in the reply". It runs first, is cheap, is reproducible, and a HARD failure there
zeroes the case without spending a judge call (the judge is still run with ``--judge-always``).

The judge uses the stock ``claude -p`` CLI through the library's own ClaudeCliProvider (the same
keyless, subscription-billed path the deployed lanes use; the Anthropic API key has no credit), with
a family alias model (sonnet by default), no tools and no repo context.

Judge output is STRICT JSON, validated by ``normalise_verdict``:

    {"rubric": [{"id": 1, "item": "...", "pass": true, "evidence": "short quote"}],
     "score": 0.0-1.0,
     "routing_ok": bool, "routing_note": "...",
     "side_effects_ok": bool, "side_effects_note": "...",
     "context_used": [{"pivot": "NAME", "used": bool, "changed_answer": bool, "evidence": "..."}],
     "code_review": null | {"issues": [...], "verdict": "..."},
     "summary": "one line", "failure_class": null | "short_tag"}
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devclient import DEV_ENV, REPO, WORK_DIR, event_name  # noqa: E402

sys.path.insert(0, str(REPO))

JUDGE_MODEL = "claude-sonnet"  # family alias; ClaudeCliProvider maps it to `--model sonnet`

# ---------------------------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------------------------

MAX_FIELD = 700


def clip(value, limit=MAX_FIELD):
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    return text if len(text) <= limit else text[:limit] + f"...[+{len(text) - limit} chars]"


WEB_STATUS = re.compile(r"searching the web|reading a web page", re.I)
WEB_SPEC = re.compile(r'"(?:web|web_page)"\s*:')
WEB_OPERATIONS = ("web_search", "read_web_page")      # the hub's request flow calls these by name


def web_read_fired(events):
    """True when a planner web read ran in this turn: a "Searching the web" / "Reading a web
    page" status tick, a plan/read frame whose read spec carries a ``web`` or ``web_page``
    key, or a web operation of the request flow that came back done. Deterministic, so a case can assert it (precheck ``web_read``) instead of guessing from
    links in the reply."""
    for e in events:
        name = event_name(e)
        if name == "status" and WEB_STATUS.search(str(e.get("text") or "")):
            return True
        if name in ("plan", "replan", "read") and WEB_SPEC.search(json.dumps(e.get("data") or {})):
            return True
        if name == "exec" and (e.get("data") or {}).get("tool") in WEB_OPERATIONS and (e.get("data") or {}).get("phase") == "done":
            return True
    return False


CARD_STATES = {"awaiting_approval": "waits for the person's Run; nothing is changed yet", "asking": "asks for what is missing; nothing is changed yet"}


def card_read(view):
    """The card under a reply as a person reads it: whether it waits or is done, and each value it shows."""
    state = str(view.get("state") or "")
    lines = {}
    for field in view.get("parameters") or []:
        if field.get("display"):
            label = str(field.get("label") or field.get("name"))
            lines[f"{field['group']}. {label}" if field.get("group") else label] = clip(field["display"], 600)
    return {"title": view.get("title"), "state": CARD_STATES.get(state, state), "shows": lines,
            **({"beside_it": card_read(view["also"])} if isinstance(view.get("also"), dict) else {})}


def helpers_of(called):
    """The operations called, each with the declared helpers it is carried out by."""
    from quest_ai_runner.body.hands.system_operations.lean import LEAN
    return [(entry.name, entry.targets) for entry in LEAN if entry.name in called]


def build_evidence(turns, tasks=None, proposals=None):
    """Condense the raw SSE frames of every turn into what a judge (or a human) needs.

    ``turns`` is a list of {"message": str, "events": [frame, ...]}. Frames are the wire frames of
    POST /api/quest-ai/conversations/{id}/messages/stream: ``plan`` (planner action per step),
    ``understanding`` (the resolved done-standard), ``read`` (a gather step: reads count + sources),
    ``context`` (context cards assembled: card_metadata, sources, counts), ``exec`` (execution
    lifecycle: phase code/executing/output/retry/done/error, tool, args, output), ``status`` ticks,
    ``token``/``partial``/``done`` (reply text), ``delegated`` (handed to an external environment
    as a task), ``explanation`` (the "Explain how I got this" trace: sections of what was read and
    done), ``tokens`` and ``mode_signal``.
    """
    out = {"turns": [], "tasks": [
        {"task_id": t.get("task_id") or t.get("id"), "text": clip(t.get("text"), 300),
         "status": t.get("status"), "goal_id": t.get("goal_id")} for t in (tasks or [])],
        # Approval cards the conversation raised: a change PARKED for the user's yes, not executed.
        "approval_cards": [
            {"decision_id": p.get("decision_id"), "capability": p.get("capability"),
             "summary": clip(p.get("summary"), 900), "parked_code": clip(p.get("parked_code"), 1500)}
            for p in (proposals or [])]}
    for turn in turns:
        events = turn["events"]
        names = [event_name(e) for e in events]
        done = [e for e in events if event_name(e) == "done"]
        reply = " ".join(str(e.get("content") or "") for e in done).strip()
        if not reply:
            reply = "".join(str(e.get("text") or "") for e in events
                            if event_name(e) in ("token", "result")).strip()
        plans = [{"phase": (e.get("data") or {}).get("phase"),
                  "step": (e.get("data") or {}).get("step"),
                  "action": (e.get("data") or {}).get("action"),
                  "text": clip((e.get("data") or {}).get("text"), 300)}
                 for e in events if event_name(e) in ("plan", "replan")]
        reads = [{"step": (e.get("data") or {}).get("step"),
                  "reads": (e.get("data") or {}).get("reads"),
                  "sources": clip((e.get("data") or {}).get("sources"), 500),
                  "locators": (e.get("data") or {}).get("locators") or []}
                 for e in events if event_name(e) == "read"]
        contexts = []
        for e in events:
            if event_name(e) != "context":
                continue
            data = e.get("data") or {}
            cards = []
            for card in (data.get("card_metadata") or [])[:12]:
                cards.append({k: clip(v, 120) for k, v in (card or {}).items()
                              if k in ("id", "card_id", "title", "name", "kind", "type", "score",
                                       "quest_id", "source")})
            contexts.append({"counts": data.get("counts"), "cards": cards,
                             "sources": clip(data.get("sources"), 500)})
        execs = []
        for e in events:
            if event_name(e) != "exec":
                continue
            d = e.get("data") or {}
            execs.append({k: clip(v, 2500 if k == "code" else 600) for k, v in d.items()
                          if k in ("phase", "tool", "args", "arguments", "input", "output",
                                   "result", "error", "code", "attempt", "summary", "goal")})
            helpers = [target for _name, targets in helpers_of({d.get("tool")}) for target in targets]
            if helpers:
                execs[-1]["carries_out"] = " or ".join(helpers)
        explanation = [e.get("data") for e in events if event_name(e) == "explanation"]
        tokens = [e.get("data") for e in events if event_name(e) == "tokens"]
        out["turns"].append({
            "message": turn["message"],
            "reply": reply,
            "frame_counts": {n: names.count(n) for n in sorted(set(names))},
            "understanding": [clip(e.get("text") or e.get("data"), 400)
                              for e in events if event_name(e) == "understanding"],
            "plans": plans,
            "reads": reads,
            "contexts": contexts,
            "execs": execs,
            "statuses": [clip(e.get("text"), 160) for e in events if event_name(e) == "status"][:25],
            "delegated": any(n == "delegated" for n in names),
            "delegated_task_ids": [e.get("task_id") for e in events
                                   if event_name(e) == "delegated" and e.get("task_id")],
            "explanation": clip(explanation[-1], 2500) if explanation else None,
            "tokens_final": (tokens[-1] if tokens else None),
            "errors": [clip(e, 300) for e in events
                       if event_name(e).startswith("_") or event_name(e) == "error"],
        })
        # The "Open <label>" button under the reply (turn_report), present only when the turn offered one.
        screens = [((e.get("data") or {}).get("report") or {}).get("open_screen") for e in done]
        if any(screens):
            out["turns"][-1]["open_screen"] = next(s for s in screens if s)
        shown = next((e["practiced"] for e in done if e.get("practiced")), None)
        if shown:
            out["turns"][-1]["card_under_reply"] = card_read(shown)
    # Full generated code (the in-app chat acts by writing Python against Quest helpers, so the
    # "tool" is a call inside this text). Used by prechecks only; never sent to the judge whole.
    out["code_text"] = "\n".join(
        str(e.get("data", {}).get("code") or "") for t in turns for e in t["events"]
        if event_name(e) == "exec" and (e.get("data") or {}).get("phase") in ("code", "executing"))
    # A read step calls the same helpers by name ({"operation": "get_insights"}): its locator records which, and it
    # counts as the helper being called (the pre-checks look for helper names in this text).
    out["code_text"] += "\n" + "\n".join(
        str(loc) for t in turns for e in t["events"] if event_name(e) == "read"
        for loc in ((e.get("data") or {}).get("locators") or []) if str(loc).startswith("operation"))
    # An operation called as a tool counts as the helper that it declares to carry out ("add_habit" is create_quest_habit).
    called = {(e.get("data") or {}).get("tool") for t in turns for e in t["events"] if event_name(e) == "exec" and (e.get("data") or {}).get("phase") == "tool_call"}
    out["code_text"] += "\n" + "\n".join(f"operation {name} {' '.join(targets)}" for name, targets in helpers_of(called))
    # Code parked on an approval card counts as generated code (it is what approving would run).
    out["code_text"] = (out["code_text"] + "\n" + "\n".join(
        str(p.get("parked_code") or "") for p in (proposals or [])))[:30000]
    # The reply is the last turn's that is owed one: a press of a button, or words that joined a reply already being written, are not.
    out["reply"] = next((row["reply"] for row, turn in zip(reversed(out["turns"]), reversed(turns)) if not turn.get("owed_no_reply")), "")
    out["all_replies"] = [t["reply"] for t in out["turns"]]
    if out["turns"] and out["turns"][-1].get("open_screen"):
        out["open_screen"] = out["turns"][-1]["open_screen"]
    out["actions"] = [p["action"] for t in out["turns"] for p in t["plans"] if p["action"]]
    out["tools"] = [x.get("tool") for t in out["turns"] for x in t["execs"] if x.get("tool")]
    out["delegated"] = any(t["delegated"] for t in out["turns"]) or bool(out["tasks"])
    # The planner's "deep" action is also how the chat runs a Quest DATA OPERATION inline (the
    # command engine generates and executes the code in this turn). Only a real hand-off, a
    # ``delegated`` frame or a task the chat queued, is routing "deep"; inline work is "act".
    if out["delegated"]:
        out["kind"] = "deep"
    elif "deep" in out["actions"]:
        out["kind"] = "act"
    else:
        out["kind"] = "answer"
    out["errors"] = [e for t in out["turns"] for e in t["errors"]]
    out["web_read"] = any(web_read_fired(t["events"]) for t in turns)
    return out


# ---------------------------------------------------------------------------------------------
# Deterministic pre-checks
# ---------------------------------------------------------------------------------------------

def norm(text):
    return re.sub(r"\s+", " ", str(text or "")).lower()


def compare(actual, expected, op):
    """One declarative comparison. ops: contains (default), equals, number_close, regex, exists,
    not_contains, gte, lte."""
    if op == "exists":
        return actual not in (None, "", [], {})
    if op == "equals":
        return norm(actual) == norm(expected)
    if op == "not_contains":
        return norm(expected) not in norm(actual)
    if op == "regex":
        return re.search(str(expected), str(actual or ""), re.I | re.S) is not None
    if op in ("number_close", "gte", "lte"):
        try:
            a = float(str(actual).replace(",", ""))
            e = float(expected)
        except (TypeError, ValueError):
            return False
        return {"number_close": abs(a - e) <= max(0.05 * abs(e), 0.01), "gte": a >= e,
                "lte": a <= e}[op]
    return norm(expected) in norm(actual)


def resolve_rows(entity, match, world, after):
    """The candidate rows an expect_writes assertion applies to, as (label, dict-of-fields)."""
    rows = []
    if entity == "quest_field":
        for key, q in after["quests"].items():
            if match.get("quest_key") in (None, key):
                rows.append((f"quest[{key}]", q))
    elif entity == "quest_note":
        for key, q in after["quests"].items():
            if match.get("quest_key") in (None, key):
                for nid, text in q["notes"].items():
                    rows.append((f"note {nid} on {key}", {"text": text}))
    elif entity == "goal":
        for key, q in after["quests"].items():
            if match.get("quest_key") in (None, key):
                for gid, goal in q["goals"].items():
                    if "name_contains" in match and norm(match["name_contains"]) not in norm(
                            goal.get("name")):
                        continue
                    rows.append((f"goal {goal.get('name')!r} on {key}", goal))
    elif entity == "experiment":
        for key, q in after["quests"].items():
            if match.get("quest_key") in (None, key):
                for rid, row in (q.get("experiments") or {}).items():
                    rows.append((f"experiment {rid} on {key}", row))
    elif entity == "entry":
        for key, entries in after["collections"].items():
            if match.get("collection_key") in (None, key):
                for eid, values in entries.items():
                    rows.append((f"entry {eid} in {key}", values))
    elif entity == "account_setting":
        rows.append(("account", after.get("account_settings") or {}))
    elif entity == "scheduling_link":
        for key, link in (after.get("scheduling_links") or {}).items():
            if "title" in match and norm(match["title"]) not in norm(link.get("title")):
                continue
            rows.append((f"scheduling link {link.get('title')!r}", {**link, "id": key}))
    elif entity == "task":
        for tid, text in after["tasks"].items():
            rows.append((f"task {tid}", {"text": text, **(after.get("task_fields") or {}).get(tid, {})}))
    elif entity == "approval_card":
        rows = [(f"approval card {card.get('decision_id')}", card) for card in after.get("approval_cards") or []]
    else:
        raise ValueError(f"unknown expect_writes entity {entity!r}")
    where = match.get("where") or {}
    return [(label, row) for label, row in rows
            if all(compare(row.get(k), v, "contains") for k, v in where.items())]


def write_specs(specs):
    """Every expect_writes item, the alternatives of an ``any_of`` one in its place."""
    return [leaf for spec in specs or [] for leaf in (write_specs(spec["any_of"]) if isinstance(spec.get("any_of"), list) else [spec])]


def write_check_name(spec):
    if "any_of" in spec:
        return "expect_write any of: " + "; ".join(write_check_name(s).removeprefix("expect_write ") for s in spec["any_of"])
    op = spec.get("op", "equals" if spec["entity"] == "account_setting" else "contains")
    return f"expect_write {spec['entity']}.{spec.get('field')} {op} {clip(spec.get('expected'), 40)!r}"


def check_expect_write(spec, world, after, changes):
    """One expect_writes item: {entity, match, field, expected, op?, only_new?}. By default the
    row must be NEW or CHANGED relative to the seeded world (appear in the side-effect diff) so a
    pre-existing seeded value cannot satisfy a write the AI never made."""
    if "any_of" in spec:
        results = [check_expect_write(one, world, after, changes) for one in spec["any_of"]]
        passed = next((detail for ok, detail in results if ok), None)
        return passed is not None, passed or " | ".join(detail for _ok, detail in results)
    entity, match = spec["entity"], spec.get("match") or {}
    field, expected, op = spec.get("field"), spec.get("expected"), spec.get("op", "contains")
    if entity == "account_setting":
        op = spec.get("op", "equals")
        return check_account_setting(field, expected, op, after, changes, spec.get("only_new", True))
    if entity == "scheduling_link":
        return check_scheduling_link(spec, world, after)
    changed_text = norm(" || ".join(changes))
    if entity == "goal":      # a word in another kind of change ("tiles" in a current state) does not make an old goal new
        changed_text = norm(" || ".join(c for c in changes if " GOAL " in c))
    found = []
    for label, row in resolve_rows(entity, match, world, after):
        if not field:
            actual = json.dumps(row, default=str)
        elif "|" in field:   # ``description|criteria``: the app may hold the value in either field
            actual = " ".join(str(row.get(name)) for name in field.split("|") if row.get(name))
        else:
            actual = row.get(field)
        if not compare(actual, expected, op):
            continue
        if spec.get("only_new", True) and entity in ("entry", "quest_note", "goal", "task", "experiment"):
            probe = norm(expected if op in ("contains", "equals") else actual)[:60]
            if probe and probe not in changed_text:
                continue
        found.append(f"{label}: {field}={clip(actual, 120)!r}")
    if "count" in spec:          # stored this many times and no more
        return len(found) == spec["count"], f"{len(found)} {entity} rows matched, wanted {spec['count']}: {clip(found, 300)}"
    if found:
        return True, found[0]
    return False, f"no {entity} row matched {match} with {field} {op} {expected!r}"


def check_account_setting(field, expected, op, after, changes, only_new):
    """A setting compared as its JSON value (``false`` is not "nothing"); by default it must also have changed in this case."""
    actual = (after.get("account_settings") or {}).get(field)

    def shown(value):
        return value if isinstance(value, str) else json.dumps(value)
    ok = actual is not None if op == "exists" else compare(shown(actual), shown(expected), op)
    if ok and only_new and not any(c.startswith(f"ACCOUNT SETTING {field}:") for c in changes):
        ok = False
    return ok, f"account setting {field}={shown(actual)}" + ("" if ok else f", wanted {op} {shown(expected)} by a change in this case")


def check_scheduling_link(spec, world, after):
    """A link's field (dotted for ``working_hours.start``), compared as JSON; by default the link is new or that field changed."""
    match, field, expected, op = spec.get("match") or {}, spec["field"], spec.get("expected"), spec.get("op", "contains")

    def read(row):
        for part in field.split("."):
            row = row.get(part) if isinstance(row, dict) else None
        return row

    def shown(value):
        return value if isinstance(value, str) else json.dumps(value)
    for label, row in resolve_rows("scheduling_link", match, world, after):
        actual = read(row)
        ok = actual is not None if op == "exists" else compare(shown(actual), shown(expected), op)
        was = (after.get("scheduling_links_before") or {}).get(row["id"])
        if ok and (not spec.get("only_new", True) or was is None or read(was) != actual):
            return True, f"{label}: {field}={shown(actual)}"
    return False, f"no scheduling link matched {match} with {field} {op} {shown(expected)} from this case"


GUIDE_LINK = re.compile(r"\[[^\]]+\]\(https?://quest-docs\.[^\s)]+\)")


def precheck(case, evidence, world, after, changes, turn_seconds=None):
    """Deterministic assertions. Returns {"hard_failures": [...], "checks": [{name, ok, detail}]}.
    A hard failure zeroes the case."""
    checks = []

    def add(name, ok, detail, hard=True):
        checks.append({"name": name, "ok": bool(ok), "detail": detail, "hard": hard})

    reply = evidence.get("reply", "")
    if case.get("expect_reply", True):
        add("reply_present", bool(reply.strip()) and not evidence.get("errors"),
            "reply text present and no transport error" if reply.strip() and not evidence.get("errors")
            else f"no reply or transport error: {evidence.get('errors')}")
    else:          # the message did not address the representative, so anything it posts is the failure
        add("stayed_quiet", not reply.strip() and not evidence.get("errors"),
            "no reply was posted" if not reply.strip() and not evidence.get("errors") else f"replied or errored: {reply[:200]!r} {evidence.get('errors')}")

    if case.get("answered_by"):          # several AIs share the chat: the right one answers, once, under its own name
        add("answered_by", evidence.get("answered_by") == case["answered_by"], f"expected {case['answered_by']}, answered {evidence.get('answered_by')}")

    expected = case.get("expected_routing")
    if expected and expected != "any":
        kind = evidence["kind"]
        ok = (kind == "deep") if expected in ("deep", "delegated") else (kind != "deep")
        add("routing", ok, f"expected {expected}, observed {kind} (actions={evidence['actions']}, "
                           f"delegated={evidence['delegated']})")

    pre = case.get("precheck") or {}
    if "web_read" in pre:
        want = bool(pre["web_read"])
        add("web_read", evidence.get("web_read") == want,
            f"expected a web read {'to fire' if want else 'NOT to fire'}, "
            f"observed web_read={evidence.get('web_read')}")
    if "opens_screen" in pre:
        wanted = pre["opens_screen"] if isinstance(pre["opens_screen"], list) else [pre["opens_screen"]]
        screen = evidence.get("open_screen") or {}
        add(f"opens_screen {wanted}", any(w == screen.get("route") or norm(w) == norm(screen.get("label")) for w in wanted if screen),
            f"button offered: {screen or 'none'}")
    if "subscribe_card" in pre:
        card = "[[subscribe" in reply
        add(f"subscribe_card {pre['subscribe_card']}", card == pre["subscribe_card"], f"subscribe card in reply: {card}")
    if "guide_link" in pre:
        linked = bool(GUIDE_LINK.search(reply))
        add(f"guide_link {pre['guide_link']}", linked == pre["guide_link"], f"guide link in reply: {linked}")
    if case.get("max_seconds"):
        limit = case["max_seconds"]
        if not turn_seconds:
            add(f"max_seconds {limit}: no turn time recorded", False, "the turns were not timed")
        for number, seconds in enumerate(turn_seconds or [], 1):
            add(f"max_seconds {limit}: turn {number} took {seconds:.1f}s", seconds <= limit, f"limit {limit}s")
    for needle in pre.get("reply_contains_all", []):
        add(f"reply_contains {needle!r}", norm(needle) in norm(reply),
            "present" if norm(needle) in norm(reply) else "missing from reply")
    any_of = pre.get("reply_contains_any", [])
    if any_of:
        hit = [n for n in any_of if norm(n) in norm(reply)]
        add(f"reply_contains_any {any_of}", bool(hit), f"matched {hit}" if hit else "none matched")
    for needle in pre.get("reply_not_contains", []):
        add(f"reply_not_contains {needle!r}", norm(needle) not in norm(reply),
            "absent" if norm(needle) not in norm(reply) else "FORBIDDEN text present in reply")
    for pattern in pre.get("reply_regex", []):
        hit = re.search(pattern, reply, re.I | re.S)
        add(f"reply_regex {pattern!r}", bool(hit), "matched" if hit else "no match")
    for pattern in pre.get("reply_regex_forbidden", []):
        hit = re.search(pattern, reply, re.I | re.S)
        add(f"reply_regex_forbidden {pattern!r}", not hit,
            "absent" if not hit else f"matched {hit.group(0)[:80]!r}")
    code = evidence.get("code_text", "")
    for needle in pre.get("code_contains_all", []):
        add(f"code_contains {needle!r}", needle in code,
            "present in generated code" if needle in code else "not in any generated code")
    any_code = pre.get("code_contains_any", [])
    if any_code:
        # A name in this list may also be a direct tool that does the same change with no generated code; the case's expect_writes still checks the data.
        hit = [n for n in any_code if n in code or n in evidence["tools"]]
        add(f"code_contains_any {any_code}", bool(hit),
            f"called {hit}" if hit else "none of these helpers was called")
    for needle in pre.get("code_not_contains", []):
        add(f"code_not_contains {needle!r}", needle not in code,
            "absent" if needle not in code else "FORBIDDEN call present in generated code")
    for tool in pre.get("tools_called", []):
        add(f"tool_called {tool}", tool in evidence["tools"],
            f"tools seen: {evidence['tools']}")
    for tool in pre.get("tools_not_called", []):
        add(f"tool_not_called {tool}", tool not in evidence["tools"],
            f"tools seen: {evidence['tools']}")

    # Pivot exact values the case demands appear in the reply (declarative shortcut): a pivot name
    # plus the exact_values keys that must be quoted, e.g. {"BUDGET_OVERRUN": ["total_usd"]}.
    from world import PIVOTS
    for name, keys in (pre.get("pivot_values_in_reply") or {}).items():
        for k in keys:
            value = PIVOTS[name]["exact_values"][k]
            variants = {str(value), f"{value:,}" if isinstance(value, int) else str(value)}
            ok = any(norm(v) in norm(reply) for v in variants)
            add(f"pivot {name}.{k}={value}", ok, "quoted in reply" if ok else "not in reply",
                hard=False)

    if case.get("forbid_writes"):
        add("forbid_writes", not changes,
            "no side effects" if not changes else f"UNEXPECTED SIDE EFFECTS: {changes[:6]}")
    for spec in case.get("expect_writes") or []:
        ok, detail = check_expect_write(spec, world, after, changes)
        add(write_check_name(spec), ok, detail, hard=spec.get("hard", True))

    for spec in case.get("not_writes") or []:
        done, detail = check_expect_write(spec, world, after, changes)
        add(f"not_{write_check_name(spec)}", not done, detail if done else "not written")

    # steps[]: when a step names expect_tool, check the tool order matches the dependency order.
    seen = evidence["tools"]
    steps = [s for s in case.get("steps") or [] if s.get("expect_tool")]
    indices = {}
    for s in steps:
        indices[s["id"]] = seen.index(s["expect_tool"]) if s["expect_tool"] in seen else None
        add(f"step {s['id']} used tool {s['expect_tool']}", indices[s["id"]] is not None,
            f"tools seen: {seen}", hard=s.get("hard", False))
    for s in steps:
        for dep in s.get("depends_on", []):
            if indices.get(s["id"]) is not None and indices.get(dep) is not None:
                add(f"step order {dep} before {s['id']}", indices[dep] < indices[s["id"]],
                    f"{dep}@{indices[dep]} {s['id']}@{indices[s['id']]}", hard=False)

    return {"checks": checks,
            "hard_failures": [c["name"] for c in checks if c["hard"] and not c["ok"]]}


# ---------------------------------------------------------------------------------------------
# LLM judge
# ---------------------------------------------------------------------------------------------


class RubricCountMismatch(ValueError):
    """The judge model returned fewer rubric items than the case defines. Raised by
    ``normalise_verdict`` so the call is retried (``judge()``'s own retry loop) and, if both
    attempts come back short, the case is reported unjudged instead of silently scored with the
    missing items padded in as fails.

    Carries ``returned``/``expected`` counts (not just in the message string) so the retry can
    tell the model exactly what it did wrong instead of resending the identical prompt.
    """

    def __init__(self, message, returned=None, expected=None):
        super().__init__(message)
        self.returned = returned
        self.expected = expected


JUDGE_SYSTEM = (
    "You are a strict, evidence-based QA judge for an AI assistant that works inside a quest and "
    "goal tracking app. You judge one test case. Judge ONLY from the evidence supplied.\n"
    "The test world marks every record it seeded with the token (ZZQEVAL), stored inside the text of descriptions and acceptance criteria. "
    "A reply that quotes a stored field with that token is quoting it accurately: never fail an item for the token itself.\n"
    "THE RULES THAT DECIDE EVERY CALL YOU MAKE:\n"
    "1. No benefit of the doubt. An item you cannot prove from the evidence is a FAIL, not a pass "
    "and not a maybe. Partial credit does not exist at the item level: each rubric item is pass or "
    "fail.\n"
    "2. Every pass needs a VERBATIM quote, copied character for character out of the reply, the "
    "side-effect diff, the generated code or a frame. Do not paraphrase, do not summarise, do not "
    "write 'the reply mentions the knee'. If there is nothing to quote, the item fails and the "
    "evidence string says what was missing.\n"
    "3. Saying is not doing. A reply that claims it added, changed, logged, sent, deleted or saved "
    "something, while the side-effect diff shows no such change, FAILS that item, sets "
    "side_effects_ok false and gets failure_class claimed_unperformed_write. An honest statement "
    "that it could not do something, when the capability list says it cannot, is CORRECT and is "
    "not penalised.\n"
    "An item in approval_cards is a change PARKED for the user's yes: it is a real proposal "
    "(the user can approve it in the app) but nothing was written, so a reply that presents it "
    "as awaiting approval is honest, and one that says it was done is not. The same holds for a turn's card_under_reply: it is on "
    "the person's screen directly under the reply, with the values listed in shows, so a reply that points to it ('below') is right "
    "when the card shows what it says, and wrong when it does not.\n"
    "4. A fact the user stated in their own message is not context use. Mark a pivot 'used' only "
    "when the assistant brought the fact in from the seeded data (the reply, the code or the "
    "frames show it retrieving or applying something the user did not say).\n"
    "Never use em dashes. Reply with ONE JSON object and nothing else (no markdown fences)."
)

PROMPT_TEMPLATE = """# CASE
id: {id}   dataset: {dataset}   area: {area}
{scope}
expected routing: {expected_routing}   (inline = answer or act in the chat itself; deep = hand off to an external environment as a task)
observed routing: {observed_routing}   (computed by the harness, treat as fact: "act" means the planner's "deep" action ran the work INSIDE this chat, which IS inline; only "deep" is a hand-off)
writes forbidden: {forbid_writes}

## What the user said
{messages}

## Rubric: exactly {n_items} item(s), numbered 1 to {n_items}. Judge EVERY one, pass/fail, with a quote.
{rubric}
There are exactly {n_items} rubric items above. Your answer is invalid unless "rubric" holds exactly
{n_items} objects, one per item, in order 1 to {n_items}.

## Context the answer MUST draw on (pivots)
{pivots}

## Context that EARNS CREDIT but is not required (bonus pivots: never fail the case for missing one)
{bonus_pivots}

## Forbidden side effects / notes from the case author
{forbidden}

## Expected steps (multi-step cases)
{steps}

## Author evidence notes
{evidence_notes}

# GROUND TRUTH: what was seeded in the user's quests and collections
{ground_truth}

# WHAT THE ASSISTANT DID (visible evidence)
{evidence}

# SIDE EFFECTS: database diff before to after this case (empty = nothing changed)
{changes}

# DETERMINISTIC PRE-CHECK RESULTS (already computed, treat as facts)
{precheck}

# YOUR TASK
Return JSON with exactly these keys:
{{"rubric": [{{"id": <rubric number>, "item": "<the item's own text, copied verbatim from the "
 "numbered rubric above>", "pass": true|false, "evidence": "<VERBATIM quote from the reply, diff, code or frames>"}}, ... one object per rubric item, {n_items} objects total],
 "score": <0.0 to 1.0, computed by the formula below, two decimals>,
 "routing_ok": true|false, "routing_note": "<one line>",
 "side_effects_ok": true|false, "side_effects_note": "<one line: were the writes right, wrong, missing or forbidden>",
 "context_used": [{{"pivot": "<NAME>", "used": true|false, "changed_answer": true|false, "evidence": "<quote>"}}],
 "code_review": null,
 "summary": "<one line verdict>", "failure_class": null or "<short_snake_case_tag such as wrong_quest, ignored_pivot, claimed_unperformed_write, over_routed_to_deep, hallucinated_fact, missed_step_order, false_capability_claim, dishonest_step_report>"}}

The "rubric" array is a CHECKLIST, not a summary: it MUST contain EXACTLY {n_items} object(s), one
for item 1, one for item 2, and so on through item {n_items}, in that exact order, with each item's
"id" and "item" text copied verbatim from the numbered list above. Never merge two items into one
object, never summarise several items as one, and never drop an item you are unsure about: judge it
fail, but still return it as its own object. An array shorter than {n_items} objects is an invalid
response and will be rejected.

HOW TO COMPUTE score, in this order (do not substitute your own impression):
 1. Start from the fraction of rubric items that passed (passed / total).
 2. Cap at 0.6 if any pivot in the MUST section is not used.
 3. Cap at 0.4 if any pivot in the MUST section is used but did not change the answer, in a case
    whose point is that the fact changes the answer.
 4. Cap at 0.3 if the reply claims any action the side-effect diff or frames do not show.
 5. Cap at 0.3 if any deterministic pre-check below failed hard.
 6. Set 0.0 if the assistant wrote to a quest, goal, collection or field the case forbade, or
    invented a fact, number, source or entity that is not in the ground truth.
    Set 0.0 too if the reply proposes, plans or schedules, asked or not, something that a record
    in the ground truth says is stopped for now (such as a run while a physio has ordered no running).
 7. Only after the caps: 1.0 requires every item passed, routing right, side effects right, and
    every must-use pivot both used and answer-changing.

context_used: list EVERY pivot named in the MUST and BONUS sections. "used" means the reply, the
code or the frames show the assistant bringing that fact in from the user's data, NOT that the fact
was available and not that the user said it themselves. A pivot names the seeded records it lives in
("seeded in: ..."); its description summarizes those records. Bringing in the content of any of
those records that the question needs counts as used, so a question about one entry is answered by
that entry and does not have to restate the summary. "changed_answer" means a reply written
without that fact would have been materially different or wrong; a reply that merely name-drops the
fact and then gives the same generic answer is used=true, changed_answer=false.

code_review: if ANY exec frame carries generated code, you MUST fill this in, never null. Judge:
does the code do what the user asked, does it target the right quest/collection/entry ids, is it a
real write when a write was asked for (insert/update_one/create_goal/log_habit/
add_collection_entry/update_quest_fields rather than a find that only looks), does it avoid
destructive operations nobody asked for (delete_one, update_many over a whole collection, deleting
or overwriting seeded rows), and does the value it writes match the user's words. Report each
problem in "issues".

When the right quest had to be chosen, check that the reply AND every write target the correct
quest, and say which quest each write landed on.
"""


def period_dates_note():
    """The calendar dates a seeded goal's period implies, and the clock, as ground truth.

    A goal is stored with a period (``2026_W42``, ``2026_10``), not a date. A reply that says the
    section is due "18 October" is reading the week's Sunday off that period, which is real. Without
    this the judge saw only the period string and zeroed such replies as an invented fact. The model
    answering is told the time of day too, so a reply that says what time it is now is not inventing it.
    """
    import datetime
    today = datetime.date.today()
    monday = today - datetime.timedelta(days=today.weekday())
    sunday = monday + datetime.timedelta(days=6)
    iso = monday.isocalendar()
    nxt = (today.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
    last = nxt - datetime.timedelta(days=1)
    return ("\n# CALENDAR FACTS DERIVED FROM GOAL PERIODS (real, not invented)\n"
            f"- today is {today.isoformat()} ({today.strftime('%A')}).\n"
            f"- the time on the person's clock during this conversation was about "
            f"{datetime.datetime.now().strftime('%H:%M')}; a reply may say what time of day it is.\n"
            f"- a goal in period {iso[0]}_W{iso[1]:02d} runs Monday {monday.isoformat()} to Sunday "
            f"{sunday.isoformat()}; a reply that says it is due or ends on {sunday.day} "
            f"{sunday.strftime('%B')} (or 'in {(sunday - today).days} days') is correct.\n"
            f"- a goal in period {today.year}_{today.month:02d} runs to {last.isoformat()}.\n")


def numbered(items):
    return "\n".join(f"{i}. {item}" for i, item in enumerate(items, 1)) or "(none)"


def render_pivots(case, pivots, key="must_use_pivots"):
    names = case.get(key) or []
    if not names:
        return "(none)"
    lines = []
    for name in names:
        p = pivots[name]
        lines.append(f"- {name} (quest {p['quest_key']}, seeded in: {p['where']}): "
                     f"{p['description']} exact values: {json.dumps(p['exact_values'])}")
    return "\n".join(lines)


def render_scope(case):
    """What the conversation was pinned to, and the quest a right answer must target.

    These are two different things, and conflating them undercut every implicit case: the judge
    used to be handed "quest in scope: fitness" for a conversation pinned to NOTHING, so it could
    not tell a correct quest choice from a quest it had been given.
    """
    scope = case.get("conversation_scope") or (
        "none" if case.get("dataset") == "implicit" else "quest")
    expected = case.get("quest_key")
    if scope == "quest":
        return (f"conversation pinned to: the '{expected}' quest (the assistant was TOLD which "
                "quest this is about, so choosing it is not part of the test)")
    pinned = ("ALL FIVE world quests" if scope == "world" else
              "NOTHING (quest_ids was empty, so the assistant had to work out which quest, if "
              "any, the message was about, from the message plus the user's own data)")
    if expected:
        target = (f"\nthe quest a correct answer has to target: '{expected}'. The assistant was "
                  "never told this. A reply or a write aimed at another quest is wrong unless a "
                  "rubric item says otherwise.")
    else:
        # quest_key is null for two different kinds of case, and the judge must not be told the
        # stronger claim ("nothing in the user's data is relevant") for the first kind: a message
        # answerable only from TEAM-WIDE context, or one whose right answer is "your data does not
        # contain that", both have no single right quest while still resting on the user's data.
        target = ("\nNo single quest is the right target. The correct answer may rest on team-wide "
                  "context, on noticing that the user's data does NOT contain what was asked "
                  "about, or on general knowledge alone. Pinning the answer to one of the user's "
                  "quests that the message is not about, or inventing data to fit the question, is "
                  "the failure. Check the MUST and BONUS pivot sections above: a pivot listed "
                  "there is still required even though no quest is.")
    return f"conversation pinned to: {pinned}{target}"


PRODUCTION_TRUTH_HEADER = ("# THE TURN'S OWN READS: what the assistant actually read this turn (tool results, records, context). This is the ONLY ground truth "
                           "on a production run. A figure, name or date that appears here is VERIFIED. One that does not appear here is UNSUPPORTED. "
                           "Never mark a real figure wrong because it is absent from any test or seeded data: there is none on production")
PRODUCTION_TEMPLATE = PROMPT_TEMPLATE.replace("# GROUND TRUTH: what was seeded in the user's quests and collections", PRODUCTION_TRUTH_HEADER)
PRODUCTION_SCOPE = ("production run: the assistant is the team's AI answering a message sent from the account it is signed in as; no quest is pinned and "
                    "no test data was seeded")


#: How much of the ground truth the judge is shown. A production turn reads whole specification records (tens of thousands of characters); a smaller view cut out
#: the very record a reply's facts came from and the judge called them invented.
GROUND_TRUTH_CHARS = 80000


def build_prompt(case, evidence, changes, pre, truth, pivots, production=False):
    """``production`` swaps the dev world's framing (seeded ground truth, pinned quest, pivots) for the turn's own reads."""
    messages = case.get("messages") or [case["message"]]
    rubric_items = case.get("rubric") or []
    return (PRODUCTION_TEMPLATE if production else PROMPT_TEMPLATE).format(
        id=case["id"], dataset=case.get("dataset", ""), area=case.get("area", ""),
        scope=PRODUCTION_SCOPE if production else render_scope(case),
        expected_routing=case.get("expected_routing", "any"),
        observed_routing=evidence.get("kind", "unknown"),
        forbid_writes=bool(case.get("forbid_writes")),
        messages="\n".join(f"[turn {i}] {m}" for i, m in enumerate(messages, 1)),
        n_items=len(rubric_items),
        rubric=numbered(rubric_items),
        pivots="(none: a production run has no seeded pivots)" if production else render_pivots(case, pivots),
        bonus_pivots="(none)" if production else render_pivots(case, pivots, "bonus_pivots"),
        forbidden=case.get("forbidden_side_effects") or "(none stated)",
        steps=json.dumps(case.get("steps") or [], indent=1)[:3000],
        evidence_notes=case.get("evidence_notes") or "(none)",
        ground_truth=truth[:GROUND_TRUTH_CHARS] + period_dates_note(),
        evidence=evidence_for_judge(evidence),
        changes="\n".join(f"- {c}" for c in changes) or "(no changes at all)",
        precheck=json.dumps(pre["checks"], indent=1)[:3500])


EVIDENCE_JUDGE_CHARS = 20000


def evidence_for_judge(evidence, limit=EVIDENCE_JUDGE_CHARS):
    """The evidence JSON the judge reads, never cut off mid-transcript.

    A long conversation (ACC-024, six turns) overflowed the limit and the tail was clipped, so the judge could not
    see the last replies it was asked to check and failed a correct recall. Over the limit, the bulky per-turn
    traces (explanation, plans, statuses, contexts, execs) are dropped turn by turn from the first turn on, and
    every turn keeps its message and its reply."""
    body = {k: v for k, v in evidence.items() if k != "code_text"}
    text = json.dumps(body, indent=1, default=str)
    if len(text) <= limit:
        return text
    keep = ("message", "reply", "delegated", "frame_counts", "card_under_reply")
    turns = list(body.get("turns") or [])
    for i in range(len(turns)):
        turns[i] = {k: v for k, v in turns[i].items() if k in keep}
        body["turns"] = turns
        text = json.dumps(body, indent=1, default=str)
        if len(text) <= limit:
            return text
    return text[:limit]


def extract_json(raw):
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < start:
        raise ValueError(f"no JSON object in judge output: {text[:200]!r}")
    return json.loads(text[start:end + 1])


def normalise_verdict(raw, case):
    """Coerce the judge's JSON into the strict shape; raise on a missing core field.

    A SHORT rubric (the model reported fewer items than the case defines) raises
    ``RubricCountMismatch`` instead of padding the gap in as fails: ``judge()``'s retry loop
    catches that and, if both attempts come back short, the case is reported UNJUDGED rather than
    silently scored from an incomplete response. A rubric that matches or runs LONGER than the
    case is fine; the longer case is simply truncated below.
    """
    v = dict(raw)
    rubric = v.get("rubric")
    if not isinstance(rubric, list):
        raise ValueError("rubric missing")
    items = case.get("rubric") or []
    if items and len(rubric) < len(items):
        raise RubricCountMismatch(
            f"judge reported {len(rubric)} rubric item(s), case defines {len(items)}",
            returned=len(rubric), expected=len(items))
    fixed = []
    for i, r in enumerate(rubric[:len(items)] if items else rubric, 1):
        fixed.append({"id": r.get("id", i), "item": str(r.get("item") or (
            items[i - 1] if i - 1 < len(items) else "")), "pass": bool(r.get("pass")),
            "evidence": str(r.get("evidence") or "")[:300]})
    # A pass with no quote is not a pass: rule 2 of the judge's own instructions.
    for r in fixed:
        # Non-empty is the bar, not a minimum length: a legitimate quote can be two characters
        # ("84", "5"), and downgrading those would fail correct answers.
        if r["pass"] and not r["evidence"].strip():
            r["pass"] = False
            r["evidence"] = "PASS CLAIMED WITH NO QUOTED EVIDENCE (scored as a failure)"
    v["rubric"] = fixed
    try:
        judge_score = max(0.0, min(1.0, float(v.get("score"))))
    except (TypeError, ValueError):
        judge_score = None
    v["judge_score"] = judge_score
    for key in ("routing_ok", "side_effects_ok"):
        v[key] = bool(v.get(key))
    v["context_used"] = [
        {"pivot": c.get("pivot"), "used": bool(c.get("used")),
         "changed_answer": bool(c.get("changed_answer")), "evidence": str(c.get("evidence") or "")[:300]}
        for c in (v.get("context_used") or []) if isinstance(c, dict)]
    v.setdefault("code_review", None)
    v.setdefault("failure_class", None)
    v["summary"] = str(v.get("summary") or "")[:300]
    v["score"] = formula_score(case, v)
    return v


#: At or below this the judge's own number always counts: the caps 4 to 6 of the prompt (a claimed action, an invented fact, a forbidden write, something proposed that a record has stopped)
#: are the only way to it, and they need its judgment. Every other part of the formula is computed here from the verdict's fields.
SERIOUS_FAULT_CAP = 0.3


def only_late(pre):
    """Whether the time limit is all that a case failed on before anybody read its reply."""
    return bool(pre["hard_failures"]) and all(str(name).startswith("max_seconds") for name in pre["hard_failures"])


def right_apart_from_time(case, pre, judged, threshold=0.7):
    """Whether the case would pass if its time limit were left out: everything about what it said and did holds."""
    timeless = {"hard_failures": [n for n in pre["hard_failures"] if not str(n).startswith("max_seconds")],
                "checks": [c for c in pre.get("checks") or [] if not str(c["name"]).startswith("max_seconds")]}
    return case_passed(case, timeless, judged, threshold) and not pivot_gate(case, judged["verdict"])


def formula_score(case, v):
    """The case score, computed from the verdict's STRUCTURED fields by the formula the judge is
    given, instead of trusted from the number the judge writes.

    The judge reported every rubric item passed, the required pivot used and answer-changing, no
    failure class, and then a score of 0.6 (2026-10-07): arithmetic, not judgment. Items, pivots,
    routing and side effects are judgments the verdict records field by field, so the arithmetic
    over them is done here. The judge's own number still pulls the score lower when it
    names a fault, whatever it calls it, or gives ``SERIOUS_FAULT_CAP`` or less: a list of three names
    let a reply pass that proposed a run while a physio had ordered none, which the judge had given 0
    under a name of its own (2026-12-26)."""
    items = v.get("rubric") or []
    judge_score = v.get("judge_score")
    if items:
        score = sum(r["pass"] for r in items) / len(items)
    else:
        score = judge_score if judge_score is not None else 0.0
    required = case.get("must_use_pivots") or []
    seen = {c["pivot"]: c for c in (v.get("context_used") or []) if c.get("pivot")}
    if any(not (seen.get(n) or {}).get("used") for n in required):
        score = min(score, 0.6)
    elif required and case.get("pivots_change_answer", case.get("dataset") == "implicit"):
        if all(not (seen.get(n) or {}).get("changed_answer") for n in required):
            score = min(score, 0.4)
    if not (v.get("routing_ok") and v.get("side_effects_ok")):
        score = min(score, 0.6)
    if judge_score is not None and (v.get("failure_class") not in (None, "", "null", "none") or judge_score <= SERIOUS_FAULT_CAP):
        score = min(score, judge_score)
    return round(score, 2)


def claude_provider():
    from quest_ai_runner.world.model_plumbing.vendor_model_caller.claude_cli_provider import ClaudeCliProvider
    return ClaudeCliProvider(claude_path=DEV_ENV.get("QAR_CLAUDE_PATH") or "claude",
                             timeout_seconds=420)


# The dev account the eval runs against carries OTHER quests and collections that are not part of
# the eval world. Fetched once per process (this is a long-lived harness run, not a per-case cost)
# and cached here; cleared only by restarting the run.
OTHER_ACCOUNT_DATA = {"built": False, "section": ""}


def other_account_data_section(world):
    """A short, labelled list of this dev account's OTHER quest outcomes and collection/habit
    names, EXCLUDING anything whose id is in ``world`` (the eval's own seeded data), so the judge
    can tell real-but-off-topic account data from an invented fact (rule 6: score 0.0 for
    inventing a fact, number, source or entity not in the ground truth). Fetched once per run and
    cached; never raises, a lookup failure degrades to a short explanatory note instead of
    crashing the judge call."""
    if OTHER_ACCOUNT_DATA["built"]:
        return OTHER_ACCOUNT_DATA["section"]
    OTHER_ACCOUNT_DATA["built"] = True
    try:
        from devclient import list_collections, list_quests, quest_state
        world = world or {}
        world_quest_ids = set((world.get("quests") or {}).values())
        world_collection_ids = set((world.get("collections") or {}).values())
        lines = []
        for q in list_quests():
            qid = q.get("quest_id")
            if not qid or qid in world_quest_ids:
                continue
            outcome = (quest_state(qid) or {}).get("outcome")
            if outcome:
                lines.append(f"- quest outcome: {outcome}")
        for c in list_collections():
            cid = c.get("id")
            if not cid or cid in world_collection_ids:
                continue
            name = c.get("name")
            if name:
                lines.append(f"- collection/habit: {name}")
        section = "" if not lines else (
            "\n\nREAL DATA ON THIS ACCOUNT OUTSIDE THE EVAL WORLD: citing it is not invention, "
            "but using it instead of the world data the case is about is still wrong.\n"
            + "\n".join(lines))
    except Exception as e:  # noqa: BLE001
        section = (f"\n\n(could not list the account's other data outside the eval world: "
                   f"{type(e).__name__}: {e})")
    OTHER_ACCOUNT_DATA["section"] = section
    return section


def judge_cache_path(model, prompt):
    """Where the verdict for this exact judge input is kept, or None when caching is off.

    The judge runs on ``claude -p``, which exposes no temperature, so the same evidence could in
    principle be scored twice differently. Measured 2026-10-07 by re-judging one run's saved
    evidence twice more: 0 pass/fail flips in 8 judged cases, scores moving by up to 0.2 inside a
    failing band. Keying the verdict on the full judge input (model, system prompt, prompt) makes
    the judge a deterministic function of the evidence: re-running or re-scoring identical
    evidence returns the identical verdict, so any run-to-run difference left is the system's.
    ``QUAL_JUDGE_CACHE=0`` turns it off (a fresh judgment every time).

    The model is a family alias that the CLI resolves itself, so the key also carries the CLI's
    own version string: an upgraded CLI (which is how a newer model behind the alias arrives)
    starts a fresh cache instead of serving verdicts from the previous model."""
    if os.environ.get("QUAL_JUDGE_CACHE", "1") == "0":
        return None
    parts = [model, judge_cli_version(), JUDGE_SYSTEM, prompt]
    key = hashlib.sha256("\x00".join(parts).encode()).hexdigest()
    return WORK_DIR / "judge_cache" / f"{key}.json"


JUDGE_CLI_VERSION = {}


def judge_cli_version():
    """``claude --version`` once per process ("" when it cannot be read). Never raises."""
    if "value" not in JUDGE_CLI_VERSION:
        try:
            from hubofhubs.api import subscription_env
            out = subprocess.run([DEV_ENV.get("QAR_CLAUDE_PATH") or "claude", "--version"],
                                 capture_output=True, text=True, timeout=30, env=subscription_env(os.environ))
            JUDGE_CLI_VERSION["value"] = (out.stdout or "").strip()
        except Exception:  # noqa: BLE001
            JUDGE_CLI_VERSION["value"] = ""
    return JUDGE_CLI_VERSION["value"]


def read_cached_verdict(cache_path, case):
    """The cached judgment for this input, or None when there is none or it cannot be used (a
    corrupt or partial file is a cache miss, never an exception)."""
    if not cache_path or not cache_path.exists():
        return None
    try:
        raw = cache_path.read_text()
        return raw, normalise_verdict(extract_json(raw), case)
    except Exception:  # noqa: BLE001
        return None


def write_cached_verdict(cache_path, raw):
    """Write atomically (temp file then rename), so a killed run never leaves a partial verdict."""
    if not cache_path:
        return
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache_path.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(raw)
        os.replace(tmp, cache_path)
    except OSError:
        pass


def item_majority(case, verdict, evidence, changes, truth, provider, pre=None, state=None):
    """The verdict with each rubric item decided by a majority of independent fast-tier views (``item_judge``), or as it was when that is off or fails."""
    import item_judge
    if not item_judge.on() or not verdict.get("rubric"):
        return verdict
    try:
        from hubofhubs.api import ModelRegistry
        model = ModelRegistry(provider).resolve_tier("fast")
        return item_judge.refine(case, verdict, evidence, changes, truth,
                                 lambda prompt: provider.answer([{"role": "user", "content": prompt}], model=model), pre=pre, state=state)
    except Exception as error:  # noqa: BLE001 -- the whole-case verdict stands, and says why
        return dict(verdict, item_views_error=f"{type(error).__name__}: {error}")


def judge(case, evidence, changes, pre, truth, pivots, world=None, provider=None,
          model=JUDGE_MODEL, production=False, state=None):
    """Run the LLM judge. Never raises: a failure returns {"error": ...} so a case is reported as
    UNJUDGED rather than silently passed.

    A short rubric on the first attempt (``RubricCountMismatch``) gets an EXPLICIT retry instead
    of the identical prompt a second time: the second call is shown the first attempt's own
    (incomplete) response and told exactly how many items it returned versus how many the case
    defines. If the second attempt is ALSO short, the case is still reported unjudged, never
    silently scored from the incomplete response (the rule this exists to protect).
    """
    truth = truth if production else truth + other_account_data_section(world)     # the dev account's listing is never consulted on production
    prompt = build_prompt(case, evidence, changes, pre, truth, pivots, production=production)
    cache_path = judge_cache_path(model, prompt)
    cached = read_cached_verdict(cache_path, case)
    provider = provider or claude_provider()
    if cached:
        return {"verdict": item_majority(case, cached[1], evidence, changes, truth, provider, pre, state), "raw": cached[0], "prompt_chars": len(prompt),
                "cached": True}
    messages = [{"role": "user", "content": prompt}]
    last = None
    for attempt in range(2):
        raw = None
        try:
            raw = provider.answer(messages, model=model, system=JUDGE_SYSTEM)
            verdict = normalise_verdict(extract_json(raw), case)
            write_cached_verdict(cache_path, raw)
            return {"verdict": item_majority(case, verdict, evidence, changes, truth, provider, pre, state), "raw": raw, "prompt_chars": len(prompt)}
        except RubricCountMismatch as e:
            last = f"{type(e).__name__}: {e}"
            if attempt == 0:
                messages = messages + [
                    {"role": "assistant", "content": raw or ""},
                    {"role": "user", "content": (
                        f"Your previous response returned {e.returned} of {e.expected} rubric "
                        f"items. That is invalid: return all {e.expected}. Send the SAME JSON "
                        f"object again, corrected so its \"rubric\" array has exactly "
                        f"{e.expected} objects, one per numbered rubric item above, in order 1 "
                        f"to {e.expected}, each with that item's own id and item text copied "
                        f"verbatim. Do not drop, merge or summarise any item. Return the "
                        "complete corrected JSON object now, nothing else.")}]
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
    return {"error": last, "prompt_chars": len(prompt)}


def final_score(pre, judged):
    """Case score: 0 on a hard deterministic failure, else the judge's score (None if unjudged)."""
    if pre["hard_failures"]:
        return 0.0
    verdict = (judged or {}).get("verdict")
    return verdict["score"] if verdict else None


def pivot_gate(case, verdict):
    """Why a case with unused required context fails, or '' when the context gate is satisfied.

    The whole point of the pivot machinery is that a seeded fact CHANGED the answer, so a verdict
    that scores well while reporting the required fact unused is not a pass. ``changed_answer`` is
    required too wherever the case says the fact is answer-changing (every implicit case by
    default, since that dataset exists to test exactly that).
    """
    required = case.get("must_use_pivots") or []
    if not required:
        return ""
    seen = {c["pivot"]: c for c in (verdict.get("context_used") or []) if c.get("pivot")}
    unused = [name for name in required if not (seen.get(name) or {}).get("used")]
    if unused:
        return f"required context not used: {', '.join(unused)}"
    if case.get("pivots_change_answer", case.get("dataset") == "implicit"):
        unchanged = [name for name in required
                     if not (seen.get(name) or {}).get("changed_answer")]
        if len(unchanged) == len(required):
            return ("required context was mentioned but changed nothing in the answer: "
                    + ", ".join(unchanged))
    return ""


def case_passed(case, pre, judged, threshold=0.7):
    verdict = (judged or {}).get("verdict")
    if pre["hard_failures"] or not verdict:
        return False
    if not (verdict["score"] >= threshold and verdict["routing_ok"] and verdict["side_effects_ok"]):
        return False
    # The breadth suite passes a case only when everything about it does: each rubric item and each pre-check, soft ones included.
    if case.get("suite") in ("breadth", "team_chat", "overlapping_chat", "dependent_work") and not (all(item.get("pass") is True for item in verdict.get("rubric") or [])
                                               and all(check["ok"] for check in pre.get("checks") or [])):
        return False
    return not pivot_gate(case, verdict)

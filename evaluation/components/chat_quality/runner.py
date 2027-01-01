"""Qualitative QAR evaluation runner: real in-app Quest AI chat, DB side-effect diffs, LLM judge.

    .venv/bin/python3 evaluation/components/chat_quality/runner.py validate      # datasets only, no world, no network
    .venv/bin/python3 evaluation/components/chat_quality/runner.py setup [--wait SECONDS] [--partial]
    .venv/bin/python3 evaluation/components/chat_quality/runner.py run [--dataset explicit|implicit|multistep|all]
                                                           [--only ID,ID] [--workers N] [--no-judge]
    .venv/bin/python3 evaluation/components/chat_quality/runner.py report
    .venv/bin/python3 evaluation/components/chat_quality/runner.py reset
    .venv/bin/python3 evaluation/components/chat_quality/runner.py teardown [--keep-quests]
    .venv/bin/python3 evaluation/components/chat_quality/runner.py cleanup-asks [--apply]

Each case drives ONE FRESH conversation of the real chat (POST
/api/quest-ai/conversations/{id}/messages/stream, auto_run true, the surface a subscriber uses).
Explicit cases pin the conversation to the case's quest; implicit cases leave quest_ids empty so
the assistant must find the right quest itself. See README.md and datasets/schema.md.
"""
import argparse
import json
import os
import re
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import case_setup  # noqa: E402
import dependency  # noqa: E402
import judge as J  # noqa: E402
import overlap  # noqa: E402
import world as W  # noqa: E402
from devclient import (  # noqa: E402
    connect_runner,
    INPROCESS,
    QUEST_BASE, WORK_DIR, WorldLock, api, conversation_proposals, create_conversation,
    delete_conversation, forget_earlier_chats, sse_send)

DATASET_DIR = HERE / "datasets"
RAW_DIR = WORK_DIR / "raw"
RESULTS_JSON = WORK_DIR / "results.json"
RESULTS_MD = HERE / "RESULTS.md"
DATASETS = ("explicit", "implicit", "multistep")
SUITES = ("acceptance", "overall", "suggestions", "apply", "breadth", "team_chat", "overlapping_chat", "dependent_work")
#: Suites whose every case names its suite, and is read by whether it names a quest.
OWN_SUITES = ("team_chat", "overlapping_chat", "dependent_work")
NOT_DATASETS = ("case_sources", "case_sources.local")   # the digest of the private case sources (``case_sources.py``), hashed with the datasets but holding no case
PASS_THRESHOLD = 0.7
RESET_LOCK = threading.Lock()


# ---------------------------------------------------------------------------------------------
# Datasets
# ---------------------------------------------------------------------------------------------

PRECHECK_KEYS = frozenset({
    "reply_contains_all", "reply_contains_any", "reply_not_contains", "reply_regex",
    "reply_regex_forbidden", "code_contains_all", "code_contains_any", "code_not_contains",
    "tools_called", "tools_not_called", "pivot_values_in_reply", "web_read",
    "opens_screen", "subscribe_card", "guide_link"})
WRITE_ENTITIES = frozenset({"quest_field", "quest_note", "goal", "entry", "task", "experiment",
                            "account_setting", "scheduling_link", "approval_card"})
OPTIONAL_RUBRIC = re.compile(r"\(bonus|\bbonus:|\boptionally\b|\bmay (?:mention|note|say|add)\b", re.I)
WRITE_OPS = frozenset({"contains", "equals", "number_close", "gte", "lte", "regex", "exists",
                       "not_contains"})


def validate_case(case, source):
    problems = []
    for key in ("id", "area", "rubric"):
        if not case.get(key):
            problems.append(f"missing {key}")
    if not (case.get("message") or case.get("messages")):
        problems.append("needs message or messages[]")
    if case.get("dataset") not in DATASETS:
        problems.append(f"dataset must be one of {DATASETS}")
    if case.get("dataset") == "explicit" and not case.get("quest_key"):
        problems.append("explicit cases need quest_key")
    if case.get("conversation_scope") not in (None, "quest", "none", "world"):
        problems.append(f"bad conversation_scope {case.get('conversation_scope')}")
    if case.get("expected_routing") not in (None, "inline", "deep", "delegated", "any"):
        problems.append(f"bad expected_routing {case.get('expected_routing')}")
    # The judge scores every rubric item pass/fail and fails one it cannot quote, so an optional
    # item ("may mention X") fails a correct answer that leaves X out: on a 3-item rubric that is
    # 0.67, under the pass threshold. Optional facts belong in bonus_pivots.
    for item in case.get("rubric") or []:
        if OPTIONAL_RUBRIC.search(item):
            problems.append(f"optional rubric item (move it to bonus_pivots): {item[:60]!r}")
    for key in ("must_use_pivots", "bonus_pivots"):
        for name in case.get(key) or []:
            if name not in W.PIVOTS:
                problems.append(f"unknown pivot {name} in {key}")
    overlap = set(case.get("must_use_pivots") or []) & set(case.get("bonus_pivots") or [])
    if overlap:
        problems.append(f"pivots in both must_use and bonus: {sorted(overlap)}")
    # A misspelled pre-check key used to be silently ignored, so the case looked strict and
    # asserted nothing at all.
    for key in (case.get("precheck") or {}):
        if key not in PRECHECK_KEYS:
            problems.append(f"unknown precheck key {key!r}")
    for spec in J.write_specs([*(case.get("expect_writes") or []), *(case.get("not_writes") or [])]):
        if spec.get("entity") not in WRITE_ENTITIES:
            problems.append(f"bad expect_writes entity {spec.get('entity')}")
        if "count" in spec and (not isinstance(spec["count"], int) or spec["count"] < 1):
            problems.append("expect_writes count is a whole number from 1")
        if spec.get("op", "contains") not in WRITE_OPS:
            problems.append(f"bad expect_writes op {spec.get('op')}")
        if spec.get("entity") == "entry" and not (spec.get("match") or {}).get("collection_key"):
            problems.append("an entry expect_writes needs match.collection_key")
    if any("any_of" in spec and not (isinstance(spec["any_of"], list) and spec["any_of"]) for spec in case.get("expect_writes") or []):
        problems.append("expect_writes any_of must be a non-empty list of expect_writes items")
    problems += case_setup.case_problems(case)
    if problems:
        raise ValueError(f"{source}: case {case.get('id')!r}: {'; '.join(problems)}")


def read_dataset(path):
    data = json.loads(W.resolve_date_tokens(path.read_text()))
    return data["cases"] if isinstance(data, dict) else data


def named_cases(names_needed_by):
    """{id: case} of every dataset file, the pool ``same_as`` fills from; ``names_needed_by`` is the file being loaded, which is not re-read."""
    pool = {}
    for path in sorted(DATASET_DIR.glob("*.json")):
        if path.name.startswith("_") or path.stem in NOT_DATASETS or path == names_needed_by:
            continue
        for case in read_dataset(path):
            if case.get("id"):
                pool[case["id"]] = {"dataset": path.stem, **case} if path.stem in DATASETS else case
    return pool


def load_cases(dataset="all", only=None):
    """``dataset``: ``all`` (every file except the suites), a dataset name, or a suite file name (``acceptance``).

    A suite (``SUITES``) holds copies of cases under new ids, so ``all`` skips it and a run never executes a case twice."""
    cases = []
    for path in sorted(DATASET_DIR.glob("*.json")):
        if path.name.startswith("_") or path.stem in NOT_DATASETS:
            continue
        if dataset in SUITES:
            if path.stem != dataset:
                continue
        elif path.stem in SUITES:
            continue
        rows = read_dataset(path)
        pool = None
        for case in rows:
            if case.get("same_as"):
                if pool is None:
                    pool = {**named_cases(path), **{c["id"]: c for c in rows if c.get("id") and not c.get("same_as")}}
                case = case_setup.fill_same_as(case, pool)
            # breadth is its own suite, not a dataset: a case that names none is read by whether it names a quest
            if path.stem in (case_setup.WATCHED_SUITE, *OWN_SUITES):
                case["suite"] = path.stem
            case.setdefault("dataset", path.stem if path.stem not in ("breadth", *OWN_SUITES) else "explicit" if case.get("quest_key") else "implicit")
            validate_case(case, path.name)
            cases.append(case)
    ids = [c["id"] for c in cases]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise SystemExit(f"duplicate case ids: {sorted(dupes)}")
    if dataset in SUITES:
        pass
    elif dataset != "all":
        cases = [c for c in cases if c["dataset"] == dataset]
    if only:
        cases = [c for c in cases if c["id"] in set(only)]
    return cases


def validate_datasets():
    """Load and validate every dataset without touching the world or the network.

    Authoring guard: `run` validates on load too, but only after a world exists and a backend is
    reachable, so a schema mistake used to surface minutes into a session (or on someone else's
    machine). This is the cheap check to run after editing a dataset file.
    """
    cases = load_cases("all")
    examples = load_example_cases()
    per_dataset = {ds: sum(1 for c in cases if c["dataset"] == ds) for ds in DATASETS}
    pivot_use = sum(1 for c in cases if c.get("must_use_pivots"))
    writes = sum(1 for c in cases if c.get("expect_writes"))
    print(f"datasets    : {', '.join(f'{ds}={n}' for ds, n in per_dataset.items())}")
    print(f"suites      : {', '.join(f'{name}={len(load_cases(name))}' for name in SUITES)} (copies under new ids, run with --dataset <name>)")
    print(f"cases       : {len(cases)} valid, no duplicate ids ({len(examples)} example cases too)")
    print(f"             {pivot_use} with required pivots, {writes} with expect_writes, "
          f"{sum(1 for c in cases if c.get('forbid_writes'))} write-forbidden")
    unused = sorted(set(W.PIVOTS) - {p for c in cases
                                     for p in (c.get("must_use_pivots") or [])
                                     + (c.get("bonus_pivots") or [])})
    if unused:
        print(f"NOTE: pivots no case references: {unused}")
    print("VALIDATION OK")
    return cases


def load_example_cases():
    """The two smoke cases in cases.json (the component's case file; ignored by normal dataset runs)."""
    data = json.loads((HERE / "cases.json").read_text())
    cases = data["cases"] if isinstance(data, dict) else data
    for case in cases:
        validate_case(case, "cases.json")
    return cases


def mutates(case):
    """Cases that may write share the world and run serially. Default: anything not explicitly
    read-only (forbid_writes true and no expect_writes) is treated as mutating."""
    if case_setup.needs_serial(case):
        return True
    if "mutates" in case:
        return bool(case["mutates"])
    return bool(case.get("expect_writes")) or not case.get("forbid_writes")


# ---------------------------------------------------------------------------------------------
# One case
# ---------------------------------------------------------------------------------------------

def fill(value, world, replies):
    """``value`` with ``{quest:<key>}`` and ``{reply:<step>.<dotted path>}`` (an earlier step's response) replaced, through dicts and lists."""
    if isinstance(value, dict):
        return {k: fill(v, world, replies) for k, v in value.items()}
    if isinstance(value, list):
        return [fill(v, world, replies) for v in value]
    if not isinstance(value, str):
        return value

    def found(match):
        kind, name = match.group(1), match.group(2)
        if kind == "quest":
            return world["quests"][name]
        step, _, path = name.partition(".")
        node = replies[step]
        for part in path.split("."):
            node = node[int(part)] if isinstance(node, list) else node[part]
        return str(node)

    return re.sub(r"\{(quest|reply):([\w.]+)\}", found, value)


def without_empties(value):
    """The same response with nothing that says nothing: empty strings, lists and nulls, and a ``what``/``question`` that only repeats ``label``."""
    if isinstance(value, dict):
        kept = {k: without_empties(v) for k, v in value.items() if v not in ("", None, [], {})}
        return {k: v for k, v in kept.items() if not (k in ("what", "question") and v == kept.get("label") or k == "question" and v == kept.get("what"))}
    return [without_empties(v) for v in value] if isinstance(value, list) else value


def shown_body(out, limit):
    """A step's response as the judge reads it. Over the case's limit it is first packed without the empties and repeats, so more of
    what it says fits; what still does not fit is cut, and the cut is said."""
    text = json.dumps(out, default=str)
    if len(text) <= limit:
        return text
    text = json.dumps(without_empties(out), default=str, separators=(",", ":"))
    return text if len(text) <= limit else f"{text[:limit]} [cut here: {limit} of {len(text)} characters shown]"


def run_api_steps(case, world):
    """An app action that is not a chat message (quest creation, applying a solution): the calls the screen makes, in order, each
    ``{name, method, path, body?}``. The responses are the evidence, one turn holding them all. ``cleanup`` steps run afterwards
    and undo what the diff cannot see; a failed one is not fatal."""
    replies, shown = {}, []
    events = []
    try:
        for step in case["api_steps"]:
            path = fill(step["path"], world, replies)
            status, out = api(step["method"], path, fill(step.get("body"), world, replies))
            replies[step["name"]] = out
            shown.append(f"{step['method']} {step['path']} -> HTTP {status}: {shown_body(out, step.get('show', 2500))}")
            if status >= 400:
                events.append({"type": "_http_error", "text": f"{status}: {str(out)[:400]}"})
                break
    finally:
        for step in case.get("cleanup") or []:
            try:
                api(step["method"], fill(step["path"], world, replies))
            except (KeyError, IndexError, TypeError):
                pass
    return events + [{"type": "done", "content": "\n\n".join(shown)}]


def conversation_quests(case, world):
    scope = case.get("conversation_scope") or (
        "none" if case["dataset"] == "implicit" else "quest")
    if scope == "none":
        return []
    if scope == "world":
        return list(world["quests"].values())
    if scope == "quest":
        return [world["quests"][case["quest_key"]]]
    raise ValueError(f"bad conversation_scope {scope}")


def ground_truth_keys(case):
    """Which quests' seeded data the judge is shown, the case's quest FIRST.

    All of them, also for a case pinned to one quest: the assistant may know the person's other
    quests, and a judge that sees only one calls a true fact from another one invented. Whether a
    reply SHOULD bring such a fact in is for the rubric and the pre-checks, not for this. A case the
    assistant had to choose a quest for needs them all too, or the judge cannot tell a right choice
    from a wrong one (IMP-014 asks about both the launch total and the bathroom total).
    """
    key = case.get("quest_key")
    keys = list(W.QUESTS)
    if key in keys:
        keys.remove(key)
        keys.insert(0, key)
    return keys


def label_case(case_id):
    """Name the case on every model call logged from here (in-process runs; over HTTP the calls are the server's)."""
    if INPROCESS:
        import inprocess
        inprocess.STATE["case"] = case_id


def turn_time(events, elapsed):
    """Seconds from sending to the finished reply: the ``done`` frame's arrival, else (no done frame) the whole call."""
    return round(next((e["_seconds"] for e in reversed(events) if "_seconds" in e), elapsed), 2)


def run_case(case, world, use_judge=True, parallel=False):
    started = time.time()
    record = {"id": case["id"], "dataset": case["dataset"], "area": case["area"],
              "quest_key": case.get("quest_key"), "mutates": mutates(case),
              "messages": case.get("messages") or [case["message"]]}
    conv, convs = None, []          # the chat a message goes to, and every chat this case opened
    setup = case_setup.CaseSetup(case)
    empty = case.get("account") == "empty"
    if empty:          # its own identity with nothing on it: none of the seeded world is part of this case
        world = {"quests": {}, "collections": {}, "cards_baseline": None}
    setup.quest_ids = list(world["quests"].values())
    # Snapshot CARD CONTENT (not just ids) right before the case starts, so a case that only EDITS
    # an existing card (most often a world quest's own managed card, see world.py's card-restore
    # section) can be undone too, not only a card the case created outright. Skipped for a parallel
    # case for the same reason ``sweep_new_cards`` is: with several cases in flight, a diff against
    # one case's own before-snapshot cannot tell its drift from a sibling case's.
    cards_before = W.card_snapshot() if not parallel else None
    try:
        connect_runner()      # before each case: a heartbeat stays fresh for a short window only
        if INPROCESS:
            import inprocess
            inprocess.handed_pages()      # pages left over from a case nobody judged belong to no later case
        if not parallel:
            forget_earlier_chats()
            case_setup.forget_saved_opening()
            case_setup.forget_learned_steps()
        setup.enter()
        if empty:          # the cards to compare against are the empty account's, not the main one's
            forget_earlier_chats()
            cards_before = W.card_snapshot()
        before = W.snapshot(world)
        setup.settings_before, setup.links_before = setup.settings(), setup.links()
        schedules_before, records_before = setup.schedules(), setup.records()
        label_case(case["id"])
        turns, turn_seconds = [], []
        overlapped, presses = None, []
        if case.get("api_steps"):
            turns.append({"message": record["messages"][0], "events": run_api_steps(case, world)})
        else:
            conv = setup.conversation or create_conversation(conversation_quests(case, world))
            record["conversation"] = conv
            convs.append(conv)
            setup.store_earlier(conv)
            if case.get("followups"):
                turns, overlapped = overlap.converse(case, setup, conv)
                record["overlap"] = overlapped
            for number, message in enumerate([] if overlapped else record["messages"]):
                fresh = number > 0 and number == case.get("new_chat_at")
                if fresh:          # what the chat before taught is saved after its reply, so it is waited for as a person's pause would
                    W.settle_card_set(W.card_snapshot)
                    conv = create_conversation(conversation_quests(case, world))
                    record["conversation"] = conv
                    convs.append(conv)
                sent = time.monotonic()
                attached = setup.attachment_ids if not turns else None          # files go with the first message
                other = setup.sender(number)
                events = (setup.send_as(other, message) if other else setup.send_team(message) if setup.team else setup.send_group(message, attached) if setup.group
                          else setup.send_place(message) if setup.place else setup.send_mentor(message) if setup.mentor
                          else sse_send(conv, message, auto_run=case.get("auto_run", True), attachment_ids=attached))
                turn_seconds.append(turn_time(events, time.monotonic() - sent))
                record["turn_seconds"] = list(turn_seconds)
                said = f"[{other}] {message}" if other else message
                turns.append({"message": f"[in a new chat] {said}" if fresh else said, "events": events})
                for press in case.get("presses") or []:
                    if press["after"] == number:
                        who, outcome = press.get("by") or "the asker", setup.press(press.get("by"))
                        presses.append({"name": f"press {len(presses) + 1} by {who} is {press['expect']}", "ok": outcome == press["expect"],
                                        "detail": outcome, "hard": True})
                        turns.append({"message": f"[{who} presses Run on the card: {outcome}]", "events": [], "owed_no_reply": True})
        time.sleep(1.0)  # let the backend finish persisting writes before the second snapshot
        after = W.snapshot(world)
        changes = W.diff(before, after)
        after["account_settings"] = setup.settings()
        changes += case_setup.setting_changes(setup.settings_before, after["account_settings"])
        after["scheduling_links"], after["scheduling_links_before"] = setup.links(), setup.links_before
        changes += case_setup.link_changes(setup.links_before, after["scheduling_links"])
        changes += case_setup.schedule_changes(schedules_before, setup.schedules())
        changes += case_setup.record_changes(records_before, setup.records())
        queued = [task for one in convs for task in W.conversation_tasks(one)]
        dependencies = dependency.observe(case, convs) if "expect_tasks" in case else None          # before the tasks are deleted
        for task in queued:
            tid = W.task_id_of(task)
            where = f" on environment {task['env_id']}" if task.get("env_id") else ""
            listed = [i for i, c in enumerate(changes) if tid in c]
            if not listed:
                changes.append(f"TASK QUEUED via chat {tid}{where}: {W.task_line(task)!r}")
            elif where and not any(task["env_id"] in changes[i] for i in listed):
                changes[listed[0]] += where      # a task on a world quest is listed by the world diff, which does not say where it runs
            # A task the chat queued is only in ``after["tasks"]`` when it happens to carry the
            # tag or sit on a world quest, so every expect_writes on a task used to look for a row
            # the snapshot never held. Put it there before the pre-checks read it.
            after["tasks"].setdefault(tid, W.task_line(task))
            after.setdefault("task_fields", {})[tid] = {k: task.get(k) for k in ("scheduled_date", "scheduled_time", "recurrence", "env_id")}
            api("DELETE", f"/api/assistant-tasks/{tid}")  # never let the dev lane execute it
        proposals = [card for one in convs for card in conversation_proposals(one)]
        if setup.team or setup.group or setup.mentor:
            proposals += setup.shared_cards()
        evidence = J.build_evidence(turns, queued, proposals)
        after["approval_cards"] = evidence["approval_cards"]
        if case_setup.watched(case):
            evidence["notes_created"] = case_setup.notes_created(before, after)
            if cards_before is not None:
                evidence["saved_cards"] = case_setup.saved_cards(cards_before, W.settle_card_set(W.card_snapshot))
        if setup.group or setup.mentor:
            evidence["answered_by"] = setup.answered_by()
            if len(evidence["answered_by"]) > 1:          # the done frame holds only the first AI's words: the judge reads every one
                evidence["all_ai_replies"] = [f"{name}: {text}" for name, text in setup.ai_replies()]
        pre = J.precheck(case, evidence, world, after, changes, turn_seconds)
        more = [*presses, *(overlap.checks(case, overlapped) if overlapped else [])]
        if dependencies is not None:
            record["dependencies"] = dependencies
            more += dependency.checks(case, dependencies)
        pre["checks"] += more
        pre["hard_failures"] += [c["name"] for c in more if not c["ok"]]
        if "target_seconds" in case:
            record["target_seconds"], record["target_met"] = case["target_seconds"], case_setup.target_met(case, turn_seconds)
        record.update({"evidence": evidence, "changes": changes, "precheck": pre,
                       "side_effects_ambiguous": bool(parallel and changes)})
        if use_judge:
            truth = ("" if empty else W.ground_truth(ground_truth_keys(case))) + setup.truth_note() + overlap.note(case)
            import inprocess
            truth += inprocess.handed_pages()
            # every reply is read, whatever else the case failed, so that one run finds all that is wrong with it; only with no reply is there nothing to read
            if not case.get("expect_reply", True):          # silence is checked by the pre-checks; there are no words to judge
                quiet = not pre["hard_failures"]
                record["judged"] = {"verdict": {"score": 1.0 if quiet else 0.0, "routing_ok": True, "side_effects_ok": True,
                                                "rubric": [{"item": item, "pass": quiet, "evidence": "pre-checks"} for item in case["rubric"]]}}
            elif "reply_present" in pre["hard_failures"] and not case.get("judge_always", False):
                record["judged"] = {"skipped": "no reply to read"}
            else:
                record["judged"] = J.judge(case, evidence, changes, pre, truth, W.PIVOTS, world)
        record["score"] = J.final_score(pre, record.get("judged"))
        record["passed"] = J.case_passed(case, pre, record.get("judged"), PASS_THRESHOLD)
        verdict = (record.get("judged") or {}).get("verdict")
        if verdict and J.only_late(pre):
            record["right_but_late"] = J.right_apart_from_time(case, pre, record["judged"], PASS_THRESHOLD)
        if verdict:
            record["pivot_gate"] = J.pivot_gate(case, verdict)
        record["_before_after"] = (before, after)
        # Clear any approval card / decision-request THIS case's own conversation raised (a
        # field-edit proposal, a quest-command confirm), so it cannot clutter the account or leak
        # into the next case's live_context. Scoped by conv_id (a fresh conversation per case), so
        # this can only ever touch what this case itself just created; see world.cancel_decisions
        # and cancel_own_asks.py for why it cancels rather than declines.
        cancel_ids = [p["decision_id"] for p in proposals
                      if p.get("decision_id")
                      and p.get("executable_kind") not in W.NEVER_CANCEL_EXECUTABLE_KINDS]
        if cancel_ids:
            record["decisions_cancelled"] = W.cancel_decisions(cancel_ids)
        # SWEEP THE CARDS THIS CASE LEARNED, after judging and after waiting for the turn's card
        # writes to settle. The brain's card updater runs in a background thread and finishes after
        # the response this case already read, so a sweep fired the instant the case returned left
        # the write behind for the NEXT case to be answered from. Serial runs only: with several
        # cases in flight the baseline diff cannot tell whose card is whose, so the parallel batch
        # keeps its single sweep after the batch (see run_cases).
        if not parallel:
            record["cards_swept"] = W.sweep_new_cards(world.get("cards_baseline"))
    except Exception as e:  # noqa: BLE001
        record["error"] = f"{type(e).__name__}: {e}"
        record["traceback"] = traceback.format_exc()[-1500:]
        record["score"], record["passed"] = None, False
    finally:
        if convs:
            # An inline chat write leaves a finished task row behind (source chat, result "Added
            # the experiment ...") a moment AFTER the turn returns, and every later turn on that
            # quest is shown it as "what actually happened" (core quest_activity_context). Left in
            # place it made EXPT-019/023 answer about an experiment EXPT-014 had created and the
            # revert had deleted. Wait for it to land, then remove this conversation's rows.
            try:
                time.sleep(3.0)
                for one in convs:
                    W.delete_conversation_tasks(one)
            except Exception:  # noqa: BLE001 -- cleanup must not mask the case's own result
                pass
            if not setup.team:
                for one in convs:
                    delete_conversation(one)
        # RESTORE CARD CONTENT this case changed on an already-existing card (the id-only sweep
        # above never sees this: the id was already in the baseline). Runs in `finally` so a case
        # that raised mid-turn still gets its card drift undone, not just a clean one. A restore
        # worth reporting even when nothing moved (0/0 is itself a useful "this case taught the
        # card learner nothing" signal, see README "How a case runs").
        if cards_before is not None:
            record["cards_restored"] = W.restore_cards(cards_before)
        try:
            setup.exit()
        except Exception as e:  # noqa: BLE001 -- the case's record is kept, and says what was left behind
            record["error"] = f"{type(e).__name__}: {e}"
            record["score"], record["passed"] = None, False
    if empty:
        record.pop("_before_after", None)          # the wipe undid it; the main world was never in the case
    record["seconds"] = round(time.time() - started, 1)
    return record


def restore_world(record, world):
    """After a mutating case, put the world back; fall back to a full reset (no approvals needed)."""
    pair = record.pop("_before_after", None)
    if pair is None:
        return world
    before, after = pair
    if not W.diff(before, after):
        return world
    ok = False
    try:
        ok = W.revert(before, after, world)
    except Exception as e:  # noqa: BLE001
        print(f"      revert raised {e}")
    record["reverted"] = ok
    if not ok:
        print("      revert incomplete: resetting the world")
        with RESET_LOCK:
            W.reset()
        world = W.load()
        record["world_reset"] = True
    return world


def print_row(r):
    judged = (r.get("judged") or {}).get("verdict") or {}
    flag = "PASS" if r.get("passed") else "FAIL"
    score = "n/a" if r.get("score") is None else f"{r['score']:.2f}"
    print(f"[{r['id']:8}] {flag} score={score} route={'ok' if judged.get('routing_ok', True) else 'BAD'} "
          f"fx={'ok' if judged.get('side_effects_ok', True) else 'BAD'} "
          f"changes={len(r.get('changes') or [])} ({r['seconds']}s)")
    if r.get("error"):
        print(f"           ERROR {r['error']}")
    pre = r.get("precheck") or {}
    if pre.get("hard_failures"):
        print(f"           hard fail: {pre['hard_failures'][:4]}")
    if "right_but_late" in r:
        print(f"           read all the same: {'right, only late' if r['right_but_late'] else 'late and not right: ' + str(((r.get('judged') or {}).get('verdict') or {}).get('summary'))[:300]}")
    if r.get("pivot_gate"):
        print(f"           context gate: {r['pivot_gate']}")
    cancelled = r.get("decisions_cancelled") or []
    if cancelled:
        ok = sum(1 for c in cancelled if c.get("ok"))
        print(f"           cleared {ok}/{len(cancelled)} approval card(s) this case raised")
    restored = r.get("cards_restored") or {}
    if restored.get("deleted") or restored.get("restored"):
        # A non-zero count here is itself a finding: this case taught the card learner something
        # (and, pre-fix, that something would have leaked into whatever case ran next).
        print(f"           card drift: deleted {restored.get('deleted', 0)} new, restored "
              f"{restored.get('restored', 0)} changed {restored.get('changed_ids') or ''}")
    if (r.get("judged") or {}).get("cached"):
        print("           (verdict from the judge cache: identical evidence was judged before)")
    if judged.get("summary"):
        print(f"           {judged['summary']}")
    elif (r.get("judged") or {}).get("error"):
        print(f"           JUDGE ERROR {r['judged']['error']}")


def save_result(record):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / f"{record['id']}.json").write_text(json.dumps(record, indent=1, default=str))


def merge_results(records):
    existing = json.loads(RESULTS_JSON.read_text()) if RESULTS_JSON.exists() else {}
    for r in records:
        existing[r["id"]] = r
    RESULTS_JSON.write_text(json.dumps(existing, indent=1, default=str))


INFRA_RETRIES = int(os.environ.get("QUAL_INFRA_RETRIES", "2"))


def infra_errored(record):
    """True when any turn's reply is the chat's own "the AI service errored" fallback."""
    turns = (record.get("evidence") or {}).get("turns") or []
    return any("the AI service errored" in (t.get("reply") or "") for t in turns)


def run_serial_case(case, world, use_judge=True, on_abort=None):
    """One case with the lifecycle a serial run gives it, returned as ``(record, world)``: sweep the cards the last
    case learned, run it (again when the chat says its model service errored), put the world back, sweep again.
    ``on_abort(record)`` runs before a failed world reset stops the run."""
    # Right before this case starts: catch anything the previous case's updater wrote late.
    W.sweep_new_cards(world.get("cards_baseline"))
    # A world quest's OWN card also learns from a turn ("Goals added: Email Northwick...") some seconds after
    # the case, after the restore ran, and the next case then quotes it as fact (MS-038 reported an "existing
    # email goal" that only MS-011 had made). Strip the learned content right before every case.
    W.reset_world_quest_cards(world)
    for attempt in range(1 + INFRA_RETRIES):
        r = run_case(case, world, use_judge)
        try:
            world = restore_world(r, world)
        except SystemExit as stop:  # reset aborted: keep this case's record, then stop the run
            r["world_reset_failed"] = str(stop)
            if on_abort:
                on_abort(r)
            raise
        if not infra_errored(r) or attempt == INFRA_RETRIES:
            break
        # The model proxy shared with other agents answered 429 or empty: the chat said "the AI
        # service errored" and did nothing. That is the environment, not the code under test, so
        # run the case again (world already restored) instead of scoring it as a failure.
        print(f"  {case['id']}: model service errored, retrying ({attempt + 1}/{INFRA_RETRIES})")
    r["infra_retries"] = attempt
    W.sweep_new_cards(world.get("cards_baseline"))
    return r, world


def run_cases(cases, use_judge=True, workers=1):
    world = W.load()
    print(f"Quest backend : {QUEST_BASE} (in-app Quest AI chat, auto_run on)")
    print(f"World         : {len(world['quests'])} quests, {len(world['collections'])} collections"
          f"{' (PARTIAL smoke world)' if world.get('partial') else ''}")
    print(f"Cases         : {len(cases)} ({sum(1 for c in cases if not mutates(c))} parallel-safe, "
          f"{sum(1 for c in cases if mutates(c))} mutating, run serially)\n")
    read_only = [c for c in cases if not mutates(c)]
    mutating = [c for c in cases if mutates(c)]
    records = []
    if read_only:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for r in pool.map(lambda c: run_case(c, world, use_judge, parallel=workers > 1),
                              read_only):
                r.pop("_before_after", None)
                if workers <= 1:
                    # Serial: drop the cards this case learned before the next case starts, or the
                    # next case is answered from this one's conversation card (seen 2026-10-07).
                    # The case already swept once after judging; this second sweep is what catches
                    # a card the background updater wrote after that one.
                    W.sweep_new_cards(world.get("cards_baseline"))
                records.append(r)
                save_result(r)
                print_row(r)
    # Between the parallel batch and the serial one: the only sweep the parallel cases get.
    W.sweep_new_cards(world.get("cards_baseline"))
    for case in mutating:
        def abort(record):
            save_result(record)
            print_row(record)
            merge_results(records + [record])
        r, world = run_serial_case(case, world, use_judge, on_abort=abort)
        records.append(r)
        save_result(r)
        print_row(r)
    merge_results(records)
    done = [r for r in records if r.get("score") is not None]
    unjudged = [r["id"] for r in records if r.get("score") is None]
    print("\n==================== SUMMARY ====================")
    # "passed" is counted over ALL cases run (len(records)), never over just the judged ones
    # (len(done)): an unjudged case is never a pass, and the denominator here must never shrink
    # to make a run look like a higher pass rate than it earned.
    print(f"cases run   : {len(records)}   passed: {sum(bool(r['passed']) for r in records)}   "
          f"errors/unjudged: {len(unjudged)}")
    if unjudged:
        print(f"UNJUDGED ids: {', '.join(unjudged)}  (never counted as a pass; excluded from mean "
              "score below, not from the cases-run denominator above)")
    if done:
        print(f"mean score  : {sum(r['score'] for r in done) / len(done):.2f}")
    timed = [r for r in records if "target_seconds" in r]
    if timed:
        print(f"time target : met {sum(bool(r.get('target_met')) for r in timed)} of {len(timed)} cases that have target_seconds")
    print(f"raw JSON    : {RAW_DIR}   merged: {RESULTS_JSON}")
    return records


# ---------------------------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------------------------

def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def fmt(value):
    return "n/a" if value is None else f"{value:.2f}"


def one_line(text, limit=160):
    return " ".join(str(text or "").split())[:limit].replace("|", "/")


def write_report():
    results = json.loads(RESULTS_JSON.read_text()) if RESULTS_JSON.exists() else {}
    rows = sorted(results.values(), key=lambda r: (r["dataset"], r["id"]))
    lines = ["# Qualitative QAR evaluation results", "",
             f"Generated {time.strftime('%Y-%m-%d %H:%M')} against `{QUEST_BASE}` (dev). "
             "Surface: the real in-app Quest AI chat, auto_run on, one fresh conversation per case. "
             "Judge: `claude -p` sonnet over the transcript evidence plus a database side-effect "
             "diff, after deterministic pre-checks. Raw JSON per case: `/tmp/qualeval/raw/`.", ""]
    if not rows:
        lines.append("No results yet. Run `runner.py run`.")
        RESULTS_MD.write_text("\n".join(lines) + "\n")
        return
    lines += ["## By dataset", "", "| dataset | cases | passed | mean score | routing ok | side effects ok |",
              "|---|---|---|---|---|---|"]
    for ds in DATASETS:
        sub = [r for r in rows if r["dataset"] == ds]
        if not sub:
            continue
        verdicts = [((r.get("judged") or {}).get("verdict") or {}) for r in sub]
        judged = [v for v in verdicts if v]
        lines.append(f"| {ds} | {len(sub)} | {sum(bool(r['passed']) for r in sub)} | "
                     f"{fmt(mean(r.get('score') for r in sub))} | "
                     f"{sum(v['routing_ok'] for v in judged)}/{len(judged)} | "
                     f"{sum(v['side_effects_ok'] for v in judged)}/{len(judged)} |")
    lines += ["", "## By area", "", "| area | cases | passed | mean score |", "|---|---|---|---|"]
    for area in sorted({r["area"] for r in rows}):
        sub = [r for r in rows if r["area"] == area]
        lines.append(f"| {area} | {len(sub)} | {sum(bool(r['passed']) for r in sub)} | "
                     f"{fmt(mean(r.get('score') for r in sub))} |")
    classes = {}
    for r in rows:
        fc = (((r.get("judged") or {}).get("verdict") or {}).get("failure_class"))
        if fc and not r.get("passed"):
            classes.setdefault(fc, []).append(r["id"])
    if classes:
        lines += ["", "## Failure classes", ""]
        for fc, ids in sorted(classes.items(), key=lambda kv: -len(kv[1])):
            lines.append(f"- `{fc}`: {len(ids)} ({', '.join(ids)})")
    pivot_stats = {}
    for r in rows:
        for c in (((r.get("judged") or {}).get("verdict") or {}).get("context_used") or []):
            s = pivot_stats.setdefault(c["pivot"], [0, 0, 0])
            s[0] += 1
            s[1] += bool(c["used"])
            s[2] += bool(c["changed_answer"])
    if pivot_stats:
        lines += ["", "## Pivot use", "", "| pivot | cases | used | changed the answer |", "|---|---|---|---|"]
        for name, (n, used, changed) in sorted(pivot_stats.items()):
            lines.append(f"| {name} | {n} | {used} | {changed} |")
    # Cases that drifted an EXISTING card's content (not one it merely created, which the id-only
    # sweep already catches): a useful signal of which cases teach the card learner something, and
    # therefore which to watch for a later case citing it before this restore existed.
    drifted = [r for r in rows
              if (r.get("cards_restored") or {}).get("deleted")
              or (r.get("cards_restored") or {}).get("restored")]
    if drifted:
        lines += ["", "## Card drift", "",
                  "Cases whose card restore deleted a new card or wrote back a changed one.", "",
                  "| id | new cards deleted | cards restored | restored ids |", "|---|---|---|---|"]
        for r in drifted:
            cr = r["cards_restored"]
            lines.append(f"| {r['id']} | {cr.get('deleted', 0)} | {cr.get('restored', 0)} | "
                         f"{', '.join(cr.get('changed_ids') or [])} |")
    lines += ["", "## Per case", "",
              "| id | dataset | area | pass | score | route | effects | secs | verdict |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        v = ((r.get("judged") or {}).get("verdict") or {})
        lines.append(
            f"| {r['id']} | {r['dataset']} | {r['area']} | {'yes' if r.get('passed') else 'NO'} | "
            f"{fmt(r.get('score'))} | {'ok' if v.get('routing_ok', True) else 'BAD'} | "
            f"{'ok' if v.get('side_effects_ok', True) else 'BAD'} | {r.get('seconds')} | "
            f"{one_line(r.get('error') or (r.get('precheck') or {}).get('hard_failures') or r.get('pivot_gate') or v.get('summary'))} |")
    RESULTS_MD.write_text("\n".join(lines) + "\n")
    print(f"report written to {RESULTS_MD}")


def tidy_leftover_asks():
    """Cancel every open approval card the eval account raised to itself and nobody answered, before a run or after a reset, so old
    test asks never pile up on the account and never ride into a later case's context (an invented 'pending goal' in IMP-028 came
    from 7 October asks). Safe by construction: ``sweep_cancel_candidates`` returns only OPEN, SELF-authored decisions that are not
    the world's quest-creation asks, and the cancel is the no-side-effect path of ``cancel_own_asks.py`` (it never runs the parked
    write and never records a decline). Holds the world lock already; a failure here never stops the run."""
    try:
        candidates = W.sweep_cancel_candidates()
        if candidates:
            W.cancel_decisions([c["decision_id"] for c in candidates])
        print(f"tidied {len(candidates)} leftover ask(s) on the eval account")
        return len(candidates)
    except Exception as exc:  # noqa: BLE001 -- housekeeping must not stop an evaluation
        print(f"could not tidy leftover asks ({type(exc).__name__}: {exc})")
        return 0


def cleanup_asks(apply=False):
    """One-shot sweep of leftover eval approval cards accumulated on the dev account across past
    runs. The per-case cleanup in ``run_case`` already clears what each case itself raised; this
    is for anything that slipped through (a run killed mid-case, an older run from before this
    cleanup existed). Dry run by default: prints what it would touch and does nothing. ``--apply``
    actually cancels it, through the same no-side-effect path as the per-case cleanup (see
    ``cancel_own_asks.py``). Holds the world lock like every other command (see ``main``)."""
    candidates = W.sweep_cancel_candidates()
    by_kind = {}
    for c in candidates:
        by_kind.setdefault(c["kind"] or "unknown", []).append(c)
    verb = "would cancel" if not apply else "cancelling"
    print(f"{verb} {len(candidates)} leftover decision(s) on the eval account:")
    for kind, items in sorted(by_kind.items()):
        print(f"  {kind}: {len(items)}")
    for c in candidates:
        print(f"    {c['decision_id']} [{c['kind']}] quest={c['quest_id']} {c['summary']!r}")
    if not candidates:
        print("nothing to clean")
        return
    if not apply:
        print("\nDRY RUN: re-run with --apply to cancel these")
        return
    for result in W.cancel_decisions([c["decision_id"] for c in candidates]):
        print(f"  {result}")


# ---------------------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command",
                        choices=["setup", "run", "teardown", "report", "reset", "validate",
                                "cleanup-asks"])
    parser.add_argument("--dataset", default="all", choices=["all", *DATASETS, *SUITES])
    parser.add_argument("--only", default=None, help="comma-separated case ids")
    parser.add_argument("--workers", type=int, default=1,
                        help="parallelism for read-only cases (mutating cases always run serially)")
    parser.add_argument("--no-judge", action="store_true", help="deterministic pre-checks only")
    parser.add_argument("--examples", action="store_true",
                        help="run cases.json (pipeline smoke test) instead of datasets")
    parser.add_argument("--wait", type=int, default=0, help="setup: seconds to wait for approvals")
    parser.add_argument("--partial", action="store_true", help="setup: smoke world, no quests")
    parser.add_argument("--approve-own-asks", action="store_true",
                        help="setup, DEV ONLY: approve the world's own quest-creation asks through "
                             "quest-backend's resolve path (refuses on a non-dev backend)")
    parser.add_argument("--isolate-cards", action="store_true",
                        help="run: stash the account's learned cards first (to /tmp/qualeval/"
                             "cards_stash.json) and restore them afterwards, so old-run memory "
                             "cannot leak into replies")
    parser.add_argument("--keep-quests", action="store_true")
    parser.add_argument("--decline-asks", action="store_true")
    parser.add_argument("--apply", action="store_true",
                        help="cleanup-asks: actually cancel the leftover cards (default: dry run)")
    args = parser.parse_args()
    global RESULTS_JSON, RESULTS_MD
    if args.examples:  # smoke runs never pollute the real results or RESULTS.md
        RESULTS_JSON, RESULTS_MD = WORK_DIR / "results_examples.json", WORK_DIR / "RESULTS_examples.md"
    if args.command in ("validate", "report"):
        validate_datasets() if args.command == "validate" else write_report()
        return
    with WorldLock(f"runner.py {' '.join(sys.argv[1:])}"):
        run_command(args)


def run_command(args):
    """setup/reset/teardown/run/cleanup-asks, each holding the world lock (see devclient.WorldLock)."""
    if args.command == "setup":
        W.setup_partial() if args.partial else W.setup(args.wait, args.approve_own_asks)
    elif args.command == "reset":
        W.reset()
        tidy_leftover_asks()
    elif args.command == "teardown":
        sys.exit(0 if W.teardown(args.keep_quests, args.decline_asks) else 1)
    elif args.command == "cleanup-asks":
        cleanup_asks(args.apply)
    else:
        only = args.only.split(",") if args.only else None
        cases = load_example_cases() if args.examples else load_cases(args.dataset, only)
        if args.examples and only:
            cases = [c for c in cases if c["id"] in only]
        if not cases:
            raise SystemExit("no cases matched")
        if not args.examples:
            if W.contents_are_stale(W.load()):
                print("the world was seeded on an earlier day: resetting it, so its dates match the cases' dates")
                W.reset()
            W.restore_drifted_fields(W.load())
            tidy_leftover_asks()
        stash = WORK_DIR / "cards_stash.json"
        if args.isolate_cards:
            print(f"isolated: stashed {W.stash_learned_cards(stash)} learned cards -> {stash}")
        try:
            run_cases(cases, use_judge=not args.no_judge, workers=args.workers)
        finally:
            if args.isolate_cards:
                print(f"restored {W.unstash_learned_cards(stash)} learned cards")
        write_report()


if __name__ == "__main__":
    main()

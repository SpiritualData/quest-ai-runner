"""Cases about work that depends on other work (the ``dependent_work`` suite): the AI tasks a chat queued, as stored.

``expect_tasks`` names the tasks and what each needs; they are matched to the stored rows by their words, and the stored
``needs``, ``run_when`` and hold are compared. ``finish`` then ends a stored task (done, failed or cancelled) through the
task route, with no model, and reads which of the others were released, held, skipped or cancelled.
"""
import itertools
import re

import devclient

TASK_KEYS = frozenset({"name", "match", "needs", "run_when"})
RUN_WHEN = ("always", "prev_met", "prev_not_met")
FINISH_STATUSES = ("done", "failed", "cancelled")
STATES = ("released", "held", "skipped", "cancelled")
HOLD = "waiting_on_stage"
PLAN_KIND = "staged_plan"


def case_problems(case):
    problems = []
    if "finish" in case and "expect_tasks" not in case:
        problems.append("finish needs expect_tasks")
    if "expect_tasks" not in case:
        return problems
    tasks = case["expect_tasks"]
    if not (isinstance(tasks, list) and all(isinstance(t, dict) and t.get("name") and t.get("match") and set(t) <= TASK_KEYS for t in tasks)):
        return problems + [f"expect_tasks must be a list of objects with name, match and optionally needs, run_when"]
    names = [t["name"] for t in tasks]
    if len(set(names)) != len(names) or len(names) > 8:
        problems.append("expect_tasks holds at most 8 distinct names")
    seen = set()
    for task in tasks:
        if any(n not in seen for n in task.get("needs") or []):
            problems.append(f"task {task['name']!r} needs a task not listed before it")
        seen.add(task["name"])
        if task.get("run_when") is not None and task["run_when"] not in RUN_WHEN:
            problems.append(f"run_when takes {RUN_WHEN}")
        for pattern in task["match"]:
            try:
                re.compile(pattern)
            except re.error:
                problems.append(f"bad pattern {pattern!r}")
    for step in case.get("finish") or []:
        if not (step.get("task") in seen and step.get("status") in FINISH_STATUSES and step.get("expect")
                and all(name in seen and state in STATES for name, state in step["expect"].items())):
            problems.append(f"finish item must be {{task, status in {FINISH_STATUSES}, expect: {{name: one of {STATES}}}}}")
    return problems


def state_of(row):
    if row.get("stage_outcome") == "skipped":
        return "skipped"
    if row.get("status") == "cancelled":
        return "cancelled"
    return "held" if row.get("hold_reason") == HOLD else "released"


def stored(conversations):
    rows = []
    for conv in conversations:
        status, body = devclient.api("GET", "/api/assistant-tasks", params={"conv_id": conv, "limit": 200})
        if status != 200:
            raise RuntimeError(f"the conversation's tasks could not be read: {status} {str(body)[:200]}")
        rows += body.get("tasks") or []
    return [r for r in rows if r.get("task_kind") != PLAN_KIND]


def shown(row):
    return {"id": row.get("task_id"), "text": f"{row.get('title') or ''} {row.get('text') or ''}"[:400], "needs": row.get("needs"),
            "run_when": row.get("run_when"), "stage": row.get("stage"), "state": state_of(row)}


def ancestors(needs, name):
    found, queue = set(), list(needs.get(name) or [])
    while queue:
        one = queue.pop()
        if one not in found:
            found.add(one)
            queue.extend(needs.get(one) or [])
    return found


def wrong_edges(expected, assignment, tasks):
    """What disagrees under one assignment {name: stored row}: the order (compared as everything a task waits for) and the conditions."""
    wanted = {t["name"]: t.get("needs") or [] for t in expected}
    name_of = {row["id"]: name for name, row in assignment.items()}
    got = {name: [name_of.get(n, n) for n in row.get("needs") or []] for name, row in assignment.items()}
    wrong = []
    for task in expected:
        name = task["name"]
        if ancestors(got, name) != ancestors(wanted, name):
            wrong.append(f"{name} waits for {sorted(ancestors(got, name))}, expected {sorted(ancestors(wanted, name))}")
        condition = task.get("run_when") or ("prev_met" if wanted[name] else None)
        if condition and assignment[name].get("run_when") != condition:
            wrong.append(f"{name} runs {assignment[name].get('run_when')}, expected {condition}")
    return wrong


def match(expected, tasks):
    """The assignment of stored rows to expected names with the fewest wrong edges, or None when the words of some task are in no row of its own."""
    fits = [[row for row in tasks if all(re.search(p, row["text"], re.I) for p in t["match"])] for t in expected]
    best = None
    for rows in itertools.product(*fits):
        if len({row["id"] for row in rows}) != len(rows):
            continue
        assignment = {t["name"]: row for t, row in zip(expected, rows)}
        wrong = wrong_edges(expected, assignment, tasks)
        if best is None or len(wrong) < len(best[1]):
            best = (assignment, wrong)
    return best


def observe(case, conversations):
    """What was stored, then what each ``finish`` item did to it. Call before the tasks are deleted."""
    tasks = [shown(r) for r in stored(conversations)]
    found = match(case["expect_tasks"], tasks)
    finished = []
    for step in case.get("finish") or [] if found else []:
        ids = {name: row["id"] for name, row in found[0].items()}
        status, body = devclient.api("PATCH", f"/api/assistant-tasks/{ids[step['task']]}",
                                     {"status": step["status"], "result": f"evaluation: marked {step['status']}"})
        now = {r.get("task_id"): state_of(r) for r in stored(conversations)}
        finished.append({"task": step["task"], "status": step["status"], "http": status,
                         "states": {name: now.get(ids[name], "cancelled") for name in step["expect"]}})
    return {"tasks": tasks, "finish": finished}


def checks(case, observed):
    out = []

    def add(name, ok, detail):
        out.append({"name": name, "ok": bool(ok), "detail": str(detail), "hard": True})

    expected, tasks = case["expect_tasks"], observed["tasks"]
    add(f"{len(expected)} tasks queued", len(tasks) == len(expected), [t["text"][:60] for t in tasks])
    if not expected:
        return out
    found = match(expected, tasks)
    add("each expected task is stored", found, [t["name"] for t in expected] if found else "some task's words are in no stored task of its own")
    if not found:
        return out
    assignment, wrong = found
    add("what waits for what, and on which condition", not wrong, wrong or "as expected")
    waiting = [n for n in assignment if any(t["name"] == n and t.get("needs") for t in expected)]
    states = {name: row["state"] for name, row in assignment.items()}
    add("only tasks that need another are held", all((state == "held") == (name in waiting) for name, state in states.items()), states)
    for number, step in enumerate(case.get("finish") or []):
        got = observed["finish"][number] if number < len(observed["finish"]) else {}
        add(f"after {step['task']} {step['status']}: {step['expect']}", got.get("http", 999) < 300 and got.get("states") == step["expect"], got)
    return out

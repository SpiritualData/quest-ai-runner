"""Rebuild cases.json for the quest-reads-ready metric: scripted turns proving the structural guarantees of a Neural Pathways arm (no model call, no
network). The kind names the scenario ``impls/quest_turn.py`` runs; the expectation is written by hand from the rule, never produced by an arm."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build():
    return [
        {"id": "learned-read-runs-before-first-plan", "kind": "learned_read_before_first_plan",
         "rule": "a learned read that at least two similar met requests needed runs before the first plan, inside the budget"},
        {"id": "mutating-step-never-runs-ahead", "kind": "mutating_step_never_runs_ahead",
         "rule": "a step that changes the account is only listed as a hint; it is never run ahead of the plan"},
        {"id": "failing-read-is-skipped", "kind": "failing_read_is_skipped",
         "rule": "a read that fails is skipped silently and the turn still answers, with no fetched-ahead note"},
        {"id": "slow-read-is-given-up-on", "kind": "slow_read_is_given_up_on",
         "rule": "a read slower than the prefetch budget is given up on inside the budget and the turn still answers promptly"},
        {"id": "one-persons-log-never-reaches-another", "kind": "scope_fences_the_log",
         "rule": "a turn whose scope tag differs from the entry's reads nothing ahead; the same turn with the matching scope does"},
        {"id": "nothing-happens-with-no-log-wired", "kind": "no_log_wired_leaves_prompt_unchanged",
         "rule": "a turn with no pathway log wired, or the switch off, leaves the planner's input byte-identical"},
    ]


if __name__ == "__main__":
    (HERE / "cases.json").write_text(json.dumps(build(), indent=1) + "\n")

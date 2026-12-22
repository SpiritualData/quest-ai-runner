"""Compare repeated runs of the same cases: passes per case, the average, model calls and seconds.

    python summarize_runs.py <run dir> <run dir> <run dir> [--before <run dir> ...]

A run dir holds what one run left: ``raw/<case id>.json`` (the record with ``passed`` and ``seconds``), ``calls.jsonl`` (one line per
model call of the chat, the judge not counted) and ``meta.json`` (the code that ran). ``--before`` compares with an earlier set of runs
by the pass rule of a migration stage: the average no more than 2 below, and no case going from always passing to never passing.
"""
import argparse
import json
from collections import Counter
from pathlib import Path


def read_run(folder):
    """``{case id: (passed, seconds, model calls)}`` of one run."""
    folder = Path(folder)
    log = folder / "calls.jsonl"
    calls = Counter(json.loads(line).get("case") for line in log.read_text().splitlines() if line.strip()) if log.exists() else Counter()
    records = (json.loads(path.read_text()) for path in sorted(folder.glob("raw/*.json")))
    return {r["id"]: (bool(r.get("passed")), float(r.get("seconds") or 0), calls.get(r["id"], 0)) for r in records}


def summarize(runs):
    """``{case id: {passes, runs, seconds, calls}}``, seconds and calls averaged over the runs that hold the case."""
    out = {}
    for case in sorted({c for run in runs for c in run}):
        rows = [run[case] for run in runs if case in run]
        out[case] = {"passes": sum(r[0] for r in rows), "runs": len(rows),
                     "seconds": sum(r[1] for r in rows) / len(rows), "calls": sum(r[2] for r in rows) / len(rows)}
    return out


def average_passes(runs):
    return sum(sum(row[0] for row in run.values()) for run in runs) / len(runs)


def against(before, after):
    """The pass rule of a stage: ``(average no more than 2 below, the cases that went from always to never passing)``."""
    old, new = summarize(before), summarize(after)
    lost = [c for c, row in old.items() if row["passes"] == row["runs"] and c in new and new[c]["passes"] == 0]
    return average_passes(after) >= average_passes(before) - 2, lost


def report(runs):
    cases = summarize(runs)
    lines = [f"{case}  {row['passes']}/{row['runs']}  calls {row['calls']:.0f}  {row['seconds']:.0f}s" for case, row in cases.items()]
    totals = ", ".join(str(sum(r[0] for r in run.values())) for run in runs)
    lines.append(f"passes per run: {totals}; average {average_passes(runs):.1f} of {len(cases)}")
    lines.append(f"model calls per case: {sum(r['calls'] for r in cases.values()) / len(cases):.1f}; "
                 f"seconds per run: {sum(r['seconds'] for r in cases.values()):.0f}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--before", nargs="+", default=[])
    args = parser.parse_args()
    after = [read_run(r) for r in args.runs]
    print(report(after))
    if args.before:
        within, lost = against([read_run(r) for r in args.before], after)
        print(f"average no more than 2 below before: {within}; always to never: {', '.join(lost) or 'none'}")


if __name__ == "__main__":
    main()

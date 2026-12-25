"""Make the folder the reviewers work in: ``python prepare.py DIR --accounts ENVDIR --model ID [--backend PATH] [--hub PATH] [--ids P-001 ...]``. It calls no model and no service, and creates no account.

DIR gets ``how_to_review.md``, ``people/ID.json`` (only who they are: no tier, no pass level, no other person), a copy of this repository for each (``repo-ID``), a work folder (``work-ID``) and a
command for each, ``run-ID``, which runs Python against that person's own test account and drops every variable but the few it needs. ``version.json`` records what will be played. It prints the
command that wipes or creates each account, for whoever runs the round (``chat_quality/make_eval_account.py``, run in the backend checkout; dev only).

``ENVDIR`` is where ``make_eval_account.py`` writes the account env files. ``--model`` is the one model every tier of the in-process backend is pinned to (the harness can pin no other way).
The copies leave out this metric and every line that names it, so a reviewer is never told what is hoped for."""
from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from typing import Dict, Iterable

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HIDDEN = ("would_they_use_it", "would-they-use", "would they use")
ACCOUNTS_FROM = 200    # account 200 + n plays perspective n; the harness uses 91 to 100 for its empty accounts


def revision(checkout: Path, *code: str) -> str:
    """The commit of a checkout, marked ``+dirty`` when the code that is played has uncommitted changes."""
    git = lambda *args: subprocess.run(["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True).stdout.strip()
    return git("rev-parse", "--short", "HEAD") + ("+dirty" if git("status", "--porcelain", "--", *code) else "")


def versions(backend: Path, hub: Path, model: str) -> Dict[str, str]:
    return {"version": f"qar={revision(REPO, 'quest_ai_runner', 'evaluation/components/chat_quality')} backend={revision(backend, 'app')} model={model}", "hub": revision(hub, "hubofhubs")}


def played(folder: Path) -> Dict[str, str]:
    """What the folder was prepared for, marked ``+moved`` where the code is no longer that."""
    record = json.loads((folder / "version.json").read_text(encoding="utf-8"))
    now = versions(Path(record["backend_path"]), Path(record["hub_path"]), record["model"])
    return {key: record[key] + ("" if now[key] == record[key] else "+moved") for key in ("version", "hub")}


def strip(copy: Path) -> None:
    """Take this metric out of a copy: its folder, the rows of a table that name it and the lines of a page that name it."""
    shutil.rmtree(copy / "evaluation" / "components" / "would_they_use_it", ignore_errors=True)
    names = lambda text: any(word in text.lower() for word in HIDDEN)
    for path in [*copy.rglob("*.csv"), *copy.rglob("*.md"), *copy.rglob("*.toml")]:
        text = path.read_text(encoding="utf-8", errors="replace")
        if not names(text):
            continue
        if path.suffix == ".csv":
            out = io.StringIO()
            csv.writer(out, lineterminator="\n").writerows(row for row in csv.reader(io.StringIO(text)) if not names(",".join(row)))
            path.write_text(out.getvalue(), encoding="utf-8")
        else:
            path.write_text("".join(line for line in text.splitlines(keepends=True) if not names(line)), encoding="utf-8")


def command(folder: Path, identifier: str, backend: Path, accounts: Path, model: str) -> None:
    account = ACCOUNTS_FROM + int(identifier[2:])
    env = {"QUAL_INPROCESS": "1", "QUAL_INPROCESS_MODEL": model, "QUAL_BACKEND_DIR": backend, "QUAL_EVAL_ACCOUNT": account, "QUAL_DEV_ENV_FILE": accounts / f"eval-account-{account}.env",
           "QUAL_WORK_DIR": folder / f"work-{identifier}", "PYTHONPATH": folder / f"repo-{identifier}" / "evaluation" / "components" / "chat_quality"}
    settings = " ".join(f'{key}="{item}"' for key, item in env.items())
    path = folder / f"run-{identifier}"
    path.write_text(f'#!/bin/sh\nexec env -i HOME="$HOME" LANG="${{LANG:-C.UTF-8}}" PATH="{backend / "venv" / "bin"}:/usr/bin:/bin" {settings} python "$@"\n', encoding="utf-8")
    path.chmod(0o755)


def prepare(folder: Path, backend: Path, hub: Path, accounts: Path, model: str, ids: Iterable[str]) -> None:
    folder, backend, hub, accounts = folder.resolve(), backend.resolve(), hub.resolve(), accounts.resolve()
    if folder == REPO or REPO in folder.parents:
        sys.exit("choose a folder outside the repository")
    cases = {case["id"]: case["args"] for case in json.loads((HERE / "cases.json").read_text(encoding="utf-8")) if case["kind"] == "perspective"}
    record = {**versions(backend, hub, model), "backend_path": str(backend), "hub_path": str(hub), "model": model}
    archive = subprocess.run(["git", "-C", str(REPO), "archive", "HEAD"], check=True, capture_output=True).stdout
    (folder / "people").mkdir(parents=True, exist_ok=False)
    shutil.copy(HERE / "how_to_review.md", folder)
    for identifier in list(ids) or sorted(cases):
        (folder / "people" / f"{identifier}.json").write_text(json.dumps(cases[identifier], indent=1) + "\n", encoding="utf-8")
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(folder / f"repo-{identifier}", filter="data")
        strip(folder / f"repo-{identifier}")
        (folder / f"work-{identifier}").mkdir()
        command(folder, identifier, backend, accounts, model)
        maker = REPO / "evaluation" / "components" / "chat_quality" / "make_eval_account.py"
        number = ACCOUNTS_FROM + int(identifier[2:])
        print(f"(cd {backend} && export QUAL_EVAL_ACCOUNT={number} QAR_EVAL_ACCOUNT_ENV_FILE={accounts}/eval-account-{number}.env && venv/bin/python3 {maker} && venv/bin/python3 {maker} --wipe)")
    (folder / "version.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--accounts", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--backend", type=Path, default=REPO.parent / "quest-backend")
    parser.add_argument("--hub", type=Path, default=REPO.parent / "ai-hub-of-hubs-structure")
    parser.add_argument("--ids", nargs="*", default=[])
    args = parser.parse_args()
    prepare(args.folder, args.backend, args.hub, args.accounts, args.model, args.ids)

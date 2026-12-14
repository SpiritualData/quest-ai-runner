# Keep a repository's ESOI specifications in step with Quest

Use this when one intent's specification lives in a repository's `esoi/` files and people also edit it in Quest (or the reverse). The generic
two-way merge is the `esoi remote` command of the esoi library; Quest AI Runner supplies the Quest adapter it needs. The contract and the merge rules are
in the library's remote sync reference; this page is only the Quest side.

## Configure it

In the repository's `esoi.toml` (the adapter and its options; no key goes here):

```toml
[remote]
adapter = "quest_ai_runner.body.internal_context.quest.remote_copy_adapter:make_adapter"
state_file = ".esoi_remote_state.json"            # holds real Quest record ids: keep it out of git

[remote.options]
quest_id = "quest_example"                         # or intent_id = "int_example": name exactly one
config_file = "~/lanes/example/qar.toml"           # optional: the lane config whose environment holds the Quest credentials
```

Where the credentials come from, in this order: the `config_file` option, the `QAR_CONFIG_FILE` environment variable, then `QUEST_BASE_URL` and
`QUEST_API_KEY` in the environment. The same loader any script uses is called (`quest_ai_runner.load_client`), so the key stays in the lane's own files.
Use the account that owns the quest, never another one. Add `.esoi_remote_state.json` and `.esoi_remote_conflicts.md` to `.gitignore`. Quest AI Runner
must be installed in the environment that runs `esoi` (the module is imported by name).

## Use it

```bash
esoi remote status          # read only: what differs and what each direction would do
esoi remote pull            # Quest to the files
esoi remote push            # the files to Quest
esoi remote sync            # both
```

`quest_id` reads the quest's own intent (every quest has one on a current server); `intent_id` reads any intent. A first sync with no state file matches records
by the repository id Quest stores for each record (`repoId`, written when a record is created from the files), then by type and name, which needs
`--accept-matches`. Run `status` first and read the matches.

## What is synced

Problems, ideals, solutions, implementations and metrics, and the intent's own fields (name, vision statement, opportunities, solution coherence,
solution diagram, and on a current server owner and background).

| In the repository | In Quest | Note |
|---|---|---|
| `opportunities` | `opportunity` | renamed both ways |
| a metric's `limitations` or `disadvantages` | `limitations` (older server: `disadvantages`) | the column the file has is used; the adapter writes the name the server stores |
| `metric_ids_limitations`, `ideal_ids_limitations` | a solution's `metric_limitations`, `ideal_limitations` | text per linked record; a limitation on a metric that does not exist yet is sent when the metric is created |
| `milestones` | structured milestones | see below |
| `cascading_conditionals` | the metric's conditionals | text both ways; a list of text stages is joined with ` > `; a structured form the adapter does not know is not read |
| links (`problem_ids`, `solution_id`, ...) | the same, as Quest record ids | translated through the state file's map |
| derived links (a problem's `solution_ids`, a solution's `metric_ids`) | computed by Quest | pulled, never pushed |

**Milestones.** Quest keeps each milestone with a strategy, a target, a direction, final and optional flags and the time it was met. A pull writes the
sentences as the library's numbered text (`1. First. [met: 2026-12-01] 2. Second.`). A push turns the text back into milestones: a sentence Quest already
holds keeps every one of its Quest-only attributes, a new sentence is added with none, and the order is the text's. A reworded sentence is a new milestone,
so reword in one place at a time. A `[met]` marker typed in the files is applied only when Quest lets this caller mark the milestone met; otherwise the record
is skipped with a note and the marker is set in Quest.

## What stays in the files

Never read or written: `implementations`, `selected`, `sub_intent` and `implements` (they name keys a map cannot translate), a solution's `tags` (risk ids sit
inside a JSON text), the stage columns of `cascading_conditionals`, `reviewed_by`, `delegates_to` and `change_driver`, columns only Quest has, a sub-intent's
implementation fields, and a quest's own context (purpose, acceptance criteria, current state, preferences), which are quest fields and never specifications.

## Who wrote it

Every write the adapter sends is the AI's: the library does not tell an adapter who changed a field in the files, and the adapter never sends a person's
words it was not given. So Quest treats a push like any AI write:

- A field a person edited in Quest is theirs. The push of that record is skipped with a note ("a person edited purpose in Quest") and nothing else about it
  changes; the next run tries again, and `pull` takes the person's text.
- A text that breaks a field standard (a one-liner with a line break, a placeholder name, a problem phrased as a task) is refused with the findings. On an
  update the record is skipped with the findings printed; fix the text in the files and push again. A record that cannot be created stops the run with the
  findings, because the library cannot skip a create.
- A rename or a new vision statement is held as an ask for the owner; the note says so and it applies when they approve.
- Nothing is archived: Quest refuses an AI archive, so a record deleted in the files is deleted in Quest by hand.

A skipped record is never marked synced, so no text is lost: the files keep it, and a field changed on both sides is a conflict the library lists in
`.esoi_remote_conflicts.md` (the remote text is kept unless `--prefer local`).

## Against an older Quest server

The adapter works unchanged against a server that predates a quest's own intent: it skips the computed rows that server lists (a pretend outcome, problem
and plan), writes `disadvantages`, finds no catalog and holds only the fields it knows. A quest's own intent has no fields of its own there, so the intent's
columns stay in the files. Use an `intent_id` to sync an intent's own fields on such a server.

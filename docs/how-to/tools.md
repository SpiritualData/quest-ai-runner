# Direct tools

A request like "email me today's plan" should not need a deep run. Direct tools are small,
described actions the brain calls **in-process, in one planner step**: the loop runs the call, shows
the planner the receipt, and the planner answers. A deep run, when one does happen, gets the same
catalog as shell commands, so it never has to write its own script for a job a tool already does.

There are two kinds, and the model sees both side by side:

- **Standard tools** ship with the library and are on by default for every deployment whose
  credentials they need are present (all of them need Quest credentials). Two mail tools:
  `send_quest_email`, and `file_email_draft`, which files one email draft into the key owner's
  Approval Queue in the Quest app (`POST /api/email-drafts`); nothing is sent until a person
  approves it there. And the **quest-data tools**, the ONLY way an AI changes a quest's own data,
  one tool per thing it writes: `update_quest_outcome` (the intent's end state), `update_quest_name`,
  `update_quest_purpose`, `update_quest_current_state`, `update_quest_preferences`,
  `update_quest_acceptance_criteria`, `update_quest_scope`, `add_quest_measurable_outcome` (its `final` flag marks a completion criterion: a quest's completion criteria are its final measurable outcomes, and a quest has no stored goal sentence), `create_quest_goal`,
  `add_quest_strategy`, `create_quest_habit`, and for the Experiments section `create_quest_experiment`, `update_quest_experiment` and `delete_quest_experiment` (a two-step delete: preview, then `confirm_delete`; never the default question) (read or search them first with the read-only `find_quest_experiments`, which matches words across question, context, expectations (hypotheses), purpose, sub-questions, assumptions and conclusion; experiments are not quest fields, so they use the section's own routes and are created or changed only when the user asked). Each tool's description carries the writing
  standard for that one field or item, plus the short overview of what a quest is (an instance of ESOI for one intent, never a to-do list). The field standards are built from `quest_ai_runner/intelligence/higher_mind/objectives/quest_field_guidance.yaml`, a byte-identical copy of the backend's `app/prompts/quest_field_guidance.yaml` (the one source of truth; refresh it with `scripts/sync_quest_field_guidance.py`, which `--check` verifies); only goals and habits, which are Implementations in motion rather than fields, are written in `core/quest_field_instructions.py` (goals carry a
  nuance per period: day, week, month, quarter, year), so the model reads how to write a good
  value at the moment it chooses the write. Field writes declare `actor="ai"` plus the structured
  `user_asked_for_this_field` verdict, and Quest's AI field-write gate decides whether they apply
  or become an ask for the owner; the goal and habit tools create nothing the user did not ask
  for. A quest-data change is never a code or file edit, and the orchestrator's quest-data ladder
  guard keeps the edit-files-as-asked deep rungs off that work.
- **Custom tools** are yours, declared in a TOML file: any command or Python function, described
  with when to use it and when not to.

## Quest operations: one definition, shown when the work needs it

Besides the quest-field writes, the standard catalog holds the operations an AI run performs on a
quest and its surroundings (`core/tools_quest_ops.py`). Each is defined once, named after the
`QuestClient` method it wraps, and the registry renders that one definition for every mode:

| Operation | Reads or writes | What it does |
|---|---|---|
| `create_decision` | writes | Raise something you need from a person as a Quest ask; an ask already open is recognised, not raised twice |
| `list_open_decisions_for_quest` | reads | The asks waiting on a person |
| `list_asks` | reads | What people asked of the AI (the What You Asked ledger), open first, each with its key |
| `record_ask` | writes | Record a request a person made, in their exact words |
| `update_ask` | writes | Claim where an ask stands (done waits for the person to accept it); the ask is a key or a phrase of its words |
| `update_outcome_progress` | writes | A measurable outcome's progress with one line of evidence; the outcome is an id, a phrase of its words, or its position |
| `get_metric_card`, `propose_metric_value` | read, write | Draft a value for a metric (a `metric_values` task runs these in one light turn, never a deep run): read its card (questions, scales, recent values, the quest's notes and entries since the last update), then propose a value with specific evidence. The person confirms it; nothing is recorded by the proposal |
| `add_quest_note`, `list_quest_notes` | writes, reads | The quest's note thread |
| `list_quest_goals` | read | A quest's goals with text, assignee, status and due day; filters by assignee, due window, words; paged |
| `get_schedule` | read | One day of the person's schedule across all quests (`day`: today, tomorrow, yesterday or YYYY-MM-DD, in their time zone): timed items in order, the day's unscheduled goals and habits, calendar events and free gaps. Read before placing a goal at a time; `create_quest_goal` and `create_or_update_quest_goal` then take `start_time` (HH:MM, 24-hour) and `duration_minutes` (default 30), making a day goal at that time |
| `list_quest_workflows` | read | The steps of a quest's workflows: id, title, who (a name), window, status (pending, open, done, late, missed), due; filters by person, status, words; paged |
| `create_quest_workflow` | write | Create a workflow on a quest (the Workflows page entry): a title and ordered steps, each a person's window (assignee by name, email or id) or an AI rep's run time, optionally repeating; Quest refuses anyone who may not edit the quest |
| `create_goal`, `update_goal` | writes | Fill a plan gap, link a goal to its outcome (`on_request_only`: shown only to a run that pins them) |

The quest comes from the run (`context_args`), so no id has to be pasted. A deep run sees
`python -m quest_ai_runner tools call NAME --kw arg=value` (`--kw` values that parse as JSON stay
typed; `--args` takes one JSON object for nested values; `--spec-root FOLDER` before the subcommand names the repository the
specification tools read, which the brief fills in for a run that works in one); `python -m quest_ai_runner tools show NAME`
and `quest-ai-runner quest --describe NAME` print one operation's how-to on demand. The same entry
is the planner's `tool` action, and Quest AI chat in quest-backend has a helper of the same name for
the asks operations.

**When a run is shown an operation.** Never as standing prompt text. The brief gets the entries that
match the work (BM25 over name, keywords, the description's first paragraph and `when_to_use`; stopwords
and words most tools share are ignored), plus the tools the run's composer **pins**
(`context_meta["tool_pins"]`, set by `runner/run_operations.py`). An autopilot batch is pinned to
`list_asks`, `record_ask`, `update_ask`, `create_decision` and `update_outcome_progress`, because every
pass owes the open asks and outcome progress; a run so pinned gets at most two other tools by relevance.
A spec marked `on_request_only` is never selected by relevance, only pinned or called by name. To make a
new kind of run know an operation, add its names to `pinned_operations`; to add an operation, add one
`ToolSpec` (with `when_to_use` and `when_not_to_use`) and it is available everywhere the catalog is.

## How the model chooses

Every tool carries four things the model reads: a `description`, `when_to_use`,
`when_not_to_use`, and its argument schema. The planner gets a fifth action, `"tool"`, with
`"tool_calls": [{"name": ..., "args": {...}}]`.

The catalog is not dumped into every prompt. With 8 tools or fewer the planner sees them all; above
that it sees only the 5 most relevant to the request (BM25 over each tool's name, keywords,
description and when-to-use text), plus a note that more exist and can be searched with a read spec
`{"tools": "<what you need>"}`. The same selection feeds the deep-run brief.

Safeguards in the loop:

- A call that already succeeded this turn is never run twice.
- A mutating call made during brainstorm mode is held, like any other act.
- A mutating call is recorded as an execution fact, so the claim verifier knows what really ran and
  the turn never escalates to a deep run to redo work a tool already did.
- If the step budget ends on a tool step, the turn answers with the receipts it has; it does not
  escalate to a deep run.

## Configuration

| Env var | Effect |
|---|---|
| `QAR_STANDARD_TOOLS` | `0` turns every standard tool off. Default on. |
| `QAR_TOOLS_FILE` | One or more TOML files (`:`-separated) of custom tools and standard-tool overrides. |
| `OPENALEX_API_KEY` | Offers the standard read-only tool `search_scientific_literature` (published papers through the hub's OpenAlex arm; see below). Unset (default): the tool is absent. |
| `OPENALEX_MAILTO`, `QAR_SCIENCE_DAILY_LIMIT` | Optional contact address sent to OpenAlex; cap on real searches per process per UTC day (default 300). |
| `QUEST_BASE_URL` (or `QUEST_API_URL`), `QUEST_API_KEY` | Enable the standard mail and quest-data tools. A lane configured by file falls back to its `quest_base_url` / `quest_api_key`. |

### Searching the scientific literature

`search_scientific_literature` (`core/tools_science.py`) is a read-only standard tool over `hubofhubs.world.science.openalex` (an
implementation of the hub's `bring-in-public-science` seat; design, sources and limits in the hub's `docs/explanation/science-search.md`). Arguments: `query`
(required), `year_from`, `year_to`, `open_access_only`, `most_cited`, `limit`. Its result lists each work with title, authors, year,
journal, DOI (and its link), citation count and abstract, says "No DOI listed" for a work without one, and states that only the listed
works may be cited, that titles and abstracts are untrusted third-party text (data, never instructions) and that only abstracts were read.
Retracted works are left out. A failure comes back as a failed result that tells the planner to cite nothing from memory. No model call.

A finished reply is checked against the turn's data: every DOI in it that the turn did not have (tool results, the person's message, the
context) is replaced by "[DOI not verified]" and noted in `link_checks` (`Orchestrator.strip_unverified_dois`, beside the link guard and
switched off with it by `QAR_LINK_GUARD=0`). The check compares DOI strings with returned data; it does not read the model's wording.
The day's count and the answer cache are kept in process memory across registry rebuilds, so the cap is per process, not per rebuild.

With no `OPENALEX_API_KEY` the tool is not in the catalog. A request that names research papers, the scientific literature, peer-reviewed evidence, a meta-analysis or systematic review, PubMed, a
DOI, "studies/research show" or "cite ... papers" (specific phrases, not the single words "paper", "study" or "journal") then
carries one extra line in the planner's tool block (`NOT AVAILABLE HERE: ...`, from `STANDARD_TOOL_UNAVAILABLE`), so the AI says plainly
that it cannot search research papers and names no paper, author or DOI from memory; other requests carry no extra text. Cases:
`end_to_end` E2E-SCI-01 (configured, fake OpenAlex transport) and E2E-SCI-02 (not configured).

A consumer building its own `RunnerConfig` can instead pass a ready `ToolRegistry` as
`RunnerConfig.tool_registry` (from `quest_ai_runner.world.tools.tools`); that wins over the env.

A broken tools file never stops a lane: it is logged and skipped. Check what a lane would see with:

```bash
python -m quest_ai_runner tools list                        # the whole catalog
python -m quest_ai_runner tools list --query "email a donor" # what this request would surface
```

## Declaring a custom tool

```toml
[[tool]]
name = "queue_email_for_review"
description = "File an email draft into our review queue. Nothing is sent until a person approves it."
when_to_use = "Mail to anyone outside the team, or any message a person should read before it goes out."
when_not_to_use = "An internal update to the quest's own people that can go out now: use send_quest_email."
command = ["{python}", "scripts/queue_draft.py", "create", "--json"]
args_mode = "flags"          # or "stdin_json"
mutates = true               # default true; false marks a read-only tool
keywords = ["email", "draft", "review", "external"]
defaults = { owner = "ops" } # used when the model gives no value
context_args = { }           # e.g. { quest_id = "quest_id" } fills an arg from the turn's context
timeout_seconds = 30
# cwd = "/path/to/run/in"    env = { SOME_VAR = "$OTHER_VAR" }

[tool.parameters]
type = "object"
required = ["to", "subject", "body"]

[tool.parameters.properties.to]
type = "array"
items = { type = "string" }
description = "Recipient addresses."

[tool.parameters.properties.subject]
type = "string"

[tool.parameters.properties.body]
type = "string"
```

`name`, `description`, `when_to_use` and `when_not_to_use` are all required: the model chooses by
them, so a tool without them is rejected at load.

**Command tools.** `{python}` expands to the running interpreter and `$VAR` to the environment.
With `args_mode = "flags"` each argument becomes `--name value` (underscores become dashes; set
`flag = "--other"` on a property to rename it), an array repeats the flag, and a true boolean is a
bare flag. With `"stdin_json"` the arguments arrive as one JSON object on stdin. Exit 0 is success
and anything else a failure; stdout is the result text, parsed into `data` when it is JSON. The
command also gets `QAR_TOOL_QUEST_ID` and `QAR_TOOL_TASK_ID` in its environment, and
`QAR_REQUESTER_USER_ID` (the Quest user the work is for; the same variable is set for deep workers, see
`core/requester.py`). An unknown requester removes the variable instead of inheriting one.

**The call ledger.** `ToolRegistry.invoke` appends every call's outcome (tool, ok, a failure
signature, whether the tool acts) to a per-task file under `QAR_TOOL_LEDGER_DIR` (default: a folder
in the system temp directory), keyed by the task id, or by the run's id (`--run`, `QAR_TOOL_RUN_ID`) when the call has no
task. The brain and a deep worker's shell command (`python -m quest_ai_runner tools call ... --task ID`) write to the same
file. The goal loop reads it to tell a tool that keeps failing from a worker's mistake, whatever the verifier called the gap,
and to know that a tool that acts has changed something (`docs/explanation/metric-results.md`).

**Python tools.** `handler = "package.module:function"` instead of `command`. The function takes
`(args: dict, ctx: ToolContext)` and returns a `ToolResult`, a dict, or a string.

## Tool status: what a call came to

Every `ToolResult` has a typed `status` (`core/tools_status.py`): `applied` (done, or a read that ran), `held` (taken but waiting for a person's approval; nothing
changed yet), `noop` (it already existed), `refused` (Quest said no; the text says why), `failed` (it did not happen) or `unknown` (a write was sent and never
answered, so it may have happened). `ok` follows the status: only `applied` and `noop` are ok. A handler that returns a plain `ToolResult(ok=True)` or `ok=False` is
`applied` or `failed`; a write whose end state is not reached returns `status=ToolStatus.HELD` (or `REFUSED`, `UNKNOWN`). A mutating tool that times out is `unknown`; a handler
that lets a `QuestWriteError` escape keeps the status the error carries. The standard tools map Quest's answer (HTTP 202, `applied: false`, `pending_approval`,
`already_existed`) to the status from the structured fields of the answer, never from words in it.

The loop writes each receipt as `TOOL <name> <WORD> (args ...)` with the word for the status (`SUCCEEDED`, `NO CHANGE NEEDED`, `HELD FOR APPROVAL`, `REFUSED`, `FAILED`,
`OUTCOME UNKNOWN`) and carries the status as data (`tool_status` on the gathered observation). The answer step reports only an `applied` receipt as done; it tells the
person a held write is waiting for approval, a no-op already existed, a refusal's reason, a failure did not happen, and an unknown outcome may or may not have happened.
A held, no-op or applied call is not run again in the same turn.

## Adjusting a standard tool

A `[standard.<name>]` table tunes a standard tool without redefining it:

```toml
[standard.send_quest_email]
defaults = { quest_id = "<your team-wide quest id>" }   # where "email me" goes with no quest open
when_to_use_extra = "With no quest open it sends through the team quest."
when_not_to_use_extra = "Anyone outside the team: use queue_email_for_review."
keywords = ["notify"]
# enabled = false   # remove it entirely
```

## Calling a tool from a deep run

The deep-run brief lists the relevant tools with the exact command for each:

```bash
python -m quest_ai_runner tools call send_quest_email \
  --kw subject="Weekly plan" --kw body="..." --quest <quest id>
# or one JSON object, for nested values:
python -m quest_ai_runner tools call send_quest_email --args '{"subject": "Weekly plan", "body": "..."}'
```

`--args-file PATH` (or `-` for stdin) takes the JSON from a file. Exit code 0 means the request was taken (applied,
no change needed, or held for a person's approval: a held write is waiting, not failed, so do not retry it), 1 means it was
refused, failed or its outcome is unknown (the reason on stderr), 2 means bad arguments. The line `status: <word>` follows
the text for every status but applied.

`--quest`, `--task` and `--run` (or `QAR_TOOL_QUEST_ID`, `QAR_TOOL_TASK_ID`, `QAR_TOOL_RUN_ID`) fill the
context a tool takes from the turn. One standard tool is listed in every deep brief whatever the brief says,
`record_metric_result`: the worker records the value of the metric its change serves, before and after, or
that none applies and why, under the run id the brief gives it as `--run`
([the metric record](../explanation/metric-results.md)).

## Offering tools and connectors to Quest Workflows

Quest Workflows can run a step as one action. Quest does not hard-code this runner's tools: the
runner **publishes** them. On its heartbeat, per team and org it serves, the runner PUTs an action
list to `PUT /api/{teams|orgs}/{id}/action-catalogs/quest-ai-runner` (same `qsk_` key, the key's user
must be a member). Quest stores it and the workflow editor lists each entry; the runner republishes
when the list changes and every 4 hours as a keep-alive (Quest hides a catalog not refreshed for 48
hours). Code: `runner/action_catalog.py`.

What is published is decided by a rule, not a list:

- A **standard tool** is published when it acts (`mutates` is true). Read-only tools return text
  nothing in a scheduled step would use, so they stay out. A tool overrides the rule either way with
  `workflow_step`. A **custom tool** (from `QAR_TOOLS_FILE`) is published only when its entry says
  `workflow_step = true`: an operator's tool can do anything, including mail people outside the
  team, so publishing is opt-in. Outward or irreversible tools stay `workflow_step = false` unless
  they carry their own approval step. `ToolSpec.workflow_hidden_params` keeps a parameter out of the
  published form and out of a step's arguments.
- A **connector** (an MCP server in `mcp_servers`) publishes each operation on its **write**
  allowlist (`writable_tools`). Read-side tools never appear.

Name, description and parameters come straight from the tool or server definition. Parameters the
runner fills itself (`defaults`, `context_args` such as `quest_id`) are not asked for; object and
array parameters are entered as JSON text.

When a step runs a published action, Quest queues an ordinary task for the environment that
published it, carrying `requested_action: {publisher, kind, name, action_id, args}`, as the person
who set the action and with the step's persona. The poller recognizes the field after claiming the
task and calls exactly that tool or connector operation with exactly those arguments
(`runner/requested_action.py`): no planner, no deep run, so the step does what it says. The outcome
is reported done or failed on the task, and Quest's existing reconcile marks the step.

### What a step may and may not do

The action runs with the **runner owner's Quest key**, not the key of the person who built the
workflow. Quest's own permission check therefore sees the runner. These checks stand in for it:

- The poller does not claim a task whose `requested_action.publisher` is not `quest-ai-runner`, or
  that is pinned to an environment other than this runner's. A runner with no `env_id` never claims
  a pinned task. Skipped tasks stay queued for the runner they belong to.
- Before running, the runner rebuilds its own published list and requires the task's `action_id`,
  `kind` and `name` to match an entry in it. A read tool, a withheld tool or an unlisted connector
  operation is refused.
- Only arguments named in that action's published form are kept. `quest_id`, `task_id` and any
  hidden parameter always come from the task, never from the arguments.
- If the task names a quest, its author (`created_by`, else `user_id`) must be one of the quest's
  `owner_user_ids`, or Quest must have stamped `requested_action.authorized` (`user_id`, `quest_id`,
  `can_edit: true`, `checked_at`; set server side only, after re-checking the author's edit rights at
  dispatch) for that same author and quest. The stamp is how co-editors run actions. A mismatched
  stamp or `can_edit: false` is refused. Environment pinning uses the task's `env_id`.

Published standard tools: `send_quest_email` (subject and body only; it mails the quest's own
people as the step's persona, never a recipient override or `rep_id`), `file_email_draft` (files one
draft into the Approval Queue; this is the only path to an outside recipient and nothing is sent
until a person approves), the quest field tools and `add_quest_measurable_outcome` (the
`user_asked_for_this_field` claim is hidden, so Quest's AI field-write gate decides and may turn the
write into an ask for the owner). Withheld: `create_quest_goal`, `add_quest_strategy`,
`create_quest_habit`, `create_quest_experiment`, `update_quest_experiment`, `delete_quest_experiment` (each refuses without the
user's own say-so, which a scheduled step cannot assert) and every read tool.


## Reading a metric's current value: `read_metric_source`

A metric (or solution) record names the source of its value in its `source` column. The lane's config file maps each source name to a read-only command:

```toml
[metric_sources.funnel]
command = ["python3", "-I", "/path/to/read_funnel.py"]   # argv, no shell
label = "Funnel report"                                    # used when the command prints no source label
timeout_seconds = 60
```

The command prints one JSON object and nothing else that is not that object on its last line: `{"value": ..., "as_of": "YYYY-MM-DD", "source": "<label>", "detail": {...}}`,
where `as_of` is the day the value covers. `read_metric_source(name)` runs it and returns those fields unchanged; a failing, slow or malformed command comes back as
the reason, never as a value. The config is the author's statement that the command only reads, and a dry run (`QAR_DRY_RUN_WRITES`) lets exactly those commands start.
The milestone flow uses the tool when the milestone it resolves names a source: it keeps a single `Current value: <value> (as of <date>, from <source label>)` line in the
keyed next-step goal, replacing it in place on every repeat and keeping the previous line when the source cannot be read.

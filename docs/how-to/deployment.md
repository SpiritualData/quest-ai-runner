# Deployment

The executor lane is a single process: `quest-ai-runner` (the installed CLI) or your own script
around `Poller`. It runs in one of three ways: `--check`, `--once`, or loop forever, under cron (A), systemd (B) or the built-in supervisor (C). Run it
wherever your corpus and the model are reachable.

## Configuration

All configuration is environment-driven (see [`.env.example`](../../.env.example)):

| Variable | Required | Purpose |
|---|---|---|
| `QUEST_BASE_URL` | yes | Quest API base URL |
| `QUEST_API_KEY` | yes | executor identity (`qsk_...`), keep secret |
| `QUEST_TEAM_ID` | yes | the lane's HOME team (task claiming/escalation, the environment heartbeat, always required) |
| `QUEST_TEAM_IDS` | optional | comma-separated team ids this ONE lane discovers work from (`team_a,team_b,team_c`). Unset = single-team mode, unchanged. See [One lane, several teams](#one-lane-several-teams) |
| `QUEST_ORG_ID` | optional | when set, the environment heartbeat registers at ORG scope instead of team scope, making this runner available to every team in the org, not just `QUEST_TEAM_ID` |
| `ANTHROPIC_API_KEY` | yes (for the reference provider) | model calls |
| `QAR_CORPUS_ROOT` | optional | file root for the `FilesAdapter` |
| `QAR_DEEP_WORKING_DIR` | optional | working dir for the subprocess deep-runner |
| `QAR_CLAUDE_PATH` | optional | the deep-runner worker binary (default `claude`) |
| `QAR_STATE_PATH` | optional | signature dedup store (default `qar_state.json`) |
| `QAR_POLL_INTERVAL` | optional | loop cadence in seconds (default 900) |
| `QAR_MAX_MEMORY_PERCENT` | optional | pause pickup when memory usage exceeds this % |
| `QAR_MIN_FREE_MEMORY_MB` | optional | pause pickup when available memory drops below this MB |
| `QAR_MAX_LOAD_PER_CORE` | optional | pause pickup when 1-min load per CPU core exceeds this |
| `QAR_RESOURCE_RESUME_MARGIN` | optional | hysteresis % a tripped limit must clear to resume (default 10) |
| `QAR_RESOURCE_CHECK_INTERVAL` | optional | seconds between re-checks while paused (default 30) |

## Validate first

```bash
quest-ai-runner --check     # exits 0 and prints whoami if the key is valid
```

The CLI degrades visibly: if a required key/url is missing it logs the problem and exits 0 (so a
scheduler doesn't error-spam while a key is still being provisioned).

## Option A: cron (`--once`)

Each tick does one scan and exits. Scheduling/timing is Quest's job (the poller only asks "what's
due now?"), so a frequent, simple cron is all you need:

```cron
# every 5 minutes; load env from a file you keep out of version control
*/5 * * * * set -a; . /etc/quest-ai-runner.env; set +a; /usr/local/bin/quest-ai-runner --once >> /var/log/quest-ai-runner.log 2>&1
```

## Option B: systemd service (loop forever)

`/etc/systemd/system/quest-ai-runner.service`:

```ini
[Unit]
Description=quest-ai-runner executor lane
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
EnvironmentFile=/etc/quest-ai-runner.env
ExecStart=/usr/local/bin/quest-ai-runner
Restart=always
RestartSec=10
# Hardening (the deep-runner spawns a coding agent, so scope it):
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=/var/lib/quest-ai-runner

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now quest-ai-runner
journalctl -u quest-ai-runner -f
```

## Option C: no systemd, no root

Choose this when you cannot rely on systemd: you deploy as a normal user, and a `systemctl --user`
manager dies (a reboot is enough) and only root can bring it back, so every lane silently stops.
Choose Option B instead when you have root and want journald, cgroup limits and hardening.

`quest-ai-runner lane` is a built-in supervisor. A lane is just its config file
([a lane is a config file](a-lane-is-a-config-file.md)); the supervisor runs
`quest-ai-runner poll --config <toml>` in its own session and restarts it ten seconds after every
exit, like systemd `Restart=always RestartSec=10`.

```bash
quest-ai-runner lane <start|stop|restart|status|ensure> --config <lane.toml> [--env-file PATH] [--if-idle]
```

| Verb | What it does |
|---|---|
| `ensure` | start the lane only if it is not running; safe from cron every minute, and two concurrent calls start exactly one |
| `start` | the same as `ensure` (idempotent) |
| `stop` | TERM the whole process group (the lane and every child), KILL after a 15 second grace |
| `restart` | stop, then start; with `--if-idle` it skips, and says so, while a deep run (a `claude` or `node` process in the lane's process group) is in flight |
| `status` | prints `running` with the pid, or `DOWN`, and exits 1 when down |

Options: `--env-file PATH` loads `KEY=VALUE` lines (the format a systemd `EnvironmentFile` accepts:
comments, optional quotes, an optional `export` prefix) into the lane's environment on every
restart; it is parsed in Python and never run through a shell, so `$VAR` and `$(...)` stay literal.
`--name` (default `<config parent dir>-<config stem>`), `--state-dir` (default
`$XDG_STATE_HOME/quest-ai-runner/lanes/<name>`, else `~/.local/state/...`). A lane with no
`--config` needs `--name` and polls from its own environment (`QAR_CONFIG_FILE` or plain env vars).

Cron, with the lane's own user crontab (`crontab -e`):

```cron
@reboot   /path/to/venv/bin/quest-ai-runner lane ensure --config /path/to/lane.toml --env-file /path/to/lane.env
* * * * * /path/to/venv/bin/quest-ai-runner lane ensure --config /path/to/lane.toml --env-file /path/to/lane.env
# daily, so a code change loads without ever killing a deep run
30 4 * * * /path/to/venv/bin/quest-ai-runner lane restart --if-idle --config /path/to/lane.toml --env-file /path/to/lane.env
```

The state directory holds `lane.log` (the supervisor and the lane, appended: `tail -f` it),
`lane.pid`, and the lock files. Check a lane with `lane status`, which is also a usable health probe
because of its exit code. Linux only (the idle check reads `/proc`). A lane child that starts its
own session escapes `stop`; the deep runner does not.

## Optional read-only context channels: Notion and Google Chat

A lane can read Notion databases and Google Chat spaces, and an autopilot pass can be told what
changed in them, with two TOML blocks and nothing else. Both are off unless configured.

```toml
[notion]
token_env = "NOTION_TOKEN"                  # the NAME of the variable; set its value in the unit's environment
[notion.database_ids]
tasks = "0123456789abcdef0123456789abcdef"

[google_chat]
service_account_file = "/path/to/chat-sa.json"
subject = "someone@example.org"
space_names = ["spaces/AAAA1111"]           # required unless all_spaces = true; without either Chat is not wired
# all_spaces = true                        # opt-in, see below
```

`all_spaces = true` replaces `space_names` and gives the deployment read access to every space, group
chat and direct message the subject belongs to (the start-up log says "ALL spaces the subject belongs
to"). That includes DMs, so set it only when the subject is the person who owns the deployment or has
consented. The default remains the `space_names` allowlist.

Each block is built only when its credential is actually there, and the start-up log says what was
skipped and why (never the token). A quest then opts in per card with `{"source": "notion_database",
"database": "tasks"}` or `{"source": "google_chat", "spaces": ["spaces/AAAA1111"]}` in its
`context_sources`; a card naming one on a lane without the block gets an honest "not configured" line
in its bundle. Details: [context-updates.md](context-updates.md) and
[adapters.md](adapters.md#notion-and-google-chat-opt-in-read-only).

## Scheduling is Quest's job

There is no separate scheduling plumbing. The poller discovers via
`GET /api/assistant-tasks?status=queued&due_before=<now>`:

- **Run now** → Quest stamps `due = now` → picked up on the next scan.
- **Scheduled for T** → `due = T` → not discovered/claimed until `now >= T`.
- **Recurring** → Quest re-stamps the next `due` after each completion.

So the timing layer is Quest; the runner is timing-agnostic. See
[quest-api-contract.md](../reference/quest-api-contract.md).

## One lane, several teams

A lane used to discover work for exactly one team, so an org with four teams ran four processes
that differed only in which single team each polled. `QUEST_TEAM_IDS` removes that duplication:

```bash
QUEST_TEAM_ID=team_a                 # the HOME team: heartbeat, escalation default, client default
QUEST_TEAM_IDS=team_a,team_b,team_c  # the teams this ONE lane discovers work from
```

- **Unset `QUEST_TEAM_IDS` changes nothing.** A single-team lane sends the same single team value
  it always sent; this is additive and backward compatible by construction.
- **One request, not one per team.** The set goes into the `team_id` query param as a
  comma-separated list, which the Quest assistant-task listing accepts. This matters most for the
  real-time long-poll (`/api/assistant-tasks/wait`), which returns one oldest task for the scope it
  was given: polling per team and filtering client-side would silently drop another team's task on
  every reconnect.
- **Per-task work follows the task.** Persona resolution, rep context, the quest folder map, and
  the autopilot work a pass creates all resolve from the task's or quest's own team, not the home
  team. Autopilot's daily budget stays **per team**, so a shared lane does not shrink each team's
  allowance.
- **`QUEST_TEAM_ID` is still required**, and still means the home team. Include it in
  `QUEST_TEAM_IDS` too if the lane should also run that team's work.
- **`QAR_DISCOVERY_TEAM_ID` wins** over `QUEST_TEAM_IDS` whenever it is set at all, including the
  explicit empty value that means owner-scoped discovery. Setting both is a contradiction; the
  narrower knob is honoured.
- **Still one process per QUEUE.** The hazard that made per-team lanes look necessary is two
  separate processes racing one shared owner-scoped queue (the claim PATCH is an unconditional
  set, not a guarded find-and-update, so both can claim the same task). One process serving
  several teams is not that: each task is claimed once, by one process.

The same thing in a [config file](a-lane-is-a-config-file.md): `team_ids = ["team_a", "team_b"]`.

## Resource-aware throttling (overload protection)

The deep-runner spawns a coding agent per task, which is the heaviest thing the lane does. If the
host can't take more (memory nearly exhausted, load climbing), the runner can pause gracefully
instead of thrashing. Disabled by default; opt in by setting any of the `QAR_MAX_MEMORY_PERCENT`,
`QAR_MIN_FREE_MEMORY_MB` (remaining-resource form), or `QAR_MAX_LOAD_PER_CORE` limits, or pass a
`ResourceLimits` on `RunnerConfig.resource_limits` in code.

How it behaves while a limit is tripped:

- **New pickup pauses; nothing is lost.** The runner stops discovering/claiming. Queued tasks
  stay queued on the backend and run on a later scan once resources recover. In-flight tasks are
  never killed, and the heartbeat keeps firing so the backend still sees the env as live.
- **It notices, loudly.** Entering overload logs a WARNING naming the tripped limits and the
  measured values; recovery logs at INFO. Watch `journalctl` (or your log sink) for
  `system overload detected`.
- **It resumes promptly.** In loop mode the runner re-checks every `QAR_RESOURCE_CHECK_INTERVAL`
  seconds (default 30) instead of waiting out a full poll interval. `QAR_RESOURCE_RESUME_MARGIN`
  (default 10%) is the hysteresis: a tripped metric must clear its limit by that margin before
  pickup resumes, so a value hovering at the boundary doesn't flap the lane on and off.
- **Mid-scan protection.** Each task in a batch re-checks before being claimed, so a batch that
  itself pushes the host over the limit defers its remaining tasks to a later scan.

Sampling is stdlib-only (`/proc/meminfo` on Linux, `os.getloadavg` on Unix); installing `psutil`
extends memory sampling to other platforms. A configured limit whose metric this host can't read
is logged once and skipped, never enforced blind.

## Upgrading a running lane

Standing a lane up is the easy half. The half that bites is the second deploy.

**A lane loads its code at process start.** Upgrading the package, editing your consumer, or
`pip install -e` on a working tree changes nothing about the process that is already running: it
keeps executing whatever was in memory at its last restart, silently, for as long as you let it. A
deployment in the wild was found still running five-day-old code after the fixes had landed,
because nothing ever restarted the service. If you take one thing from this page, take this: a
release is not deployed until the lane restarts.

The naive fix has its own failure. A deep run can take many minutes, and a blind
`systemctl restart` in the middle of one throws that work away.

### Verify before you restart

Run these against the code you are about to deploy, as the user the service runs as:

```bash
my_lane.py --check     # exits 0 and prints whoami; read-only, safe against a live lane
my_lane.py --once      # ONE real scan, then exit
```

`--check` proves the config builds and the key authenticates. `--once` proves the lane actually
works: it discovers, claims, runs, and reports one real task. Do not skip it because `--check`
passed. A lane that starts cleanly can still fail on its first deep run.

If the lane's config changed, confirm it changed the way you meant. Build the `RunnerConfig` from
the old and new code and diff every field:

```bash
python -c "
import my_lane
cfg = my_lane.build_config()
for f in sorted(vars(cfg)): print(f, '=', repr(getattr(cfg, f)))
" > /tmp/after.txt
# then the same against the previous version, and: diff /tmp/before.txt /tmp/after.txt
```

Every difference must be one you can explain. This is the cheapest safety net there is.

### Restart without killing work in flight

Ship the idle-guarded restart rather than a bare one:

```bash
scripts/restart_if_idle.sh my-lane.service            # a `systemctl --user` unit
scripts/restart_if_idle.sh my-lane.service --system   # a system unit
```

It restarts the unit unless a deep-run child is alive inside the service cgroup, in which case it
says so and exits 0. Shallow work is deliberately not protected: it finishes in seconds and
survives a restart losslessly, because an unclaimed task stays queued and a task claimed mid-step
is reaped by the backend's stale-task sweep.

Schedule it so a lane can never drift far from the code you released:

```ini
# ~/.config/systemd/user/my-lane-restart.timer
[Timer]
OnCalendar=*-*-* 04:30:00
Persistent=true
RandomizedDelaySec=300
```

A scheduled refresh is a safety net, not a deploy mechanism. **It will also pick up anything else
sitting in your working tree when it fires**, reviewed or not, so treat an editable install's
working tree as production.

### Then confirm it came up

```bash
systemctl --user is-active my-lane.service
journalctl --user -u my-lane.service -n 60 --no-pager
```

Look for the identity line, a poll cycle completing, and no `ImportError` / `AttributeError` /
`ConfigFileError`. Then leave it one poll interval and check that a real task ran.

### Rollback

Keep this possible before you need it. If your consumer is not in version control, copy it aside
first (`cp -a my_lane.py my_lane.py.bak.$(date +%F)`); restoring is then a copy plus a restart.
Rolling back the *library* is separate, and if several lanes share one install, a library rollback
moves all of them at once.

## Operational notes

- **State store.** `QAR_STATE_PATH` holds the signature dedup store for exactly-once handling.
  Persist it across restarts (e.g. a `ReadWritePaths` dir under systemd). It is gitignored.
- **Concurrency.** `max_concurrent_tasks` (in `RunnerConfig`) (default 5) bounds how many tasks run at once via
  a thread pool. `reserved_real_time_slots` (default 2, at most half) keeps slots for work a person is waiting on. `max_concurrent_autopilot_tasks` (default 0, no separate limit) bounds the
  autopilot work runs inside that: set it to 1 when the autopilots share one signed-in browser or
  one branch, and a queued autopilot run waits for the running one, starting in the order the day's
  passes queued them (each quest's run time, then its roster order). Work a person asked for is
  never held by it.
- **Isolation.** Task discovery is scoped to the executor user the `qsk_` key authenticates as. Keep
  each lane on its own key/owner so queues stay disjoint.
- **The deep-runner is powerful.** It launches a coding agent in `working_dir`; scope that directory
  and the tool gating to what the lane needs. See [SECURITY.md](../../SECURITY.md).

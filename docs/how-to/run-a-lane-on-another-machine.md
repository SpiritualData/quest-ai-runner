# Run a lane on another machine

One Quest account can have several runner environments: say an always-on server and a laptop. Each
machine runs its own lane and shows up in Quest as its own environment. Quest's router reads each
environment's description and sends a task to the machine that fits it.

## 1. Install

Requires Python 3.11+. [uv](https://docs.astral.sh/uv/) installs a suitable Python for you if the machine
doesn't have one, and it works the same on macOS and Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install git+https://github.com/SpiritualData/quest-ai-runner
```

The deep runner uses Claude Code, so install it and sign in once (`claude`) as the same user the lane will
run as.

## 2. Write the lane's config

Put the key in an env file only you can read (`chmod 600`):

```bash
QUEST_BASE_URL=https://...
QUEST_API_KEY=qsk_...
QUEST_TEAM_ID=team_...
```

Then the config (`qar.toml`). These are the fields that matter for a second machine:

```toml
env_files = ["/path/to/.env"]
env_id = "dana-laptop"                 # unique per machine
env_name = "Dana's MacBook"            # how it appears in Quest
env_description = """Dana's MacBook. Pick it for work that needs this laptop: files in ~/Documents,
the desktop apps, and the signed-in Chrome. It sleeps when closed, so do not pick it for scheduled or
overnight work, and it has no access to the production servers. Everything else goes to the server."""
org_id = "org_..."                     # make it available to every team in the org
corpus_root = "/Users/dana/Documents"

# This machine takes only the work routed to it. The main lane takes unrouted work and runs autopilot.
claim_unpinned = false
autopilot_ensure_pass_task = false
```

**The description is what routes work here.** Name what only this machine can do (its files, apps,
browser sign-ins and the servers it can reach). Also name its limits, such as being asleep at night or
having no production access. Give the main machine's environment a description just as specific, so the
router has two clear options to choose between.

**Which tasks a lane takes.** A task pinned to an environment only ever runs there. Some tasks are not
pinned to any environment, and they need exactly one taker. That is the main lane, which keeps the
default `claim_unpinned = true`. Every other machine sets it to `false`.

`env_name` and `env_description` only seed the environment the first time it checks in. After that, edit
them in Quest's environment settings; your edits there are kept.

## 3. Start it as a service

```bash
quest-ai-runner --check --config qar.toml     # key and identity
quest-ai-runner lane install --config qar.toml
```

`lane install` writes a LaunchAgent on macOS or a systemd user unit on Linux, then starts it. The lane
starts at login and restarts if it exits. The service gets the PATH of the shell you ran it from, so it
can find `claude`. `lane uninstall --config qar.toml` stops the lane and removes the service. On Linux, run
`loginctl enable-linger $USER` once if the lane should keep running while you are logged out.

## 4. Check it

The environment appears in Quest's environment settings, marked live within a minute. Send it a task by
asking for work that matches its description, or pin a task to it in the task form.

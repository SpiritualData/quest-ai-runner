# Specifications of delegated_agent_sessions

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Tools](../SPECS.md#tools)

## Implementations

### delegate-work-to-agent-sessions:acp

<!-- esoi-base: name=247f5084 description=aa4a1610 advantages=76dcb4c3 disadvantages=9336efee artifacts=638d6f25 solution_id=c8049d22 -->

**Name:** Agent-Protocol Deep Runner

**Description:** An opt-in alternative worker that holds a two-way session with an agent over the Agent Client Protocol, so a message can be injected into the turn that is running through a steering poll or a direct call. It never raises and turns a missing package, old runtime or wedged turn into a clear unmet result.

**Advantages:** Mid-run steering, so late user input need not wait for the next attempt, with typed protocol instead of parsed command-line output.

**Disadvantages:** Extra dependencies and a recent Node runtime are needed, there is more to configure, and it buys nothing when no one steers.

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/acp_deep_runner.py](acp_deep_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### delegate-work-to-agent-sessions:stream_json

<!-- esoi-base: name=c8207228 description=a93c462e advantages=fa469cb7 disadvantages=a84751af artifacts=904a5b99 solution_id=c8049d22 -->

**Name:** Persistent Stream-Json Runner

**Description:** Holds one live Claude Code session per run over its stream-json input and output, so the person can steer, stop or pause while it works. A message is claimed only at the moment it is written to the session, so it arrives once and only for its own run; the model's replay of it marks it seen. A stop sends an interrupt and keeps the session, and a worker that ignores it is terminated and then killed after a grace period. A pause releases the process and resumes later on the same session. It keeps the live progress stream, resume, the subscription login, the usage-limit wait and the liveness review, and hands the run to the one-shot runner when the installed Claude Code cannot report an interrupt.

**Advantages:** A message reaches the worker's next step within seconds instead of after the whole run, a stop takes effect at once and keeps finished work, a pause costs no memory while it waits, and a message that was written but not confirmed seen is handed back instead of being lost.

**Disadvantages:** Not measured against live runs yet, so it is selected by nobody. It needs a Claude Code recent enough to answer an interrupt, a long-lived process per active run on a shared host, and its replay of a message is matched by text. The priority flag that should move work to the background did not do so in the probe, so only the default priority is used.

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/goal_runner_stream.py](goal_runner_stream.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### delegate-work-to-agent-sessions:hub_loop

<!-- esoi-base: name=fd3352b1 description=e719612e advantages=3b0c579b disadvantages=e28c0b65 artifacts=696b644e solution_id=c8049d22 -->

**Name:** Hub's Own Tool Loop

**Description:** Works a goal with the hub's own loop instead of an external coding agent: a pure completion replies with actions (read, edit, run, check, delegate, report) that hub code runs in a sandbox, starting from a folder map with the relevant files already in view. This is the hub's runner with this runner's settings, handed the lane's own operations (raising a decision, adding a note to a goal) as tools that run in process, and giving its commands the same environment as the Claude Code worker; a decision raised through a tool is the run's decision id.

**Advantages:** On the hub's cases it matched Claude Code's pass rate on the same model at a fraction of the cost (measured 2026-11-09), because calls are few and small and a passing self-check ends the run with no further call.

**Disadvantages:** On trial: never chosen automatically, a lane runs it only when its configuration names it. Not yet run on this runner's own deep work; the worker has no skills or connected servers of its own, only shell commands in a sandbox, and web search and page reading through the lane's search backend, or through the Claude Code login when there is none (one agent process per search, so slower, and subject to the login's usage limits; WEB_SEARCH_ENABLED=false turns it off).

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/hub_loop_runner.py](hub_loop_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### delegate-work-to-agent-sessions:native_loop

<!-- esoi-base: name=ae1fdf96 description=82f2703f advantages=420266f4 disadvantages=47d51825 artifacts=47a21025 solution_id=c8049d22 -->

**Name:** Hub's Frame on the Model's Own Tool Loop

**Description:** Works a goal in one lean Claude Code session on its own trained tools, prepared by the hub (the files that matter in view, an outline of the folder, what is left out and why, a short plan, discover before asking, this lane's skills folder named) and checked by the hub's code check of written text after it reports; stop, steer and resume are the stream runner's. This is the hub's runner with this runner's settings, named native_loop.

**Advantages:** The model works in the format it is trained on and its own habits of looking things up (file history, a database file, the web, a command's output) apply, which the hub's text-protocol loop does not give it on long tool-heavy work; the hub's strengths (files already in view, the code check) are kept.

**Disadvantages:** On trial: never chosen automatically, a lane runs it only when its configuration names it. Not yet run on this runner's own deep work. It has no in-process lane tools (create_decision, add_quest_note run through the command line in Bash, not behind the run's requester), loads no skills of its own so the frame names the skills folder, uses Claude Code's web tools and not the lane's search backend, carries the CLI's own system prompt on every run (dearer than hub_loop on tasks that end in one or two calls) and has no command sandbox of its own.

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/native_loop_runner.py](native_loop_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

### delegate-work-to-agent-sessions:solution_agents_loop

<!-- esoi-base: name=9e9f4d0b description=8702a55f advantages=d019bed6 disadvantages=d853cbdb artifacts=f79c1497 solution_id=c8049d22 -->

**Name:** Hub's Framed Session with Sub-Agents of the Task's Quest Solutions

**Description:** Works a goal in one hub-framed Claude Code session on its own tools, like native_loop, and offers it one sub-agent for each solution of the task's own quest specification (read from Quest at run time, per task: purpose, approach, out of scope, next unmet milestone, children, role) and no other agent; every other agent is refused by a hook and the calls are budgeted. The frame carries the lane's skills folder as an index (name, what it is for, path). The brief already carries the lane's retrieved context, so no second recall is passed. A quest with no solutions, or a run whose brief names no quest, gets the hub's fallback solutions. This is the hub's runner with this runner's settings, named solution_agents_loop.

**Advantages:** The sub-agents of a task are the solutions of that task's quest, each with its own frame and the model of its role's tier, so delegated work follows the quest's own specification; the session keeps the model's trained tools and the hub's frame and code check; a real skills index replaces the plain sentence.

**Disadvantages:** The quest is read from the brief's sentence naming it (only present when the lane wires tools), one specification read per run; no in-process lane tools (same lane_note as native_loop); small work is offered no agents; the tiers of the agents come from the hub's role table, not from the quest's records.

**Artifacts:**
- [quest_ai_runner/world/tools/delegated_agent_sessions/solution_agents_loop_runner.py](solution_agents_loop_runner.py)

**Solution id:** [delegate-work-to-agent-sessions](../../../../esoi/transitional-hub-parts/SPECS.md#delegate-work-to-agent-sessions) (Delegate work to agent sessions)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

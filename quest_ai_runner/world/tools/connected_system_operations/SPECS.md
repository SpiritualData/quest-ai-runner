# Specifications of connected_system_operations

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Tools](../SPECS.md#tools)

## Solutions

### write-through-mcp

<!-- esoi-base: name=6a1ddcca description=e28ebe2b purpose=35a767eb approach=3f8c61e5 out_of_scope=6cd9d092 measures_of_success=b56ec19c milestones=9fc7012d knowledge=03e938eb parameters=96dfe6f9 inputs=270cfa75 outputs=d468e037 effects=53a5eecc usage_notes=f92219c3 application_question=e70f87a0 problem_ids=01210caf ideal_ids=204e0a94 metric_ids=dca4eb78 implementations=10182ab8 interface_name=215d282c selected=10182ab8 authoritative_metric_id=dca4eb78 delegates_to=d6ae2c00 specializes=85c357d5 milestones_sentence=88605323 -->

> Chosen now: [MCP operation writer](#write-through-mcpmcp) (it is the one selected).

**Name**: Write Through MCP

**Description**: A write to an outside tool server happens only when it is allowed.

**Purpose**: Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.

**Approach**: Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given.

**Out of scope**: Reads from a tool server (quest-context does that), any operation that is not on the write allowlist, and deciding which quest change a request asks for (quest-change-executor does that).

**Measures of success**: An allowed call reaches the client once with exact arguments, a disallowed call makes zero server calls, and server errors and dead connections come back as failed results with details recorded. Standing conditions: Guarantee that exactly the requested mutation runs once, and that anything off the allowlist is refused with no server call. Make every attempt auditable.

**Milestones**:
- allowlist-cases-passed [met=2026-10-22 | metric=metric-write-through-mcp@tier-3]
  - **Sentence**: Allowlist cases passed by the write adapter: 15 of 15, with every refused operation making zero server calls.
- allowed-writes-run [metric=metric-write-through-mcp@tier-3]
  - **Sentence**: Allowed writes run once with exact arguments on a live MCP server, recorded on the same cases.

**Knowledge**: A write allowlist is separate from any read allowlist, so being readable grants nothing here. A refused operation must never touch the server. Names are alias-prefixed so servers do not collide, and the planner may pass the prefixed or bare form. Real servers are not exercised in the offline arm.

**Parameters**: Server alias and connection spec, the write allowlist of tool names, and the timeout.

**Inputs**: An operation name (prefixed or bare) and its arguments; a discovery call for the writable catalogue.

**Outputs**: A write result with success, error and an audit detail of the tool, arguments and whether it executed; a list of writable operations with schemas.

**Effects**: One mutating call on the external server when allowed; no effect when refused.

**Usage notes**: List writable operations first, pick at most one, and escalate when refused or failed. Keep the write allowlist narrower than the read one.

**Application question**: What change do you want made on your connected tool, and what changes may it make at all?

**Problem ids**:
- [prob-unrequested-or-partial-changes](../SPECS.md#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)

**Ideal ids**:
- [ideal-exact-change](../SPECS.md#ideal-exact-change) (Exact Change)

**Metric ids**:
- [metric-write-through-mcp](../../../body/SPECS.md#metric-write-through-mcp) (Allowlist enforcement and exactly-once execution)

**Implementations**:
- [mcp](#write-through-mcpmcp) (MCP operation writer)

**Interface name**: OperationWriting

**Selected**: [mcp](#write-through-mcpmcp) (MCP operation writer)

**Authoritative metric id**: [metric-write-through-mcp](../../../body/SPECS.md#metric-write-through-mcp) (Allowlist enforcement and exactly-once execution)

**Delegates to**:
- [quest-context](../../../body/SPECS.md#quest-context) (Quest Context)
- [quest-change-executor](../SPECS.md#quest-change-executor) (Quest Change Executor)

**Specializes**: @hub/connected-system-operations

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations**: text`.

> Not filled in (add a line such as `**Research question**: text` to fill one): Research question, Tags, Application answer, Certainty, Change driver, Adopts.

## Implementations

### write-through-mcp:mcp

<!-- esoi-base: solution_id=8cbf8275 name=5ce89932 description=af8676a9 advantages=18f074c6 disadvantages=59e218dd artifacts=1124d872 -->

**Solution id**: [write-through-mcp](#write-through-mcp) (Write Through MCP)

**Name**: MCP operation writer

**Description**: Lists the allow-listed subset of a server's tools as writable operations and executes one by name through the client, refusing anything off the allowlist before the network, with alias namespacing and an audit detail on every result.

**Advantages**: Strong guard and full auditability for each attempt, sharing a connection with the read adapter while keeping a separate policy. Selected because: config_resolvers.resolve_mcp_write_runners

**Disadvantages**: Allowlist hygiene is on the host, and a call is not idempotent, so a retry after an ambiguous failure could repeat a mutation.

**Artifacts**:
- [quest_ai_runner/world/tools/connected_system_operations/mcp_write_adapter.py](mcp_write_adapter.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

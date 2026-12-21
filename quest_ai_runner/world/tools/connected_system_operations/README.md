# Write through MCP

**Purpose:** Carry out one named change on an external tool server, and only when an explicit allowlist permits that operation.

Breadcrumb: [Top](../../../../esoi/README.md) > [World](../../README.md) > [Tools](../README.md) > Write through MCP

Part of [Tools](../README.md)

## [Write through MCP](README.md) (`write-through-mcp`)

**Approach:** Permit a write to an external tool server only when it is on the write allowlist, and run it once with the exact arguments given.

**Application question:** What change do you want made on your connected tool, and what changes may it make at all?

**Out of scope:** Reads from a tool server (quest-context does that), any operation that is not on the write allowlist, and deciding which quest change a request asks for (quest-change-executor does that).

- **Problems:**
  - **[Unrequested Or Partial Changes](../SPECS.md#prob-unrequested-or-partial-changes):** A request to change a quest leads to changes that were not asked for, to only part of what was asked, or to the same change made twice.
- **Ideals:**
  - **[Exact Change](../SPECS.md#ideal-exact-change):** The final state matches the request: everything asked, nothing else, once.
- **Used by:** [Use the best tool of each category](../../SPECS.md#use-the-best-tool-of-each-category)
- **Entry call:** `quest_ai_runner.run("write-through-mcp", ...)`
- **Selected implementation:** **[MCP Operation Writer](SPECS.md#write-through-mcpmcp):** Lists the allow-listed subset of a server's tools as writable operations and executes one by name through the client, refusing anything off the allowlist before the network, with alias namespacing and an audit detail on every result.
- **Metric:** **[Measure implementations on real cases](../../../body/SPECS.md#metric-for-write-through-mcp):** Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
  - **Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]
  - **Measured by:**
    - **[measurement-harness](../../../self/measuring_methods/SPECS.md#measurement-harness)**
    - **[scripted-check](../../../self/measuring_methods/SPECS.md#scripted-check)**
- Implemented by: [`quest_ai_runner/world/tools/__init__.py`](../__init__.py), [`quest_ai_runner/world/tools/connected_system_operations/__init__.py`](__init__.py), [`quest_ai_runner/world/tools/connected_system_operations/composite_retrieval_adapter.py`](composite_retrieval_adapter.py), [`quest_ai_runner/world/tools/connected_system_operations/google_chat_adapter.py`](google_chat_adapter.py), [`quest_ai_runner/world/tools/connected_system_operations/google_drive_adapter.py`](google_drive_adapter.py), [`quest_ai_runner/world/tools/connected_system_operations/interface.py`](interface.py), [`quest_ai_runner/world/tools/connected_system_operations/mcp_retrieval_adapter.py`](mcp_retrieval_adapter.py), [`quest_ai_runner/world/tools/connected_system_operations/mcp_write_adapter.py`](mcp_write_adapter.py) and 8 more

### Top implementations of Write through MCP

| # | Implementation | Result | Cost per pass | In use |
|---|---|---|---|---|
| 1 | `allowlist_writer` | 100% (15 of 15 cases) | free |  |
| 2 | `real_stdio_server` | 47% (7 of 15 cases) | free |  |

The one in use is chosen at the deciding stage of the cascade (see the leaderboard), which can differ from the latest run ranked here.

**How it is scored:** **[Measure implementations on real cases](../../../body/SPECS.md#metric-for-write-through-mcp)**. Let people who choose between implementations of a solution rely on results that match how each implementation performs in real use.
Result is the share of the metric's cases an implementation passes (its balanced score when it has one); cost per pass is dollars per passing case.

## Implementations

| Implementation | Handle | Purpose | Code | Selected | Depends on |
|---|---|---|---|---|---|
| **[MCP Operation Writer](SPECS.md#write-through-mcpmcp)** | `write-through-mcp:mcp` | Lists the allow-listed subset of a server's tools as writable operations and executes one by name through the client, refusing anything off the allowlist before the network, with alias namespacing and an audit detail on every result. | [`mcp_write_adapter.py`](mcp_write_adapter.py) | selected | none |

## Where to go next

- Up: [quest_ai_runner](../../../README.md)
- Intent: [Tools](../README.md)
- Repository: [top README](../../../../README.md)
- Specifications as a document you can read, follow links through and edit: [SPECS.md](SPECS.md) (change a field there, then run `esoi specs apply`; find any specification by its id with `esoi specs where ID`)

*Generated from the CSV files in this folder by `esoi readmes`. Edit the CSV files, not this page.*

# Specifications of connected_system_operations

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Tools](../SPECS.md#tools)

## Implementations

### write-through-mcp:mcp

<!-- esoi-base: name=842902a6 description=af8676a9 advantages=18f074c6 disadvantages=59e218dd artifacts=1124d872 solution_id=8cbf8275 -->

**Name:** MCP Operation Writer

**Description:** Lists the allow-listed subset of a server's tools as writable operations and executes one by name through the client, refusing anything off the allowlist before the network, with alias namespacing and an audit detail on every result.

**Advantages:** Strong guard and full auditability for each attempt, sharing a connection with the read adapter while keeping a separate policy. Selected because: config_resolvers.resolve_mcp_write_runners

**Disadvantages:** Allowlist hygiene is on the host, and a call is not idempotent, so a retry after an ambiguous failure could repeat a mutation.

**Artifacts:**
- [quest_ai_runner/world/tools/connected_system_operations/mcp_write_adapter.py](mcp_write_adapter.py)

**Solution id:** [write-through-mcp](../SPECS.md#write-through-mcp) (Write through MCP)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids.

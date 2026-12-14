# Specifications of file_editing

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Tools](../SPECS.md#tools)

## Implementations

### file-editing:files

<!-- esoi-base: solution_id=9c299107 name=0fb5f7ca description=c282570e advantages=657bb3b0 disadvantages=a55f3136 artifacts=de1b6254 -->

**Solution id**: [file-editing](../SPECS.md#file-editing) (File Editing)

**Name**: Contained backed-up writer

**Description**: Resolves every path through the same containment function the reader uses, refuses secret-like names, binary files and oversize payloads, copies the previous content to a backup outside the corpus before replacing it, and returns a result value instead of raising.

**Advantages**: One shared boundary, small enough to audit, with recoverability that does not depend on version control. Selected because: RunnerConfig.file_writer

**Disadvantages**: Fixed deny lists can miss unusual names, concurrent writers are unhandled, and a failed backup makes the write refuse.

**Artifacts**:
- [quest_ai_runner/world/tools/file_editing/files_writer.py](files_writer.py)

> Not filled in (add a line such as `**Sub intent**: text` to fill one): Sub intent, Uses solution ids.

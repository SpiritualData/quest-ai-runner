# Specifications of configuration

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest Body](../SPECS.md#body)

## Implementations

### quest-context:note

<!-- esoi-base: name=0aedfbb2 description=6c3f58ff advantages=74193fbf disadvantages=fd854e91 artifacts=d5421121 solution_id=6643fd32 uses_solution_ids=61eb08a5 -->

**Name:** Registry of Built-in and Host Resolvers

**Description:** A small protocol plus a registry mapping item type to resolver, with built-in note and file resolvers, coercion of plain callables into resolvers, and host entries overriding built-ins. Missing types render an unresolved-pointer line and errors return empty text.

**Advantages:** Generic, with no host specifics, and a bad pointer cannot break assembly. Hosts add types without changing the library. Selected because: fixed in code

**Disadvantages:** A silent empty result can hide a broken host resolver unless the unresolved line is noticed, and freshness depends entirely on the host's data layer.

**Artifacts:**
- [quest_ai_runner/body/configuration/config_assembler.py](config_assembler.py)

**Solution id:** [quest-context](../SPECS.md#quest-context) (Give each request the person's own Quest context)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent.

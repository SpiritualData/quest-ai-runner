# Logic in its layer

**Read when:** About to write a rule, a ranking, a choice, a draft or a prompt in Quest AI Runner.

**Problem it prevents:** General intelligence written here, where only Quest can use it, beside a hub that already has it or could.

**Tags:** logic-in-wrong-layer
**Paths:** quest_ai_runner/**/*.py
**Rule:** Quest AI Runner plugs Quest into the hub's solutions and has no request flow of its own; AI judgement and every step of handling a request go in the hub (hubofhubs), and what follows from the structure in ESOI.
**Check:** regex:\bregister\(PromptSpec\( => A new prompt is AI judgement: add it as a solution of the hub with its cases and call it from here, or waive with what makes it Quest's own.
**Check:** general-logic:quest_ai_runner => This uses nothing of Quest AI Runner's, so any product could use it. Put it in the hub when it judges, in ESOI when it follows from the structure, or waive with the reason only Quest needs it.

What a request needs and Quest can do is added as an operation (`declare-what-quest-can-do`), never as a step, a gate or a prompt line. The loop still under `intelligence/mind/` stands until the hub's flow takes its place: faults are fixed there, nothing new is added.

The hub's own rules are in its `CLAUDE.md` ("Generic, no consumer content"), and ESOI's test for general logic is in `evolvable-structure/docs/explanation/what-belongs-where.md`.

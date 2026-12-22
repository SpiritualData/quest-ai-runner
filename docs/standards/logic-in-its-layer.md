# Logic in its layer

**Read when:** About to write a rule, a ranking, a choice, a draft or a prompt in Quest AI Runner.

**Problem it prevents:** General intelligence written here, where only Quest can use it, beside a hub that already has it or could.

**Tags:** logic-in-wrong-layer
**Paths:** quest_ai_runner/**/*.py
**Rule:** Quest AI Runner reads Quest for an AI and carries work out; AI judgement goes in the hub (hubofhubs) and what follows from the structure goes in ESOI, and this package calls them.
**Check:** regex:\bregister\(PromptSpec\( => A new prompt is AI judgement: add it as a solution of the hub with its cases and call it from here, or waive with what makes it Quest's own.
**Check:** general-logic:quest_ai_runner => This uses nothing of Quest AI Runner's, so any product could use it. Put it in the hub when it judges, in ESOI when it follows from the structure, or waive with the reason only Quest needs it.

The hub's own rules are in its `CLAUDE.md` ("Generic, no consumer content"), and ESOI's test for general logic is in `evolvable-structure/docs/explanation/what-belongs-where.md`.

These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Intelligence

Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Intelligence connect
    accDescr: 3 solutions and 2 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Prepare information for the Mind<br/>(prepare-information-for-the-mind)"]
    s1["Plan and respond to a request<br/>(plan-and-respond-to-a-request)"]
    s2["Work from the person's quests<br/>(quest-intents)"]
    s0 -->|"ready_context"| s1
    s2 -->|"intent_frame"| s0
```

The same in words:

- Prepare information for the Mind gives ready context to Plan and respond to a request
- Work from the person's quests gives intent frame to Prepare information for the Mind

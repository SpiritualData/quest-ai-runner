These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Quest Consciousness

Quest Consciousness keeps the assistant aligned with the person it serves and helps their own intents move. Quest Requests takes each request in once, from every Quest surface. Quest Representatives resolves the representative a task is for from what Quest Requests took in. Hand Off A Goal says who a new goal belongs to and whether an AI can carry it. Act When Addressed makes an AI do the work when a mention or a reply addresses it and not when a chat that waits to be addressed was not. Quest Decision Requests carries a decision only a person can make to the person it belongs to. Feedback Learning keeps what the person corrected. Guide By Feedback shows the corrections that apply on the turns where they matter. Prioritization puts the work that competes for attention in order for the person: Quest's arm calls the hub's for everything generic and adds only Quest's own rules, in three uses: the standing work to start, the asks to put to the person and the person's goals at three levels (solution milestones, a quest's period goals, each one milestone of a solution, and the day's tasks). Intent Evolution suggests the option most likely to work for their intents.

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Take in Quest requests<br/>(quest-requests)"]
    s1["Put each request with its fitting representative<br/>(quest-representatives)"]
    s2["Send a decision to the person it belongs to<br/>(quest-decision-requests)"]
    s3["Learn from feedback<br/>(learn-from-feedback)"]
    s0 -->|"request_outcome"| s1
    s2 -->|"decision_request"| s1
    s3 -->|"standing_guidance"| s1
```

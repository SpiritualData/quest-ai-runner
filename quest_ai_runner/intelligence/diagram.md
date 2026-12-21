These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Intelligence

Intelligence turns one request into a response. Quest Intents says which of the person's quests the request serves and what the work is for, and in what order its goals come, each period goal being one milestone of a solution. Subconscious prepares what the request needs before it is asked for. Mind thinks the request through step by step. Nervous System watches the run and brings in a person only where only a person can decide. Critical Thinking holds the work to the measure that serves the person's goals, and hands work nobody asked for to Quest Autopilot, which starts it only when the person allows. Quest Autopilot asks Proactivity what standing work is due, from the schedule a quest states and the events Quest reports.

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Prepare information for the Mind<br/>(prepare-information-for-the-mind)"]
    s1["Plan and respond to a request<br/>(plan-and-respond-to-a-request)"]
    s2["Think critically about a request<br/>(think-critically-about-a-request)"]
    s3["Run Quest work unasked when allowed<br/>(quest-autopilot)"]
    s4["Start standing work when due<br/>(start-standing-work-when-due)"]
    s5["Work from the person's quests<br/>(quest-intents)"]
    s0 -->|"ready_context"| s1
    s3 -->|"run_or_skip"| s2
    s4 -->|"due_triggers"| s3
    s5 -->|"intent_frame"| s0
```

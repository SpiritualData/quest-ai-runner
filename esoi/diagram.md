These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Quest AI Runner

Quest AI Runner applies the AI Hub of Hubs to Quest: the hub supplies the intelligence, and each solution here says what only Quest can say. Quest Body declares what a person's Quest holds and which operations Quest supports, so the hub reads and acts there as the account truly is. Quest Consciousness says who is asking, which representative serves them and which decisions are theirs, so nothing that is the person's to decide is settled without them. Quest Intelligence gives every request its place among the person's quests and says when work may run unasked. Quest World fences what the assistant may reach and change beyond the person's Quest. Quest Self holds the whole to what a person meets across a day, at a cost that a person with nothing but the app can bear, and keeps here only what is Quest's own.

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Quest AI Runner connect
    accDescr: 5 solutions and 4 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Hold the assistant to what a Quest user meets in a day<br/>(quest-self)"]
    s1["Declare what Quest holds and can do<br/>(quest-body)"]
    s2["Answer for what the person is working toward<br/>(quest-intelligence)"]
    s3["Fence what the assistant reaches and changes<br/>(quest-world)"]
    s4["Make the assistant each Quest user's own<br/>(quest-consciousness)"]
    s1 -->|"quest_state, operations, statement_check"| s0
    s2 -->|"placement, intent, unasked_work"| s0
    s3 -->|"authority_check, exact_change, plain_text"| s0
    s4 -->|"answered_requests, brought_decisions"| s0
```

The same in words:

- Declare what Quest holds and can do gives quest state, operations, statement check to Hold the assistant to what a Quest user meets in a day
- Answer for what the person is working toward gives placement, intent, unasked work to Hold the assistant to what a Quest user meets in a day
- Fence what the assistant reaches and changes gives authority check, exact change, plain text to Hold the assistant to what a Quest user meets in a day
- Make the assistant each Quest user's own gives answered requests, brought decisions to Hold the assistant to what a Quest user meets in a day

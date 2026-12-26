These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Quest AI Runner

Quest AI Runner joins Quest to a shared library, the hub, which does the thinking any product could use. The solutions here supply what only Quest knows. Declaring what Quest holds and can do lets the assistant read and change the account as it really is. Making the assistant each user's own settles who is asking, who answers for them and which decisions stay theirs. Answering for what the person is working toward ties each request to the right quest and says when work may run unasked. Fencing what the assistant reaches and changes keeps it within what the person allowed. Judging the assistant by a person's whole day shows whether all of this together helps, at a cost the person can bear.

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Quest AI Runner connect
    accDescr: 5 solutions and 4 arrows. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Judge the assistant by a person's whole day<br/>(quest-self)"]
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

- Declare what Quest holds and can do gives quest state, operations, statement check to Judge the assistant by a person's whole day
- Answer for what the person is working toward gives placement, intent, unasked work to Judge the assistant by a person's whole day
- Fence what the assistant reaches and changes gives authority check, exact change, plain text to Judge the assistant by a person's whole day
- Make the assistant each Quest user's own gives answered requests, brought decisions to Judge the assistant by a person's whole day

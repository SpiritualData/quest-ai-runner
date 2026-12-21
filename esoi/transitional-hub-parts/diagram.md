These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Transitional Hub Parts

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Store and find cards<br/>(store-and-find-cards)"]
    s1["Take in requests from anywhere<br/>(take-in-the-world)"]
    s2["Describe an attachment<br/>(describe-an-attachment)"]
    s3["Translate success into metrics<br/>(translate-success-into-metrics)"]
    s4["Check goal completion<br/>(check-goal-completion)"]
    s5["Plan a request into pieces<br/>(plan-a-request-into-pieces)"]
    s6["Signal risks before risky steps<br/>(signal-risks-before-risky-steps)"]
    s7["Propose cards from files<br/>(propose-cards-from-files)"]
    s8["Choose a model for each tier<br/>(choose-a-model-for-each-tier)"]
    s9["Call a vendor's model<br/>(call-a-vendors-model)"]
    s4 --> s6
    s5 --> s1
    s7 --> s0
    s8 --> s6
    s9 --> s2
    s9 --> s3
    s9 --> s5
    s9 --> s6
```

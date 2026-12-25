These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Request and Decision Routing

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    accTitle: How the solutions of Request and Decision Routing connect
    accDescr: 2 solutions and 1 arrow. Each arrow runs from a solution to one that uses what it gives. The list below the diagram says the same in words.
    s0["Put each request with its fitting representative<br/>(quest-representatives)"]
    s1["Send a decision to the person it belongs to<br/>(quest-decision-requests)"]
    s1 -->|"decision_request"| s0
```

The same in words:

- Send a decision to the person it belongs to gives decision request to Put each request with its fitting representative

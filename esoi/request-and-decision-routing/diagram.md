These are ESOI specifications rendered as a diagram (evolvable structure that optimizes intent). This page is generated from the solutions' outputs and the implementations' `uses_solution_ids` by `esoi diagram`; edit those specifications, not this page.

# Solution diagram: Request and Decision Routing

Each arrow points to a solution that uses the outputs of the one it comes from, and its label names those outputs.

```mermaid
flowchart LR
    s0["Put each request with its fitting representative<br/>(quest-representatives)"]
    s1["Send a decision to the person it belongs to<br/>(quest-decision-requests)"]
    s1 -->|"decision_request"| s0
```

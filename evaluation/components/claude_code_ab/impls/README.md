# Arms in impls

*ESOI arms kept in `evaluation/components/claude_code_ab/impls`, generated from the records of the intents that own them by `esoi readmes`. Edit those records, not this page.*

| Implementation | Handle | Code | Selected |
|---|---|---|---|
| Agent without hint | `retrieve-context-within-a-token-budget:cold_claude` | [`evaluation/components/claude_code_ab/impls/cold_claude.py`](cold_claude.py) |  |
| Offline warm-hint builder | `retrieve-context-within-a-token-budget:idf_hint` | [`evaluation/components/claude_code_ab/impls/idf_hint.py`](idf_hint.py) |  |
| Agent with hint | `retrieve-context-within-a-token-budget:warm_claude` | [`evaluation/components/claude_code_ab/impls/warm_claude.py`](warm_claude.py) |  |

## Where to go next

- Owning intent: [Selecting the context a planner reads](../../../../quest_ai_runner/intelligence/subconscious/context_retriever/README.md)
- Repository: [top README](../../../../README.md)

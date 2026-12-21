# Arms in impls

*ESOI arms kept in `evaluation/components/context_selection/impls`, generated from the records of the intents that own them by `esoi readmes`. Edit those records, not this page.*

| Implementation | Handle | Code | Selected |
|---|---|---|---|
| Hybrid that returns nothing when the corpus does not answer (hub) | `retrieve-context-within-a-token-budget:hub_abstaining_hybrid` | [`evaluation/components/context_selection/impls/hub_abstaining_hybrid.py`](hub_abstaining_hybrid.py) |  |
| Learned reranker that returns nothing when the corpus does not answer (hub) | `retrieve-context-within-a-token-budget:hub_abstaining_learned` | [`evaluation/components/context_selection/impls/hub_abstaining_learned.py`](hub_abstaining_learned.py) |  |
| BM25 over unit bodies (hub) | `retrieve-context-within-a-token-budget:hub_bm25_body` | [`evaluation/components/context_selection/impls/hub_bm25_body.py`](hub_bm25_body.py) |  |
| Fielded BM25 over title, path and body (hub) | `retrieve-context-within-a-token-budget:hub_bm25_fielded` | [`evaluation/components/context_selection/impls/hub_bm25_fielded.py`](hub_bm25_fielded.py) |  |
| BM25 over whole files (hub) | `retrieve-context-within-a-token-budget:hub_bm25_whole_files` | [`evaluation/components/context_selection/impls/hub_bm25_whole_files.py`](hub_bm25_whole_files.py) |  |
| Dense retrieval with the local bge-small embedder (hub) | `retrieve-context-within-a-token-budget:hub_dense_bge_small` | [`evaluation/components/context_selection/impls/hub_dense_bge_small.py`](hub_dense_bge_small.py) |  |
| Feature rerank without link and co-change priors (hub) | `retrieve-context-within-a-token-budget:hub_feature_rerank_no_priors` | [`evaluation/components/context_selection/impls/hub_feature_rerank_no_priors.py`](hub_feature_rerank_no_priors.py) |  |
| One card per folder, from the hub's card helpers | `retrieve-context-within-a-token-budget:hub_folder_cards` | [`evaluation/components/context_selection/impls/hub_folder_cards.py`](hub_folder_cards.py) |  |
| BM25 and dense fused by reciprocal rank (hub) | `retrieve-context-within-a-token-budget:hub_hybrid_rrf` | [`evaluation/components/context_selection/impls/hub_hybrid_rrf.py`](hub_hybrid_rrf.py) |  |
| Hybrid reranked by a model trained on past commits (repository) or on earlier private cases (hub) | `retrieve-context-within-a-token-budget:hub_learned_rerank` | [`evaluation/components/context_selection/impls/hub_learned_rerank.py`](hub_learned_rerank.py) |  |
| Latent semantic indexing (hub) | `retrieve-context-within-a-token-budget:hub_lsi` | [`evaluation/components/context_selection/impls/hub_lsi.py`](hub_lsi.py) |  |
| The hub's per-file card arm | `retrieve-context-within-a-token-budget:hub_per_file_symbols` | [`evaluation/components/context_selection/impls/hub_per_file_symbols.py`](hub_per_file_symbols.py) |  |
| Keyword plus vector fusion (measured live class) | `retrieve-context-within-a-token-budget:hybrid_union` | [`evaluation/components/context_selection/impls/hybrid_union.py`](hybrid_union.py) |  |
| Field-weighted keyword arm | `retrieve-context-within-a-token-budget:idf_docstrings` | [`evaluation/components/context_selection/impls/idf_docstrings.py`](idf_docstrings.py) |  |
| Docstring ablation of the keyword arm | `retrieve-context-within-a-token-budget:idf_paths_only` | [`evaluation/components/context_selection/impls/idf_paths_only.py`](idf_paths_only.py) |  |
| Plain cosine semantic baseline | `retrieve-context-within-a-token-budget:vector_bge_small` | [`evaluation/components/context_selection/impls/vector_bge_small.py`](vector_bge_small.py) |  |

## Where to go next

- Owning intent: [Selecting the context a planner reads](../../../../quest_ai_runner/intelligence/subconscious/context_retriever/README.md)
- Repository: [top README](../../../../README.md)

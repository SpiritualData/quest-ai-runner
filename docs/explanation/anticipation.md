# The anticipation engine

> Note (2026-12): since the old request loop was removed, no turn calls the anticipation engine.

> Status: **opt-in, off by default** (`OrchestratorConfig.anticipation_enabled = False`). With the
> flag off, or no `Anticipator` wired, a run is byte-for-byte identical to today's behavior: zero
> anticipation calls, zero background threads, zero store files touched. The optional LLM refresh
> (below) is a SECOND, separately-gated flag (`anticipation_llm_enabled` / `QAR_ANTICIPATION_LLM`),
> also off by default; with it off the engine is fully model-free even when anticipation itself is on.

## The idea

The assistant should feel like it already knows what's coming. `core/anticipation.py` learns
recurring **ask patterns** (what gets asked, at what time of day, on what day of the week) and
uses them to predict the user's likely next ask *before* they type it. When a prediction is live,
its context is precomputed in the background, so if the real ask matches, the turn is seeded with
a cheap, already-assembled bundle instead of starting cold.

This is pattern-based, not model-based, at its core: **no LLM calls happen in the learning/matching
engine itself**. Learning is pure keyword/time-signature matching plus a simple online weight
update, so it's cheap enough to run on every turn and safe enough to never be the reason a turn is
slow or wrong. The only place a model is ever optionally consulted is the display-text refresh
described below, and it is capped at one call per turn.

## v2: durable patterns, read-time chips

The chips shown to the user are **recomputed from the durable pattern store on every read**, not
tied to a short-lived planned prediction:

- **Patterns are the durable store.** A learned pattern persists until it's pruned by miss-decay
  (`PRUNE_WEIGHT`), 30-day inactivity (`PRUNE_AGE_DAYS`), or the per-scope cap
  (`MAX_PATTERNS_PER_SCOPE`). Nothing else expires a pattern: a user who returns next week or next
  month still has every pattern they built.
- **Chips are recomputed from patterns on every read.** `chips_for_now(patterns, now, recent_texts)`
  (module-level, pure) and `Anticipator.chips_for_now(scope_keys, recent_texts, now)` (the store-backed
  entry point) rank the stored patterns against the CURRENT moment's time signature (hour bucket +
  day of week), softly biased by `recent_texts` as a topic seed, and return the top `K` as chips.
  This depends only on the patterns, never on a stored live prediction or its TTL: a pattern
  learned days ago at this hour/weekday surfaces a chip now, with zero replanning.
- **Stored predictions are precompute SLOTS, not chip visibility.** `plan_next` still generates and
  persists live `Prediction`s at turn end and, when an assembler is wired, precomputes each one's
  context bundle. `PREDICTION_TTL_SECONDS` (4 hours) now only bounds how long that precomputed
  BUNDLE stays trusted: it no longer gates whether a chip shows.
- **Exact-id serve.** Each chip `chips_for_now` returns carries a STABLE id, `chip_id(scope, text)`.
  A client can send that id back on the next ask: `Anticipator.observe(actual_text, scope_keys,
  anticipated_id=chip_id)` serves that exact slot's precomputed bundle directly, bypassing keyword
  matching. This matters once a chip's `display_text` (below) can diverge from its `canonical_text`
  enough that keyword matching against the tapped chip's wording would miss the stored slot; the id
  also matches a `plan_next`-stored prediction's own id, so either kind of id round-trips. The
  outcome is still scored and logged for learning either way; keyword matching remains the fallback
  for a typed ask with no id.
- **Display vs canonical text.** A `Pattern`/`Prediction` may carry a `display_text`: a refined,
  natural-language rewording of the raw `canonical_text`/`text` used for display on a chip.
  `canonical_text`/`text` is the scoring and pattern-linkage key and is NEVER rewritten; a chip
  renders `display_text` when set, else falls back to the canonical text.

## The optional one-LLM-call-per-turn refresh

With no `refiner` wired (the default, `QAR_ANTICIPATION_LLM=0`), `Anticipator.refresh` is a no-op
and the engine stays fully model-free. When enabled, `resolve_anticipator` wires a refiner built
from `cfg.model_provider` at the `"balanced"` tier; `Orchestrator` calls
`anticipator.refresh(keys, recent_texts, now=...)` once per turn, inside the SAME single-flight
background thread as `learn`/`plan_next` (so it never blocks the answer and never runs more than
one refresh concurrently). One batched call takes every currently-planned prediction's canonical
text plus the last few conversation messages and returns, per candidate: a refined `display_text`
(or empty to keep the raw text) and a `drop` flag (for asks the conversation just answered or
obsoleted), plus up to `MAX_FOLLOWUPS` (2) brand-new follow-up predictions guessed from the
conversation. `apply_refresh` (pure) applies the result: the refined `display_text` is stamped onto
BOTH the matching stored pattern (so a later read-time chip keeps the refinement) and the matching
planned prediction; dropped predictions are removed for this round only (their source pattern is
untouched and can recur later); follow-ups are stored as new `source="followup"` predictions that
create no pattern. `build_refresh_prompt` + `parse_refresh_response` + `REFRESH_SYSTEM_PROMPT` are
generic and reusable; a consumer with a centralized prompt store (e.g. quest-backend) can supply
its own prompt string and still reuse `parse_refresh_response` + `apply_refresh`. A refiner failure
(exception, unparseable response) is swallowed and leaves the planned predictions exactly as
`plan_next` left them.

## The objective function and online learning

A prediction's quality is defined by exactly one number, `score_outcome(predicted_text,
actual_text)`: the keyword-set **similarity** between what was predicted and what was actually
asked next, in `[0, 1]`. `similarity` is `0.5 * Jaccard + 0.5 * containment-of-the-smaller-set`:
Jaccard alone punishes a short ask fully contained in a longer one; containment alone rewards tiny
overlaps in huge sets; the blend does neither.

That single score drives everything, so online learning optimizes exactly what gets measured:

- **Serving.** A live prediction is only ever served as a hint when its score against the actual
  message clears `MATCH_SERVE` (0.45). Below that, the prediction still gets scored: a miss is a
  learning signal, never user-visible breakage.
- **Logging.** Every live prediction's outcome (hit or miss) is appended to
  `predictions/prediction_log.jsonl`, so hit rate and mean score are measurable offline from the
  file alone, no code required.
- **The EMA weight update.** Each learned pattern keeps one number, its `weight`, updated online via
  `update_weight`: `w <- w + ALPHA * (score - w)` (`ALPHA = 0.3`). A pattern whose predictions keep
  scoring well drifts geometrically toward 1.0; one that keeps missing decays toward 0.0 and is
  eventually pruned (`PRUNE_WEIGHT = 0.05`), or once unseen for `PRUNE_AGE_DAYS` (30). A brand-new
  pattern starts at `CONF_FLOOR` (0.35): confident enough to predict immediately, but one bad miss
  drops it below the floor until it recurs.

The two turn-boundary operations:

- **`reinforce_or_create`** (turn end, via `Anticipator.learn`) folds the turn's actual ask into the
  scope's pattern set. If an existing pattern's keywords are at least `SIM_REINFORCE` (0.55) similar,
  it's REINFORCED (hit counted, weight EMA-updated with score 1.0, since the ask recurring is the
  strongest evidence the pattern is real, and time signature and keyword profile updated to the
  latest occurrence). Otherwise a NEW pattern is created at `CONF_FLOOR`. The set is then pruned
  (weight floor, age) and capped (`MAX_PATTERNS_PER_SCOPE = 500`, lowest weight/oldest dropped
  first): the pattern just absorbed is never itself pruned by that same pass.
- **`generate_predictions`** (turn end, via `Anticipator.plan_next`) ranks the scope's patterns by
  `rank_patterns`: `time_proximity * keyword_factor * weight`. `time_proximity` measures how close a
  pattern's hour-bucket/day-of-week signature is to now; `keyword_factor` is a floored blend
  (`0.5 + 0.5 * similarity`, or `1.0` with no topic keywords at all) so a reliably time-based
  pattern (the every-morning ask) is damped, never zeroed, by unrelated recent chatter. Patterns
  whose score clears `CONF_FLOOR` become live `Prediction`s (deduped by canonical text, capped at
  `K = 3` per scope), each with a `PREDICTION_TTL_SECONDS` (4 hours) expiry on its precomputed
  bundle only, as covered above, this TTL no longer gates chip visibility; `chips_for_now` reruns
  this same ranking read-time against the CURRENT moment, independent of any stored live
  prediction's age. `generate_predictions` is also what `chips_for_now` calls under the hood (with
  an empty ask text, so the ranking is driven by time signature + weight, softly topic-seeded by
  `recent_texts`).

## Scope keys

Patterns and predictions are stored **per scope key**, the same vocabulary `core.recent_context`
uses: `conv:<conv_id>`, `quest:<quest_id>`, and always `"global"`. `Orchestrator._anticipation_scope_keys`
builds the list narrowest-first (conv, then quest, then global) from the turn's `context_meta`;
`Anticipator.observe` consults them in that order, so on a score tie the narrower scope wins. A
consumer that never passes `conv_id`/`quest_id` still gets cross-conversation learning for free via
the always-present `"global"` scope.

## Cross-quest scope-tag fence

The `"global"` scope is in scope on EVERY turn, regardless of which quest is active, so a bundle
precomputed while quest X is active and stored under `"global"` would otherwise be servable to a
later turn scoped to a completely different quest Y (keyword matching alone has no notion of "this
prediction is ABOUT quest X"). `core.anticipation` closes this the same way `core.recent_context`
closes the identical problem for its own warm store, via the shared `core.scope_tags` predicate:

- `Anticipator.plan_next(scope_keys, ...)` computes `turn_tags = scope_tags_from_keys(scope_keys)`
  (the quest-kind keys among `scope_keys`, e.g. `["conv:a", "quest:x", "global"]` → `["quest:x"]`)
  once per call, and stamps it onto `Prediction.scope_tags` for every prediction planned that call,
  in every scope file it writes to.
- `Anticipator.observe(actual_text, scope_keys, ...)` computes the requesting turn's own
  `turn_tags` and only matches/serves/scores predictions whose `scope_tags` pass
  `scope_tags_allow(pred.scope_tags, turn_tags)`. A fenced prediction (tagged for a different
  quest) is invisible to this turn: not matched, not served (even via an exact `anticipated_id`
  tap), not scored/logged, and its source pattern's EMA weight is untouched. It is left otherwise
  unmodified (it still belongs to its own quest's later turn); the scope's live prediction set is
  still cleared at the end of the turn regardless, since `plan_next` replaces it wholesale anyway.
- `Anticipator.chips_for_now` and `Anticipator.refresh` apply the same fence to whichever
  predictions they consult, for consistency.
- A prediction with no `scope_tags` (legacy data, or planned with no quest key in scope at all)
  stays visible everywhere -- untagged is never hidden, per the shared fence rule -- so a consumer
  with no quest concept sees byte-for-byte the same behavior as before this fence existed.

The precompute call itself threads `turn_tags` through the assembler via
`assemble_with_scope_tags(assembler, text, scope_tags)`, which calls
`assembler.assemble(text, meta={"scope_tags": scope_tags})` when there are tags to pass and falls
back to the plain positional `assembler.assemble(text)` call for an assembler whose `assemble`
does not accept a `meta` keyword at all, or when there are no tags to pass. Any consumer
precomputing bundles outside the `Anticipator` class (e.g. a consumer's own chip-precompute path,
see quest-backend's `precompute_chip_bundles`) should reuse this same helper rather than
re-deriving the fallback.

## File layout

`FilePredictionStore` (rooted at `context_cards_dir`, same root the card/recent-context stores use)
writes under `<root>/predictions/`:

```
predictions/
  <sha1(scope_key)[:16]>.json   # {"patterns": [...], "predictions": [...]}
  prediction_log.jsonl          # one JSON object per outcome, append-only
```

Each scope's JSON file holds its learned `patterns` and its current live `predictions`; each
prediction record optionally carries a `context_view` sidecar (the precomputed bundle text, kept
out of the shared `Prediction` dataclass on purpose: it's a runner-lane persistence detail, not
part of the reusable contract). Every store method is best-effort: a missing or corrupt file
returns `[]`/`""` rather than raising, and writes are atomic (tempfile + `os.replace`, the same
convention `adapters.card_repository` uses).

## The never-break-a-turn guarantee

Every method on `Anticipator` and `FilePredictionStore` is wrapped so a failure degrades silently
to the normal path: a prediction miss, a corrupt file, an assembler exception, all just mean *no
anticipated context this turn*, never a broken one:

- **Off means inert.** With `anticipation_enabled = False` (the default), the orchestrator's
  anticipation blocks are skipped entirely: no `observe()` call, no background thread, no file
  under `predictions/` is ever created.
- **Serving can only save work, never cost it.** The `--- ANTICIPATED CONTEXT` block is prepended
  as a hint; the turn's normal context assembly still runs in full and still leads. A served
  prediction is a discardable shortcut, never a substitute for grounding.
- **Learning is fully backgrounded.** `Anticipator.learn` + `plan_next` run on a daemon thread
  registered the same way background context-index threads are (`config._register_index_thread`),
  so `config.shutdown_background_index()` closes and joins it; the returned answer never waits on
  learning.
- **A failed precompute is just no bundle.** If the wired `ContextAssembler`'s `assemble()` raises
  for a predicted ask, `plan_next` logs it and moves on: the prediction still exists, it just
  carries no `context_view`.
- **Concurrency is last-writer-wins, by design.** Scope files are read-modify-written without a
  lock; the atomic `os.replace` prevents *corruption*, not *lost updates*. Two concurrent turns
  touching the same scope (the always-present `global` scope, most likely) can silently clobber
  each other's pattern update, an acceptable loss for a best-effort learning signal that will be
  re-observed on the next recurrence. Turn-end learn/plan is also **single-flight per
  orchestrator**: while one turn's background thread is still running, the next turn's kickoff is
  skipped (dropped, not queued), so fast turns can't pile up threads racing the assembler. A
  consumer with real write concurrency (e.g. a multi-worker service) should back its store with
  storage whose per-scope update is atomic at the document level rather than reusing the file
  store.
- **The outcome log grows unbounded.** `prediction_log.jsonl` is append-only with no rotation;
  it's an offline metrics record, so rotate or truncate it externally if a long-running
  deployment cares.

## Enabling it

```bash
QAR_ANTICIPATION=1       # opt in the engine itself (off by default); read in cli.py's _config_from_env
QAR_ANTICIPATION_LLM=1   # ALSO opt in the optional one-call-per-turn display-text refresh (off by
                          # default, and inert unless QAR_ANTICIPATION is also on)
```

Or from config directly:

```python
from quest_ai_runner.body.configuration.config import RunnerConfig
from quest_ai_runner.body.configuration.services import wire_services

cfg = RunnerConfig(...)
cfg.orchestrator.anticipation_enabled = True
cfg.orchestrator.anticipation_llm_enabled = True   # optional; leave False to stay fully model-free
services = wire_services(cfg)   # resolve_anticipator wires a FilePredictionStore-backed
                                  # Anticipator over the same context_cards_dir the card store uses,
                                  # plus a refiner built from cfg.model_provider when the LLM flag is on
```

`resolve_anticipator(cfg, context_assembler=...)` builds the `Anticipator` over whatever
`ContextAssembler` `wire_services` already resolved (so it's never constructed twice):
that's what powers per-prediction precompute; passing `None` still works, predictions then just
carry no precomputed bundle.

## Reusing the pure functions with your own storage

The learning algorithm lives once, as pure functions with no file I/O and no REQUIRED LLM I/O:
`extract_features`, `similarity`, `score_outcome`, `update_weight`, `reinforce_or_create`,
`rank_patterns`, `generate_predictions`, `match_actual`, `chip_id`, `chips_for_now`. A consumer
with its own persistence (an async database, a distributed cache) reuses these directly instead of
porting a duplicate implementation: read/write `Pattern`/`Prediction` dataclasses from your own
store, call the same functions, and the online-learning contract (the EMA formula, the pruning
thresholds, the objective function) stays identical everywhere the module is used.
`FilePredictionStore` + `Anticipator` are just the runner lane's own wrapper of that same core.

The optional refresh's application step is pure too: `apply_refresh` (never touches storage) and
`parse_refresh_response` (never calls a model) are shared by any consumer that wires its own
`refiner` callable into `Anticipator(..., refiner=...)` or reimplements `Anticipator.refresh`'s
loop over its own store; only `build_refresh_prompt` + `REFRESH_SYSTEM_PROMPT` are optional to
reuse (a consumer with a centralized prompt store can substitute its own prompt).

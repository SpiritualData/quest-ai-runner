# Incoming items: seen per reader, applied per item

What arrives on a quest between runs (a person's note or emailed reply, an answer to an ask, an insight, a failed task, a
file a person changed under `human_context/`) reaches every autopilot and delegated task on that quest without any line in
its standing instructions. The general rule is the hub's `INCOMING_ITEMS_STANDARD`
(`hubofhubs/intelligence/proactivity/standing_work.py`, exported from `hubofhubs.api`); this page is how QAR implements it.

## The loop

1. **Collect.** `UpdateEngine.collect(card, consumer=<autopilot id>)` (`body/intake_sources/context_updates.py`) runs every
   source in `DEFAULT_ALWAYS` plus what the card names. Each item becomes a numbered ref (`[U1]`). Sources on by default:
   reflections, insights, quest notes, goal updates, quest events, decisions (answered asks), quest collections,
   folder files (`human_context/`, not `from_quest/`) and failed tasks (`context_sources_tasks.py`). A new item of any source except failed tasks also wakes a reactive autopilot (`quest_schedule.activity_rows`); a failure does not, or a reactive pass whose run failed would wake itself in a loop.
2. **Hand over.** The brief carries the refs (inline, or an index into `CONTEXT_UPDATES.md` when the quest has a folder)
   and the receipt gate (`usage_receipt_gate`), which now also carries the hub standard and the write-back rule.
3. **Account.** The run ends with one line per ref: a disposition from the fixed list (`feedback_ledger.DISPOSITIONS`)
   and a few words.
4. **Record seen** (per reader). Watermarks per (quest, consumer, source) move only when the run is reported `done`
   (`UpdateEngine.settle`). A failed run keeps its news.
5. **Record applied** (per item, in Quest). `executor_reporting._record_dispositions` folds the receipt into the runner's
   feedback ledger and then calls `context_update_writeback.write_back`, which records each item where it lives:

| Source | Disposition that writes | What Quest records |
|---|---|---|
| insights | `done` only | `acted_on` ticked, the run's words as Action Taken, in the entry's own collection (a teammate's capture on a shared quest stays in theirs) |
| decisions | `done`, `noted`, `declined`, only for asks Quest lists as waiting for the AI | the answered ask is marked acted on, with the task id |
| quest notes | `done`, `partial`, `blocked`, `declined`, `noted`, `standing` (first one on the line) | the note's ask in the asks ledger (`done` lands as awaiting acceptance; a person's own state wins) |

Every other disposition leaves the item open, which is what keeps it in front of the person: an unticked insight is what
the period review suggests to them. A source with no place in Quest for "applied" (a reflection, a habit log, a changed
file, a failed task) has no writer: being handed over once per reader is all that happens to it.

## Scale

* **Nothing is dropped for room.** The bundle cap (`MAX_UPDATES`, 20) keeps the newest. A source with dated items left
  out now advances its watermark only to just before the oldest of them, and remembers the ids it did hand over past that
  point (snapshot `_delivered_past_watermark`), so the next run gets the rest and nothing twice. The brief says how many wait.
* **Each autopilot drains its own queue**, because watermarks are per consumer. What one autopilot applies is recorded on
  the item, so the next reader of an insight or answered ask no longer sees it at all (both reads filter on Quest's own
  applied state); a quest note keeps coming back as "still owed" from the ledger until its state closes it.

## Where the state lives, and why

* Applied: in Quest, on the item (insight entry, decision, asks ledger). That is what the person, the period review and
  every other autopilot read, so it is the one that must be shared.
* Seen: the watermark file beside the runner's state (`*_context_watermarks.json`, staged advances in `*_pending.json`).
  It is a per-reader read cursor, not a record anyone else consults; it lives with the reader that owns it.

## Adding a channel

Write a `ContextSource` (`collect(request) -> [ContextUpdate]`), add it to `_builtin_sources` and, if every quest should
get it, to `DEFAULT_ALWAYS`. If Quest has a place to record "applied" for it, add one writer to
`context_update_writeback.WRITERS`. No instruction text changes anywhere.

## The folder copy

`sync-quest-folder` pulls the quest's insights into `human_context/from_quest/<date>-insight_<id>.md` beside the notes
(`quest_folder_zones.capture_quest_insights`): the capture verbatim, with `acted_on` and `action_taken` in the header,
refreshed on each pull. The AI marks one acted on in Quest (the receipt, or the `mark_insight_acted_on` tool), never by
editing the file.

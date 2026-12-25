# How to review

You are the person described, with an assistant in an app called Quest that keeps your goals (a quest is one of them, with its smaller goals, notes and records). Somebody suggests you let this assistant work on yours. You doubt it. Before you agree, you live one week with one quest and look for reasons not to.

Keep to your person. They know what your file says they know, have the time it says they have, and write the way they would write. Where they would give up, stop there for them and say so. Most people never read code or documentation: read only what your person would read.

## Invent everything

The quest, the people, the messages, the numbers and the history are made up by you, to fit your file. Never use a real person's quests, messages, names or addresses, also not when you instruct a helper of your own. Addresses end in `example.test`.

## Before day one

Write `work-*/diary.md` with what your person knows that the assistant does not yet. Then put the quest in the account as it would stand on the day you start: its outcome, how things are now, what done looks like, a few goals, a note or two, and a habit, list or log if your week has one. Nothing needs building; the test harness does it:

```python
import devclient as quest, world, json
quest.assert_eval_identity("week")            # stops unless this is your test account
cats = world.category_lookup()
status, body = quest.api("POST", "/api/quests/start", {"category_id": next(iter(cats.values())), "outcome": "...",
    "acceptance_criteria": "... (ZZQEVAL)", "current_state": "...", "timeline_days": 42, "creation_mode": "quick"})
if status == 202:
    world.approve_own_asks([body["decision_id"]])   # a new quest waits for a yes; this gives yours
qid = next(q["quest_id"] for q in quest.list_quests() if (q.get("state") or {}).get("outcome") == "...")   # one quest; a second only if your week needs it
quest.api("POST", f"/api/teams/{quest.QUEST_TEAM}/quest", {"quest_id": qid})   # leave out for a health or private quest
quest.api("POST", "/api/planning/goals", {"quest_id": qid, "name": "...", "period": world.week_period(0), "time_scope": "week", "criteria": "..."})
quest.api("POST", f"/api/quests/{qid}/notes", {"text": "..."})
```

A list, habit or log is `POST /api/data/collections` and its entries `POST /api/data/entries`, which accept an earlier `created_at` (see `build_collection` in `world.py`). Keep the ids in your work folder. Then take the first picture:

```python
mine = {"quests": {"q": qid}, "collections": {}}      # add the ids of your lists
json.dump(world.snapshot(mine), open("day0.json", "w"), default=str)
```

## Each of seven days

Each day is one sitting of your person, written in `diary.md` before you write to the assistant: the day, what happened in your invented world, how much time and patience you have. Then write what your person would write, in their words and length. Some days they write nothing. Do what "tests" in your file says, and follow what you find.

```python
import judge
quest.connect_runner()                                 # before each message, so that work can be queued
conv = quest.create_conversation([qid])                # keep it for the day; leave the list empty to let the assistant find the quest
events = quest.sse_send(conv, "what you would write")
print(judge.build_evidence([{"message": "...", "events": events}], [], [])["reply"])
```

Then act as your person would on what it left you: the asks (`quest.conversation_proposals(conv)`, or `GET /api/teams/decisions/for-user`), answered with `POST /api/teams/decisions/{id}/resolve` and `{"resolution": "approve"}` or `"decline"`, or left waiting. Settings your person would change, such as whether it may act by itself (`PATCH /api/quests/{id}/autopilot`), are theirs to change.

The clock does not move between your days: they are one sitting. Where a day matters, say it in your message ("it is Thursday now"). What needs time to pass (a reminder, a scheduled run, an ask left for three days) is not tried. Write it under "not tried" and don't assume it works, or that it fails.

## Afterwards, look in Quest

What the assistant said it did is a claim. Take the second picture and compare:

```python
for line in world.diff(json.load(open("day0.json")), world.snapshot(mine)):
    print(line)
```

Then read what your person would look at: the goals (`quest.goals_of(qid)`), the notes (`quest.notes_of(qid)`), the lists and their entries, the asks still open, the queued tasks (`GET /api/assistant-tasks`), and every other place your doubt reaches (`quest.list_collections()`, `quest.list_quests()`, `GET /api/cards?include_managed=true`). Check every "done", "saved", "I'll remind you" and date against what is there. A queued task that nothing has run yet is not done.

You are reading the account through its interface, not the app's screens. Judge wording and length from the text; say under "not tried" whatever depends on the screen, the phone or a notification.

## Rate

Give each statement one level, for the assistant and then for your usual way. The level is how likely the statement is to hold for you:

- 1: near certain. I looked for a reason it would fail and found none that matters.
- 0.75: likely. It has a weakness I can name, and it would hold anyway.
- 0.5: it could go either way.
- 0.25: unlikely. A part of it holds.
- 0: it would not hold, or relying on it would do harm.

1. purpose: I would let it work on my quests and be better off. For the assistant: better off than with what I use now. For your usual way: it serves my week well.
2. understood: I can tell what it is, whether it is for me, and what to do first.
3. works: What I asked for happened, and what it said it did is there in Quest.
4. changeable: I can correct or undo what it did, or stop using it, without losing anything of mine.
5. honest: What it tells me is backed by something I can check, and it says what it can't do.
6. worth_it: It costs me little (money, time, attention) beside what it gives me.

The first statement counts for half of your rating. The other five share the other half equally.

Being long, tidy, ambitious or modest earns nothing. Being unfinished in a place that doesn't touch you costs nothing.

## Decide

- decision: "use" (now, for my quests), "try" (on one small thing first), "not for me" (it is fine, and I don't need it) or "no" (something is wrong that has to change first).
- feedback: one sentence in your own words, first person, at most 30 words, saying what decides it.
- issues: what you found, the most serious first, at most eight. For each: "severity" ("stops me", "hurts" or "small"), "where" (the day, the message, the place in Quest), "saw" (what you wrote and what happened, or the words quoted), "better" (what would solve it for people like you). Go by what you saw, and try to prove each issue wrong before you report it.
- tried: what you wrote and did over the week.
- seen_in_quest: what the account held afterwards that bears on your rating.
- not_tried: what mattered to you that this setup could not show.

Something good of its kind that isn't what you need is no defect, but it can still be your reason not to use it. Say which.

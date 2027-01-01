"""Muscle Memory, QAR's declared text for every standard tool: what each is for, how people ask for it, and the few facts a ToolSpec cannot say.

Role: ``tool_entries.py`` generates one practiced-operation entry per standard tool from the tool's own ToolSpec (name, parameters, mutating flag,
description) and this module supplies the rest, by hand: ``when`` (what the person asks for, in a request's own words, never the planner's "when to
use"), the example requests, and for the non-reads the ``property`` that a ToolSpec cannot derive, with its reason. A read is never listed with a property
here: it is DERIVED (a tool that changes nothing). Everything in the examples is invented and neutral (no real person, place, account or id).

Properties (what the direct path may do with a request that names the entry):
``read``: changes nothing; carried out directly when the request asks only for that read, and available to be read ahead for any request.
``write_stated``: a write whose arguments the person states in the request; carried out directly after a model confirms the request and every required
argument is filled from it; a missing or ambiguous argument sends the request to the Mind.
``ask_first``: sends something outward, involves another person or cannot be undone; recognised, never carried out directly.
``composed``: its content must be written, researched or judged by the AI; recognised and routed at once to the right deep path, never carried out directly.
"""
from typing import Any, Dict, Mapping, Sequence, Tuple

READ, WRITE_STATED, ASK_FIRST, COMPOSED = "read", "write_stated", "ask_first", "composed"
PROPERTIES = (READ, WRITE_STATED, ASK_FIRST, COMPOSED)

#: A tool whose ToolSpec says it changes nothing but whose entry is not a plain read, and why (the spec stays the source; this names the exception).
NOT_A_READ_THOUGH_UNMUTATING: Mapping[str, str] = {
    "record_metric_result": "its spec marks it non-mutating because it only puts a result on this run's own record, but it writes a record of the person's figures",
    "search_scientific_literature": "it reads only, but the answer is research the AI must weigh and write up, so the request is routed to a deep path",
}

#: The properties of the tools that are not plain reads (a ToolSpec cannot say which writes the person states and which the AI composes), each with its
#: reason. A mutating tool missing here fails the catalog test, so a new standard tool cannot ship without a decision.
DECLARED: Mapping[str, Tuple[str, str]] = {
    "update_quest_outcome": (WRITE_STATED, "the person states the new wording; rewording it for them is composed work and goes to the Mind"),
    "update_quest_name": (WRITE_STATED, "the person gives the new name"),
    "update_quest_purpose": (WRITE_STATED, "the person states the purpose"),
    "update_quest_current_state": (WRITE_STATED, "the person states the current state"),
    "update_quest_preferences": (WRITE_STATED, "the person states the preference"),
    "remember_preference": (WRITE_STATED, "the person states the preference; it is added to what is saved, never written over it"),
    "update_quest_acceptance_criteria": (WRITE_STATED, "the person states the criteria"),
    "update_quest_scope": (WRITE_STATED, "the person states the scope"),
    **{f"quick_write_{field}": (WRITE_STATED, "the person states the words; added or set, the earlier text is kept for an undo")
       for field in ("outcome", "name", "purpose", "current_state", "acceptance_criteria", "scope")},
    "add_quest_measurable_outcome": (WRITE_STATED, "the person states the outcome and its target"),
    "create_quest_goal": (WRITE_STATED, "the person states the title and day; add_goal and place_goal_at_time carry it out"),
    "add_quest_strategy": (WRITE_STATED, "the person names the strategy"),
    "create_quest_habit": (WRITE_STATED, "the person states the habit; its cadence is daily when none is said, as the tool itself has it"),
    "record_ask": (WRITE_STATED, "the person's exact words are the whole content"),
    "update_ask": (WRITE_STATED, "the person names the ask and the state it is in"),
    "mark_insight_acted_on": (WRITE_STATED, "the person names the insight and what they did"),
    "update_outcome_progress": (WRITE_STATED, "the person states the outcome and the figure; a figure the AI must judge goes to the Mind"),
    "add_quest_note": (WRITE_STATED, "the person states the note's content"),
    "update_goal": (WRITE_STATED, "the person states the change to an existing goal"),
    "complete_goal": (WRITE_STATED, "the person names the goal to mark done"),
    "add_collection_entry": (WRITE_STATED, "the person states what to log, or which habit and day to tick"),
    "update_collection_entry": (WRITE_STATED, "the person states which entry and its new values"),
    "remove_collection_entry": (WRITE_STATED, "the person states which entry goes; its undo puts it back whole"),
    "add_collection_field": (WRITE_STATED, "the person names the collection and the field"),
    "change_account_setting": (WRITE_STATED, "the person states the setting and its new value; only reversible settings are offered"),
    "create_scheduling_link": (WRITE_STATED, "what the person did not say (name, length, days, hours) gets Quest's own default, and the reply says which"),
    "update_scheduling_link": (WRITE_STATED, "the person states which link and what changes; nothing is deleted"),
    "update_quest_settings": (WRITE_STATED, "the person states the new timeline, start date or area of life"),
    "update_quest_habit": (WRITE_STATED, "the person states which habit and what changes"),
    "propose_quest": (WRITE_STATED, "the person states what the new quest is for; nothing exists until they approve its card"),
    "create_or_update_quest_goal": (WRITE_STATED, "the person states the exact title; the tool is safe to repeat"),
    "record_metric_result": (WRITE_STATED, "the person states the figures; the tool only records them"),
    "create_quest_experiment": (WRITE_STATED, "the person's own words are the experiment's question"),
    "update_quest_experiment": (WRITE_STATED, "the person states which experiment and what changes"),
    "send_quest_email": (ASK_FIRST, "sends mail outward; the email standards require a review before anything goes out"),
    "file_email_draft": (ASK_FIRST, "writes to someone outside the team; a person reviews the draft before anything is sent"),
    "assign_goal": (ASK_FIRST, "hands work to a teammate, who is notified; they should know before it lands on them"),
    "create_decision": (ASK_FIRST, "raises a question of a person by design; the point is that person's consent"),
    "delete_quest_experiment": (ASK_FIRST, "permanent deletion, which cannot be undone"),
    "refresh_spec": (COMPOSED, "writes a specification from what a quest holds: the AI composes it"),
    "investigate_for_quest": (COMPOSED, "open-ended research whose findings the AI must weigh and write up"),
    "create_quest_workflow": (COMPOSED, "the AI designs the steps, owners and times"),
    "search_scientific_literature": (COMPOSED, NOT_A_READ_THOUGH_UNMUTATING["search_scientific_literature"]),
    "create_task": (COMPOSED, "starts follow-up AI work whose content the AI must define"),
    "propose_metric_value": (COMPOSED, "the AI must read the metric card and the quest's data and judge a value with evidence"),
    "apply_spec_edit": (COMPOSED, "a specification edit is consequential and its shape is chosen with judgement"),
    "edit_spec_record": (COMPOSED, "needs the record read first and the wording of the fields composed"),
    "create_sub_intent": (COMPOSED, "the AI writes the vision statement and the line on why it earns its own intent"),
    "keep_milestone_deliverable": (COMPOSED, "run by the milestone flow after it made and measured a deliverable; the content is the AI's own work"),
    "create_goal": (COMPOSED, "the autopilot's own write to fill a gap under an outcome; a person's own request for a goal is add_goal"),
    "mark_quest_investigation_item": (COMPOSED, "needs the investigation's own item ids and a judged account of what a finding changed"),
    "place_quest": (COMPOSED, "choosing the intent a quest belongs under is a judgement"),
}


#: An argument a request must supply, with the optional ones named beside it: every argument a step lists is asked for when missing, so only what is needed is listed.
ALSO_SAID = "{what}. Also put in the same arguments only what the person said of: {more}"


def entry(when: str, examples: Sequence[str], **extra: Any) -> Dict[str, Any]:
    return {"when": when, "examples": list(examples), **extra}


#: Per tool: ``when`` (what a request for it asks), ``examples`` (eight neutral phrasings), and optional hints (``args``: the request-filled arguments
#: described in place of the schema's, ``steps``, ``reply``). Tools with hand-written steps (the composite and the first three) live in
#: ``standard_operations.py``'s ``HAND_ENTRIES``, which wins over this table.
TEXT: Mapping[str, Dict[str, Any]] = {
    "list_open_decisions_for_quest": entry(
        "which decisions, approvals or asks are still waiting on a person (the person asking or someone else), on one quest or across all of their quests, one read per quest",
        ["what decisions are waiting on me", "do I owe anyone an answer", "which approvals still need my yes", "which decisions are waiting on someone", "what approvals are still open on this quest", "are there any open decision requests",
         "what is waiting for an answer from a person", "show me the pending asks for people on the quest",
         "who still has to answer something on this quest", "list the decisions nobody has answered yet", "anything blocked on a human answer here"]),
    "list_asks": entry(
        "which asks are open, or all of them: what people asked the AI to do on a quest (the What You Asked ledger of asks and requests to the AI), open ones first with how many days ago each was raised; an ask is a request to the AI, never a goal or a task",
        ["which asks are open", "show me the open asks", "are there any open asks on this quest", "what asks are still waiting",
         "what have people asked the AI to do on this quest", "show the what-you-asked ledger", "which requests to the AI are still open",
         "what did I ask the AI last week that is not finished", "list everything the team asked the assistant here", "which of my asks are done",
         "show asks including closed ones", "what is the AI still working on for me", "how long has the oldest open request on this quest been waiting",
         "which requests have been sitting here the longest", "name the request that has been open for the most days"]),
    "list_quest_notes": entry(
        "the newest notes on a quest, the person's replies and earlier runs' notes, for the last few days when the request names a period (recently, this week, since yesterday); only the notes: a request that also asks for the quest's goals or other records is more than this operation",
        ["show the latest notes on this quest", "what were the last few notes", "read me the recent notes on the quest",
         "what was jotted down on the quest lately", "list the newest notes", "what did the AI note recently on this quest",
         "any new notes since yesterday", "pull up the notes thread for this quest", "which notes were written on this quest over the past week",
         "what notes came in during the last couple of days", "anything noted here recently"],
        args={"since_days": "how many days back when the request names a period (recently or this week 7, since yesterday 1, the last couple of days 2); 0 when it names none"}),
    "list_quest_outcomes": entry(
        "a quest's measurable outcomes and how far along each is: the progress percentage, the current and target values and the note recorded with them; only those figures: how a quest stands overall (its state, goals, notes, what is next) is more than this operation",
        ["how far along are the outcomes of this quest", "what is the progress on each measurable outcome", "show the outcome figures for this quest",
         "where does each outcome stand in percent", "how close is every outcome to its target", "list the quest's outcomes with their progress",
         "are the outcomes of this quest on track", "which outcome is furthest behind", "how is the quest doing measured against what it set out to reach"]),
    "list_quest_workflows": entry(
        "the workflows on a quest: their steps, who each belongs to, when it is due and whether it is late",
        ["what workflows are on this quest", "which workflow steps are waiting on me", "show the steps of the weekly routine",
         "what is late in the workflows", "list the workflow steps due this week", "who owns the next workflow step",
         "which routines are set up on the quest", "show me pending workflow approvals"]),
    "list_intents": entry(
        "the person's intents, how many quests sit under each, and how many quests are unsorted",
        ["what are my intents", "list my top intents", "how many quests sit under each intent", "show me the intents I have",
         "which quests are unsorted", "what intents does my team have", "show my vision statements by intent", "what are the sub-intents under my main intent"]),
    "get_spec": entry(
        "the whole ESOI specification of a quest or an intent, named by the quest or intent (its problems, ideals, solutions and metrics), not one record by its record id",
        ["show me the specification for this quest", "what does the spec of my quest say", "read the spec of the launch intent",
         "does my quest have any gaps in its specification", "what problems and ideals are written for this quest",
         "show the solutions listed in the quest's spec", "open the specification for my top intent", "what metrics are in the spec"]),
    "read_spec_records": entry(
        "a quest's specification records by table and record id, with their filled columns",
        ["show the problem records of this quest's spec", "read the metric records of the quest", "list the ideals in the specification with their ids",
         "give me the ids of the solution records", "what implementation records does the quest have", "read the whole record for the milestone metric",
         "pull the spec table of metrics with ids", "which record ids can I link a goal to"]),
    "read_metric_source": entry(
        "the current value of a metric read from the source its record names",
        ["read the current value of the funnel source", "what is the latest number from the signup source", "check the metric source for weekly active users",
         "read the metric source named funnel", "what does the funnel source say right now", "get today's figure from the revenue source",
         "read the source behind the signups metric", "pull the current reading from the sales source"]),
    "find_specs": entry(
        "the few specification records (problems, ideals, solutions, metrics) a topic or task concerns, found by words; never a list of cards",
        ["which spec records are about onboarding", "find the specification entries about email deliverability", "which problems in the spec relate to retention",
         "find the ESOI records about pricing", "what records in the spec concern mobile login", "search the specification for notes about translation",
         "which spec solutions deal with reminders", "find spec records related to the weekly review"]),
    "related_specs": entry(
        "the records connected to one specification record",
        ["what is connected to record esr_demo01", "show what links to this problem record", "which metrics belong to this solution record",
         "what else is related to spec record demo-solution-2", "show the neighbours of this specification record", "list the records one step away from this ideal",
         "which implementations hang under this solution", "what problems does this solution record address"]),
    "intent_specs": entry(
        "every specification record of one intent, problems first, one line each",
        ["list every spec record of the health intent", "show all the records under my money intent", "give me the whole specification of one intent, problems first",
         "what is in the spec for the learning intent", "one line per record for the whole repository", "dump the record list for this intent",
         "show me all problems and solutions under the travel intent", "list the specification for the main intent"]),
    "show_spec": entry(
        "one specification record named by its record id (esr_...), in full or as its summary line; never a whole quest's specification",
        ["show record esr_demo02", "open the full text of that spec record", "read spec record demo-metric-4 in full",
         "give me just the summary of the record with id esr_demo03", "show tier one of this solution record", "what does this problem record say exactly",
         "display the whole record for the retention metric", "pull up record esr_demo04"]),
    "search_cards_and_specs": entry(
        "one ranked list of context cards together with specification records that a topic concerns; the person asks for cards or for cards and specs",
        ["search the cards and specs for sleep", "find cards and records about the garden redesign", "what cards and spec records mention budgeting",
         "look through cards and the spec for anything on onboarding emails", "rank the cards and records about hiring",
         "is there a solution yet for reducing churn in the cards or specs", "search everything we have written on pricing", "find cards and specs about the vacation plan"]),
    "get_metric_card": entry(
        "one metric's card: its questions and scales, recent values and the outcome it is linked to",
        ["show the metric card for collection demo-coll-1", "what are the recent values on the sleep metric card", "read the card for metric collection demo-coll-2",
         "what questions are on this metric's card", "pull up the metric card and its linked outcome", "show me the scales and last entries for collection demo-coll-3",
         "read the card for the mood metric", "what has been logged on this metric lately"]),
    "find_quest_experiments": entry(
        "the experiments themselves on a quest: which are running or concluded, their status and conclusion, or one found by words; not what was looked into, researched or checked about them (that is find_earlier_quest_investigations)",
        ["what experiments are running on this quest", "find the sleep experiment", "list my experiments and their status", "which experiments have concluded",
         "show the conclusion of the cold shower experiment", "what am I testing right now on this quest", "search experiments about caffeine",
         "any open experiments about morning routines"]),
    "find_earlier_quest_investigations": entry(
        "what was already looked into, researched or checked for a quest, a strategy or a named experiment, and what those investigations found; not the experiments' own status or conclusion (that is find_quest_experiments)",
        ["what have we already looked into on this quest", "what did we already look into for the compost experiment", "what was checked earlier about the sourdough experiment",
         "show earlier investigations for this strategy", "has anyone researched this before",
         "list past research on the quest", "what did earlier investigations find about sleep", "show me the investigations done so far",
         "was this question already investigated", "what research has been done on this experiment"]),
    "update_quest_outcome": entry(
        "set a quest's outcome to wording the person states",
        ["set my quest outcome to run a half marathon by June", "change the outcome of this quest to: launch the shop with ten products",
         "the outcome should now read: finish the draft of the novel", "update the outcome to learn conversational Spanish by autumn",
         "make the quest's outcome save three months of expenses", "rewrite the outcome as: publish one article every week",
         "the new outcome is to cook at home five nights a week", "replace the outcome with complete the garden redesign"]),
    "update_quest_name": entry(
        "rename a quest to the name the person gives",
        ["rename this quest to Garden Redesign", "call this quest Spanish Sprint", "change the quest name to Autumn Marathon", "the quest should be named Home Budget",
         "retitle my quest as Launch Week", "rename the fitness quest to Strong 2027", "give this quest the name Reading Club", "let's call the quest Studio Move"]),
    "update_quest_purpose": entry(
        "set a quest's purpose, the ideal it serves, to the person's wording",
        ["set the purpose of this quest to: living a healthier life", "the purpose should read: spend more time with family",
         "change this quest's purpose to staying curious", "update the quest purpose to build something that lasts",
         "purpose: to feel calm and in control of money", "make the purpose of the quest a tidy, welcoming home",
         "replace the purpose with help people sleep better", "the ideal behind this quest is freedom to travel, set that as the purpose"]),
    "update_quest_current_state": entry(
        "set a quest's current state, the problems and solutions tried, to what the person says",
        ["set the current state to: I tried morning runs but keep skipping them", "update the current state of the quest: budget app tried, receipts still scattered",
         "the current state is that the draft is half done and chapter two is stuck", "change current state to two classes taken, vocabulary is the problem",
         "record in the current state that the new routine failed twice", "current state: tried a standing desk, back still hurts",
         "write in the current state that I switched to evening workouts", "note in the quest's current state that the first prototype is built"]),
    "update_quest_preferences": entry(
        "set a quest's preferences to what the person says they prefer",
        ["set my quest preferences to: short sessions, no early mornings", "preferences should say I like audio lessons over reading",
         "change the preferences to prefer free tools", "update preferences: no apps that need a subscription",
         "add to the quest preferences that I want weekends off", "the preference is to work in 25 minute blocks, set it",
         "set preferences to handwritten notes over typing", "preferences: keep it simple, one metric at a time"]),
    "remember_preference": entry(
        "keep a lasting preference or rule the person states about how things should be planned or done from now on, said in passing or with a request to remember it "
        "(always, never, only, do not schedule, I work best when); not how to word or lengthen this one reply, and not a one-off change to a goal, habit, collection or setting",
        ["btw i only ever study after lunch, so don't plan study before noon", "remember that I never do phone calls on Fridays",
         "fyi I can't do anything long on weekdays, keep those short", "from now on put exercise in the evenings", "please keep in mind i hate early meetings",
         "i always rest on sundays, dont schedule anything then", "for the future: I prefer audio over reading", "note that i work best in 25 minute blocks"],
        args={"text": "the preference as one or two plain sentences in the person's own words, with everything they said of it",
              "about": "quest whenever a quest is open or named and the words concern the activity of that quest (when they write, on a writing quest), even when they name times of day; "
                       "schedule only for what reaches beyond that quest (calls, meetings, meals, their whole day) or when no quest is open",
              "quest_id": "the quest it is about, when it names one; else leave out",
              "replace": "true only when they ask to replace or overwrite what is saved; else leave out"}),
    "update_quest_acceptance_criteria": entry(
        "set the quest's own acceptance criteria, how the person will know the quest is done, to what they state (never a specification record's wording)",
        ["set the acceptance criteria to: ten paying subscribers by March", "acceptance criteria: finish a 10k in under an hour",
         "the quest is done when three chapters are drafted, set that as the criteria", "update the acceptance criteria to include a signed lease",
         "change the criteria to five workouts a week for a month", "set the success criteria for this quest to hold a conversation for ten minutes",
         "make the acceptance criteria budget balanced for three months", "criteria for done: garden planted and first harvest eaten"]),
    "update_quest_scope": entry(
        "set a quest's scope, what it covers and leaves out, to what the person states",
        ["set the scope of this quest to home and garden only", "scope: personal finance, not business", "change the scope to exclude work projects",
         "update quest scope so it covers learning Spanish but not French", "the scope is evening activities, set it",
         "narrow the scope of the quest to the kitchen renovation", "scope should include family trips and nothing else", "set the quest's scope to weekday routines"]),
    "add_quest_measurable_outcome": entry(
        "add one measurable outcome, a countable metric with its target, to a quest",
        ["add a measurable outcome: ten workouts this month", "add the outcome read twelve books this year", "new measurable outcome, save 500 dollars by June",
         "add an outcome to track 20 sales calls a week", "put publish 30 posts on the outcomes checklist", "add a final outcome: pass the language exam",
         "track three client meetings a week as an outcome", "add measurable outcome: lose four kilograms"]),
    "add_quest_strategy": entry(
        "add a strategy, an approach the person names, to a quest",
        ["add a strategy called morning pages", "add the approach cook in batches on Sunday", "new strategy for this quest: study with a partner",
         "add a strategy to walk after dinner", "add strategy use a weekly review", "put automate the invoicing in as a strategy",
         "add the approach of practicing with flashcards", "create a strategy named cold outreach"]),
    "create_quest_habit": entry(
        "add a recurring habit the person does not have yet (never one they already have, even one made a moment ago in this conversation: a detail added to it is update_quest_habit), with the cadence they state (minutes each time in duration, weekdays in days, a clock time in time, words for when "
        "it is done such as 'after dinner' in description). A practice to repeat, agreed with such words instead of a clock time, is a habit: never ask for the clock time",
        ["add a habit to stretch every morning", "create a daily habit of ten minutes of reading", "add a weekly habit: long run on Saturdays",
         "make a habit to meditate every weekday at 7am", "add a habit to water the plants every other day", "new habit: journal each night for five minutes",
         "i want a daily practice habit for my spanish", "create a habit to review the budget every Sunday", "ok lets do that, 10 minutes right after lunch"],
        args={"name": "verb-first name of the habit; when the person said an amount the name carries it (10 minutes of listening, read 5 pages), and never an amount they did not say", "frequency": "how often the person said: daily, weekly or the days named",
              "duration": "minutes each time, when said (by the person, or in the suggestion they agreed to); 0 for a habit with no length in time (a chore, a one-off act, or one "
                          "measured in distance or count, such as watering plants or a 12 km run); for practice that takes a length of time and none was said, leave it out so it is asked, never invent one",
              "days": "weekday names, only when said, as a list", "time": "HH:MM, only when a clock time is said", "description": "words for when it is done ('after dinner'), only when said",
              "start_date": "YYYY-MM-DD, only when the person says when it starts: a date, or a condition that what is known (their notes and log entries) dates, such as the day a rest period ends"}, reply="template",
        template="Added the {frequency} habit '{name}' to {quest_id}[, {duration} minutes each time][, {description}][, starting {start_date}]."),
    "update_quest_habit": entry(
        "change a habit the person already has: its minutes each time, weekdays, clock time, how often, the words for when it is done, or its name; also when they add such a "
        "detail to a habit made earlier",
        ["make my stretching habit 15 minutes", "change the reading habit to weekdays only", "move my meditation habit to 7am", "do the spanish practice after dinner",
         "rename my run habit to Long run", "make it 20 minutes instead", "change journaling to weekly", "set the piano habit to saturdays and sundays"],
        args={"habit": "the habit's name as known", "duration": "minutes each time, only when said", "days": "weekday names as a list, only when said", "time": "HH:MM, only when a clock time is said",
              "frequency": "daily, weekly, monthly, only when said", "cue": "words for when it is done ('after dinner'), only when said", "new_name": "only when a rename is asked"}),
    "propose_quest": entry(
        "start a new quest (a new aim of the person's, with its own end date); never a goal or habit on a quest they already have",
        ["start a new quest for me: sell 20 paintings at the summer market by June", "can you make a new quest for me?", "i want a new quest to run a half marathon in april",
         "create a quest: finish my novel draft in 3 months", "new quest pls, learn to cook 10 dinners", "set up a quest for getting the garage cleared out before spring",
         "make me a quest to save 5000 dollars this year", "Start a quest about sleeping 8 hours a night"],
        args={"outcome": "what the quest is for, in the person's own words, with any figure and date they gave; leave out when they have not said what it is for",
              "end_date": "YYYY-MM-DD, only when a date or a length is said", "area_of_life": "the area of life, only when said"}),
    "record_ask": entry(
        "record a request in the What You Asked ledger, in the person's exact words",
        ["record my ask: remind me to review the lease", "log this as an ask: draft the weekly update", "add to the asks ledger that I asked for a packing list",
         "save my request find a cheaper gym in the ledger", "record that I asked the AI to summarize the meeting notes", "put this in what-you-asked: book the car service",
         "log an ask for the AI to compare two phone plans", "write down my ask exactly: tidy up the goal list"]),
    "update_ask": entry(
        "say where one of the person's asks stands: in progress, done, blocked, declined or noted",
        ["mark my ask about the packing list as in progress", "the ask about the lease review is blocked", "set the ask draft the weekly update to done",
         "mark the gym comparison ask declined", "update the status of the packing ask to noted", "mark the ask about the meeting summary as in progress",
         "the ask for the phone plans is done, say it compared three", "change the state of my ask about the car service to blocked"],
        args={"ask": "the ask's key or a phrase of its words, as the person gave it", "state": "in_progress, done, blocked, declined or noted, as the person said"}),
    "mark_insight_acted_on": entry(
        "tick an insight as acted on, with a line on what was done",
        ["mark the sleep insight as acted on, I now go to bed at ten", "tick off the insight about batching emails, I set up two email slots",
         "I acted on the budgeting insight by opening a savings account, mark it", "mark the insight about weekly reviews done, my review is on Sundays",
         "the insight about walking is acted on, I walk after lunch now", "check off the cold outreach insight, I sent five messages",
         "mark the meal prep insight as acted on, I cook on Sundays", "tick the focus-time insight, my calendar now holds mornings"]),
    "update_outcome_progress": entry(
        "record how far a measurable outcome has come, as a percentage the person states with the evidence",
        ["set outcome 2 to 60 percent, I finished three of five chapters", "the first outcome is at 40 percent because I saved 200 of 500",
         "update the reading outcome to 75 percent, nine of twelve books done", "outcome 3 is now 100 percent, the exam is passed",
         "mark progress on the workouts outcome at 30 percent, six sessions so far", "record 20 percent on the savings outcome, I added 100",
         "the posting outcome is at 50 percent, fifteen of thirty posts", "progress on the sales calls outcome is 80 percent, sixteen of twenty calls"]),
    "add_quest_note": entry(
        "save a note the person states on a quest",
        ["add a note to the fitness quest that the knee felt fine today", "note on the Spanish quest: the tutor moved to Thursdays",
         "jot down on this quest that the budget review is next Monday", "save a note that the landlord agreed to fix the sink",
         "add a note: ideas for the garden include raised beds", "put a note on the launch quest saying the logo is final",
         "remember on the writing quest that chapter three needs a rewrite", "leave a note that I ran 5k in 31 minutes"],
        reply="template", template="Noted on {quest_id}: {text}"),
    "update_quest_settings": entry(
        "change how long a quest runs (its timeline, in days), when it starts, or which area of life it is in, or archive it, bring it back or mark it as reached; never its words, goals or habits",
        ["change my timeline for this quest to 90 days", "make this quest run for 6 weeks", "give the launch quest a 120 day timeline", "extend this quest to 3 months",
         "start this quest on January 5 instead", "move my fitness quest to the Health area", "can you set the timeline of the bathroom quest to 45 days pls", "timline 30 days", "archive my old podcast quest"],
        args={"timeline_days": "how many days the quest runs, only when said (weeks times 7, months times 30)", "start_date": "YYYY-MM-DD, only when a new start date is said",
              "end_date": "YYYY-MM-DD, when they say the day the quest should end (use this, not timeline_days; the start is read for you)",
              "area_of_life": "the area of life in the person's words, only when said",
              "state": "archived, active or completed, only when they ask to archive the quest, bring it back or mark it as reached"}),
    "complete_goal": entry(
        "mark a goal or task the person names as done (finding the goal by its words is part of this); never a habit or a collection entry",
        ["mark call the dentist done", "I finished the passport task, tick it off", "complete the goal book the flights", "mark read chapter 4 as done",
         "close my goal about paying rent", "check off the groceries goal", "the long run goal is done", "set the standup prep goal to done"],
        goal_lookup=True, reply="template", template="Marked '{goal_id}' done."),
    "read_collection": entry(
        "what is in one of the person's collections, logs, trackers, journals or habits: its entries, fields, totals, averages or counts, by the collection's name",
        ["show my run log", "what did I log in expenses this week", "total distance in my Run Log", "how much have I spent in Launch Expenses",
         "what fields does my reading list have", "how many entries are in the writing log", "read me the last few entries of my sleep tracker", "avg effort in run log?"],
        args={"collection": ALSO_SAID.format(what="the collection's name in the person's words", more="from_date, to_date (YYYY-MM-DD), field and value (only entries holding it)")},
        reply="say"),
    "add_collection_entry": entry(
        "log or add one entry to one of the person's collections, logs, trackers or journals (including something they just paid, bought or did and want recorded there), or mark or tick one of their habits done or skipped for a day; never a goal. Several things to log in one message are this same operation, one call for each",
        ["log a 6 km run, effort 3", "add to my run log: distance 8, effort 4, notes legs heavy", "mark my reading habit done", "i meditated today, tick it",
         "skipped the gym habit yesterday", "put a 45 dollar domain cost in my expenses under software", "log 15 minutes on my stretching timer",
         "can you please record that I did my morning walk this morning, it was a good one", "logg water habit dun", "new entry in customer interviews: Dana wants cedar",
         "bought printer ink for 25 at the corner shop, can you put it in my spending log under office"],
        needs=["collections"], repeat=True,
        args={"collection": "the collection's or habit's name in the person's words",
              "values": ("object of everything the person said to log, field name to value, using that collection's field names as listed as already known; for a habit "
                         "also \"status\" (done, partly or skipped) and \"minutes\" when said; \"date\" (YYYY-MM-DD) when a day other than today is meant; {} for a bare tick")}),
    "update_collection_entry": entry(
        "fix or change one entry already logged in a collection, picked by its day or a value it holds, or tick an item inside a collection; never a goal",
        ["the packaging boxes actually came to 135, fix that in my expenses", "change yesterday's run log distance to 7", "correct the effort on today's ride to 2",
         "mark 'Buy paint' in Bathroom Tasks as done", "that reading list entry for Klein should say year 2019", "edit my expense for jars, vendor was GlassCo",
         "update the interview with Priya: she would pay 24 dollars", "pls fix my sleep log for monday, it was 7 hours not 5"],
        needs=["collections"],
        args={"collection": "the collection's name in the person's words",
              "values": ("ALWAYS give it: an object of field name to the NEW value the person states, such as {\"Amount USD\": 135}, using the field names listed as "
                         "already known. Ticking an item off is its status field, such as {\"Status\": \"done\"}"),
              "where": ("object that picks the entry: field name to a value it holds now (such as {\"Item\": \"Packaging boxes\"}), "
                        "and \"date\": \"YYYY-MM-DD\" when picked by its day")}),
    "remove_collection_entry": entry(
        "delete or remove one entry already logged in a collection, picked by its day or a value it holds; never a goal, a habit or a whole collection",
        ["delete the domain cost from my expenses, it was refunded", "remove yesterday's run from my run log, I logged it twice", "take the Klein book off my reading list",
         "that 45 dollar entry in my spending log was a mistake, delete it", "remove the interview with Priya from customer interviews",
         "I logged the gym twice today, drop one from my habit", "pls delet the entry for monday in my sleep log", "the printer ink got returned, get rid of it in office costs"],
        needs=["collections"],
        args={"collection": "the collection's name in the person's words",
              "where": ("object that picks the entry: field name to a value it holds (such as {\"Item\": \"Packaging boxes\"}), "
                        "and \"date\": \"YYYY-MM-DD\" when picked by its day")}),
    "add_collection_field": entry(
        "add a field, column or property to an existing collection, tracker, log, journal or habit",
        ["add a Weather field (text) to my Run Log collection", "add a number field called Cost to my expenses", "my run log needs a heart rate column",
         "add a yes/no field Paid to Launch Expenses", "can you add a rating field Mood to my journal", "new field in reading list: Verdict with options supports, refutes",
         "add feild wether to run log", "I'd like the habit to also record how long it took, add a duration field"],
        args={"collection": "the collection's name in the person's words", "name": "the new field's name",
              "type": "text, long text, number, rating, yes/no, date, time, choice, multiple choice, tags, link or duration (text when unsaid)",
              "options": "a choice field's options as a list, else []"}),
    "read_account_settings": entry(
        "how the person's account settings are set: notifications, reminders, time zone, language, appearance",
        ["what are my settings", "are email notifications on", "which notifications do I get", "what time zone am I set to",
         "is dark mode on", "show my notification settings", "what language is my account in", "can i see my reminder settings"]),
    "change_account_setting": entry(
        "change an account setting: turn notifications, reminders or alarms on or off, or set the time zone, language or appearance",
        ["turn off email notifications", "stop the push notifications", "switch habit reminders back on", "set my timezone to Denver time",
         "change the app language to Spanish", "use dark mode", "i dont want emails from the community anymore", "plz turn of alarm style reminders",
         "Could you turn the sound off for notifications? It keeps waking me up."],
        args={"setting": "the setting in plain words (email notifications, push notifications, habit reminders, alarms, a category such as community, time zone, language, appearance)",
              "value": "on or off; a time zone as an IANA name such as America/Denver; the language; light or dark"}),
    "read_scheduling_links": entry(
        "the person's scheduling (booking) links: URL, days, hours, length, on or off",
        ["what are my booking links", "send me my scheduling link", "what days can people book me", "show my booking pages",
         "whats the url for my coffee chat link", "how long is a booking on my intro call link", "is my booking link still on",
         "Could you list the scheduling links I have and the hours each one offers?"]),
    "create_scheduling_link": entry(
        "create a new scheduling (booking) link others can book time through",
        ["make me a booking link called Coffee chat", "create a 20 minute scheduling link for intro calls", "i need a link people can use to book me",
         "new booking link: Mentoring, 45 min, tuesdays and thursdays", "set up a scheduling link for office hours on Friday 1pm to 4pm", "bokking link for interviews pls",
         "Can you create a booking page so people can grab a 30 minute slot with me on weekday mornings?", "add a booking link named Project review"],
        args={"title": "what the person calls the link, else []",
              "duration_minutes": "length of one booking in minutes, else []", "days": "days that can be booked such as Tuesday, Thursday, else []",
              "start": "earliest time of day HH:MM, else []", "end": "latest time of day HH:MM, else []", "description": "booking page text, else []"}),
    "update_scheduling_link": entry(
        "change a scheduling (booking) link: title, length, days, hours, description, or turn it on or off",
        ["turn off my coffee chat booking link", "make the intro call link 45 minutes", "change my booking hours to 10 to 3", "only allow bookings on wednesdays for office hours",
         "switch the mentoring link back on", "rename my booking link to Strategy session", "chnage coffee chat link to 15 min",
         "I no longer want Friday bookings on my project review link, keep Monday to Thursday"],
        args={"link": "the link's title in the person's words", "title": "new title, else []",
              "duration_minutes": "length of one booking in minutes, else []", "days": "days that can be booked such as Tuesday, Thursday, else []",
              "start": "earliest time of day HH:MM, else []", "end": "latest time of day HH:MM, else []", "description": "booking page text, else []",
              "active": "on or off, else []"}),
    "update_goal": entry(
        "change an existing goal's description, completion criterion or due date to what the person states (never its title or done state); finding the goal by its words is part of this",
        ["change the description of my reading goal to include the second book", "set the due date of the dentist goal to next Friday",
         "update the criteria of the budget goal to a balanced sheet", "change the target date on the launch milestone goal to the 15th",
         "fix the description of my passport goal to mention the photo", "give the garden goal a new completion criterion: bed built and planted",
         "set the goal plan the trip to be due on the 20th", "edit the notes of the writing goal to say outline first"],
        goal_lookup=True),
    "create_or_update_quest_goal": entry(
        "make sure exactly one goal with the exact title the person gives exists on a quest, created or updated in place, never duplicated",
        ["make sure there is a goal called weekly review on this quest", "ensure one goal named send invoices exists, don't duplicate it",
         "create the goal plan next week only if it is not already there", "keep a single goal titled monthly budget check",
         "set up one recurring goal called water the plants, safe to repeat", "make sure the backup photos goal exists this month",
         "there should be exactly one goal named inbox zero, create or update it", "ensure the goal call mom exists for Sunday"]),
    "record_metric_result": entry(
        "put the person's stated before and after numbers of a metric, or that no metric applies, on this run's record",
        ["record the metric result: signups were 120 before and 150 after", "metric result for this change: conversion 2.1 percent before, 2.8 after",
         "no metric applies to this change, record that", "record that the funnel metric moved from 40 to 55",
         "put on the run record: before 12 after 18 for the retention metric", "log the metric result: page speed 3.2 seconds before, 1.9 after",
         "record before 5 and after 9 for the weekly active metric", "store the result: error rate 4 percent down to 1 percent"],
        args={"after": "the metric's value after the change, as the person gave it", "before": "the metric's value before the change, as the person gave it"}),
    "create_quest_experiment": entry(
        "create an experiment from the question the person wants to test in their own life",
        ["create an experiment: does a cold shower improve my mood", "start an experiment on whether coffee after noon hurts my sleep",
         "add an experiment asking if standing meetings are shorter", "new experiment: does a walk before work make me more focused",
         "set up an experiment to test whether batching email saves time", "create the experiment does a smaller plate reduce snacking",
         "I want to test whether reading before bed helps, make it an experiment", "add an experiment on whether a morning list improves my day"]),
    "update_quest_experiment": entry(
        "change details of an existing experiment the person names: its status, conclusion, question or dates",
        ["mark the sleep experiment as concluded", "set the conclusion of the cold shower experiment to: no clear effect",
         "change the end date of the coffee experiment to the 30th", "update the status of the focus experiment to experimenting",
         "change the question of the plate experiment to be about snack size", "set the cold shower experiment to open again",
         "add the conclusion that standing meetings were ten percent shorter", "extend the sleep experiment until the end of the month"]),
    "send_quest_email": entry(
        "send an email now to the person, their team or the quest's own people",
        ["email my team that the review moved to Friday", "send an email to everyone on the quest about the new plan", "email me a summary of the quest",
         "notify the team that the launch is delayed", "send a message to the quest members with the schedule", "email the quest's people that I will be late",
         "mail myself the weekly progress with the subject Weekly", "tell the team by email that the draft is ready"]),
    "file_email_draft": entry(
        "draft an email to someone outside the team and file it for the person's review",
        ["draft an email to a donor thanking them for the gift", "write an email to a partner about a meeting and put it in my approvals",
         "file an email draft to the applicant about next steps", "draft an outreach email to a new lead", "prepare a reply to the sponsor and leave it for my review",
         "put a draft email to the venue in the approval queue", "draft a note to the landlord about the repair for my review",
         "write a follow-up email to the volunteer and file it as a draft"]),
    "assign_goal": entry(
        "hand a goal over to a teammate on the quest, with why and what they do first",
        ["assign the invoice goal to a teammate", "hand the passport task over to my partner", "give the flyer goal to the next person on the quest",
         "reassign the review goal to someone else on the team", "pass the packing goal on to a teammate with a next step",
         "transfer ownership of the budget goal to a teammate", "let a teammate take over the outreach goal", "hand over the venue goal and tell them what to do first"]),
    "create_decision": entry(
        "raise something as an ask that only a person can answer, approve or do",
        ["ask the owner to approve the new pricing", "raise a decision request for the team lead about the budget",
         "I need a person to confirm the venue, raise it as an ask", "create an approval request for the hiring plan",
         "ask my partner to choose between the two dates", "open an ask for someone to sign off on the flyer",
         "raise a question to the quest owner about scope", "put a decision in front of the owner on whether to proceed"]),
    "delete_quest_experiment": entry(
        "permanently delete one experiment from a quest",
        ["delete the cold shower experiment", "remove the coffee experiment for good", "permanently delete the standing meetings experiment",
         "get rid of the plate experiment", "erase the sleep experiment from the quest", "delete my old focus experiment", "remove that experiment completely",
         "drop the reading before bed experiment permanently"]),
    "refresh_spec": entry(
        "write or refresh the specification of a quest or intent from what it holds now",
        ["refresh the specification for this quest", "write the spec for my new quest", "update the ESOI spec from what the quest holds now",
         "regenerate the specification of my top intent", "can you write a spec for the garden quest", "refresh the spec, a lot has changed",
         "draft the specification of the launch intent", "bring the quest's spec up to date"]),
    "investigate_for_quest": entry(
        "look into what the evidence or research says about a question for a quest, and grade the findings",
        ["look into what research says about cold showers and mood", "investigate whether standing desks help back pain for this quest",
         "find out what the evidence says on spaced repetition", "research the best way to learn vocabulary and tell me what is solid",
         "do a small review of what studies say about intermittent fasting", "look into whether journaling reduces anxiety",
         "check what the evidence is on morning light and sleep", "investigate what works for keeping a new habit going"]),
    "create_quest_workflow": entry(
        "design a workflow with ordered steps, owners and times on a quest",
        ["create a workflow for the weekly review with steps and owners", "set up a routine for onboarding a new teammate", "make a workflow for monthly invoicing, step by step",
         "build a recurring process for the Friday wrap-up", "create a workflow where I write on Monday and a friend reviews on Tuesday",
         "set up a repeating process to publish the newsletter", "design a workflow for moving into the new apartment", "make a routine with steps for the Sunday meal prep"]),
    "search_scientific_literature": entry(
        "search published research papers on a topic and report what they say, with citations",
        ["search the literature for papers on sleep and memory", "find peer reviewed papers about intermittent fasting",
         "what do studies say about meditation and attention, with citations", "look up recent papers on spaced repetition",
         "find the most cited papers on habit formation", "search open access articles about walking and mood",
         "find scientific papers from 2020 on cold exposure", "give me published research on language learning in adults"]),
    "create_task": entry(
        "start follow-up work for the AI to do on a quest and say which goal it serves",
        ["start a task to compare three budgeting apps and report back", "have the AI follow up by drafting the packing list",
         "spin off a task to research flights for the March trip", "create an AI task to summarize last week's notes", "set up follow-up work to outline chapter five",
         "queue a task for the AI to find a cheaper insurance plan", "start work on cleaning up the goal list under the budget goal", "create a task to prepare the agenda for Thursday"]),
    "propose_metric_value": entry(
        "propose a value for one metric's period from the quest's own data, with the evidence behind it",
        ["propose a value for the mood metric from my notes this week", "draft this period's value for the sleep metric based on the quest data",
         "fill in the metric for the week using my goals and habits", "propose what the energy metric should say, with evidence",
         "suggest a value for collection demo-coll-4 for last month", "work out the weekly value of the focus metric from what I did",
         "propose my metric values for the period with what supports them", "what should I enter for the stress metric this week, based on my notes"]),
    "apply_spec_edit": entry(
        "apply one edit or one addition to a quest's specification",
        ["change the wording of the metric weekly signups in the spec", "apply an edit to the quest specification: add a milestone for launch day",
         "add a problem to the spec about unclear onboarding", "edit the spec so the solution says we use weekly reviews", "add a milestone to the spec for the end of March",
         "correct the ideal in the specification to mention calm", "make the spec's metric for sleep count hours instead of nights",
         "add one implementation to the specification for the reminder strategy"]),
    "edit_spec_record": entry(
        "change fields of one specification record the AI wrote earlier, including the wording of a specification's own acceptance criteria or description (never the quest's own fields)",
        ["edit record esr_demo05 so its description mentions budgets", "change the purpose field of solution record esr_demo06", "update the limitations of metric record esr_demo07",
         "fix the approach text on the solution record from the spec", "rewrite the description of the spec record I wrote earlier", "change the tags on record esr_demo08",
         "correct the name of record esr_demo09", "update the out of scope field of that solution record"]),
    "create_sub_intent": entry(
        "make an implementation record of an intent its own sub-intent, with a name, a vision statement and the reason it earns its own intent",
        ["make the coaching implementation its own sub-intent", "split the newsletter out as a sub-intent", "turn this implementation record into a sub-intent with a vision statement",
         "create a sub-intent for the mobile app work", "promote the reminders implementation to its own intent", "split this part out as a sub-intent called Community",
         "make the research implementation a sub-intent", "create a sub-intent from record esr_demo10"]),
    "keep_milestone_deliverable": entry(
        "keep the deliverable a milestone progress turn made, with its measured increment",
        ["keep this as the milestone's deliverable with its measured increment", "save the draft as the deliverable for the milestone goal",
         "record the milestone deliverable titled launch checklist", "keep the finished outline as this milestone's deliverable",
         "store the deliverable made for the milestone and its increment", "update the milestone goal's deliverable with the new body",
         "keep the milestone deliverable, the increment was plus twelve signups", "save today's progress turn as the milestone deliverable"]),
    "create_goal": entry(
        "fill a gap in the plan with a goal for one period linked to the measurable outcome it moves, by the autopilot's standing instructions",
        ["fill the empty week under the signups outcome with a goal linked to it", "create a goal under the reading outcome for next month",
         "the savings outcome has no goal this quarter, add one linked to it", "add a weekly goal that moves the workouts outcome",
         "create a goal with a completion criterion under the launch goal", "fill the gap in the horizon under the writing goal",
         "make a goal for the outcome that has none this week", "create a quarterly goal linked to the sales outcome"]),
    "mark_quest_investigation_item": entry(
        "record what one finding of an investigation changed, or why it changed nothing",
        ["record that the first finding of the sleep investigation was applied, it changed my bedtime", "mark the second finding as not applied, it did not fit my schedule",
         "note that finding three of the last investigation changed the reading plan", "set investigation item two as applied with what it changed",
         "mark the cold exposure finding as weighed and set aside", "record why the fasting finding changed nothing", "mark that finding from the habit investigation as applied",
         "record the outcome of the second item in the last investigation"]),
    "place_quest": entry(
        "put a quest under one of the person's intents, or back to unsorted",
        ["put this quest under my health intent", "move the Spanish quest to the learning intent", "sort my unsorted quests into intents",
         "place the fitness quest under my wellbeing intent", "which intent does this quest belong to, put it there", "move the quest back to unsorted",
         "file the writing quest under the creative intent", "sort this quest under the right intent"]),
}


# ---- Grown examples (one marked addition) -------------------------------------------------------------------------------------------------------------
# ``grown_examples.json`` (beside this file) holds the further example wordings the example-growing loop added from the mistakes of the evaluation
# (``evaluation/components/practiced_quest_operations/grow_run.py``): entry name to ``[{"wording", "source"}]``, ``source`` being "from a miss" or
# "generated". They are merged into ``operation_examples.EXTRA_EXAMPLES``, the one list ``standard_operations`` appends to every entry's examples (the
# hand-declared entries as well as the generated ones), so no other file changes. A wording already among an entry's examples is not added twice.
def grown_examples() -> Dict[str, list]:
    """The wordings in ``grown_examples.json`` per entry name (``{}`` when the file is missing or unreadable)."""
    import json
    import os
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grown_examples.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        return {str(name): [str(row["wording"] if isinstance(row, dict) else row) for row in rows] for name, rows in dict(data).items()}
    except (OSError, ValueError, TypeError, KeyError):
        return {}


def merge_grown_examples() -> None:
    from quest_ai_runner.body.muscle_memory import operation_examples
    for name, wordings in grown_examples().items():
        have = list(operation_examples.EXTRA_EXAMPLES.get(name, ()))
        operation_examples.EXTRA_EXAMPLES[name] = have + [w for w in wordings if w not in have]


merge_grown_examples()

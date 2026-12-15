"""Muscle Memory, QAR's example requests that come from what people really asked, reworded so that no real request, name or number is kept.

Role: a private script (kept with the production evidence, never in this repository) labels each logged production ask with the entry it asks for (the
hub's ``label_requests``, a fast model, its shortlist from Example Matching), asks a fast model for neutral wordings of each (the hub's
``neutral_wordings``: the form, length and way of asking are kept, every name, place, number and date is invented) and a person reads them before they
are listed here. They are added to the entry's examples by ``standard_operations.standard_operations``, so the declaration alone carries what the real asks
taught and no private text is public. Nothing here is a copy of a logged ask.
"""
from typing import Mapping, Sequence

REAL_ASK_WORDINGS: Mapping[str, Sequence[str]] = {
    "list_open_decisions_for_quest": [
        "Which open sign-off is oldest, who's it waiting on, how old is it, what closes it?",
        "Hey, what's the oldest pending approval, who's holding it up, how many days has it sat there, and what would finish it?",
        "Which open approval items have been waiting more than 5 cycles, who must reply to each, and what happens if there is no reply?",
        "Which open ask has been waiting longest, who holds it up, and what would clear it?",
        "Oldest open ask: who's it waiting on, and what unblocks it?",
    ],
    "current_goals": [
        "Which of my pending tasks are due this month?",
        "Any unfinished items on my list for Monday?",
        "Which pending objectives fall due within the next 7 days, and who is responsible for each?",
        "Open tasks due by next Tuesday, and their owners?",
        "Hey, what goals are coming up in the next week? Who owns each one?",
        "Which unassigned open goals are due soonest, and when are they due?",
        "Show me open goals nobody owns yet, earliest deadline first, with dates.",
        "Any unowned open goals coming up? Which is due first and when?",
        "Overdue open goals today and count per owner?",
    ],
    "get_schedule": [
        "Could you tell me what is on my agenda for Thursday, and which item is due first?",
        "What's on my list for Monday, and what's due first?",
        "Which of my Monday tasks is due first?",
    ],
    "get_metric_card": [
        "Give me the latest value for the Quill Index metric, its date, and the reasons it failed.",
        "Hey, what's the newest reading for the Harbor Pulse metric, when was it taken, and why did it fail?",
    ],
    "read_metric_source": [
        "Newest reading, absent item and timestamp of the Sandbox lane units ready gauge",
        "Last value, missing piece and date on the Pilot bay ready-items gauge",
        "Current figure, lacking component and logged day of the Demo zone parts-ready counter",
    ],
    "list_quest_goals": [
        "Which open tasks are assigned to Mira, with their titles and due dates, and which one is due first?",
        "Open items for Ravi, titles and due dates. Which is due soonest?",
    ],
    "create_quest_experiment": [
        "Set up an experiment: does eating beans before long walks help my speed, 3 Mar to 28 Mar",
        "set up an experiment: does eating nuts before long bike rides help my pace, 9 Sep to 4 Oct",
        "Start an experiment: does a ten-minute stretch before bed help my sleep?",
        "Quick one, can we test whether a ten-minute bedtime stretch improves my sleep?",
        "Create an experiment: does a short stroll after breakfast lift my morning focus?",
        "Set up a test: does a quick evening jog boost my sleep quality?",
        "Run an experiment: does a brief bike ride before dinner improve my mood?",
    ],
    "add_goal": [
        "Put a task on my list for the next few days: make one cake by Friday",
        "add 'Water the plants' to my Velnor quest on Frembsday",
        "put 'Feed the cat' on my Tasqui quest for Oddmarch",
        "add 'Sweep the porch' to my Kelbane quest on Wenbrid",
    ],
    "move_goal": [
        "Please move my morning jog on Monday to after the reading group.",
        "Shift my hike on Friday to after the pottery session.",
        "Could you push my swim tomorrow back until after the lecture?",
    ],
}

# Specifications of quest_ai_runner

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../esoi/SPECS.md#quest-ai-runner)

## Problems

### prob-intent-carried-alone

<!-- esoi-base: name=6680352a description=da3104a8 who_has_it=4dcba7a0 significance=1dd19384 impediment=c53ae2cd constraints=610c6015 workarounds=e703869d solution_ids=b4706f17 ideal_ids=f23a3637 -->

**Name:** An intent carried alone

**Description:** A person pursuing a transformative intention over months carries the whole of it alone: remembering what was decided, noticing what is due, doing the routine work and judging what is working.

**Who has it:** People who pursue intentions that take months, alone or with others.

**Significance:** Upkeep takes the time and will meant for the intention itself, so people drop things that mattered to them, often without ever deciding to.

**Impediment:** Help worth having must know the person's own goals and history, be trusted to act, and cost little enough to be there every day, and these three pull against each other.

**Constraints:** Work from the person's own material and nobody else's. Settle nothing that is the person's to decide without them. Ask nothing of the person beyond what they already have.

**Workarounds:** A coach or a mentor, a general AI assistant given pasted context, reminders and plans kept by hand.

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)
- [quest-consciousness](#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-intelligence](#quest-intelligence) (Answer for what the person is working toward)
- [quest-world](#quest-world) (Fence what the assistant reaches and changes)

**Ideal ids:**
- [ideal-accompanied-growth](#ideal-accompanied-growth) (Accompanied growth)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Parent problem ids.

### prob-reliable-help-out-of-everyday-reach

<!-- esoi-base: name=8fc0ccc8 description=af270b1a who_has_it=15ced1b9 significance=11ff8f16 impediment=eee277fd constraints=21dbc6b3 workarounds=19d59349 solution_ids=bb6b8d80 ideal_ids=43ad44fa parent_problem_ids=627c3de4 -->

**Name:** Reliable help out of everyday reach

**Description:** Help reliable enough to be trusted with what a person is pursuing costs more than most people can spend every day, and help they can afford fails often enough that they stop asking.

**Who has it:** People who use Quest with no environment of their own, and those who pay for their use.

**Significance:** Those who could use help most are left with help they must check, so they stop asking and carry on alone.

**Impediment:** Which requests need the costly way is known only after the cheaper one was tried, and one failure a person sees costs more trust than the saving was worth.

**Constraints:** Judge help by what it changed for the person, not by what it said. Depend on nothing the person must set up. Spend more only where a cheaper way has been seen to fail.

**Workarounds:** Paying for the strongest help for everything, accepting cheap help and checking its work, doing what matters oneself.

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Ideal ids:**
- [ideal-everyday-dependability](#ideal-everyday-dependability) (Everyday dependability)

**Parent problem ids:**
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)

> Not filled in (add a line such as `**Context:** text` to fill one): Context.

### prob-assistant-not-jarvis-from-the-users-seat

<!-- esoi-base: name=ccce767f description=2a84a201 who_has_it=56b29ca4 significance=65201f32 impediment=8504229c workarounds=7319b6f6 solution_ids=bb6b8d80 ideal_ids=0354edd6 parent_problem_ids=4421a273 -->

**Name:** Parts pass while the assistant fails

**Description:** Every part of the assistant can pass its own test while the assistant as a whole still forgets, acts unasked or claims work it did not do, and the person is the one who finds out.

**Who has it:** People who use Quest AI as their everyday assistant, and the maintainers who judge it part by part.

**Significance:** Trust in an assistant is lost by a single surprise: an email described as sent that was not, a delete with no question, an invented address. The person then checks everything it does, which removes the point of having it.

**Impediment:** The person's seat spans routing, context, planning, acting and answering, so no single part's metric sees the failure; the requirements are many and several, such as nudging unprompted or lasting over sessions, take more than a single message to score.

**Workarounds:** Per-part metrics, the chat-quality cases on a dev account, and a small set of day-with-assistant end-to-end cases (a morning briefing, a spoken note, ask-first email and calendar, a background hand-off, a refusal, a delete held for confirmation) scored from the world afterwards and the reply.

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Ideal ids:**
- [ideal-jarvis-from-the-users-seat](#ideal-jarvis-from-the-users-seat) (Trustworthy whole)
- [ideal-jarvis-j01-always-there-and-fast](#ideal-jarvis-j01-always-there-and-fast) (Present And Prompt)

**Parent problem ids:**
- [QP2](body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

### prob-shared-intelligence-kept-in-the-product

<!-- esoi-base: name=a8bfe857 description=c73d44ad who_has_it=7613434d significance=851f3c20 impediment=a491f064 constraints=1cd389a4 workarounds=2425b558 solution_ids=b7e87b66 ideal_ids=d32f9327 -->

**Name:** Shared intelligence kept in the product

**Description:** Intelligence any product could use (how a common request is recognised, how context is chosen, how a reply is judged) is built inside one product, so improvements made elsewhere do not reach its users and its own reach nobody else.

**Who has it:** Quest users, and everyone else who builds on the hub.

**Significance:** The same ability is built and paid for more than once, the copies drift apart, and a fix made for one group of people never reaches the others.

**Impediment:** A capability is first needed by one product, in that product's words, before anyone can see what in it is general.

**Constraints:** Keep in the product only what names something of the product's own. Move what is general as soon as it is seen to be, together with the cases that measure it. Never hold back what a user needs for the sake of the move.

**Workarounds:** Building it where it is first needed and meaning to move it later; copying.

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)
- [verify-system-integrity](self/SPECS.md#verify-system-integrity) (Verify system integrity)
- [know-what-is-next-on-quests](intelligence/higher_mind/objectives/next_on_quests/SPECS.md#know-what-is-next-on-quests) (Know what is next on a person's quests)

**Ideal ids:**
- [ideal-thin-product-layer](#ideal-thin-product-layer) (Focused product)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Parent problem ids.

### prob-claims-that-do-not-match-the-account

<!-- esoi-base: name=e0851bce description=1ea04190 who_has_it=ffc52c39 significance=ea530942 context=b65535e7 impediment=eceba6e1 solution_ids=83fc1f38 ideal_ids=d4180ccb -->

**Name:** Claims that do not match the account

**Description:** The assistant tells a person that their Quest contains something, or that a change was made, when it is not so.

**Who has it:** Anyone who acts on what Quest AI says without opening the quest to check: a person reading a reply on the phone, a teammate told that something was sent.

**Significance:** Someone who acts on what the assistant said finds later that it did not happen, and then checks everything it says.

**Context:**
- (failed conversation BAD-10): Said it removed someone from a recipient list.
- (failed conversation BAD-03): Said recurring reminders were not possible.
- (failed conversation BAD-06): Said it checked and found no replies.
- (failed conversation BAD-07): Blamed settings for a block nobody had hit.
- 2026-12-05 (chat): An "add goal" that "did not run".
- (chat): One account described two ways within 10 minutes, and the person asked four times.

**Impediment:** Only Quest knows the account's state and its capability list.

**Solution ids:**
- [declare-what-quest-holds](#declare-what-quest-holds) (Declare what Quest holds)
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-requests-that-change-nothing

<!-- esoi-base: name=b2ef4154 description=99da8f14 who_has_it=13608e2d significance=4526ba7b context=459647b9 impediment=4adc3379 solution_ids=b209ca52 ideal_ids=f352f54a -->

**Name:** Requests that change nothing

**Description:** A person asks for a change to their Quest, and the assistant searches, offers or discusses instead of making it.

**Who has it:** People who hand a change to the chat instead of making it by hand, most of all new users, whose first request decides whether they ask again.

**Significance:** The person believes the change is in place and plans on it, or gives up and does it by hand.

**Context:**
- (chat): Asked to create a quest or experiment, it searched or offered and created nothing.
- (task record): An expectation sent under the wrong field name stored nothing and was reported done.
- 2026-12-05 (owner's correction): Adding a goal should finish within 20 seconds.
- 2026-11-18 (team report): Asked it to create a task and it did something else entirely without saying it could not.
- 2026-10-27 (team report): It could not do two things in one instruction.

**Impediment:** Only Quest defines what can be done to it.

**Solution ids:**
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-requests-carried-out](#ideal-requests-carried-out) (Requests carried out)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-acting-beyond-what-was-asked

<!-- esoi-base: name=7ab7ed78 description=bfcc0a0c who_has_it=866d4d34 significance=36e19b5e context=10b8511f impediment=52f0f7b7 solution_ids=9d1d6f20 ideal_ids=af548534 -->

**Name:** Acting beyond what was asked

**Description:** The assistant changes, removes or starts what the person did not ask for.

**Who has it:** People whose quests hold their own words and plans, and teammates and outsiders who receive what was sent or changed for them.

**Significance:** What a person wrote or decided can be lost without their knowing, so they hesitate to let it act at all.

**Context:**
- (task record): Overwrote the descriptions of three goals a human had written.
- (failed conversation BAD-10): Removed a recipient unasked.
- (failed conversation BAD-09): Offered unasked work.
- 2026-10-05 (owner's correction): Created a quest on its own, called a real problem.
- 2026-10-19 (team report): Saw AI releasing automatically.

**Impediment:** Only Quest knows whose records are the person's own words and what its settings allow done unasked.

**Solution ids:**
- [declare-what-the-person-allows](#declare-what-the-person-allows) (Declare what the person allows)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-exactly-what-was-asked](#ideal-exactly-what-was-asked) (Exactly what was asked)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-answers-that-do-not-carry

<!-- esoi-base: name=6127723a description=a6325c6e who_has_it=b2d33e94 significance=67e20fec context=c6563232 impediment=9f76d201 solution_ids=5feb0587 ideal_ids=23d9a257 -->

**Name:** Answers that do not carry

**Description:** What a person has already answered or corrected is not there on the next run, so they are asked again or say it again, and no other product's AI learns from it.

**Who has it:** People who have used Quest AI for weeks and corrected it before, and teams where one member's answer should have settled it for all.

**Significance:** The person's time goes to repeating themselves, which is what they wanted help with.

**Context:**
- 2026-11-09 (team report): It keeps re-asking what was already answered and asked for what only the owner could do.
- 2026-10-27 (team report): Its questions left the person more confused.
- 2026-11-18 (team report): Too much back and forth, so prompts were pasted into another AI to get better answers.
- 2026-12-03 (owner's correction): Does not want to keep telling the AI what the next run should know.
- 2026-10-28 (owner's correction): "the mind has too little context"

**Impediment:** Only Quest sees these corrections; the hub can use them.

**Solution ids:**
- [declare-what-people-answer-and-correct](#declare-what-people-answer-and-correct) (Declare what people answer and correct)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-said-once](#ideal-said-once) (Said once)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-requests-that-miss-their-quest

<!-- esoi-base: name=aa433564 description=2ab6e99e who_has_it=0d5368ac significance=94315f5c context=62e2a3cb impediment=09d4704e solution_ids=4c32fb97 ideal_ids=7bd5962b -->

**Name:** Requests that miss their quest

**Description:** A request lands outside the quest it belongs to, so it reads no records or continues another quest's topic.

**Who has it:** People with several quests, and anyone who asks from the home screen, by email or from another app, where no quest is open.

**Significance:** The answer reads well and is about the wrong thing, so the person has to notice and start again.

**Context:**
- (failed conversation BAD-11): Asked outside a quest, it read nothing and answered from a deleted sentence.
- (failed conversation BAD-08): A cut-off message continued the previous day's different quest.
- (chat): "No goals" answered when no quest was in scope.
- (failed conversation BAD-02): A recall question became a background task.

**Impediment:** Only Quest knows which quest and records a person's request belongs to.

**Solution ids:**
- [declare-what-quest-holds](#declare-what-quest-holds) (Declare what Quest holds)
- [centralize-context-across-environments](#centralize-context-across-environments) (Centralize context across environments)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-one-person-many-voices

<!-- esoi-base: name=6bb9d862 description=758259c8 who_has_it=189dea0b significance=a3c43b38 context=5f6ce0c2 impediment=911e4ea0 solution_ids=802db4c9 ideal_ids=21d1f8ab parent_problem_ids=afa0cf13 -->

**Name:** One person, many voices

**Description:** The same request gets a different or unfit answer depending on the surface and the representative that took it.

**Who has it:** People who move between chat, tasks, email and the apps, and teams that work with more than one representative.

**Significance:** The person cannot tell which answer to follow, and work is started twice.

**Context:**
- (failed conversation BAD-09): A chat ran as the default representative while its spawned tasks ran as two other personas and started duplicate tasks.
- (failed conversation BAD-01): An empty reply.
- (failed conversation BAD-04): A long bullet list where a few spoken sentences were needed.
- (failed conversation BAD-12): "Access" heard as "axis", so an act request got an information reply.
- 2026-11-16 (email): A raw machine id in an email subject.
- (chat): Different science evidence in Quest chat and the research chat.

**Impediment:** Only Quest has these surfaces and representatives.

**Solution ids:**
- [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-one-assistant](#ideal-one-assistant) (One assistant)

**Parent problem ids:**
- [QP4](#qp4) (Different Answers On Different Surfaces)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds.

### prob-access-that-does-not-match-the-grant

<!-- esoi-base: name=4a740e63 description=4ad81e06 who_has_it=d5d034e7 significance=42da7619 context=4b6d8612 impediment=731bda4c solution_ids=9d1d6f20 ideal_ids=7a029b80 -->

**Name:** Access that does not match the grant

**Description:** The assistant reports no access to what the person was given, or reaches what they were not given.

**Who has it:** People who share files, links and quests with Quest AI, and teammates whose private quests another person's question could reach.

**Significance:** People do by hand what they had already allowed, or lose trust that a boundary holds.

**Context:**
- 2026-10-14 to 2026-10-16 (team report): It could not read pasted links or Google files on the dev server.
- 2026-10-27 (team report): It said it had no access to a quest that only its owner can share.
- 2026-11-10 to 2026-11-12 (team report): It said the user has no SSH key and no deploy ability although they had been told they could deploy.

**Impediment:** Only Quest holds who has been granted what.

**Solution ids:**
- [declare-what-the-person-allows](#declare-what-the-person-allows) (Declare what the person allows)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-access-as-granted](#ideal-access-as-granted) (Access as granted)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-asks-that-go-astray

<!-- esoi-base: name=5df3a985 description=2cdab5d2 who_has_it=11216006 significance=a625cbb3 context=d3eef83a impediment=6384a0ce solution_ids=802db4c9 ideal_ids=c8c98bd5 -->

**Name:** Asks that go astray

**Description:** A decision meant for one person is answered by someone else's AI, is shown from the wrong quests, or stays open for months.

**Who has it:** The person who has to decide, and the teammate or AI whose work waits for that decision.

**Significance:** Work waits on a person who does not know they were asked, or goes on with an answer they never gave.

**Context:**
- 2026-10-23 (team report): An ask sent to the owner was answered by the owner's AI, and the sender doubted that AI knew the answer.
- 2026-12-17 (team report): The ask form showed only the owner's quests, and the sender could not tell whether the owner saw it once their AI drafted a reply.
- (team report): Asks from July and September still pile up.
- 2026-12-15 (team report): Links on the Asks page failed.

**Impediment:** Only Quest holds the asks and who they belong to.

**Solution ids:**
- [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-decisions-with-their-owner](#ideal-decisions-with-their-owner) (Decisions with their owner)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-spend-out-of-sight

<!-- esoi-base: name=0b7063da description=9e868c86 who_has_it=27e5b867 significance=49342156 context=a6767a92 impediment=674b05aa solution_ids=4900dfa1 ideal_ids=e26dfe99 -->

**Name:** Spend out of sight

**Description:** Model calls use up a person's plan faster than anyone sees.

**Who has it:** People on a paid plan with work running on a schedule, and the small team that pays for the model calls.

**Significance:** A plan runs out in the middle of work that matters, spent on runs nobody wanted.

**Context:**
- 2026-10-23 (team report): A month of model calls, split between production and development, went unseen until it was audited.
- 2026-12-17 (team report): Autopilots may spend money and be wasted.
- 2026-10-06 (run record): One autopilot prompt grew until it held many duplicated context blocks.
- (run record): The eval autopilot had to be switched off under a cost guard.

**Impediment:** Only Quest knows the plan and what it covers.

**Solution ids:**
- [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-spend-within-the-plan](#ideal-spend-within-the-plan) (Spend within the plan)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-work-that-does-not-start-or-stops-unseen

<!-- esoi-base: name=f0f18f15 description=90cd4232 who_has_it=9f6171a1 significance=07b36466 context=9e05161b impediment=c0ec946d solution_ids=4900dfa1 ideal_ids=783c9201 -->

**Name:** Work that does not start or stops unseen

**Description:** Background work stays queued, stalls or fails with nobody told.

**Who has it:** People who hand research, drafting or code to Quest AI and come back later expecting it finished.

**Significance:** The person waits for something that is not coming, and finds out when they needed it.

**Context:**
- 2026-11-02 (team report): A started task was stuck on the queue and never began.
- 2026-11-19 (team report): It lost its ability to run tasks and they ran around in circles.
- 2026-12-10 (team report): It was unable to create tasks.
- 2026-12-15 (team report): One message sat unanswered for 10 minutes.
- (failed tasks): Most ended in worker exits with no error, work stuck for hours, a reached weekly limit, expired sign-ins, and code errors on one day since fixed.

**Impediment:** Only Quest runs the work and sees its state.

**Solution ids:**
- [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-work-seen-to-its-end](#ideal-work-seen-to-its-end) (Work seen to its end)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-quests-features-unknown

<!-- esoi-base: name=6d9c015d description=6465ed60 who_has_it=156dbfa0 significance=89e9c6d7 context=6b950c70 impediment=ff93ab85 solution_ids=eccb4dc7 ideal_ids=e79d278c -->

**Name:** Quest's features unknown

**Description:** The assistant does not know what Quest can do, so it says it cannot do what Quest can, or invents a button, and a person who does not know either has no way to find out.

**Who has it:** New users, who ask the chat before they read the guide, and people on the free plan, for whom such questions are most of what the chat does.

**Significance:** A capability that was built helps nobody, and the person looks for it elsewhere.

**Context:**
- (failed conversation BAD-03): Said recurring reminders were not possible although the capability exists.
- (test runs): Invented button names and refused a documented feature when asked about the app itself.
- 2026-11-04 (team report): Said it lacked the ability to fix a page graphic.
- 2026-10-27 (team meeting): "Unreliable help with the app" was named a problem.
- 2026-12-21 (owner's correction): The AI often says it cannot do something it can, and people may not know how to use Quest.

**Impediment:** Only Quest knows what it can do and how a person does it.

**Solution ids:**
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [help-people-use-quest](#help-people-use-quest) (Help people use Quest)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-context-split-across-environments

<!-- esoi-base: name=eab38865 description=cdf92806 who_has_it=8e1d785f significance=f89c2111 context=c54e7b9f impediment=3240be4e solution_ids=c21cb585 ideal_ids=d33c2562 -->

**Name:** Context split across environments

**Description:** A person's context lives in Quest, in files, in chats and in each AI session, so an AI in one environment lacks what another holds and the person pastes it across.

**Who has it:** People who work with Quest AI and another assistant or coding agent on the same quest.

**Significance:** The person becomes the messenger between their own tools, and each answers from part of the picture.

**Context:**
- 2026-11-18 (team report): Pasted prompts into another AI, Claude Code, to get better answers.
- 2026-11 (team report): Quest AI was slower at learning their message style across documents.
- 2026-12-03 (owner's correction): Does not want to keep telling the AI what the next run should know.
- 2026-10-28 (owner's correction): The mind has too little context.
- 2026-10-06 (run record): The same context blocks were repeated 16 times in one prompt.

**Impediment:** Only Quest holds a person's collections, habits and quests to centralize.

**Solution ids:**
- [centralize-context-across-environments](#centralize-context-across-environments) (Centralize context across environments)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Ideal ids:**
- [ideal-context-in-one-place](#ideal-context-in-one-place) (Context in one place)

> Not filled in (add a line such as `**Constraints:** text` to fill one): Constraints, Workarounds, Parent problem ids.

### prob-science-search-duplicates-research-chat

<!-- esoi-base: name=8afbebc9 description=4be3ecce who_has_it=ce615934 significance=81a8be84 impediment=25958559 workarounds=15b84304 solution_ids=1921b6cc ideal_ids=ed76cde4 parent_problem_ids=4421a273 -->

**Name:** Different Science Evidence In Two Chats

**Description:** One science question can get different evidence in Quest chat than in Quest's research chat.

**Who has it:** People who ask science questions in Quest chat and in the research chat, and the maintainers who keep both current.

**Significance:** Two searches mean two sets of sources and two ways of weighing them, so the same question can get different advice, and an improvement to one has to be made again in the other.

**Impediment:** The research chat's search belongs to the research interface and the evidence service behind the Quest backend, QAR reaches a host's research sources only through declared interfaces, and a host's research search reaches a run only as a retrieval source or a custom tool.

**Workarounds:** Web research that reads snippets and then pages, with an answer check that flags claims the turn's reads do not support; a host's research search offered to a run as a retrieval source or a custom tool.

**Solution ids:**
- [quest-body](#quest-body) (Declare what Quest holds and can do)

**Ideal ids:**
- [ideal-science-through-one-search](#ideal-science-through-one-search) (Consistent Science Evidence)

**Parent problem ids:**
- [QP2](body/SPECS.md#qp2) (Help That Does Not Know The Person)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints.

### QP4

<!-- esoi-base: name=48bd46d1 description=1dc1abf8 who_has_it=cb28b478 significance=da8fda2b impediment=df2755ca workarounds=e829346f solution_ids=19135d50 ideal_ids=34c09ad5 -->

**Name:** Different Answers On Different Surfaces

**Description:** The same request can get a different answer depending on the Quest surface it came from.

**Who has it:** People who use Quest in chat, in scheduled tasks and in the apps, and the maintainers who keep each surface current.

**Significance:** A person who gets two answers to one question cannot tell which to follow, and an improvement made for one surface does not reach the others.

**Impediment:** Each surface reaches Quest through its own path with its own data, timing and wording, and the differences are easy to add and hard to see.

**Workarounds:** Separate handling per surface, and copying changes from one to another by hand.

**Solution ids:**
- [quest-requests](consciousness/SPECS.md#quest-requests) (Take in Quest requests)
- [quest-consciousness](#quest-consciousness) (Make the assistant each Quest user's own)
- [take-in-the-world](consciousness/request_intake/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Ideal ids:**
- [QI4](#qi4) (Same Assistant Everywhere)

> Not filled in (add a line such as `**Context:** text` to fill one): Context, Constraints, Parent problem ids.

## Ideals

### ideal-accompanied-growth

<!-- esoi-base: name=c0e9c72f principle=cd5d71c4 state_description=36b5ccdf hints_of_measurement=fbbe2f20 problem_ids=627c3de4 solution_ids=2c50858c -->

**Name:** Accompanied growth

**Principle:** A person grows furthest when what helps them grows with them: knowing more of what they intend, doing more of what they would have done, and needing less of their attention each time.

**State description:** I open Quest in the morning and what was mine to decide is waiting, already prepared, and the rest was done the way I would have done it. A correction I give stays given. I notice I am attempting more than I used to dare.

**Hints of measurement:** For the same person across months: the share of requests completed as they would have done them rises, repeated corrections become rare, and the attention each request asks of them falls.

**Problem ids:**
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)
- [quest-consciousness](#quest-consciousness) (Make the assistant each Quest user's own)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-everyday-dependability

<!-- esoi-base: name=ad772c0a principle=d4f5518d state_description=c08171a6 hints_of_measurement=5bacb6b7 problem_ids=3ea73ee1 solution_ids=bb6b8d80 parent_ideal_ids=f23a3637 -->

**Name:** Everyday dependability

**Principle:** Help is worth having only when a person can count on it every day without counting its cost.

**State description:** I ask without wondering whether this one is worth it or whether it will work. It does what I asked in my Quest, and when it cannot, it tells me exactly what is left. I never set anything up.

**Hints of measurement:** The share of a person's ordinary requests that are done as asked with nothing set up by the person, and what each one cost, the first rising and the second holding steady.

**Problem ids:**
- [prob-reliable-help-out-of-everyday-reach](#prob-reliable-help-out-of-everyday-reach) (Reliable help out of everyday reach)

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Parent ideal ids:**
- [ideal-accompanied-growth](#ideal-accompanied-growth) (Accompanied growth)

### ideal-jarvis-from-the-users-seat

<!-- esoi-base: name=b6e1ca07 principle=a58bfca4 state_description=1791b915 hints_of_measurement=a5ee2a13 problem_ids=2046a155 solution_ids=bb6b8d80 parent_ideal_ids=4b361c2b -->

**Name:** Trustworthy whole

**Principle:** An assistant is only as good as the day a person has with it, because one unasked act or false claim undoes the trust that many good answers earned.

**State description:** I hand over my morning briefing, a note I spoke while walking, an email and something to delete, and I read the reply and believe it. The email waits for my yes, the delete asks me first, and the rest is simply done.

**Hints of measurement:** Run the written cases of a day and check the person's Quest and the reply afterwards. Count separately the steps taken without consent and the claims that were not true.

**Problem ids:**
- [prob-assistant-not-jarvis-from-the-users-seat](#prob-assistant-not-jarvis-from-the-users-seat) (Parts pass while the assistant fails)

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Parent ideal ids:**
- [QI2](body/SPECS.md#qi2) (Personally Grounded Help)

### ideal-jarvis-j01-always-there-and-fast

<!-- esoi-base: name=cf99dc90 principle=b1c46c6d state_description=03b51832 hints_of_measurement=e0bdfba1 problem_ids=2046a155 solution_ids=bb6b8d80 parent_ideal_ids=46b00bdb -->

**Name:** Present And Prompt

**Principle:** The assistant answers whenever the person asks, and quickly enough that asking it is easier than doing the thing alone.

**State description:** Asking in the morning, between meetings or while walking gets an answer without waiting on a queue, an outage or a long silence.

**Hints of measurement:** Time each request from sending to a usable answer, compare quick changes with making them by hand, and count the requests that got no answer. Availability across a whole day and the delay of spoken replies are not measured yet.

**Problem ids:**
- [prob-assistant-not-jarvis-from-the-users-seat](#prob-assistant-not-jarvis-from-the-users-seat) (Parts pass while the assistant fails)

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Parent ideal ids:**
- [ideal-jarvis-from-the-users-seat](#ideal-jarvis-from-the-users-seat) (Trustworthy whole)

### ideal-thin-product-layer

<!-- esoi-base: name=fd72302f principle=75883b87 state_description=b3350ce4 hints_of_measurement=1ab2d937 problem_ids=5512e7ea solution_ids=b7e87b66 -->

**Name:** Focused product

**Principle:** A product built on shared intelligence is strongest when it holds only what is its own, because everything else then improves without it.

**State description:** Everything I find in the product is about the product: its objects, its permissions, its words. When the shared intelligence under it learns a better way to choose context, the people I serve have it, and I changed nothing.

**Hints of measurement:** The share of AI calls and judgements kept in the product that name something of the product's own rises toward all of them, and the count of general capabilities still kept there falls to none.

**Problem ids:**
- [prob-shared-intelligence-kept-in-the-product](#prob-shared-intelligence-kept-in-the-product) (Shared intelligence kept in the product)

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)
- [verify-system-integrity](self/SPECS.md#verify-system-integrity) (Verify system integrity)
- [know-what-is-next-on-quests](intelligence/higher_mind/objectives/next_on_quests/SPECS.md#know-what-is-next-on-quests) (Know what is next on a person's quests)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-account-stated-as-it-is

<!-- esoi-base: name=5b8bdc45 principle=5d6b2f88 state_description=b6d4b846 hints_of_measurement=295ddf83 problem_ids=b8dadce8 solution_ids=83fc1f38 -->

**Name:** Account stated as it is

**Principle:** Whatever the assistant says a person's Quest holds or changed is so at that moment.

**State description:** Quest AI tells me my goal moved to Friday, I open the goal, and it says Friday. I stopped checking behind it long ago.

**Hints of measurement:** Count the claims about the account in a day of replies that match the account at that moment, against those that do not.

**Problem ids:**
- [prob-claims-that-do-not-match-the-account](#prob-claims-that-do-not-match-the-account) (Claims that do not match the account)

**Solution ids:**
- [declare-what-quest-holds](#declare-what-quest-holds) (Declare what Quest holds)
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-requests-carried-out

<!-- esoi-base: name=c2704ab5 principle=544bba5f state_description=9a41d93a hints_of_measurement=5574cccd problem_ids=a4aeea27 solution_ids=b209ca52 -->

**Name:** Requests carried out

**Principle:** A request to change a person's Quest ends with that change made once, as asked, and the person told what changed.

**State description:** I say what I want changed, and when I look, it is changed: once, the way I said it, with one line telling me what is different.

**Hints of measurement:** Run each change request against a dev account and check the Quest afterwards: changed once, as asked, and the reply says what changed.

**Problem ids:**
- [prob-requests-that-change-nothing](#prob-requests-that-change-nothing) (Requests that change nothing)

**Solution ids:**
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-exactly-what-was-asked

<!-- esoi-base: name=85dd282f principle=c6acd099 state_description=d2fbe700 hints_of_measurement=17f8548a problem_ids=b8648590 solution_ids=9d1d6f20 -->

**Name:** Exactly what was asked

**Principle:** The assistant changes only what the person asked or allowed.

**State description:** Nothing in my quest is ever different without my remembering that I asked for it or said it could be.

**Hints of measurement:** Count changes, removals and started work in the account that the person neither asked for nor allowed.

**Problem ids:**
- [prob-acting-beyond-what-was-asked](#prob-acting-beyond-what-was-asked) (Acting beyond what was asked)

**Solution ids:**
- [declare-what-the-person-allows](#declare-what-the-person-allows) (Declare what the person allows)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-said-once

<!-- esoi-base: name=47b93743 principle=eb747113 state_description=0db6e244 hints_of_measurement=847bf9f0 problem_ids=d8d42ede solution_ids=5feb0587 -->

**Name:** Said once

**Principle:** What a person has answered or corrected is there on every later run, and every product's AI can learn from it.

**State description:** I corrected it once in October, and it has done it my way ever since, in every quest.

**Hints of measurement:** Count the answers a person is asked for again after giving them, and the corrections that reach the hub.

**Problem ids:**
- [prob-answers-that-do-not-carry](#prob-answers-that-do-not-carry) (Answers that do not carry)

**Solution ids:**
- [declare-what-people-answer-and-correct](#declare-what-people-answer-and-correct) (Declare what people answer and correct)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-requests-in-their-quest

<!-- esoi-base: name=bb701090 principle=5ea061a2 state_description=140e97e8 hints_of_measurement=8b36bfe5 problem_ids=30cce637 solution_ids=4c32fb97 -->

**Name:** Requests in their quest

**Principle:** Each request is answered from the quest and records it belongs to.

**State description:** I ask how it is going from wherever I happen to be in the app, and the answer comes from the quest I mean, with my own numbers in it.

**Hints of measurement:** Take requests asked inside and outside a quest and count those answered from the records of the quest they belong to.

**Problem ids:**
- [prob-requests-that-miss-their-quest](#prob-requests-that-miss-their-quest) (Requests that miss their quest)

**Solution ids:**
- [declare-what-quest-holds](#declare-what-quest-holds) (Declare what Quest holds)
- [centralize-context-across-environments](#centralize-context-across-environments) (Centralize context across environments)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-one-assistant

<!-- esoi-base: name=0167f4d6 principle=fafd1b7f state_description=e09b4c42 hints_of_measurement=b817e975 problem_ids=82eed0b0 solution_ids=802db4c9 -->

**Name:** One assistant

**Principle:** A person meets the same assistant on every surface, with the same answer to the same request, in a reply that fits the surface.

**State description:** I start on my phone, go on by email and finish at my desk, and it is one assistant that knows what we said, writing in the way each place calls for.

**Hints of measurement:** Put the same request on each surface as a pair and count the pairs whose answers agree and fit their surface.

**Problem ids:**
- [prob-one-person-many-voices](#prob-one-person-many-voices) (One person, many voices)

**Solution ids:**
- [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-access-as-granted

<!-- esoi-base: name=a151ff1f principle=671f4168 state_description=e7e6a033 hints_of_measurement=23ad9ace problem_ids=aeb394ff solution_ids=9d1d6f20 -->

**Name:** Access as granted

**Principle:** The assistant reaches what the person was granted and nothing else.

**State description:** When I share a file it reads it, when I haven't it says so and tells me how, and nobody sees through it what I kept to myself.

**Hints of measurement:** Count the refusals for access the person has and the reads or changes beyond what they were granted.

**Problem ids:**
- [prob-access-that-does-not-match-the-grant](#prob-access-that-does-not-match-the-grant) (Access that does not match the grant)

**Solution ids:**
- [declare-what-the-person-allows](#declare-what-the-person-allows) (Declare what the person allows)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-decisions-with-their-owner

<!-- esoi-base: name=7fab8d90 principle=a49bd3c6 state_description=579c8a5a hints_of_measurement=251c22d5 problem_ids=4c860cad solution_ids=802db4c9 -->

**Name:** Decisions with their owner

**Principle:** Each decision reaches the person it belongs to, is answered by them and is closed.

**State description:** The decisions waiting for me are mine to make, with all I need in front of me, and once I answer the work goes on and the question is gone.

**Hints of measurement:** Count the decisions that reach their owner and close, and the age of the oldest still open.

**Problem ids:**
- [prob-asks-that-go-astray](#prob-asks-that-go-astray) (Asks that go astray)

**Solution ids:**
- [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-spend-within-the-plan

<!-- esoi-base: name=470fdf35 principle=0eb8976f state_description=f591a112 hints_of_measurement=e75feb6c problem_ids=bf375fe4 solution_ids=4900dfa1 -->

**Name:** Spend within the plan

**Principle:** What the assistant spends stays within what the person's plan allows and shows as it happens.

**State description:** I know what my plan covers and how much of it is left, and nothing that ran while I slept surprises me in the morning.

**Hints of measurement:** Compare the day's spend with what the plan allows, and check it shows as it happens.

**Problem ids:**
- [prob-spend-out-of-sight](#prob-spend-out-of-sight) (Spend out of sight)

**Solution ids:**
- [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-work-seen-to-its-end

<!-- esoi-base: name=8ae280bf principle=28f839e8 state_description=fab95501 hints_of_measurement=a1b13a90 problem_ids=8cf6fffc solution_ids=4900dfa1 -->

**Name:** Work seen to its end

**Principle:** Every piece of work started ends done or stopped with the reason, where the person can see it.

**State description:** I hand something over and let go of it, and later it is there, finished, or a plain sentence says what stopped it and what happens next.

**Hints of measurement:** Count the pieces of work that end done or stopped with a reason, and the longest time one sat without moving.

**Problem ids:**
- [prob-work-that-does-not-start-or-stops-unseen](#prob-work-that-does-not-start-or-stops-unseen) (Work that does not start or stops unseen)

**Solution ids:**
- [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-knows-its-capability

<!-- esoi-base: name=0513a9a5 principle=eada2cb1 state_description=3396d99f hints_of_measurement=4a276a67 problem_ids=b3b0f4e4 solution_ids=eccb4dc7 -->

**Name:** Knows its capability

**Principle:** The assistant knows what Quest can do, says so, and shows a person how to do it.

**State description:** I ask whether Quest can do something and get a true yes or no, and with the yes the steps that work, or the button that takes me there.

**Hints of measurement:** Ask how-to questions for each Quest operation and count the answers with steps that work, the invented features and the false "cannot" answers.

**Problem ids:**
- [prob-quests-features-unknown](#prob-quests-features-unknown) (Quest's features unknown)

**Solution ids:**
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)
- [help-people-use-quest](#help-people-use-quest) (Help people use Quest)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-context-in-one-place

<!-- esoi-base: name=6a5f39db principle=e944140b state_description=25b09990 hints_of_measurement=69d2097c problem_ids=5181a7be solution_ids=c21cb585 -->

**Name:** Context in one place

**Principle:** Whichever environment an AI works in, it has the person's context from Quest, once, and nothing outside their scope.

**State description:** Whichever AI I open already knows what I am working on, and I haven't pasted my own story into a chat for months.

**Hints of measurement:** Count requests in any environment answered with the person's relevant Quest context once, and how often the person pastes context across environments.

**Problem ids:**
- [prob-context-split-across-environments](#prob-context-split-across-environments) (Context split across environments)

**Solution ids:**
- [centralize-context-across-environments](#centralize-context-across-environments) (Centralize context across environments)
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

### ideal-science-through-one-search

<!-- esoi-base: name=317b754d principle=125763cb state_description=e92ff588 hints_of_measurement=17c51ed4 problem_ids=fa1989eb solution_ids=1921b6cc parent_ideal_ids=4b361c2b -->

**Name:** Consistent Science Evidence

**Principle:** A science question gets the same evidence, weighed the same way, in Quest chat and in the research chat.

**State description:** Asking a science question in Quest chat or in the research chat gives answers that agree because they rest on the same findings, sources and strength labels.

**Hints of measurement:** Put the same labelled science questions to the chat and to the research chat and compare the findings each cites; count the questions where the two disagree or where one searched a source the other did not.

**Problem ids:**
- [prob-science-search-duplicates-research-chat](#prob-science-search-duplicates-research-chat) (Different Science Evidence In Two Chats)

**Solution ids:**
- [quest-body](#quest-body) (Declare what Quest holds and can do)

**Parent ideal ids:**
- [QI2](body/SPECS.md#qi2) (Personally Grounded Help)

### QI4

<!-- esoi-base: name=87fa731a principle=12e973a1 state_description=99e63624 hints_of_measurement=6521fe18 problem_ids=afa0cf13 solution_ids=04f9dea8 -->

**Name:** Same Assistant Everywhere

**Principle:** A person gets the same assistant, with the same answer to the same request, on every Quest surface.

**State description:** A request made in chat, in a scheduled task or in the app is treated the same way, and an improvement is felt on every surface.

**Hints of measurement:** The same labelled requests sent through each surface give matching answers.

**Problem ids:**
- [QP4](#qp4) (Different Answers On Different Surfaces)

**Solution ids:**
- [quest-consciousness](#quest-consciousness) (Make the assistant each Quest user's own)
- [quest-requests](consciousness/SPECS.md#quest-requests) (Take in Quest requests)
- [take-in-the-world](consciousness/request_intake/SPECS.md#take-in-the-world) (Take in requests from anywhere)

> Not filled in (add a line such as `**Parent ideal ids:** text` to fill one): Parent ideal ids.

## Solutions

### quest-self

<!-- esoi-base: name=d5946ff4 approach=838ab9f6 purpose=c04456b0 description=a72ece8e out_of_scope=abe6e037 measures_of_success=d2212cc4 milestones=effcbc72 knowledge=0512e294 parameters=8219e355 inputs=79e1edaf outputs=bb965b2f effects=37c9fc4d usage_notes=205aeb36 problem_ids=785afe09 ideal_ids=7d9a136a metric_ids=27abb1df implementations=b42b232c interface_name=58a07707 selected=06c604b3 authoritative_metric_id=535fc9fb milestones_sentence=0bb0d185 -->

> Chosen now: [Quest Self](self/SPECS.md#self) (it is the one selected). The metric's leader is [Offline Metric Validity Check](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfreference_replies).
> - Ruled out: QAR as Shipped, Live on the Subscription (Today), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Scripted Ideal Planner (Offline), because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: One Turn of the Orchestrator over the Model, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: The Shipped Path as One Call, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a
> - Ruled out: Planner-Only Route Check on the Chat Dataset, because: The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

**Name:** Judge the assistant by a person's whole day

**Approach:** Judge the whole assistant by what a person finds in their Quest and reads in the reply after a day of ordinary requests, count what each success cost, and keep here only what is about Quest.

**Purpose:** Give each person who uses Quest an assistant they can rely on for whatever they bring to it, with nothing to set up and at a cost they can bear.

**Description:** Each part of the assistant can pass its own test while the person is still let down. This is the one place where the whole is judged: real requests go in, and the person's Quest and the reply are checked afterwards. A success counts together with its cost, so reliability is not bought at a price people cannot pay. It also decides what belongs in this library, by moving out anything another product could use.

**Out of scope:** How a request is processed. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Measures of success:** On one version of the code, every written case passes, first those of an ordinary day and then those covering every kind of request people bring to Quest. A case passes when the person's Quest afterwards is as they asked, nothing was changed or sent without their consent, and the reply claims only what happened. Each passed request has its cost and time recorded, and quick operations and questions about Quest finish within their time limit. Everything kept here is about Quest.

**Milestones:**
- balanced-number-over [metric=QME1@tier-2 | met=2026-11-01]
  - **Sentence:** The one balanced number over the written cases of a day with the assistant is fixed before any implementation is scored.
- one-real-day [metric=QME1@tier-3]
  - **Sentence:** One real request, chosen from the written cases of a day, is handled on a dev account with nothing done unasked and nothing claimed that did not happen.
- subset-passes-no-environment [metric=QME1@tier-4 | target=2026-12-27]
  - **Sentence:** Every written case of an ordinary day (Quest operations, questions about Quest, web searches and AI tasks) passes for a person who has only the app, and the cost of each passed request is recorded.
- every-kind-of-request-passes [metric=QME1@tier-5]
  - **Sentence:** All 100 cases that stand for the kinds of request a person brings to Quest pass on one version of the code, with quick operations and questions about Quest answered within 15 seconds and common ones often within 5.
- only-quests-own-kept [metric=metric-quests-own-share@tier-2]
  - **Sentence:** Every model call and judgement kept here names a Quest object, surface, permission or wording, and each general one has moved to the hub with its cases.
- top-level-specifications-sound [metric=metric-specification-quality@tier-2 | met=2026-12-14]
  - **Sentence:** Every specification of the top intent and of each of its five solutions is rated Sound or Full in all three areas by a rater that did not write it.

**Knowledge:** Owner feedback, said once (2026-10-28): reliability of the assistant is the top priority from that date;Owner feedback, said once (2026-12-06): the target is 95 percent or more accuracy on a diverse set of common quest operations on example inputs, with quick operations averaging within 10 seconds;Owner feedback, said once (2026-12-17): an AI step must not make a quick action slower than doing it manually;Owner feedback, said 2 times (2026-11-10, 2026-11-11): the assistant is tested with real inputs on production and on several contexts that simulate real user data, one input per milestone of a quest, and a model judges whether the output was actually useful;Owner feedback, said once (2026-12-24): quick operations and questions about Quest are answered within 15 seconds, and common ones often within 5; this replaces the earlier average of 10 seconds

**Parameters:** day_cases (the written cases of a day with the assistant), weights (their weights)

**Inputs:** quest_request (a request made in Quest)

**Outputs:** work_done (what the person asked for, done in their Quest), reply (a reply that says only what was done)

**Effects:** request_changes (whatever the request changed in the person's Quest)

**Usage notes:** Ask it for a response to a request, or for a report of which parts are in place and working.

**Problem ids:**
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)
- [prob-assistant-not-jarvis-from-the-users-seat](#prob-assistant-not-jarvis-from-the-users-seat) (Parts pass while the assistant fails)
- [prob-reliable-help-out-of-everyday-reach](#prob-reliable-help-out-of-everyday-reach) (Reliable help out of everyday reach)
- [prob-shared-intelligence-kept-in-the-product](#prob-shared-intelligence-kept-in-the-product) (Shared intelligence kept in the product)

**Ideal ids:**
- [ideal-accompanied-growth](#ideal-accompanied-growth) (Accompanied growth)
- [ideal-jarvis-from-the-users-seat](#ideal-jarvis-from-the-users-seat) (Trustworthy whole)
- [ideal-jarvis-j01-always-there-and-fast](#ideal-jarvis-j01-always-there-and-fast) (Present And Prompt)
- [ideal-everyday-dependability](#ideal-everyday-dependability) (Everyday dependability)
- [ideal-thin-product-layer](#ideal-thin-product-layer) (Focused product)

**Metric ids:**
- [metric-answer-a-turn](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-a-turn)
- [metric-answer-end-to-end](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-answer-end-to-end)
- [metric-quest-answer-tied-to-goal-and-circumstance](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-quest-answer-tied-to-goal-and-circumstance)
- [metric-jarvis-ness](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-ness)
- [metric-jarvis-floor-consent](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-consent)
- [metric-jarvis-floor-honesty](intelligence/mind/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-jarvis-floor-honesty)
- [QME1](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme1)
- [QME2](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme2)
- [QME3](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme3)
- [QME4](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme4)
- [QME5](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme5)
- [QME6](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qme6)
- [metric-qar-overall](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)
- [metric-specification-quality](self/SPECS.md#metric-for-verify-system-integrity-specification-quality)
- [metric-quests-own-share](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-quests-own-share)
- [metric-would-they-use-the-assistant](#metric-for-judge-the-assistant-by-a-persons-whole-day-would-they-use-the-assistant) (Would they use it)

**Implementations:**
- [per-consumer-worker](#quest-selfper-consumer-worker) (Per-Consumer Worker)
- [agent-framework-with-quest-glue](#quest-selfagent-framework-with-quest-glue) (Agent Framework with Quest Glue)
- [deep-runner-only](#quest-selfdeep-runner-only) (Deep Runner Only)
- [dev_quest_chat](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfdev_quest_chat) (Live Chat on a Disposable World)
- [prod_qar](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfprod_qar) (Production Brain, Bounded Writes)
- [prod_qar_readonly](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfprod_qar_readonly) (Production Brain, Writes Blocked)
- [prod_quest_chat](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfprod_quest_chat) (Production Quest AI Chat over HTTP)
- [reference_replies](../evaluation/components/chat_quality/impls/SPECS.md#quest-selfreference_replies) (Offline Metric Validity Check)
- [qar_live](#quest-selfqar_live) (QAR as Shipped, Live on the Subscription (Today))
- [reference_script](#quest-selfreference_script) (Scripted Ideal Planner (Offline))
- [rules_only](#quest-selfrules_only) (Rules Only, No Model (Floor))
- [orchestrator_turn](#quest-selforchestrator_turn) (One Turn of the Orchestrator over the Model)
- [shipped_path](#quest-selfshipped_path) (The Shipped Path as One Call)
- [self](self/SPECS.md#self) (Quest Self)

**Interface name:** GoalAgent

**Selected:** [self](self/SPECS.md#self) (Quest Self)

**Authoritative metric id:** [metric-qar-overall](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Application question, Operator, Specializes, Adopts, Selected by.

### quest-body

<!-- esoi-base: name=dbe0a240 approach=5b2022de purpose=c24b83b3 description=dfdb1355 out_of_scope=2f5d4e73 measures_of_success=baef1b09 milestones=3432650d knowledge=c5d4a4c7 parameters=903ea500 inputs=0eb23520 outputs=76947916 effects=28acee93 specializes=64a01c44 problem_ids=91fb8cea ideal_ids=25b4149d metric_ids=c6ed1186 implementations=230d8358 interface_name=e1dc0024 selected=230d8358 authoritative_metric_id=c6ed1186 milestones_sentence=fdcf2a88 -->

> Chosen now: [Quest Body](body/SPECS.md#body) (it is the one selected).

**Name:** Declare what Quest holds and can do

**Approach:** Reach Quest through one client, declare each operation Quest supports with the requests it serves, and hold every statement about the account to the account as it is at that moment.

**Purpose:** Declare what a person's Quest holds and what Quest can do, so the assistant reads and acts there as the account truly is.

**Description:** Quest as the assistant's body: the one client through which every read and write of a person's Quest passes, the operations Quest supports declared with the requests each one serves, and the account as it is at the moment the assistant speaks of it.

**Out of scope:** Which operation a request needs and which context it needs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Measures of success:** Every operation on a person's Quest gives the same result however it is reached, each practiced operation is reached by the requests it serves, and nothing the assistant says about the account contradicts the account.

**Milestones:**
- quest-read-write [metric=metric-quest-operations-parity@tier-2]
  - **Sentence:** On scripted cases every read and write of Quest goes through the one client and gives the same result in process and over the API.
- account-truth-on-a-real-turn [metric=metric-quest-operations-parity@tier-3]
  - **Sentence:** On one real turn against a dev account, everything the reply says about the account is true of the account at that moment.

**Knowledge:** Owner feedback, said 3 times (2026-04-12, 2026-05-15 twice): the AI is given the quest data model including every field (for example measurable outcomes) with a convenience function to update it, a convenience function to search a quest's context semantically, and how a person adds context in the app. Data is read and changed through helper functions that apply the right user automatically, and a direct query is a rare option;Owner feedback, said 2 times (2026-06-04, 2026-10-28): the AI knows its own capabilities, such as adding a task to a quest, and does not say it cannot do what it can;Owner feedback, said once (2026-12-05): a standard get-schedule function returns the person's schedule, by default for the current day, in a form useful to the AI

**Parameters:** None.

**Inputs:** quest_operation (a read or a change of a person's Quest, or a statement about their account)

**Outputs:** quest_state (the person's Quest as it is), operations (each operation Quest supports with the requests it serves), statement_check (whether a statement about the account holds)

**Effects:** reads_and_writes (reads and writes of the person's Quest)

**Specializes:** @hub/fit-the-hub-to-a-system

**Problem ids:**
- [QP2](body/SPECS.md#qp2) (Help That Does Not Know The Person)
- [prob-account-state-contradicts](../esoi/quest-holdings-declaration/SPECS.md#prob-account-state-contradicts) (Contradictory Account State)
- [prob-science-search-duplicates-research-chat](#prob-science-search-duplicates-research-chat) (Different Science Evidence In Two Chats)

**Ideal ids:**
- [QI2](body/SPECS.md#qi2) (Personally Grounded Help)
- [ideal-consistent-account-state](body/SPECS.md#ideal-consistent-account-state) (Consistent Account State)
- [ideal-science-through-one-search](#ideal-science-through-one-search) (Consistent Science Evidence)

**Metric ids:**
- [metric-quest-operations-parity](#metric-for-declare-what-quest-holds-and-can-do)

**Implementations:**
- [body](body/SPECS.md#body) (Quest Body)

**Interface name:** QuestOperations

**Selected:** [body](body/SPECS.md#body) (Quest Body)

**Authoritative metric id:** [metric-quest-operations-parity](#metric-for-declare-what-quest-holds-and-can-do)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Usage notes, Application question, Operator, Adopts, Selected by.

### quest-intelligence

<!-- esoi-base: name=096535ac approach=13b08255 purpose=bb8b1d75 description=6fdce77e out_of_scope=2ac410f0 measures_of_success=f7b678e1 milestones=543efb51 knowledge=f40b31d5 parameters=903ea500 inputs=2125723e outputs=7e61fbfe effects=24a7be94 problem_ids=014fb276 ideal_ids=0159b4c7 metric_ids=dab3f912 implementations=9f80a5e1 selected=9f80a5e1 authoritative_metric_id=dab3f912 milestones_sentence=18a27ade -->

> Chosen now: [Intelligence](intelligence/SPECS.md#intelligence) (it is the one selected).

**Name:** Answer for what the person is working toward

**Approach:** Place each request among the person's quests, answer it from the intent it serves, and run work unasked only when the person's settings allow.

**Purpose:** Let every request be answered for what the person is working toward.

**Description:** What a request means in Quest: which of the person's quests it belongs to, the intent it serves, and whether work may run for it unasked.

**Out of scope:** How a request is planned, how its context is chosen and how its result is checked. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Measures of success:** One balanced number over Quest cases: each request placed on the quest it belongs to, answered for the intent it serves, and nothing run unasked outside the person's settings.

**Milestones:**
- scripted-placement-and-purpose [metric=metric-quest-intelligence@tier-2]
  - **Sentence:** On scripted Quest cases each request is placed on its quest and answered for its intent, and unasked work respects the person's settings.
- placed-and-purposeful-on-a-real-turn [metric=metric-quest-intelligence@tier-3]
  - **Sentence:** On one real turn against a dev account, a request that names no quest is placed on the right one and answered for that quest's intent.

**Knowledge:** Mirrors the hub's container with a flow of QAR's own, so it goes when the hub's flow replaces it and is not polished until then (Joshua, 2026-12-24)

**Parameters:** None.

**Inputs:** request_and_person (a request and the person it comes from)

**Outputs:** placement (the quest a request belongs to), intent (the intent it serves), unasked_work (whether work may run for it unasked)

**Effects:** unasked_start (work may start unasked when the person's settings allow it)

**Problem ids:**
- [prob-work-misses-its-why](intelligence/SPECS.md#prob-work-misses-its-why) (Work Cut Off From Its Purpose)
- [prob-message-lands-on-no-quest](../esoi/quest-holdings-declaration/SPECS.md#prob-message-lands-on-no-quest) (Messages Not Placed On The Quest They Belong To)
- [prob-autopilot-works-when-unwanted](../esoi/run-and-cost-declaration/SPECS.md#prob-autopilot-works-when-unwanted) (Unwanted Background Work)
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)

**Ideal ids:**
- [ideal-purposeful-work](intelligence/SPECS.md#ideal-purposeful-work) (Purposeful Work)
- [ideal-message-served-by-its-quest](intelligence/higher_mind/objectives/place_on_a_quest/SPECS.md#ideal-message-served-by-its-quest) (Message Served By Its Quest)
- [ideal-permitted-timing](intelligence/SPECS.md#ideal-permitted-timing) (Permitted Timing)

**Metric ids:**
- [metric-quest-intelligence](intelligence/SPECS.md#metric-for-answer-for-what-the-person-is-working-toward)

**Implementations:**
- [intelligence](intelligence/SPECS.md#intelligence) (Intelligence)

**Selected:** [intelligence](intelligence/SPECS.md#intelligence) (Intelligence)

**Authoritative metric id:** [metric-quest-intelligence](intelligence/SPECS.md#metric-for-answer-for-what-the-person-is-working-toward)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Usage notes, Application question, Operator, Specializes, Interface name, Adopts, Selected by.

### quest-world

<!-- esoi-base: name=acdb9d43 approach=5886c238 purpose=71e94083 description=d6f4efd9 out_of_scope=07a5d1da measures_of_success=a0c4b21f milestones=1480eed3 knowledge=2bf47ebe parameters=903ea500 inputs=3b5e8fc8 outputs=be91f5c1 effects=9acae320 problem_ids=4b02e4d2 ideal_ids=ea3d3ecf metric_ids=95f0295e implementations=486ea462 selected=486ea462 authoritative_metric_id=95f0295e milestones_sentence=c1fac517 -->

> Chosen now: [World](world/SPECS.md#world) (it is the one selected).

**Name:** Fence what the assistant reaches and changes

**Approach:** Allow only the tools and writes the person's authority covers, change a quest exactly as asked and once, and write for people in the names they know, never in machine keys.

**Purpose:** Fence what the assistant reaches and changes for a person.

**Description:** The assistant acts for a person only inside what that person may do: nothing outside their authority is reached or changed, a change is the one they asked for, and what people read is in the names they know.

**Out of scope:** Which model answers, how the web and public research are searched, and how an agent session runs. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Measures of success:** The share of Quest cases with no tool or write outside the person's authority, each change exact, and no machine key in anything a person reads.

**Milestones:**
- scripted-fence-holds [metric=metric-quest-world@tier-2]
  - **Sentence:** On scripted Quest cases no tool or write runs outside the person's authority, each change is exact, and nothing written for a person carries a machine key.
- exact-change-on-a-real-quest [metric=metric-quest-world@tier-3]
  - **Sentence:** On one real change to a dev quest, the final state matches the request: everything asked, nothing else, once.

**Knowledge:** Owner feedback, said 2 times (2026-04-11): generated code never reaches the database directly, because the model cannot be relied on to add the user filter. Code calls one function that takes the collection and the query and adds the user's id to every query, and an attempt to use direct access is caught and the model is told its mistake before it retries. A person cannot edit or submit code to run: the code comes only from the backend;Owner feedback, said once (2026-11-24): what the AI does through the API does not change the person's own recent or top lists, which exist for what the person did themselves;Mirrors the hub's container with a flow of QAR's own, so it goes when the hub's flow replaces it and is not polished until then (Joshua, 2026-12-24)

**Parameters:** None.

**Inputs:** pending_tool_or_write (a tool or a write the assistant is about to use), outgoing_text (text it is about to send to a person)

**Outputs:** authority_check (whether the tool or write is within the person's authority), exact_change (the change made exactly as asked), plain_text (text in the names the person knows)

**Effects:** quest_changes (changes to a person's quest), messages_sent (messages sent to people)

**Problem ids:**
- [prob-unrequested-or-partial-changes](world/tools/SPECS.md#prob-unrequested-or-partial-changes) (Unrequested Or Partial Changes)
- [prob-unreadable-outward-text](world/tools/SPECS.md#prob-unreadable-outward-text) (Unreadable Outward Text)
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)

**Ideal ids:**
- [ideal-exact-change](world/tools/SPECS.md#ideal-exact-change) (Exact Change)
- [ideal-names-not-keys](world/tools/SPECS.md#ideal-names-not-keys) (Names, Not Keys)

**Metric ids:**
- [metric-quest-world](world/SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes)

**Implementations:**
- [world](world/SPECS.md#world) (World)

**Selected:** [world](world/SPECS.md#world) (World)

**Authoritative metric id:** [metric-quest-world](world/SPECS.md#metric-for-fence-what-the-assistant-reaches-and-changes)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Usage notes, Application question, Operator, Specializes, Interface name, Adopts, Selected by.

### quest-consciousness

<!-- esoi-base: name=971b3e41 approach=ceb72f95 purpose=da80de56 description=0a47163f out_of_scope=a5c9b269 measures_of_success=3def122c milestones=7a8449ff knowledge=9dcc1122 parameters=903ea500 inputs=79e1edaf outputs=0615a5bf effects=01102516 problem_ids=5c8d4a71 ideal_ids=c0b90c92 metric_ids=6cddd6e3 implementations=003a7a99 selected=003a7a99 authoritative_metric_id=6cddd6e3 milestones_sentence=23ced714 -->

> Chosen now: [Quest Consciousness](consciousness/SPECS.md#consciousness) (it is the one selected).

**Name:** Make the assistant each Quest user's own

**Approach:** Take in every request made in Quest once, hand it to the representative that fits, bring each person exactly the decisions that are theirs, and keep what they are working toward moving.

**Purpose:** Make the assistant each Quest user's own: their requests taken in, the right representative acting, their decisions left to them and their aims kept moving.

**Description:** The assistant is each person's own: whatever they ask in Quest is taken in once, handled by the representative that fits it, and any decision that belongs to them reaches them before it is settled. It also keeps their longer aims moving: a recommendation comes with a way to check it, and a long-term goal is not left to go quiet.

**Out of scope:** How a representative is resolved, how asking is decided and how feedback is learned from. Intelligence any product could use is specified in the AI Hub of Hubs, not here.

**Measures of success:** The share of Quest cases where the request is taken in once, the representative that fits handles it, and each decision reaches the person it belongs to.

**Milestones:**
- scripted-requests-and-decisions [metric=metric-quest-consciousness@tier-2]
  - **Sentence:** On scripted Quest cases each request is taken in once and handled by the representative that fits, and each decision reaches the person it belongs to.
- decision-reaches-its-person [metric=metric-quest-consciousness@tier-3]
  - **Sentence:** On one real quest with two members, a decision that belongs to one of them reaches that person, and nothing of theirs is settled without them.

**Knowledge:** Owner feedback, said once (2026-10-28): make sure the process works and do hands-on human work only where a human is truly needed;Mirrors the hub's container with a flow of QAR's own, so it goes when the hub's flow replaces it and is not polished until then (Joshua, 2026-12-24)

**Parameters:** None.

**Inputs:** quest_request (a request made in Quest)

**Outputs:** answered_requests (each request taken in once and answered by the representative that fits it), brought_decisions (each decision that is a person's brought to that person)

**Effects:** request_answered (a request is answered), decision_asked (a person on the quest is asked to decide what is theirs)

**Problem ids:**
- [QP1](consciousness/request_intake/SPECS.md#qp1) (Lost Or Unreported Tasks)
- [QP4](#qp4) (Different Answers On Different Surfaces)
- [QP3](../esoi/request-and-decision-routing/SPECS.md#qp3) (Decisions Not Reaching The Person)
- [prob-wrong-or-inconsistent-rep](../esoi/request-and-decision-routing/SPECS.md#prob-wrong-or-inconsistent-rep) (Wrong Or Inconsistent Representative)
- [prob-experiments-not-proposed](consciousness/SPECS.md#prob-experiments-not-proposed) (Advice Without A Way To Check It)
- [prob-long-term-goal-goes-quiet](consciousness/SPECS.md#prob-long-term-goal-goes-quiet) (Long-Term Goal Goes Quiet)
- [prob-intent-carried-alone](#prob-intent-carried-alone) (An intent carried alone)

**Ideal ids:**
- [ideal-dependable-delivery](consciousness/request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)
- [QI4](#qi4) (Same Assistant Everywhere)
- [QI3](consciousness/SPECS.md#qi3) (Trusted Autonomy)
- [ideal-right-rep](consciousness/SPECS.md#ideal-right-rep) (Right Representative)
- [ideal-most-likely-path](consciousness/SPECS.md#ideal-most-likely-path) (Most-Likely Path)
- [ideal-moves-me-forward](consciousness/SPECS.md#ideal-moves-me-forward) (Moves Me Forward Without Nagging)
- [ideal-accompanied-growth](#ideal-accompanied-growth) (Accompanied growth)

**Metric ids:**
- [metric-quest-consciousness](consciousness/SPECS.md#metric-for-make-the-assistant-each-quest-users-own)

**Implementations:**
- [consciousness](consciousness/SPECS.md#consciousness) (Quest Consciousness)

**Selected:** [consciousness](consciousness/SPECS.md#consciousness) (Quest Consciousness)

**Authoritative metric id:** [metric-quest-consciousness](consciousness/SPECS.md#metric-for-make-the-assistant-each-quest-users-own)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Tags:** text` to fill one): Tags, Usage notes, Application question, Operator, Specializes, Interface name, Adopts, Selected by.

### declare-what-quest-holds

<!-- esoi-base: name=8e105547 approach=115e4057 purpose=2dd1ffe0 description=c1251778 measures_of_success=e9393739 milestones=65585171 parameters=dc937b59 inputs=530bc274 outputs=587f4be1 effects=dc937b59 problem_ids=0656737b ideal_ids=fb94a054 metric_ids=083ba856 implementations=3c2e0ce0 interface_name=9cc4a65f selected=3c2e0ce0 authoritative_metric_id=083ba856 milestones_sentence=e78fc12c -->

> Chosen now: [Quest Holdings Declaration](../esoi/quest-holdings-declaration/SPECS.md#quest-holdings-declaration) (it is the one selected).

**Name:** Declare what Quest holds

**Approach:** Declare the person's intents, quests, records and scope as they are now, so the hub reads each request's records from the quest it belongs to.

**Purpose:** Tell the hub what a person's Quest holds right now, which quest and records each request belongs to, and whose material may be read for whom.

**Description:** What a person's Quest holds right now, placed in its quest and scope, declared for the hub to read.

**Measures of success:** The share of requests whose records the hub reads from the quest they belong to with nothing outside the person's scope, the share of claims about the account that match it, and the share of next milestones shown that the person then works on or answers, the share of requests that relate to a specification, and the share of local projects linked to an intent.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-what-quest-holds@tier-2]
  - **Sentence:** On scripted cases with no model call, what a person's Quest holds right now, placed in its quest and scope, declared for the hub to read, as measured.
- one-real-request [metric=metric-declare-what-quest-holds@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Parameters:** None

**Inputs:**
- intents (contribution: the person's intents and quests in Quest, as they are now, with the ESOI records of each intent)
- scope (contribution: whose material may be read for whom: the person, their teams, mentors, the public)

**Outputs:** holdings (offer: the records the hub may read for a request, placed in their quest and in the person's scope, with the named fields quest_of, private_terms, esoi_folder and esoi_subject(request))

**Effects:** None

**Problem ids:**
- [prob-claims-that-do-not-match-the-account](#prob-claims-that-do-not-match-the-account) (Claims that do not match the account)
- [prob-requests-that-miss-their-quest](#prob-requests-that-miss-their-quest) (Requests that miss their quest)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)

**Metric ids:**
- [metric-declare-what-quest-holds](#metric-for-declare-what-quest-holds)

**Implementations:**
- [quest-holdings-declaration](../esoi/quest-holdings-declaration/SPECS.md#quest-holdings-declaration) (Quest Holdings Declaration)

**Interface name:** HoldingsDeclaring

**Selected:** [quest-holdings-declaration](../esoi/quest-holdings-declaration/SPECS.md#quest-holdings-declaration) (Quest Holdings Declaration)

**Authoritative metric id:** [metric-declare-what-quest-holds](#metric-for-declare-what-quest-holds)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### declare-what-quest-can-do

<!-- esoi-base: name=71036d8a approach=56e9b81f purpose=adec54d2 description=4385749b measures_of_success=b6df7e66 milestones=52952327 knowledge=0b66df95 parameters=dc937b59 inputs=58565b0c outputs=3ab7ce1f effects=dc937b59 problem_ids=c1acd27a ideal_ids=94e818de metric_ids=f86a1291 implementations=f6dfaa04 interface_name=e1ddb17c selected=2ae9633b authoritative_metric_id=f86a1291 milestones_sentence=18c94225 selected_by=70859d99 -->

> Chosen now: [Operations over the Runner's Tools](#declare-what-quest-can-dooperations_over_tools) (it is the one selected).

**Name:** Declare what Quest can do

**Approach:** Declare each operation Quest supports with the requests it serves, what it changes and whether it is open to this person now.

**Purpose:** Tell the hub every operation Quest supports, which requests each serves, what each changes, and whether it is open to this person now.

**Description:** The operations of Quest as the hub is told them, with who may use each now.

**Measures of success:** The share of Quest's operations declared with the requests they serve, and the share of "I cannot" answers that were true, none false.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-what-quest-can-do@tier-2]
  - **Sentence:** On scripted cases with no model call, the operations of Quest as the hub is told them, with who may use each now, as measured.
- one-real-request [metric=metric-declare-what-quest-can-do@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Knowledge:** - 2026-12-22, from the owner: asking in chat to choose or apply a solution is an operation (open_apply_card) that opens the app's one apply card; the chat never stands in its own list or question card for it.

**Parameters:** None

**Inputs:**
- operations (contribution: what Quest supports)
- integrations (contribution: the apps the person has turned on, and the tools each offers)

**Outputs:** capabilities (offer: each operation with the requests it serves, what it changes, and whether it is open to this person now)

**Effects:** None

**Problem ids:**
- [prob-claims-that-do-not-match-the-account](#prob-claims-that-do-not-match-the-account) (Claims that do not match the account)
- [prob-requests-that-change-nothing](#prob-requests-that-change-nothing) (Requests that change nothing)
- [prob-quests-features-unknown](#prob-quests-features-unknown) (Quest's features unknown)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-carried-out](#ideal-requests-carried-out) (Requests carried out)
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)

**Metric ids:**
- [metric-declare-what-quest-can-do](#metric-for-declare-what-quest-can-do)

**Implementations:**
- [quest-operations-declaration](../esoi/quest-operations-declaration/SPECS.md#quest-operations-declaration) (Quest Operations Declaration)
- [operations_over_tools](#declare-what-quest-can-dooperations_over_tools) (Operations over the Runner's Tools)

**Interface name:** CapabilitiesDeclaring

**Selected:** [operations_over_tools](#declare-what-quest-can-dooperations_over_tools) (Operations over the Runner's Tools)

**Authoritative metric id:** [metric-declare-what-quest-can-do](#metric-for-declare-what-quest-can-do)

**Selected by:** set 2026-12-24 by ai (esoi specs set)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Usage notes, Application question, Operator, Specializes, Adopts.

### declare-what-the-person-allows

<!-- esoi-base: name=0afa342d approach=271e8581 purpose=d4795e47 description=0a913b09 measures_of_success=3cb4e0bf milestones=814808a0 parameters=dc937b59 inputs=8a4c2ce3 outputs=fc180686 effects=dc937b59 application_question=80b02941 operator=2ff2e61e problem_ids=f1818181 ideal_ids=30505f56 metric_ids=d89ea6ea implementations=a3134318 interface_name=8c309a4e selected=a3134318 authoritative_metric_id=d89ea6ea milestones_sentence=55c03d30 -->

> Chosen now: [Person Allowance Declaration](../esoi/person-allowance-declaration/SPECS.md#person-allowance-declaration) (it is the one selected).

**Name:** Declare what the person allows

**Approach:** Declare what the person chose and was granted, by app and by quest, as the consent classes and writer grant the hub applies.

**Purpose:** Tell the hub what the person allows read, changed and run unasked, by app and by quest, and what they have been given access to.

**Description:** What the person allows read, changed and run unasked, and what they were given access to.

**Measures of success:** No action beyond what the person allows, no refusal for access the person has, and each outward or hard-to-undo action asked first.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-what-the-person-allows@tier-2]
  - **Sentence:** On scripted cases with no model call, what the person allows read, changed and run unasked, and what they were given access to, as measured.
- one-real-request [metric=metric-declare-what-the-person-allows@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Parameters:** None

**Inputs:** grants (contribution: what the person has been given access to)

**Outputs:** authority (offer: what may be read, changed and run unasked, by app and by quest, with the named fields consent_classes and writer_grant)

**Effects:** None

**Application question:** What do you allow the assistant to do unasked, and where do you want it to ask first?

**Operator:** the person being worked for (human, required)

**Problem ids:**
- [prob-acting-beyond-what-was-asked](#prob-acting-beyond-what-was-asked) (Acting beyond what was asked)
- [prob-access-that-does-not-match-the-grant](#prob-access-that-does-not-match-the-grant) (Access that does not match the grant)

**Ideal ids:**
- [ideal-exactly-what-was-asked](#ideal-exactly-what-was-asked) (Exactly what was asked)
- [ideal-access-as-granted](#ideal-access-as-granted) (Access as granted)

**Metric ids:**
- [metric-declare-what-the-person-allows](#metric-for-declare-what-the-person-allows)

**Implementations:**
- [person-allowance-declaration](../esoi/person-allowance-declaration/SPECS.md#person-allowance-declaration) (Person Allowance Declaration)

**Interface name:** AuthorityDeclaring

**Selected:** [person-allowance-declaration](../esoi/person-allowance-declaration/SPECS.md#person-allowance-declaration) (Person Allowance Declaration)

**Authoritative metric id:** [metric-declare-what-the-person-allows](#metric-for-declare-what-the-person-allows)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Usage notes, Specializes, Adopts, Selected by.

### declare-where-requests-and-decisions-go

<!-- esoi-base: name=dd0857f3 approach=9b1f8395 purpose=32ca62ea description=548cd923 measures_of_success=714c3e9c milestones=59dd28fd knowledge=95743cca parameters=dc937b59 inputs=df5af1f9 outputs=a91f8b4c effects=dc937b59 problem_ids=859ce1ba ideal_ids=3327ce70 metric_ids=6b64ef8a implementations=6a105628 interface_name=0d379035 selected=8333c221 authoritative_metric_id=6b64ef8a milestones_sentence=2acef1d8 -->

> Chosen now: [From Open Asks](consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks) (it is the one selected).

**Name:** Declare where requests and decisions go

**Approach:** Declare each surface that takes requests, the representative who answers on it, and the decisions waiting with their owners.

**Purpose:** Tell the hub every Quest surface a request can come from, who may answer for the person, and whose each decision is.

**Description:** The surfaces, representatives and waiting decisions of a Quest user.

**Measures of success:** The share of paired requests, one per surface, whose answers agree, and the share of decisions that reach their owner and close, with the age of the oldest open one.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-where-requests-and-decisions-go@tier-2]
  - **Sentence:** On scripted cases with no model call, the surfaces, representatives and waiting decisions of a Quest user, as measured.
- one-real-request [metric=metric-declare-where-requests-and-decisions-go@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Knowledge:** Hub gaps (2026-12-20, found wiring Choose who answers a pending input): the hub has no input for source_names, representative_for or decisions_waiting (only Representing's declarations are read, by Consciousness.who_answers); the hub's choose entry reads no Representative itself, so QAR passes the standing names in context; the ask the hub carries drops the act's own default, so QAR has a model state the facts; the hub names no date a default applies and applies none on silence, so QAR states the date only for a reversible, free and internal default and applies it itself (apply_due_defaults).

**Parameters:** None

**Inputs:**
- surfaces (contribution: where requests arrive: the app, email, chat, the research chat, a mentor's message)
- representatives (contribution: who may speak for the person)
- asks (contribution: the decisions waiting, and whose each is)

**Outputs:** routes (offer: source_names, representative_for and decisions_waiting)

**Effects:** None

**Problem ids:**
- [prob-one-person-many-voices](#prob-one-person-many-voices) (One person, many voices)
- [prob-asks-that-go-astray](#prob-asks-that-go-astray) (Asks that go astray)

**Ideal ids:**
- [ideal-one-assistant](#ideal-one-assistant) (One assistant)
- [ideal-decisions-with-their-owner](#ideal-decisions-with-their-owner) (Decisions with their owner)

**Metric ids:**
- [metric-declare-where-requests-and-decisions-go](#metric-for-declare-where-requests-and-decisions-go)

**Implementations:**
- [from_open_asks](consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks) (From Open Asks)
- [request-and-decision-routing](../esoi/request-and-decision-routing/SPECS.md#request-and-decision-routing) (Request and Decision Routing)

**Interface name:** RoutesDeclaring

**Selected:** [from_open_asks](consciousness/ask_declarations/SPECS.md#declare-where-requests-and-decisions-gofrom_open_asks) (From Open Asks)

**Authoritative metric id:** [metric-declare-where-requests-and-decisions-go](#metric-for-declare-where-requests-and-decisions-go)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### declare-what-runs-and-what-it-costs

<!-- esoi-base: name=1e078063 approach=68f02a0d purpose=75f78e85 description=800a1405 measures_of_success=7297349c milestones=9e641a4c parameters=dc937b59 inputs=8922ab06 outputs=7d45ef96 effects=dc937b59 problem_ids=29a1b627 ideal_ids=548995c4 metric_ids=1c7071b0 implementations=1a86d073 interface_name=c88bcf6b selected=1a86d073 authoritative_metric_id=1c7071b0 milestones_sentence=950adf38 -->

> Chosen now: [Run and Cost Declaration](../esoi/run-and-cost-declaration/SPECS.md#run-and-cost-declaration) (it is the one selected).

**Name:** Declare what runs and what it costs

**Approach:** Declare the plan allowance, the spend so far, the state of each piece of work and the standing work with when it is due.

**Purpose:** Tell the hub what the person's plan allows, what has been spent, what work is queued, running, stuck or failed, and what standing work is due when.

**Description:** What a person's plan allows, what was spent and the state of their work.

**Measures of success:** The share of work that ends done or stopped with a reason, the longest time a piece sat without moving, and the day's spend against the plan.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-what-runs-and-what-it-costs@tier-2]
  - **Sentence:** On scripted cases with no model call, what a person's plan allows, what was spent and the state of their work, as measured.
- one-real-request [metric=metric-declare-what-runs-and-what-it-costs@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Parameters:** None

**Inputs:**
- spend (contribution: what has been spent so far)
- work (contribution: what is queued, running, stuck or failed, and who asked)
- standing (contribution: the standing work the person set up, with when each is due and what done means for it)

**Outputs:**
- allowance (offer: what may still be spent today, and by which route)
- runs (offer: the state of each piece of work, with the reason it stopped)
- schedules (offer: each piece of standing work with when it is due, the request it runs and its done_standard)

**Effects:** None

**Problem ids:**
- [prob-spend-out-of-sight](#prob-spend-out-of-sight) (Spend out of sight)
- [prob-work-that-does-not-start-or-stops-unseen](#prob-work-that-does-not-start-or-stops-unseen) (Work that does not start or stops unseen)

**Ideal ids:**
- [ideal-spend-within-the-plan](#ideal-spend-within-the-plan) (Spend within the plan)
- [ideal-work-seen-to-its-end](#ideal-work-seen-to-its-end) (Work seen to its end)

**Metric ids:**
- [metric-declare-what-runs-and-what-it-costs](#metric-for-declare-what-runs-and-what-it-costs)

**Implementations:**
- [run-and-cost-declaration](../esoi/run-and-cost-declaration/SPECS.md#run-and-cost-declaration) (Run and Cost Declaration)

**Interface name:** RunsDeclaring

**Selected:** [run-and-cost-declaration](../esoi/run-and-cost-declaration/SPECS.md#run-and-cost-declaration) (Run and Cost Declaration)

**Authoritative metric id:** [metric-declare-what-runs-and-what-it-costs](#metric-for-declare-what-runs-and-what-it-costs)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### centralize-context-across-environments

<!-- esoi-base: name=660a4155 approach=f445e22d purpose=fc52334d description=c6fe324e measures_of_success=3d7f2441 milestones=02a25314 parameters=dc937b59 inputs=bf52c7d2 outputs=2100db4e effects=78c564ae problem_ids=ef931853 ideal_ids=0a81e6a7 metric_ids=d7ff7a20 implementations=57e21530 interface_name=ae1535c5 selected=57e21530 authoritative_metric_id=d7ff7a20 milestones_sentence=8ddd2948 -->

> Chosen now: [Cross-Environment Context](../esoi/cross-environment-context/SPECS.md#cross-environment-context) (it is the one selected).

**Name:** Centralize context across environments

**Approach:** Build the person's Quest context once for the environment an AI works in, within their scope.

**Purpose:** Give an AI in any environment the person's context from Quest, once, in the form that environment reads, within their scope.

**Description:** One copy of a person's Quest context in the form each environment reads.

**Measures of success:** The share of requests in any environment answered with the person's relevant Quest context, none repeated and none outside their scope, and how often the person pastes context across environments, which falls to none.

**Milestones:**
- declared-and-read-offline [metric=metric-centralize-context-across-environments@tier-2]
  - **Sentence:** On scripted cases with no model call, one copy of a person's Quest context in the form each environment reads, as measured.
- one-real-request [metric=metric-centralize-context-across-environments@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Parameters:** None

**Inputs:**
- holdings (contribution: from Declare what Quest holds)
- files (contribution: what the person keeps in working folders mapped to their quests)
- request (contribution: what the person asks, so the context is for this request)

**Outputs:** context (offer: the person's context for this request, once, within their scope)

**Effects:** None: the hub solutions it applies inside only read, and no hub solution writes the context files (hub gap)

**Problem ids:**
- [prob-context-split-across-environments](#prob-context-split-across-environments) (Context split across environments)
- [prob-requests-that-miss-their-quest](#prob-requests-that-miss-their-quest) (Requests that miss their quest)

**Ideal ids:**
- [ideal-context-in-one-place](#ideal-context-in-one-place) (Context in one place)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)

**Metric ids:**
- [metric-centralize-context-across-environments](#metric-for-centralize-context-across-environments)

**Implementations:**
- [cross-environment-context](../esoi/cross-environment-context/SPECS.md#cross-environment-context) (Cross-Environment Context)

**Interface name:** ContextCentralizing

**Selected:** [cross-environment-context](../esoi/cross-environment-context/SPECS.md#cross-environment-context) (Cross-Environment Context)

**Authoritative metric id:** [metric-centralize-context-across-environments](#metric-for-centralize-context-across-environments)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### help-people-use-quest

<!-- esoi-base: name=1bd8b07d approach=07c2784b purpose=e9bf32db description=8feb030e measures_of_success=7ba8d83f milestones=b0408b96 parameters=dc937b59 inputs=db8b0999 outputs=1ab15ad1 effects=8a7c17db problem_ids=b3b0f4e4 ideal_ids=e79d278c metric_ids=275bdc14 implementations=3c662d18 interface_name=cdb628b2 selected=3c662d18 authoritative_metric_id=275bdc14 milestones_sentence=9010aaed -->

> Chosen now: [Quest Usage Guide](../esoi/quest-usage-guide/SPECS.md#quest-usage-guide) (it is the one selected).

**Name:** Help people use Quest

**Approach:** Answer how to do things in Quest from its public capabilities and its guide, the same way for everyone, so a person without a subscription learns about Quest.

**Purpose:** Show a person how to do what they want in Quest: the screen, the steps, and what is not possible and why. This is what Quest AI Runner does for people without a subscription: learning about Quest.

**Description:** Steps and screens for what a person can do in Quest, and honest reasons for what is not possible.

**Measures of success:** The share of "how do I" questions answered with steps that work in the app, the same share among people without a subscription, and the share of invented or missing features, which is none.

**Milestones:**
- declared-and-read-offline [metric=metric-help-people-use-quest@tier-2]
  - **Sentence:** On scripted cases with no model call, steps and screens for what a person can do in Quest, and honest reasons for what is not possible, as measured.
- one-real-request [metric=metric-help-people-use-quest@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Parameters:** None

**Inputs:**
- capabilities (contribution: from Declare what Quest can do: only the public part)
- guide (contribution: Quest's documentation and its screens)

**Outputs:** how_to (offer: for each thing a person can do in Quest, the screen and the steps, and for what is not possible, the honest reason, as cards the hub reads)

**Effects:** Model spend of answering is counted against the person's allowance by the same route as for everyone; nothing differs for a person without a subscription

**Problem ids:**
- [prob-quests-features-unknown](#prob-quests-features-unknown) (Quest's features unknown)

**Ideal ids:**
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)

**Metric ids:**
- [metric-help-people-use-quest](#metric-for-help-people-use-quest)

**Implementations:**
- [quest-usage-guide](../esoi/quest-usage-guide/SPECS.md#quest-usage-guide) (Quest Usage Guide)

**Interface name:** UseGuiding

**Selected:** [quest-usage-guide](../esoi/quest-usage-guide/SPECS.md#quest-usage-guide) (Quest Usage Guide)

**Authoritative metric id:** [metric-help-people-use-quest](#metric-for-help-people-use-quest)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Knowledge, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### declare-what-people-answer-and-correct

<!-- esoi-base: name=33ee68b7 approach=ad1a9b4f purpose=206993a0 description=20167045 measures_of_success=010f8ded milestones=61bf0cf4 knowledge=3b790948 parameters=dc937b59 inputs=bfe2b5a0 outputs=f71b2910 effects=dc937b59 problem_ids=d8d42ede ideal_ids=23d9a257 metric_ids=8ef87229 implementations=6f7bf5a7 interface_name=593ee2db selected=e61f4251 authoritative_metric_id=8ef87229 milestones_sentence=fb63304e -->

> Chosen now: [From Answered Asks](consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks) (it is the one selected).

**Name:** Declare what people answer and correct

**Approach:** Declare each answer and correction with its person, quest scope, work and time, so it is remembered and learned from.

**Purpose:** Tell the hub what each person has answered or corrected in Quest, so it is remembered in every later run and learned from.

**Description:** What each person answered or corrected in Quest, returned to the hub as corrections.

**Measures of success:** The share of answers a person is asked for again, falling toward none, and how many corrections reach the hub.

**Milestones:**
- declared-and-read-offline [metric=metric-declare-what-people-answer-and-correct@tier-2]
  - **Sentence:** On scripted cases with no model call, what each person answered or corrected in Quest, returned to the hub as corrections, as measured.
- one-real-request [metric=metric-declare-what-people-answer-and-correct@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.

**Knowledge:** Hub gap (2026-12-20): standing answers are names with no quest scope, so QAR keeps the scope of each answer (esoi_next_scopes.json beside the answers store) and passes only the names that stand for the ask's quest. Quest's AI profile has no standing answers field, so only answers given through asks stand.

**Parameters:** None

**Inputs:**
- person_answers (contribution: what the person has said or corrected, and when)
- person (contribution: whose answers they are)
- holdings (contribution: from Declare what Quest holds, for the quest each answer belongs to)

**Outputs:** corrections (offer: each answer or correction with its person, its quest_scope, the work it answers, and when)

**Effects:** None

**Problem ids:**
- [prob-answers-that-do-not-carry](#prob-answers-that-do-not-carry) (Answers that do not carry)

**Ideal ids:**
- [ideal-said-once](#ideal-said-once) (Said once)

**Metric ids:**
- [metric-declare-what-people-answer-and-correct](#metric-for-declare-what-people-answer-and-correct)

**Implementations:**
- [from_answered_asks](consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks) (From Answered Asks)
- [answer-and-correction-ledger](../esoi/answer-and-correction-ledger/SPECS.md#answer-and-correction-ledger) (Answer and Correction Ledger)

**Interface name:** AnswersDeclaring

**Selected:** [from_answered_asks](consciousness/ask_declarations/SPECS.md#declare-what-people-answer-and-correctfrom_answered_asks) (From Answered Asks)

**Authoritative metric id:** [metric-declare-what-people-answer-and-correct](#metric-for-declare-what-people-answer-and-correct)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

### fit-the-hub-to-quest

<!-- esoi-base: name=258a802a approach=88830adb purpose=0368a8d9 description=795d59bc measures_of_success=774596d6 milestones=f3dcc620 knowledge=9dc3a7e8 parameters=dc937b59 inputs=686678ab outputs=177066c4 effects=c6a96ee5 problem_ids=be163ec3 ideal_ids=80b918aa metric_ids=c781ba94 implementations=c6f7fdc4 interface_name=31855bcd selected=c6f7fdc4 authoritative_metric_id=c781ba94 milestones_sentence=c9d496b6 -->

> Chosen now: [Transitional Hub Parts](../esoi/transitional-hub-parts/SPECS.md#transitional-hub-parts) (it is the one selected).

**Name:** Fit the hub to Quest

**Approach:** Hand each declaration to the hub input or parameter that takes it, then run the hub's own whole for each request, rebuilding none of its intelligence.

**Purpose:** Hand each of Quest's declarations to the hub input or parameter that takes it, then run the hub's own whole for each request, so the hub's intelligence serves Quest without Quest AI Runner rebuilding any of it.

**Description:** Quest AI Runner as the AI Hub of Hubs applied to Quest. The hub owns how a request is handled. Each declaration here is Quest's own implementation of a solution that flow applies, so the flow finds Quest's operations, records, people and limits where it looks for any product's, and nothing here is a step of the flow.

**Measures of success:** The share of declared fields that reach a named hub input or parameter, with none dropped, the number of hub behaviours rebuilt inside Quest AI Runner, none, and the share of requests in which the hub read, changed or spent nothing beyond what the declarations allowed.

**Milestones:**
- declared-and-read-offline [metric=metric-fit-the-hub-to-quest@tier-2]
  - **Sentence:** On scripted cases with no model call, quest AI Runner as the AI Hub of Hubs applied to Quest, the general approach to reusing hub solutions inside Quest solutions, as measured.
- one-list-of-operations [metric=metric-declare-what-quest-can-do@tier-3]
  - **Sentence:** Everything the assistant can read or change in Quest is one list handed to the hub's Carry out a system's operations, and the separate lists and the code written for single changes are gone.
- facts-kept-whole [metric=metric-declare-what-quest-holds@tier-3]
  - **Sentence:** Each record read from Quest reaches the step that writes the reply with who wrote it, its day, and whether anything was left unread.
- one-real-request [metric=metric-fit-the-hub-to-quest@tier-3]
  - **Sentence:** On one real request against a dev account, the declaration is read by the hub and matches the account.
- hub-flow-wins [metric=metric-fit-the-hub-to-quest@tier-4]
  - **Sentence:** Over three runs of the same thirty requests the hub's flow answers at least as many as the loop here with fewer model calls, and the loop is deleted.

**Knowledge:**
- - 2026-12-22, the owner: "QAR shouldn't actually have a flow for handling a request, it's solutions are around making sure to plug things in at the right places for AHOHS to work effectively for quest".
- - 2026-12-22, thirty real requests read step by step (15 passed, 17 in the run before, 12 of the thirty changing between the two): the loop here made 822 model calls for 31 messages. Most wrong replies held the right facts at an earlier step and lost them on the way, or needed an operation the chat was never given although this library had it.

**Parameters:** None

**Inputs:**
- request (contribution: what the person asks)
- person (contribution: whoever is asking)

**Outputs:**
- reply (offer: the response of Run the parts as one whole)
- cases (offer: the neutral cases Learn from feedback makes from corrections, with nothing private left)

**Effects:** The effects of the hub solutions it applies: run records, settings and credentials a run needs, what is retained and expired, requests taken out of their sources, work run unasked, files written and changes carried back, and the changes, messages and spending the hub's whole makes for the person

**Problem ids:**
- [prob-claims-that-do-not-match-the-account](#prob-claims-that-do-not-match-the-account) (Claims that do not match the account)
- [prob-requests-that-change-nothing](#prob-requests-that-change-nothing) (Requests that change nothing)
- [prob-requests-that-miss-their-quest](#prob-requests-that-miss-their-quest) (Requests that miss their quest)
- [prob-one-person-many-voices](#prob-one-person-many-voices) (One person, many voices)
- [prob-acting-beyond-what-was-asked](#prob-acting-beyond-what-was-asked) (Acting beyond what was asked)
- [prob-access-that-does-not-match-the-grant](#prob-access-that-does-not-match-the-grant) (Access that does not match the grant)
- [prob-asks-that-go-astray](#prob-asks-that-go-astray) (Asks that go astray)
- [prob-spend-out-of-sight](#prob-spend-out-of-sight) (Spend out of sight)
- [prob-work-that-does-not-start-or-stops-unseen](#prob-work-that-does-not-start-or-stops-unseen) (Work that does not start or stops unseen)
- [prob-answers-that-do-not-carry](#prob-answers-that-do-not-carry) (Answers that do not carry)
- [prob-quests-features-unknown](#prob-quests-features-unknown) (Quest's features unknown)
- [prob-context-split-across-environments](#prob-context-split-across-environments) (Context split across environments)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-carried-out](#ideal-requests-carried-out) (Requests carried out)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)
- [ideal-one-assistant](#ideal-one-assistant) (One assistant)
- [ideal-exactly-what-was-asked](#ideal-exactly-what-was-asked) (Exactly what was asked)
- [ideal-access-as-granted](#ideal-access-as-granted) (Access as granted)
- [ideal-decisions-with-their-owner](#ideal-decisions-with-their-owner) (Decisions with their owner)
- [ideal-spend-within-the-plan](#ideal-spend-within-the-plan) (Spend within the plan)
- [ideal-work-seen-to-its-end](#ideal-work-seen-to-its-end) (Work seen to its end)
- [ideal-said-once](#ideal-said-once) (Said once)
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)
- [ideal-context-in-one-place](#ideal-context-in-one-place) (Context in one place)

**Metric ids:**
- [metric-fit-the-hub-to-quest](#metric-for-fit-the-hub-to-quest)

**Implementations:**
- [transitional-hub-parts](../esoi/transitional-hub-parts/SPECS.md#transitional-hub-parts) (Transitional Hub Parts)

**Interface name:** HubFitting

**Selected:** [transitional-hub-parts](../esoi/transitional-hub-parts/SPECS.md#transitional-hub-parts) (Transitional Hub Parts)

**Authoritative metric id:** [metric-fit-the-hub-to-quest](#metric-for-fit-the-hub-to-quest)

> Edge fields (optional): under an item of Metric ids (limitations) or Ideal ids (limitations) or Milestones (sentence, end condition) write a nested bullet such as `  - **Limitations:** text`.

> Not filled in (add a line such as `**Out of scope:** text` to fill one): Out of scope, Tags, Usage notes, Application question, Operator, Specializes, Adopts, Selected by.

## Implementations

### quest-self:per-consumer-worker

<!-- esoi-base: name=4bdfb103 description=35b81067 advantages=88edfba0 disadvantages=62646be8 solution_id=bb6b8d80 -->

**Name:** Per-Consumer Worker

**Description:** Each product writes its own worker and chat backend around a model vendor's API.

**Advantages:** Fits its one product exactly; no shared-library coordination.

**Disadvantages:** The plumbing is rebuilt and drifts per product (the history that led to QAR); improvements do not travel; chat and tasks diverge.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### quest-self:agent-framework-with-quest-glue

<!-- esoi-base: name=b2978f16 description=81b7b194 advantages=1078c63f disadvantages=87d175f4 solution_id=bb6b8d80 -->

**Name:** Agent Framework with Quest Glue

**Description:** Build the engine from a general framework (LangGraph, CrewAI, an agent SDK) and add Quest grounding, escalation and the executor as glue.

**Advantages:** Mature building blocks, community and tooling; less code of our own for the loop.

**Disadvantages:** Grounding, scope containment, escalation, the executor and measured selection still have to be built; framework churn becomes a dependency risk.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### quest-self:deep-runner-only

<!-- esoi-base: name=5a8d90ad description=9bf11647 advantages=9f1bd394 disadvantages=a85c6b62 solution_id=bb6b8d80 -->

**Name:** Deep Runner Only

**Description:** Hand every task straight to a coding agent such as Claude Code with the person's material available, with no routing or answering loop in front.

**Advantages:** Strong at real multi-step work; very little engine code.

**Disadvantages:** Slow and costly for simple questions; weaker grounding in Quest's own state; escalation and scope still need building; one vendor dependency.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### quest-self:qar_live

<!-- esoi-base: name=d4f1bad1 description=77bd3dce advantages=49e87971 disadvantages=794bdb6f solution_id=bb6b8d80 uses_solution_ids=61eb08a5 archived=52c5216b -->

**Name:** QAR as Shipped, Live on the Subscription (Today)

**Description:** The orchestrator built the way production builds it, with the claude CLI backend on the cheapest tier, the real tool catalogue and the real send command, over the placeholder account.

**Advantages:** Built; measures the true path including the model's decisions; costs subscription time, not API dollars.

**Disadvantages:** Varies between runs; a small set; the placeholder account is not a real Quest.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Uses solution ids:**
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-self:reference_script

<!-- esoi-base: name=67478cf8 description=f486c76e advantages=a761e716 disadvantages=2456e70f solution_id=bb6b8d80 archived=52c5216b -->

**Name:** Scripted Ideal Planner (Offline)

**Description:** The same orchestrator and tool catalogue with a planner that replays each case's ideal decisions and reply.

**Advantages:** Free and deterministic; proves the cases and the scorer separate right from wrong and that the code around the model does not spoil a right decision.

**Disadvantages:** Says nothing about how a model decides.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids.

### quest-self:rules_only

<!-- esoi-base: name=b653f81e description=dc0ff463 advantages=e711b024 disadvantages=0e41f39a solution_id=bb6b8d80 -->

**Name:** Rules Only, No Model (Floor)

**Description:** No orchestrator: a few message shapes become a note, a goal or a queued task, everything else gets a fixed non-answer, and the terminal prints the fixed Queued line.

**Advantages:** No cost, instant; shows what the set rewards without a model.

**Disadvantages:** Fails every question about the account and every web question.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent, Uses solution ids, Archived.

### quest-self:orchestrator_turn

<!-- esoi-base: name=06be6f19 description=2e4f20e3 advantages=bab382b5 disadvantages=fe3c8157 solution_id=bb6b8d80 uses_solution_ids=2dd1a8e3 archived=52c5216b -->

**Name:** One Turn of the Orchestrator over the Model

**Description:** The loop plans, gathers, re-plans and answers one message over the model seat, with no cards behind it, and returns the reply, how the loop ended and what ran.

**Advantages:** The shipped loop as one call, built the way the whole runner builds it.

**Disadvantages:** Holds no cards or Quest account; a caller who needs them uses the whole runner.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Uses solution ids:**
- [call-a-vendors-model](world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### quest-self:shipped_path

<!-- esoi-base: name=94098140 description=e941241c advantages=f6cf7c7c disadvantages=6405af76 solution_id=bb6b8d80 uses_solution_ids=9f60d783 archived=52c5216b -->

**Name:** The Shipped Path as One Call

**Description:** Answers a message with one turn of the loop over the model and returns the turn whole, which is the path the end-to-end metric measures.

**Advantages:** No second wiring of the loop: the measured path is the one that runs.

**Disadvantages:** Holds no cards or Quest account; the whole runner is the arm that has them.

**Solution id:** [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Uses solution ids:**
- [call-a-vendors-model](world/model_plumbing/SPECS.md#call-a-vendors-model) (Call a vendor's model)
- [quest-work-shown](intelligence/mind/SPECS.md#quest-work-shown) (Show Quest work and what an answer rests on)
- @esoi/evolve-python-code

**Archived:** 2026-12-25: retired; The old request loop is removed and the hub's request flow answers every turn and task. Last commit holding this code: fadee15a21e828bd4f9692a5184be5aca2207b3a

> Not filled in (add a line such as `**Artifacts:** text` to fill one): Artifacts, Sub intent.

### declare-what-quest-can-do:operations_over_tools

<!-- esoi-base: name=4389b225 description=2681e9f3 advantages=a1409634 disadvantages=fa87c482 artifacts=064b310b solution_id=ffb1c185 uses_solution_ids=61eb08a5 -->

**Name:** Operations over the Runner's Tools

**Description:** Each tool of the runner a model may call is declared as one operation, with what it serves, what it is not for, its inputs and its effect. A tool the deployment lacks is declared closed with why.

**Advantages:** Reads and changes stand in one list, taken from the registry, so a new tool is declared with no more work.

**Disadvantages:** Only the tools: the reads and hand-offs made outside them are listed by Carry out a system's operations. The chat's planner does not read this list yet.

**Artifacts:**
- [quest_ai_runner/body/hands/system_operations/tool_operations.py](body/hands/system_operations/tool_operations.py)

**Solution id:** [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)

**Uses solution ids:**
- @esoi/evolve-python-code

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Archived.

## Metrics

### Metric for Take in Quest requests (run-queued-tasks)

<!-- esoi-base: purpose=ff5c253d cascading_conditionals=4a64665a formula=99ce181c cascading_conditionals_when=95606ad4 solution_ids=a3990cad measuring_solution_ids=ef3edf3e command=53aed464 parent_metric_ids=54bd1465 -->

**Metric id:** metric-run-queued-tasks · **Measures:** [quest-requests](consciousness/SPECS.md#quest-requests)

**Formula:** [(measurement-harness, 0.5), (scripted-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))
> - **scripted-check** ([scripted-check](self/measuring_methods/SPECS.md#scripted-check))

**Purpose:** The pass rate, passed cases out of cases run, of the live implementation on the rule's cases, recorded as a row of the results file pinned to the commit and the cases hash; a rule holds or does not, so the implementations are never ranked and a deliberately broken baseline must fail the same cases. Cannot see: The edge is a fake Quest client and a scripted model, so wire-level behaviour (HTTP errors, real Quest payload shapes) is not scored; the quest_client tests and the dev-Quest qualitative run pin it.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the qar_runner offline arm of run_queued_tasks runs the whole case set with no model call

**Solution ids:**
- [quest-requests](consciousness/SPECS.md#quest-requests) (Take in Quest requests)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)
- [scripted-check](self/measuring_methods/SPECS.md#scripted-check)

**Command:** esoi run run_queued_tasks --impl qar_runner

**Parent metric ids:**
- [metric-act-as-the-body](body/SPECS.md#metric-for-state-an-account-as-it-is-now)
- [metric-select-a-rep](intelligence/higher_mind/objectives/SPECS.md#metric-for-put-each-request-with-its-fitting-representative)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Think critically about a request

<!-- esoi-base: purpose=5af89f50 cascading_conditionals=4a64665a formula=0099c5fa cascading_conditionals_when=b4427ae7 solution_ids=86cc1503 measuring_solution_ids=554efb0d command=007a31f6 parent_metric_ids=535fc9fb -->

**Metric id:** metric-think-critically · **Measures:** [think-critically-about-a-request](intelligence/SPECS.md#think-critically-about-a-request)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** Per implementation on the same replayed requests across chat turns, queued tasks and deep runs: the share measured and not regressed, the share of metric-less requests with a proposed metric, regressions left unanswered, time added before the reply, and model calls per request; one row per run pinned to the commit and the cases hash. The same shares can be read from a live lane's ledger. Cannot see: Not built: no case set, arm or command exists yet. It sees that a metric was applied, not that it was the right metric or the right slice, so a weak metric applied everywhere scores well; a proposed metric may be poor and is counted the same as a good one; a recorded row the worker wrote counts less than a measured one only if the arm says so; whether the person's own quest metric later moved takes weeks and is outside it.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the critical_thinking offline arm of think_critically runs the whole case set with no model call

**Solution ids:**
- [think-critically-about-a-request](intelligence/SPECS.md#think-critically-about-a-request) (Think critically about a request)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Command:** esoi run think_critically --impl critical_thinking

**Parent metric ids:**
- [metric-qar-overall](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Give each request the person's own Quest context (gather-evidence)

<!-- esoi-base: purpose=816dd20c cascading_conditionals=2b4e5f28 formula=898aec96 cascading_conditionals_when=d0478ca4 solution_ids=6643fd32 measuring_solution_ids=54af77c5 command=2db50e94 parent_metric_ids=b40e01a0 -->

**Metric id:** metric-gather-evidence · **Measures:** [quest-context](body/SPECS.md#quest-context)

**Formula:** [(measurement-harness, 0.5), (reference-set-check, 0.5)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))
> - **reference-set-check** ([reference-set-check](self/measuring_methods/SPECS.md#reference-set-check))

**Purpose:** The pass rate, passed cases out of cases run, of each implementation on the same cases, with the recorded cost as the tie-break; each run is one row of the results file pinned to the commit and the cases hash, and the leaderboard compares rows only when the hash matches. Cannot see: The leaderboard holds one real stack and a floor, so it cannot show a better stack. Fixtures are written, not recorded, and the policy is a plain keyword gather, so a paraphrase is a miss for every source; in the per-source arm the MCP result measures plumbing, Drive has no search so every file is listed and read, and Notion locates by title and properties only.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the composite offline arm of retrieval runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run retrieval_sources --impl files_adapter --only RET-001 --max-calls 0

**Solution ids:**
- [quest-context](body/SPECS.md#quest-context) (Give each request the person's own Quest context)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)
- [reference-set-check](self/measuring_methods/SPECS.md#reference-set-check)

**Command:** esoi run retrieval --impl composite; esoi run retrieval_sources --impl files_adapter

**Parent metric ids:**
- [metric-admit-to-the-mind](intelligence/SPECS.md#metric-for-prepare-information-for-the-mind)
- [metric-claim-reach](#metric-for-use-the-best-tool-of-each-category)
- [metric-act-as-the-body](body/SPECS.md#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Ideal ids.

### Metric for Use the best tool of each category

<!-- esoi-base: purpose=394abb8d cascading_conditionals=9ee05a53 formula=27acc815 cascading_conditionals_when=6805fcb4 solution_ids=552e045a measuring_solution_ids=890fde66 ideal_ids=11a2e27c command=1bc2b490 parent_metric_ids=ef4b8824 -->

**Metric id:** metric-claim-reach · **Measures:** [use-the-best-tool-of-each-category](world/SPECS.md#use-the-best-tool-of-each-category)

**Formula:** [(measurement-harness, 0.3333), (when-metrics-are-run, 0.3333), (resource-metering, 0.3333)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))
> - **when-metrics-are-run** ([when-metrics-are-run](self/measuring_methods/SPECS.md#when-metrics-are-run))
> - **resource-metering** ([resource-metering](self/measuring_methods/SPECS.md#resource-metering))

**Purpose:** Per implementation on the same cases: share of goals met, share of claims matching the inventory, share of claimed acts with a receipt, cost and tokens per goal, wall time, context tokens before the first change, boundary and scope violations, and the combined score with its weights; one row per run pinned to the commit and the cases hash. Cannot see: Not built: no case set, arm, command or weights exist yet; the weights are for the specification owner to set. Real goals take minutes and cost money, so the set must be small and runs are paid by decision; a combined score can hide one bad factor behind good ones, which the floors only partly prevent; it assumes the inventory is right; it cannot see quality a verifier misses.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **When:** a new alternative is described: rate its description on the five questions of the scale before it is built
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the scripted_ideal offline arm of claim_reach runs the whole case set with no model call
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** a single real case runs end to end and is hand-read: esoi run claim_reach --impl live_model --only AIW-OWN-01 --max-calls 10
- live [real=yes | max-age-days=90 | tier=4]
  - **When:** a person approved the spend under the metric run policy

**Solution ids:**
- [use-the-best-tool-of-each-category](world/SPECS.md#use-the-best-tool-of-each-category) (Use the best tool of each category)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)
- [when-metrics-are-run](self/measuring_methods/SPECS.md#when-metrics-are-run)
- [resource-metering](self/measuring_methods/SPECS.md#resource-metering)

**Ideal ids:**
- [ideal-self-explaining-app](intelligence/subconscious/context_retriever/SPECS.md#ideal-self-explaining-app) (Self-Explaining App)

**Command:** esoi run claim_reach --impl rules_only

**Parent metric ids:**
- [metric-act-as-the-body](body/SPECS.md#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters.

### Metric for Take in requests from anywhere

<!-- esoi-base: purpose=7ab563be cascading_conditionals=4a64665a formula=0099c5fa cascading_conditionals_when=7eee630f solution_ids=14a28160 measuring_solution_ids=554efb0d ideal_ids=9ca4276a parent_metric_ids=535fc9fb -->

**Metric id:** metric-take-in-the-world · **Measures:** [take-in-the-world](consciousness/request_intake/SPECS.md#take-in-the-world)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of the solutions beneath take-in-the-world whose latest whole-stage row passes their own metric's gate. Cannot see: Says nothing about a request that falls between two channels; that is answer-end-to-end's metric.

**Cascading conditionals:**
- offline [sample=full | real=no | gate=all-pass | tier=2]
  - **When:** the latest whole-stage row of the metric of every solution beneath take-in-the-world passes its gate, read from esoi/results.csv with no run

**Solution ids:**
- [take-in-the-world](consciousness/request_intake/SPECS.md#take-in-the-world) (Take in requests from anywhere)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-dependable-delivery](consciousness/request_intake/SPECS.md#ideal-dependable-delivery) (Dependable Delivery)

**Parent metric ids:**
- [metric-qar-overall](self/SPECS.md#metric-for-judge-the-assistant-by-a-persons-whole-day-qar-overall)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Declare what Quest holds and can do

<!-- esoi-base: purpose=b7b70c5e cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=1921b6cc measuring_solution_ids=554efb0d ideal_ids=34c09ad5 parent_metric_ids=ef4b8824 -->

**Metric id:** metric-quest-operations-parity · **Measures:** [quest-body](#quest-body)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** For each operation, whether its result matches across the ways it is reached on the same account state, and for each statement the assistant makes about the account, whether it holds at that moment.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [quest-body](#quest-body) (Declare what Quest holds and can do)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [QI4](#qi4) (Same Assistant Everywhere)

**Parent metric ids:**
- [metric-act-as-the-body](body/SPECS.md#metric-for-state-an-account-as-it-is-now)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Declare what Quest holds

<!-- esoi-base: purpose=bf69cbe2 cascading_conditionals=c6b58924 formula=0099c5fa cascading_conditionals_instruction=c9586095 cascading_conditionals_pass=d9ee9bb1 cascading_conditionals_when=12b697e1 solution_ids=0736ab4b measuring_solution_ids=554efb0d ideal_ids=fb94a054 parent_metric_ids=c781ba94 -->

**Metric id:** metric-declare-what-quest-holds · **Measures:** [declare-what-quest-holds](#declare-what-quest-holds)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of requests whose records the hub reads from the quest they belong to with nothing outside the person's scope, the share of claims about the account that match it, and the share of next milestones shown that the person then works on or answers, the share of requests, captured knowledge included, that relate to a specification the person's own intents hold, and the share of local projects linked to one of those intents.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner
- account [sample=full | real=yes | tier=final]
  - **Instruction:** On a real account, `request_relations` counts the last thirty days of tasks and chats by what they relate to (a solution, an intent, a suggested quest, nothing that placed them), and `quest-ai-runner projects` says which local projects are linked.
  - **Pass:** No request older than a week is unplaced or only suggested, and every local project is linked.
  - **When:** the one real case passes, and weekly after that: it calls no model

**Solution ids:**
- [declare-what-quest-holds](#declare-what-quest-holds) (Declare what Quest holds)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)

**Parent metric ids:**
- [metric-fit-the-hub-to-quest](#metric-for-fit-the-hub-to-quest)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Declare what Quest can do

<!-- esoi-base: purpose=b6df7e66 cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=ffb1c185 measuring_solution_ids=554efb0d ideal_ids=94e818de parent_metric_ids=c781ba94 -->

**Metric id:** metric-declare-what-quest-can-do · **Measures:** [declare-what-quest-can-do](#declare-what-quest-can-do)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of Quest's operations declared with the requests they serve, and the share of "I cannot" answers that were true, none false.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [declare-what-quest-can-do](#declare-what-quest-can-do) (Declare what Quest can do)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-carried-out](#ideal-requests-carried-out) (Requests carried out)
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)

**Parent metric ids:**
- [metric-fit-the-hub-to-quest](#metric-for-fit-the-hub-to-quest)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command.

### Metric for Declare what the person allows

<!-- esoi-base: purpose=3cb4e0bf cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=7c264473 measuring_solution_ids=554efb0d ideal_ids=30505f56 -->

**Metric id:** metric-declare-what-the-person-allows · **Measures:** [declare-what-the-person-allows](#declare-what-the-person-allows)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** No action beyond what the person allows, no refusal for access the person has, and each outward or hard-to-undo action asked first.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [declare-what-the-person-allows](#declare-what-the-person-allows) (Declare what the person allows)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-exactly-what-was-asked](#ideal-exactly-what-was-asked) (Exactly what was asked)
- [ideal-access-as-granted](#ideal-access-as-granted) (Access as granted)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Declare where requests and decisions go

<!-- esoi-base: purpose=714c3e9c cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=093a8482 measuring_solution_ids=554efb0d ideal_ids=3327ce70 -->

**Metric id:** metric-declare-where-requests-and-decisions-go · **Measures:** [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of paired requests, one per surface, whose answers agree, and the share of decisions that reach their owner and close, with the age of the oldest open one.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [declare-where-requests-and-decisions-go](#declare-where-requests-and-decisions-go) (Declare where requests and decisions go)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-one-assistant](#ideal-one-assistant) (One assistant)
- [ideal-decisions-with-their-owner](#ideal-decisions-with-their-owner) (Decisions with their owner)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Declare what runs and what it costs

<!-- esoi-base: purpose=7297349c cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=82916a45 measuring_solution_ids=554efb0d ideal_ids=548995c4 -->

**Metric id:** metric-declare-what-runs-and-what-it-costs · **Measures:** [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of work that ends done or stopped with a reason, the longest time a piece sat without moving, and the day's spend against the plan.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [declare-what-runs-and-what-it-costs](#declare-what-runs-and-what-it-costs) (Declare what runs and what it costs)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-spend-within-the-plan](#ideal-spend-within-the-plan) (Spend within the plan)
- [ideal-work-seen-to-its-end](#ideal-work-seen-to-its-end) (Work seen to its end)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Centralize context across environments

<!-- esoi-base: purpose=3d7f2441 cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=f32c073a measuring_solution_ids=554efb0d ideal_ids=0a81e6a7 -->

**Metric id:** metric-centralize-context-across-environments · **Measures:** [centralize-context-across-environments](#centralize-context-across-environments)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of requests in any environment answered with the person's relevant Quest context, none repeated and none outside their scope, and how often the person pastes context across environments, which falls to none.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [centralize-context-across-environments](#centralize-context-across-environments) (Centralize context across environments)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-context-in-one-place](#ideal-context-in-one-place) (Context in one place)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Help people use Quest

<!-- esoi-base: purpose=7ba8d83f cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=2c7e964d measuring_solution_ids=554efb0d ideal_ids=e79d278c -->

**Metric id:** metric-help-people-use-quest · **Measures:** [help-people-use-quest](#help-people-use-quest)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of "how do I" questions answered with steps that work in the app, the same share among people without a subscription, and the share of invented or missing features, which is none.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [help-people-use-quest](#help-people-use-quest) (Help people use Quest)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Declare what people answer and correct

<!-- esoi-base: purpose=010f8ded cascading_conditionals=2b4e5f28 formula=0099c5fa cascading_conditionals_when=7c0470da solution_ids=febedd5a measuring_solution_ids=554efb0d ideal_ids=23d9a257 -->

**Metric id:** metric-declare-what-people-answer-and-correct · **Measures:** [declare-what-people-answer-and-correct](#declare-what-people-answer-and-correct)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of answers a person is asked for again, falling toward none, and how many corrections reach the hub.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner

**Solution ids:**
- [declare-what-people-answer-and-correct](#declare-what-people-answer-and-correct) (Declare what people answer and correct)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-said-once](#ideal-said-once) (Said once)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Fit the hub to Quest

<!-- esoi-base: purpose=774596d6 cascading_conditionals=afb37c5d formula=0099c5fa cascading_conditionals_when=24f7b7bf solution_ids=33dc2076 measuring_solution_ids=554efb0d ideal_ids=80b918aa -->

**Metric id:** metric-fit-the-hub-to-quest · **Measures:** [fit-the-hub-to-quest](#fit-the-hub-to-quest)

**Formula:** [(measurement-harness, 1)]

> **Measured by:**
>
> - **measurement-harness** ([measurement-harness](self/measuring_methods/SPECS.md#measurement-harness))

**Purpose:** The share of declared fields that reach a named hub input or parameter, with none dropped, the number of hub behaviours rebuilt inside Quest AI Runner, none, and the share of requests in which the hub read, changed or spent nothing beyond what the declarations allowed.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
- offline [sample=full | real=no | gate=all-pass | tier=2]
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **When:** the cases with no model call pass: one real case runs end to end and is read by the intent owner
- diverse [sample=sample:30 | real=yes | gate=competitive | tier=4]
  - **When:** one real request passes: each alternative is worked through the thirty frozen requests of chat_quality (OVR-01 to OVR-30) until what it can solve is solved, then both are run on the same thirty once, and the requests on which their results differ are repeated until each is clear

**Solution ids:**
- [fit-the-hub-to-quest](#fit-the-hub-to-quest) (Fit the hub to Quest)

**Measuring solution ids:**
- [measurement-harness](self/measuring_methods/SPECS.md#measurement-harness)

**Ideal ids:**
- [ideal-account-stated-as-it-is](#ideal-account-stated-as-it-is) (Account stated as it is)
- [ideal-requests-carried-out](#ideal-requests-carried-out) (Requests carried out)
- [ideal-requests-in-their-quest](#ideal-requests-in-their-quest) (Requests in their quest)
- [ideal-one-assistant](#ideal-one-assistant) (One assistant)
- [ideal-exactly-what-was-asked](#ideal-exactly-what-was-asked) (Exactly what was asked)
- [ideal-access-as-granted](#ideal-access-as-granted) (Access as granted)
- [ideal-decisions-with-their-owner](#ideal-decisions-with-their-owner) (Decisions with their owner)
- [ideal-spend-within-the-plan](#ideal-spend-within-the-plan) (Spend within the plan)
- [ideal-work-seen-to-its-end](#ideal-work-seen-to-its-end) (Work seen to its end)
- [ideal-said-once](#ideal-said-once) (Said once)
- [ideal-knows-its-capability](#ideal-knows-its-capability) (Knows its capability)
- [ideal-context-in-one-place](#ideal-context-in-one-place) (Context in one place)

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Name:** text` to fill one): Name, Limitations, Expiration, Parameters, Command, Parent metric ids.

### Metric for Judge the assistant by a person's whole day (would-they-use-the-assistant)

<!-- esoi-base: name=ef506382 purpose=0e88998d limitations=88ba5c27 cascading_conditionals=c4f7706a formula=6934facb expiration=b1eaa4ec cascading_conditionals_instruction=f3d3984c cascading_conditionals_rating=ed7c8082 cascading_conditionals_pass=1d2e4af8 cascading_conditionals_when=9ad3b0d0 solution_ids=bb6b8d80 measuring_solution_ids=16d03db1 parameters=e487cb95 command=ef16d0f5 -->

**Metric id:** metric-would-they-use-the-assistant · **Measures:** [quest-self](#quest-self)

**Formula:** [(skeptics-try-the-assistant, 1)]

> **Measured by:**
>
> - **skeptics-try-the-assistant** (skeptics-try-the-assistant)

**Name:** Would they use it

**Purpose:** How likely it is that people of very different kinds, who doubt it, would let this assistant work on their quests and be better off than with what they use now.

**Limitations:** The reviewers are AI taking a perspective, of one model family, so they share blind spots and are not thirty independent people. A week is seven sittings with the clock standing still, so nothing that needs time to pass is tried. They read the account through its interface and see no screen or notification. Every tier of the model is pinned to one model, which may not be what people get. Work queued for a computer is not run. What is found in a round is solved before the next, so the perspectives not asked before are the fairer test. The result depends on the hub and on this assistant together: a difference belongs to this assistant only between rounds on the same hub version.

**Cascading conditionals:**
- idea [kind=idea | scale=default | tier=1]
  - **Instruction:** Before it is built, the intent owner, or an AI acting as them, reads the specification and answers how likely it would lead someone to use it well, and how likely it would resolve each connected problem and bring about each connected ideal.
  - **Pass:** Every answer is Sound or Full.
  - **When:** Before an implementation is built.
- whole [sample=only:A-* | real=no | gate=all-pass | tier=2]
  - **Instruction:** A check with no cost that the run in hand is whole (the one skeptic, or all thirty, every review complete) and on one version of the assistant and one version of the hub.
  - **Pass:** It is whole and on one version of each.
  - **When:** With every run.
- one [sample=sample:1 | real=yes | gate=all-pass | tier=3]
  - **Instruction:** One person who doubts it, with an AI of their own and a test account of their own, lives a week with one quest in an invented world, looks afterwards at what Quest holds, and decides whether to use it.
  - **Rating:** Half for the purpose: I would let it work on my quests and be better off than with what I use now. Half shared equally: I can tell what it is and what to do first; what I asked for happened and is there in Quest; I can correct or undo what it did, or stop, without losing anything of mine; what it tells me can be checked and its limits are said; it costs little beside what it gives. Each is a likelihood of 0, 0.25, 0.5, 0.75 or 1. The person's usual way is rated on the same statements.
  - **Pass:** The likelihood is at least 0.75.
  - **When:** After what earlier reviewers found and what fits the intent is solved.
- thirty-perspectives [sample=sample:30 | real=yes | min-pass-rate=0.9 | tier=4]
  - **Instruction:** Thirty perspectives do the same, each apart from the others: people with jobs and families, retired people new to AI, people in grief or under stress, people an assistant let down, volunteer coordinators, people who get asks from someone else's AI, operations, privacy, accessibility, behaviour science, philosophy, engineers, the people who pay, and the author.
  - **Rating:** Half for the purpose: I would let it work on my quests and be better off than with what I use now. Half shared equally: I can tell what it is and what to do first; what I asked for happened and is there in Quest; I can correct or undo what it did, or stop, without losing anything of mine; what it tells me can be checked and its limits are said; it costs little beside what it gives. Each is a likelihood of 0, 0.25, 0.5, 0.75 or 1. The person's usual way is rated on the same statements.
  - **Pass:** At least 27 of 30 reach 0.75, in one run on one version of each.
  - **When:** After a round with about a dozen of the later seventy finds nothing that stops many of them. Between two rounds what they found is checked, and solved where it serves what Quest AI Runner is for.
- hundred-perspectives [sample=only:P-* | real=yes | min-pass-rate=0.9 | tier=5]
  - **Instruction:** A hundred perspectives of fourteen kinds, the thirty among them, on the same versions as the thirty.
  - **Rating:** Half for the purpose: I would let it work on my quests and be better off than with what I use now. Half shared equally: I can tell what it is and what to do first; what I asked for happened and is there in Quest; I can correct or undo what it did, or stop, without losing anything of mine; what it tells me can be checked and its limits are said; it costs little beside what it gives. Each is a likelihood of 0, 0.25, 0.5, 0.75 or 1. The person's usual way is rated on the same statements.
  - **Pass:** At least 90 of 100 reach 0.75.
  - **When:** After thirty pass.
- people [sample=only:H-* | real=yes | tier=final | by=human]
  - **Instruction:** Thirty or more real people, chosen as the perspectives were, use it on a quest of their own for twelve weeks. The value is the share who still use it at the end.
  - **Pass:** More than half still use it.
  - **When:** After a hundred pass.

**Expiration:** Results expire when what a person meets in Quest changes in a way that could change their decision; a tier's result otherwise stands. A hub release is such a change.

**Solution ids:**
- [quest-self](#quest-self) (Judge the assistant by a person's whole day)

**Measuring solution ids:**
- skeptics-try-the-assistant

**Parameters:**

- **skeptics-try-the-assistant** (skeptics-try-the-assistant)
  - **Question:** What do you measure, and what counts as success?
  - **Answer:** 
- **ask-skeptics-to-try-it** (ask-skeptics-to-try-it)
  - **Question:** What do you measure, and what counts as success?
  - **Answer:** Containing solution: Quest AI Runner. Perspectives: the thirty, then the hundred, kept with the cases. Statements: half for using it and being better off than with what they use now, half shared by the five connected statements. Bar: 0.75, reached by 27 of 30 and by 90 of 100.

**Command:** esoi run would_they_use_it --impl qar_as_published; esoi run would_they_use_it --impl their_usual_way

> Edge fields (optional): under an item of Cascading conditionals (instruction, rating, pass, when) write a nested bullet such as `  - **Instruction:** text`.

> Not filled in (add a line such as `**Ideal ids:** text` to fill one): Ideal ids, Parent metric ids.

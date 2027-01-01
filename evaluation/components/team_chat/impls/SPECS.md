# Specifications of impls

*Generated from the CSV files in this folder by `esoi check --write-docs` (or `esoi specs pages`). You may edit the fields below, here on GitHub or in an editor: write each field as `**Name**: text`, a list as bullets, a new specification as a `### new` heading with its fields under the kind it belongs to. A field written by a person carries `[human]` inside its bold name (generated; leave it as it is). Then run `esoi specs apply`, which writes your changes into the CSV files; `esoi check` reports a page with changes not yet applied. Lines that start with `>` are generated and are not read back.*

**Go to**: [Overview of this folder](README.md) · Part of intent: [Quest AI Runner](../../../../esoi/SPECS.md#quest-ai-runner)

## Implementations

### take-part-in-a-shared-chat:dev_quest_chat

<!-- esoi-base: name=70d533ee description=eec4347c advantages=26e7bbd3 disadvantages=96f1cf4e artifacts=f0d069a4 solution_id=00e1bb00 -->

**Name:** The app's one chat send path

**Description:** Every chat is one kind with parameters: its people and AIs, who each AI acts for, and when AIs reply. The hub's conversation core decides who a message is for: an AI that is mentioned, replied to or called by name at the opening answers under its own name; a person alone with one or more AIs is answered by the AI whose area fits, else the one they last spoke with; among several people the chat's setting decides whether any AI answers unasked (only when addressed, when relevant to its area, or always); AIs wake each other only by mention or reply. The same core says who else reads the answer and limits what the answering AI may use to what all of them may see, and each speaker is named to the AIs. Measured by sending each case's message through this path on a disposable development account, checking who answered and what changed, and judging the reply against the case's rubric.

**Advantages:** One set of rules for every chat, so a fix or a privacy limit holds everywhere; the measure runs the shipped path.

**Disadvantages:** An area written poorly picks the wrong AI; the measure does not see the screen.

**Artifacts:**
- [evaluation/components/team_chat/impls/dev_quest_chat.py](dev_quest_chat.py)

**Solution id:** [take-part-in-a-shared-chat](../../../../quest_ai_runner/consciousness/SPECS.md#take-part-in-a-shared-chat) (Take part in a chat people share)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids, Archived.

### take-part-in-a-shared-chat:reference_replies

<!-- esoi-base: name=8cf84c8c description=cbbd5f59 advantages=ac389feb disadvantages=eeb95ead artifacts=ca40fbe4 solution_id=00e1bb00 -->

**Name:** Offline Metric Validity Check

**Description:** Without a model, checks that each case's pre-checks accept a good answer and reject a bad one.

**Advantages:** Free and deterministic.

**Disadvantages:** Says nothing about how well the chat answers.

**Artifacts:**
- [evaluation/components/team_chat/impls/reference_replies.py](reference_replies.py)

**Solution id:** [take-part-in-a-shared-chat](../../../../quest_ai_runner/consciousness/SPECS.md#take-part-in-a-shared-chat) (Take part in a chat people share)

> Not filled in (add a line such as `**Sub intent:** text` to fill one): Sub intent, Uses solution ids, Archived.

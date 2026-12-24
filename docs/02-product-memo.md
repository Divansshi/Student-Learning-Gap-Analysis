# Product memo: show teachers the likely reason, next to the flag

## User

A maths teacher with about 150 students and time to see 20 of them this week.

## Decision

Who to see, and how to use the time with each one.

## What I'd build

Keep the list simple: lowest recent marks first. In my test on real Eedi data, 15 of the 20 students it flagged went on to struggle, against 5 picked at random. A regression reached 15.4, which isn't worth the loss of a rule teachers can check themselves.

Then add what the mark can't show. For each student, show the likely reason, how many mistakes it is based on, the topics involved and one suggested action. If there are fewer than 3 labelled mistakes, say there isn't enough to go on.

## Cost of getting it wrong

A wrong flag costs the teacher one short conversation. A missed student may go weeks without help. In a group of 150, about 39 students went on to struggle, so 20 slots can't reach all of them. A wrong reason has a cost too, because a teacher could reteach an idea the student already understands. That is why the screen says "possible" and shows the evidence.

## Biggest doubt

Some students are confident about everything. Of those labelled "possible misconception", 53% were confident on at least 90% of their answers. Before launch I'd compare each answer with the student's own usual confidence, then ask students why they got questions wrong and see if the labels agree.

## How I'd test it

An A/B test with teachers. Both groups get the same list of 20. Only one group sees the reasons, topics and actions.

- Randomise by school, so teachers in the two groups don't share what they see.
- Main measure: flagged students' percentage correct on the same topics over the next 28 days.
- Also track how many flagged students were actually seen, and how often teachers marked a reason as wrong.
- Work out the number of schools needed before starting, using how much results vary between schools.
- Stop if students in the reasons group do worse, or if teachers with reasons see fewer students.

## Decision after the test

Launch if students improve and teachers say the reasons are usually right. If teachers like the reasons but results don't move, the suggested actions are the first thing to change.

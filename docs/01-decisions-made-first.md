# Decisions made before looking at any results

Written on 25 December 2026, before the simulation was run and before the Eedi
data was opened. If anything here changes later, the change and the reason go
in the log at the bottom.

## Reason labels

An answer is **confident** if the student gave a confidence of 75 or more out
of 100. Anything lower is not confident.

A student's **usual pace** is worked out in two steps. First, each answer time
is divided by the typical (median) time for that question, so long questions
don't look slow. Then I take the student's own median of those numbers. An
answer is **fast** if it took less than half the student's usual pace.

The rules are checked in this order and the first match wins:

| Order | Pattern | Label | Action |
|---|---|---|---|
| 1 | Wrong and fast | Rushed | Practise pacing and checking |
| 2 | Wrong and confident | Possible misconception | Reteach the idea |
| 3 | Wrong and not confident | Knowledge gap | Go over the basics |
| 4 | Right and not confident | Shaky | Short practice set |
| 5 | Right and confident | Secure | None |

Rushed comes first because confidence says little about an answer the student
barely read. Wrong answers with no confidence score get no label. Eedi has no
timing, so rule 1 is skipped there.

## Simulation

Every number below is an assumption, not a finding about real students.

- 300 students, 12 questions each. Ability and question difficulty both come
  from a normal distribution (mean 0, spread 1). The chance of a right answer
  is the logistic function of ability minus difficulty.
- Each student has one main reason for mistakes: misconception 40%, knowledge
  gap 40%, rushed 20%. Each mistake has a 70% chance of coming from the main
  reason and a 15% chance of coming from each of the others.
- Confidence for a mistake is centred on 75 for a misconception, 30 for a gap
  and 55 for rushing. For a right answer it is centred on 65. It is then
  rounded to 0, 25, 50, 75 or 100.
- Time is question length x student's pace x a reason effect x noise. The
  reason effect is 1.0 for a misconception, 1.1 for a gap, 0.4 for rushing and
  1.0 for a right answer.
- Some mistakes look like a different reason altogether. For these, confidence
  and time are drawn from one of the other two reasons.

| Noise | Confidence spread | Time spread (log scale) | Mistakes that look like another reason |
|---|---|---|---|
| Low | 12 | 0.20 | 5% |
| Medium | 25 | 0.35 | 15% |
| High | 40 | 0.60 | 30% |

The label rules never see the hidden reason. Each noise level is run 200 times
with different random seeds. I compare against always guessing the most common
reason. The numbers above will not be adjusted to improve the result.

## Who to see (Eedi)

The "pretend today" is Monday 17 February 2020. The teacher knows the answers
from the 56 days before it. The check uses the 28 days from it, which end
before schools in England closed on 20 March 2020. A student needs at least 10
answers before and at least 5 after. "Struggled" means under 50% correct in the
28 days after.

| Method | How it ranks students |
|---|---|
| Baseline | Lowest percentage correct first |
| Points rule | Most points first, ties to the lower percentage |
| Logistic regression | Highest chance of struggling first |

Points rule:

- 2 points if under 50% correct, 1 point if 50% to under 65%
- 1 point if the most recent half of answers is at least 15 percentage points
  worse than the earlier half
- 1 point if at least 20% of all answers with a confidence score were wrong and
  confident

The regression is trained on the same set-up 84 days earlier (25 November
2019), so it never sees the test period.

The main measure is how many of 20 flagged students struggled. One teacher
doesn't look after the whole platform, so I draw 1,000 random groups of 150
students, flag 20 in each and take the average.

If the baseline wins, I report that.

## Change log

### After opening Eedi, before calculating any "who" or "why" result

Only 9.5% of answers have a confidence score, and in the 17 February group
only 18% of eligible students have 5 or more. That is still 1.5 million scored
answers, so I stayed with Eedi. The main "who" test uses every eligible
student, as planned. I also repeat it for students with at least 5 scored
answers in the 56 days, because they are the only ones who can get a reason.
The dashboard's example group comes from them. In the points rule and the
regression, a student with no confidence scores counts as having no wrong and
confident answers.

### Data choice

I use the training file for tasks 1 and 2 only. The two test files hold a
random 20% of answers and are left out to keep things simple.

### After the "who" result, before labelling any real mistakes

Lowest marks first beat the points rule and nearly matched the regression, so
the dashboard uses lowest marks. A student's **main reason** is the most
common label among their labelled mistakes. It needs at least 3 labelled
mistakes, otherwise it says "Not enough to say". A tie says "Mixed". I test
the main reason on the simulation too.

### An extra check, added at the same time

For real students with at least 5 labelled mistakes both before and after 17
February, does the main reason stay the same? If it doesn't, the label is
probably noise. If it does, the label is at least consistent, though that
doesn't prove it's the true reason.

### After seeing the labels

Some students on the list were confident about nearly every answer, right or
wrong. I added a count of how common that is. The label rules stayed the same.

### After building the dashboard

I added results for 10 to 40 flagged students so a teacher can change how many
they have time for. 20 is still the main result.

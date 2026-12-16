# Cases 151–175 | Where Core still needs to help

**Keep draft.11 as the baseline. Keep draft.15’s question about what a record actually said. Change the opening and the time check before adding more connections.**

Investigators working without Core found **43 of 71** early questions. Draft.11 found **35** and draft.15 found **36**. Once evidence arrived, both drafts supported more than 97% of the required answers. This includes all six expected unknowns. On draft.15, only 3 of the 25 cases passed every individual check. The most useful place to improve Core is the moment an investigator decides what to ask.

[First 100 decisions](../field/README.md) · [Previous 25](../retrieval/RESULTS.md) · [Protocol](PROTOCOL.md) · [Replay](README.md) · [Full scores](data/151-175.json) · [Misses](data/failures.json)

## Three decisions

1. **Keep the investigator’s original questions visible.** Draft.11 added nine and lost three on the second pass. Draft.15 added ten and lost four. Neutral added twelve and lost one. Test a short cue next to each alert claim. *What was observed? What would establish the explanation? What would rule it out?* Run relevant questions in parallel, keeping the subject and time visible. For instance, two recommendations can form a loop. Establishing the links and establishing coordination are separate questions. Both drafts omitted the latter in one simulation.
2. **Match the strength of a time claim to its evidence.** A record showing a permission at one instant cannot establish that it applied for the entire interval. A correct time in the alert is still a lead. Ask *Which cited record puts this event inside that window?* Keep the instant test. For a claim about the whole period, require coverage or a counterexample, or say what remains unknown. A [research check](time_scope.py) and [tests](test_time_scope.py) cover 4,000 small interval combinations, gaps, withdrawals, conflicting evidence and isolated points. These check structured time coverage only. No graph or live validator changed.
3. **Keep the optional statement question.** Investigators used it 42 times in 19 cases across all seven subject groups. Fourteen were direct starts and twelve followed confirmed display. Reviewers flagged none. Across [both draft.15 batches](data/matched.json), it had 89 uses in 36 cases without a flagged use. It separates what a record says from what happened. Keep a way to record missing tests. In the previous batch, .11 and .15 recorded 23 and 2 assessments without a matching question. In this batch they recorded 6 and 16. One added question did not resolve the broader problem.

## What the investigators did

All groups worked the same 25 fictional incidents with the same limits. Guided investigators received the required questions. Neutral had a second planning pass without the graph. Each group had 114 initial answers due and 46 due after corrections. Five cases each received two successive corrections. A reviewer reconstructed all five anonymized exports for each case, using cited evidence and declared dependencies. The primary results include held cases.

| Measure | Draft.11 | Draft.15 | Neutral | Guided .11 | Guided .15 |
|---|---:|---:|---:|---:|---:|
| Alert plan → second plan, of 71 | 29 → 35 | 30 → 36 | 32 → 43 | 70 → 71 | 71 → 71 |
| Directly correct answers, of 160 | 157 | 158 | 156 | 160 | 160 |
| Correct with sufficient proof, of 160 | 156 | 157 | 155 | 159 | 159 |
| Fully supported reports, of 35 | 31 | 32 | 31 | 34 | 34 |
| All required answers supported, of 25 cases | 21 | 22 | 21 | 24 | 24 |
| Every finding reconstructed, of 25 cases | 22 | 22 | 21 | 22 | 23 |
| Reconstructed findings | 400/404 | 426/432 | 368/372 | 354/358 | 333/337 |
| Unsupported definite findings | 4 | 5 | 4 | 3 | 2 |
| Silent scope changes | 2 | 1 | 2 | 0 | 0 |
| Declared dependencies reassessed | 56/56 | 59/59 | 46/46 | 45/45 | 42/42 |
| Stale evidence | 0 | 0 | 0 | 0 | 0 |
| Assessments including replacements | 341 | 369 | 316 | 303 | 282 |
| Cases meeting all individual checks | 5 | 3 | 5 | 22 | 23 |

Draft.11 and draft.15 found 49.3% and 50.7% of early questions against the 90% goal. Both cleared 95% for correct answers and for supported answers. Reconstruction was 99.0% and 98.6%, short of 100%. Both missed the zero tolerance for unsupported findings and scope changes. Reassessment covered all declared dependencies, including two and six indirect ones. Twenty and 22 checks reaffirmed the previous answer. In one case both drafts dropped a required conclusion after a second correction. Rechecking every declared link can still leave a question unanswered.

Draft.11 used **1.125×** its guided group's effort. Draft.15 used **1.309×**, above 1.25× even before charging the three replacement assessments. The same 14-finding limit applied to every group. Assessments measure submitted work, not time. Each group included a reference on all 25 initial reports under the synthetic context measure in the [FIRST and NIST crosswalk](../../qualification11/SOURCES.md). No estimate of analyst hours, source authenticity or operational impact follows.

## Did Core help investigators choose the right records?

Investigators requested **604 of 605 available records** across the five groups. Only one of 125 runs stopped voluntarily. The original support sets required all available records in 20 of 25 cases. At best five records could be skipped per group. The test gave investigators little opportunity to demonstrate sound stopping judgment.

| Sufficient evidence available for initial questions, of 114 | Draft.11 | Draft.15 | Neutral | Guided .11 | Guided .15 |
|---|---:|---:|---:|---:|---:|
| After two records | 34 | 30 | 35 | 33 | 36 |
| Through three records | 56 | 57 | 61 | 66 | 67 |
| By stop or exhaustion | 114 | 113 | 114 | 114 | 114 |
| Answers actually supported at that point | 111 | 110 | 110 | 113 | 113 |
| Answers supported after full disclosure | 111 | 112 | 110 | 113 | 113 |

Under the authored evidence combinations, perfect selection of three records could cover 81 questions and random selection would average 52.35. In the 24 cases where all groups opened every source, a complete proof first became available after an average of 3.47 records on .11, 3.53 on .15 and 3.43 on neutral. Guided groups reached 3.35 and 3.26. This measures access to proof. Conclusions were submitted later. [Exact enumeration and limitations](METHOD.md) · [Ordering results](data/order.json)

**The one early stop exposed a scoring problem.** The investigator missed a question about the meaning of a record. The withheld source answered it. After disclosure, two new findings and three replacements produced a two-answer improvement on the scorecard. Only one improvement had new proof. Five previously flagged findings, including a second required answer, were accepted by the full reviewer with identical citations and dependencies. A fresh reader of the early export independently flagged all five again. Treat only the one new answer as a demonstrated evidence gain. If the unchanged proof retained its original grade, .15 support would fall to 156/160, tied with .11, and reconstruction to 421/432. Preserve the original scores and flag the case. Never credit additional evidence for a change of reviewer.

In a separate case all five groups matched a reference that assumed a timed event fell within an authorization period. The report reviewer found the time link missing in every group. A second blinded reference reading also accepted the answer without establishing that link. The case remains held. These two focused checks added no investigations. [Disagreement checks](dispute.py)

## How certain is the difference?

All three unguided groups missed the same 21 early questions. A separate alert reader judged seven directly signaled, ten broadly suggested and four dependent on later evidence. All three groups ultimately supported 20 of the 21. On the alternative set of 60 directly signaled questions, including twelve initially classified as later, the second plans found 40 on .11, 39 on .15 and 46 on neutral. Changing the early denominator does not close the gap.

Giving every case equal weight, .15 minus .11 was +3.33 percentage points for discovery and +0.80 for support. Across 5,000 paired resamples the central 95% ranges were −8.00 to +14.33 and 0 to +2.40 by case, or −4.00 to +12.75 and 0 to +2.14 by subject and author group. The only case separating the drafts on primary support concerned whether a displayed status had refreshed. The two readers’ disagreement about time occurred in a different case. The .15 versus neutral discovery difference was −8.33 points with a case range of −17.00 to +0.33. None establishes a reliable advantage.

| Subject | Cases | Early .11 / .15 | Supported .11 / .15 |
|---|---:|---:|---:|
| Forum activity | 4 | 2 / 3 of 9 | 19 / 19 of 20 |
| Automated client privileges | 3 | 6 / 7 of 8 | 23 / 23 of 23 |
| Hosted commercial activity | 6 | 6 / 6 of 18 | 25 / 25 of 26 |
| Federated services | 1 | 3 / 2 of 3 | 4 / 4 of 4 |
| Assurance marks | 4 | 8 / 8 of 10 | 34 / 34 of 34 |
| Automated commitments | 1 | 1 / 2 of 3 | 4 / 4 of 4 |
| Shared entitlements | 6 | 9 / 8 of 20 | 47 / 48 of 49 |
| Corrected | 5 | 9 / 8 of 14 | 68 / 68 of 69 |
| No corrections | 20 | 26 / 28 of 57 | 88 / 89 of 91 |
| Eligible | 22 | 30 / 32 of 63 | 146 / 147 of 149 |
| Held | 3 | 5 / 4 of 8 | 10 / 10 of 11 |

Across both unguided drafts, 31 of 50 questions with an unflagged use appeared in multiple subject groups. Across all 175 simulations including guided work, observed usage now covers **116 of 533 questions and 203 of 1,405 listed connections**, up five and eleven. Structural checks separately passed 31,876 draft.11 checks, 31,905 draft.15 checks and 31,612 draft.15 scope checks. Passing these checks does not establish practical usefulness for the unvisited graph.

## Decision for the next 25

Use the next unused cases. Keep the opening focused on the claim, the observation and the alternative explanation. Preserve the questions that remain open. When a report changes, compare the cited proof before and after. Require a reason for changed acceptance of identical evidence. Keep the groups matched. Measure first-three selection and actual supported answers. Defer further stopping claims until the supplied records include credible alternatives that can safely be left unread.

Across [cases 126–175](data/matched.json), the drafts fully supported 42 and 43 of 50 cases. Both succeeded in 41, .11 alone in one, .15 alone in two and neither in six. The drafts used 683 and 730 assessments, fully reconstructed 46 and 43 cases and made 5 and 10 unsupported definite findings. The two batches used different evidence-release rules. Their combined counts are descriptive. No promotion.

## Accounting

The 25 proposals ran in order. A blinded reference reader agreed with all 160 authored verdicts and cited an accepted evidence set. The later report and proof disputes remain visible. Of six initial origin concerns, seven material pair comparisons cleared and both disguised duplicate controls were recognized. One possible overlap with protected material remains held without opening that material. Two more cases are held over proof disagreements. Of the 22 eligible cases, .11 fully supported 19 and .15 supported 20.

**175 attempted, 175 paired completions, 175 independently reviewed, 142 eligible development simulations and 33 held.** The first 125 compared .11 with .12. The last 50 compared .11 with .15. Forty-five existing proposals remain unused. The reviewers are separate contexts of one model family. Formal qualification is 0/3,000. The final reserve is 0/500 and excludes this provider. No humans, live systems, certification or deployment were involved.

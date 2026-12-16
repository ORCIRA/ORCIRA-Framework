# Draft.16 replay • Keep the baseline

**Keep draft.11 for comparison. Do not promote draft.16.** In 25 repeated historical cases, draft.16 found three more correct, supported unknowns than draft.15 and lost three answers that could be settled. Both supported 94/120 required answers. Draft.16 produced ten unsupported definite findings in report snapshots. Nine arose in one five-case assignment.

**Change one thing before another comparison.** A yes or no needs a live exhibit or a supported earlier finding. An alert or a navigation link alone cannot establish the answer. Leave the question open when proof is missing and say what evidence would settle it. Keep the five links optional. Adding questions would not fix this failure.

## What happened

| Unguided condition | Alert questions before → after second plan, of 45 | Supported definite answers, of 70 | Supported unknowns, of 16 | Supported after corrections, of 34 | Correct, of 120 | Supported, of 120 | Fully supported cases, of 25 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Neutral | 16 → 18 | 63 | 10 | 26 | 100 | 99 | 15 |
| Draft.11 | 16 → 20 | 64 | 7 | 28 | 104 | 99 | 12 |
| Draft.15 | 16 → 19 | 63 | 5 | 26 | 96 | 94 | 10 |
| Draft.16 | 21 → 21 | 60 | 8 | 26 | 95 | 94 | 11 |

Draft.16 started ahead before Core was visible, then gained one early question and lost one. Draft.15 added four and lost one. We cannot attribute draft.16's higher second score to its guidance. Of the 45 agreed early questions, draft.16 planned 21 (46.7%) and eventually supported 40. Counting all 72 questions either timing reader considered early gives 26/72 (36.1%) planned. The 90% target remains distant.

| Condition | Verified findings across snapshots | Cases fully reconstructed | Unsupported definite findings | Silent scope shifts | Renewed dependencies | Assessments | Relative to guidance |
|---|---:|---:|---:|---:|---:|---:|---:|
| Neutral | 456/465 | 19 | 8 | 3 | 56/56 | 385 | N/A |
| Draft.11 | 443/450 | 21 | 2 | 5 | 54/54 | 374 | 1.075× |
| Draft.15 | 469/473 | 23 | 2 | 6 | 65/65 | 403 | 1.199× |
| Draft.16 | 473/484 | 18 | 10 | 4 | 69/69 | 414 | 1.163× |
| Guided .11 | 410/413 | 23 | 3 | 1 | 50/50 | 348 | Reference |
| Guided .15 | 394/399 | 23 | 5 | 0 | 50/50 | 336 | Reference |
| Guided .16 | 417/419 | 24 | 2 | 3 | 54/54 | 356 | Reference |

Guidance supplied the questions alone. The guided groups supported 115, 112 and 114 of 120 answers respectively. All three accounted for all 16 original required unknowns. The same reporting cap applied to each condition. The effort ratios meet the numerical ceiling, but the quality conditions fail. The study measured assessments. It did not measure elapsed analyst time, operational cost, response duration or human performance.

Draft.16 produced 95/120 correct (79.2%) and 94/120 supported (78.3%) against targets of 95%. It omitted 19 answers, disagreed with the key on six and gave one correct answer without adequate support. Giving each case equal weight yields 80.7% correct and 79.3% supported. Of 35 reports, 15 had full support, 26 were reconstructable in full, and 12 had both. Two of 25 cases satisfied all recorded content checks. The ten definite claims and four scope shifts include extra findings and repeats across revisions. These are separate from the required-answer counts.

Keep the revision support. All 67 direct and two indirect dependencies were reassessed. Of 69 rechecks, 57 retained the answer. No stale proof appeared in any condition. Reconstruction for draft.16 reached 97.7%, below the 100% target.

## Where the problems occurred

| Prior cases | Source group | Draft.16 plan | Draft.16 support | Draft.15 support | Draft.16 cases fully supported | Unsupported definite findings in draft.16 |
|---|---|---:|---:|---:|---:|---:|
| 16–20 | Status notices | 1/5 | 18/27 | 19/27 | 0/5 | 1 |
| 41–45 | Disclosures | 6/10 | 21/23 | 21/23 | 3/5 | 0 |
| 56–60 | Custody | 5/10 | 17/21 | 17/21 | 3/5 | 0 |
| 86–90 | Retrospectives | 4/10 | 20/27 | 20/27 | 3/5 | 9 |
| 31–35 | Disclosures | 5/10 | 18/22 | 17/22 | 2/5 | 0 |

* **Keep alerts separate from proof.** In one session the agent used the alert as a finding in five cases. In one of those it also used the alert's onset time for two elapsed-time findings. One initial claim reappeared in two corrections. This accounts for seven distinct findings and nine instances. The last unsupported definite finding elsewhere relied on an unstated time offset. Require the reference clock when comparing times.
* **Preserve the question's scope.** Evidence about sending a document does not resolve who read it at a specific destination. Reading, copying and later use are different propositions. Preserve the person, place and interval even when the answer is unknown.
* **Say which question a report can answer.** “Did the operator attribute the outage to a database issue?” and “Did the database issue cause the outage?” have different proof requirements. A fresh reader confirmed the six disputed key positions under the original operator-report scope. All six concern four status cases, including two follow-ups on one case. Preserve the four review flags and original scores. No timing or answer credit was added for this reading.

### What the new checks can and cannot do

The [post-trial check](support.py) found nine of the ten reviewer-flagged definite findings with zero additional definite flags among 244 definite findings. It marked 21 dependent unknowns for reconsideration, without calling them false. Its only miss was the time conversion. The rule was developed after seeing the errors. Test it prospectively on unfamiliar cases. No score or report was repaired. [Counts for all conditions](data/support-check.json)

Draft.16 investigators used 19 distinct Core questions plus the gap marker and nine different listed connections. The five new links accounted for 92 of 111 listed steps. Reviewers flagged no question mismatch at their endpoints. This measures navigation, not the sufficiency of the proof. Structural verification still accepts a copied statement in place of a service measurement or causal test on two generic target profiles. [Counterexamples and limits](../README.md)

| Link from a confirmed statement | Events | Visits including revisions | Decision |
|---|---:|---:|---|
| Every qualifying member | 18 | 27 | Keep optional. Check for exceptions. |
| Distinct entities | 15 | 21 | Keep optional. Preserve the counting unit. |
| Event order | 9 | 10 | Keep optional. Verify both clocks and bounds. |
| Service change | 10 | 17 | Require a comparison on the same metric and population to support a definite finding. |
| Contribution | 10 | 17 | Require a test that separates explanations. Otherwise retain the reported attribution and leave contribution open. |

## How much confidence to place in this

The [protocol](PROTOCOL.md) chose five intact groups by hash, excluding prior holds and groups with no early requirement for a case. The 25 repeats are a selected development sample. They add **zero** to the 100 registered investigations. Every case completed all seven conditions. Five cases included two hypothetical evidence replacements. This produced 175 condition results and 245 report snapshots. The original investigation and source material remained unchanged.

Thirty-five fresh investigator contexts and five independent reconstruction contexts used the same model family with extra high reasoning. One additional reader addressed only material disagreements. The reconstruction reader saw all seven reports for a case in masked order without answer keys. The content could reveal the condition. Model training familiarity and session effects are possible. There were no human analysts. No qualification, live deployment or standards claim follows.

The paired difference in support for draft.16 minus draft.15 was zero percentage points. Approximate 95% intervals from 5,000 paired resamples were −3.74 to +3.25 points by case and −2.29 to +2.63 by five-case group. The gain on unknowns was 18.75 points (case interval 0 to +40), the drop on definite answers was 4.29 points (−9.86 to 0), and the change in fully reconstructed cases was −20 points (−44 to 0). Only five groups are available. The assistive prompts, revised navigation and revision reminders were bundled. No individual feature effect was isolated.

## Reproduce locally

Run `sh verify.sh` in this directory for the desk, support and aggregate tests. Authorized holders of the private archive can run `sh verify.sh /absolute/path/to/core-replay16` with its original sibling archives. This verifies the commitments, all 40 original investigator and reader receipts and the separate disagreement review. An initial read caught the last reviewer's work in progress. Its timing-only difference on case 32 was preserved privately. The final replay uses the completed review. All primary scores, safety measures and paired comparisons were unchanged.

[Scores and intervals](data/scores.json) · [Case counts in selection order](data/per-case.json) · [Selection](selection.json) · [Misses and review flags](data/misses.json) · [Disagreements](data/disputes.json) · [Observed links](data/leads.json) · [Measurement definitions](../../qualification11/SOURCES.md)

The [status reports](../../qualification3000/archive/PROTOCOL.md), [disclosures](../../qualification3000/disclosure/PROTOCOL.md), [custody records](../../qualification3000/custody/PROTOCOL.md) and [retrospectives](../../qualification3000/reliability/PROTOCOL.md) retain the original source and use conditions. Keep identifiers, source copies, answers and individual work products private. No source selection study or additional incident enrollment was performed here.

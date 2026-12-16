# ORCIRA Core | What belongs in an investigation?

**The most useful next change is to tell reviewers which records are necessary for a conclusion and which ones add context.** Across 100 fictional proposals, two reference readers and the author reached the same verdict in 2,474 of 2,496 decisions. Only 1,940 also agreed on a full sufficient set of evidence. A separate test found that removing context sometimes changed the conclusion, even when the original readers agreed.

**Progress remains 0 of 3,000 qualified investigations.** The first 100 are sealed separately. The final reserve grew from 82 to 85 provisional cases, leaving 415. The [study protocol](../PROTOCOL.md) requires the final 500 to be frozen before matched investigations begin. All current work is offline. No Core-assisted trials, human measurements, release, deployment or certification occurred.

## What changed from checkpoint 08

Authors described the suspected cause and the kind of evidence distinguishing it from an innocent explanation. A fresh group inspected the original exhibits for missing questions before anyone wrote an answer key. The [registered design](REGISTER.md) kept the unaided plans separate, preserved previous holds and removed the prescribed number of later questions.

| Across 100 proposals per round | [08](../discovery/RESULTS.md) | 09 |
|---|---:|---:|
| Held for possible overlap | 65 | 46 |
| Held for a potentially omitted follow-up | 47 | 27 |
| Held for unresolved proof disputes | 19 | 40 |
| Provisional additions | 11 | 13 |
| Earlier cases reopened | 10 | 10 |
| Net reserve change | +1 | +3 |
| Retained among openings with fewer than half the issues found | 0/9 | 0/7 |

Reasons can overlap. Different topics, evidence and reader groups make this a descriptive comparison. Earlier scope checks appear worth retaining. A causal effect has yet to be demonstrated. Selection still favors easier openings, and evidence disagreement now accounts for 40 holds.

## What the planners actually asked

Two groups generated 1,071 questions. Editors mapped 1,043 to 680 propositions and set aside 22 optional inquiries and six procedural ones. Independent challengers added 96 across 77 alerts and flagged three cases. The 776 opening propositions were fixed before evidence. Authors produced 546 original records and two successive corrections per case. They proposed 19 later issues. The new completeness review added 37 across 33 cases, including 27 in which authors had proposed none.

The measurement group received no list, graph, answer hints or target counts. It submitted 530 opening inquiries and 212 follow-ups. Two separate reviewers had to point to the same inquiry for credit. A question could explicitly cover multiple facts.

| Measure | Strict result | 95% resampling range |
|---|---:|---:|
| Opening questions found at alert time | 559/776 (72.0%) | 69.5% to 74.6% |
| Complete opening plans | 11/100 | |
| Earlier omissions recovered after seeing evidence | 65/217 (30.0%) | |
| Issues labelled later and first raised after evidence | 23/56 (41.1%) | 30.4% to 52.1% |
| All issues raised at either stage | 662/832 (79.6%) | 75.8% to 83.3% |
| Plans covering every issue | 15/100 | 8% to 23% |

Of 170 still missing, 152 were opening questions. The group found 455/568 questions identified by both nominating panels, 57/111 identified by one, zero of one added by an editor and 47/96 added in challenge. Even the more permissive rule allowing a match from either reviewer gives 595/776 opening questions and 703/832 overall. The 54 cases without keyed later issues still prompted 110 follow-ups in 48 cases, recovering 31 opening omissions. Extra questions are not necessarily errors.

The equal-case opening mean was 72.6%. Author group rates ranged from 66.7% to 78.9%. The [opening estimates](data/estimates.json) and [combined estimates](data/discovery.json) use 10,000 whole-author resamples, seed 531029. The four displayed intervals were defined in every draw. Six draws had no usable lower-versus-higher retention contrast. Ten selected author groups with shared model ancestry limit these ranges to sensitivity within this batch.

## When was a question justified?

Readers shown the propositions recognized all 1,552 opening opportunities. They placed 49/112 nominally later items at opening. Adjudicators agreed that 26 of the 56 later issues actually belonged at opening, 13 from authors and 13 from completeness reviewers. One remained disputed. Twenty-five proposals were held for timing changes. A separate review of the original records agreed on common triggers for 48/56. Judging a question from the alert and spotting its trigger in later evidence are different tests.

| Originally labelled later | Issues | Already asked | First asked after evidence | Never asked |
|---|---:|---:|---:|---:|
| Timing remained later | 29 | 5 | 12 | 12 |
| Adjudicated to opening | 26 | 9 | 11 | 6 |
| Timing unresolved | 1 | 1 | 0 | 0 |
| All | 56 | 15 | 23 | 18 |

This [secondary breakdown](data/sensitivity.json) leaves the registered results intact. Of 24 still-later issues that had not been anticipated, half were subsequently found. Across the original 56, planners first raised 8/19 author additions and 15/37 reviewer additions after evidence. A wording test given the hidden number of additions would identify an expected 18.5/56 by selecting the lowest vocabulary overlap, versus 8.49/56 uniformly. Supplied-list recognition overstates unaided discovery.

## What counts as enough evidence?

Across 832 issues at three stages, the two readers agreed on 2,484/2,496 verdicts (Cohen’s κ 0.991). Including the author, 2,474/2,496 verdicts agreed (99.1%). With a shared sufficient proof alternative the count fell to 1,940/2,496 (77.7%). Those results covered 89/100 entire cases on verdict, 12/100 on verdict plus proof. The two adjudicators resolved 167/224 disputed evidence issues. The other 57 affected 40 proposals. [Detailed results](data/summary.json) retain the original disagreements.

Among 534 matching verdicts with disputed support, 356 had no common alternative between the two readers. In 324 of the 356, one proposed proof was a strict subset of another. We explored that disagreement after seeing the aggregate results. In each of 75 eligible cases we picked one nested comparison by a fixed hash, gave two fresh readers the smaller set and two others the larger set, and rotated the assignments. Each reviewer saw one version per case, the question, organization, interval and record text only. Original answers, source labels, the alert narrative and other evidence were hidden.

| [Evidence comparison](data/citations.json) | Smaller set | Larger set |
|---|---:|---:|
| Records across the 75 examples, before replication | 100 | 185 |
| Individual readers matching the original shared verdict | 133/150 | 139/150 |
| Both readers matching | 65/75 | 68/75 |
| Two readers agreeing with each other | 72/75 | 72/75 |

Larger sets produced more matching votes in seven pairs, fewer in three, and the same number in 65. Both readers matched in both conditions for 62/75. Shared verdicts are fallible, reviewer identities differ and the comparison selected disputed examples. This small exercise cannot establish sufficiency or a benefit from always adding records. It contributes zero trial cases. Keep all eligibility decisions intact. Test requiring a minimal proof plus explicitly marked corroboration. For each supposedly necessary record ask what becomes unresolved if it is withheld.

## Why revisits matter

At each of two corrections, [citation bounds](data/corrections.json) check whether all or only some prior sufficient alternatives use the retired record. The 1,664 correction opportunities in the initial proposals included 448 that necessarily used it and 24 more that depended on proof choice. Of the 448, **298 kept the same verdict**. In the 13 new provisional cases after adjudication, 51 required that citation and 34 kept their verdict. All 13 included a changed answer and an unchanged answer needing renewed proof. No investigator effort is inferred. The [method](CORRECTIONS.md) separates reference exposure from actual direct and transitive dependencies.

## Reserve and independence

Two reuse reviewers assessed 4,950 peer pairs and 69,200 comparisons with 692 historical examples. The name screen covered 66,185 earlier names. No automatic identity hold fired. The reviewers agreed on caution versus clear in 85/100 cases (κ 0.684). Of two potential first-cohort links, one was jointly cleared and one remains quarantined. Both new proposals stayed out. Recheck the separation before opening any trial.

The 87 held proposals had 36 single reasons and 51 combinations. The [reserve accounting](data/carry.json) reconciles 72 surviving earlier cases and 13 additions. The 85 contain 488 exhibits and 170 corrections, with 41 cases introducing a new question and 37 containing an unresolved finding. The 100 first-cohort and 85 reserve records have different local organizations, alert text, causes, source collections, correction schedules, keys and proof structures. This cannot prove independent origin. Separate contexts on one computer do not guarantee isolation.

## Core and sampling checks

* [Time-window comparison](README.md#a-parallel-path-can-ask-the-same-question-twice) found separate obligations for all 1,596 equivalent offset examples. The optional read-only index flagged those pairs and left the original duties intact. No changed subject, event, precision or time bound was flagged. All 6,384 comparisons matched a second calendar implementation. The unchanged candidate also repeated its 31,876 structural checks without a miss. No speed claim follows.
* The [Canadian reporting tables](INVENTORY.md) illustrate how a pooled percentage can conceal different reporting populations. They add no incident-level evidence.
* [Verification](README.md) includes the preserved original calculator and a two-line variable rename after the initial run stopped before producing results. Scores, scope and selection rules were unchanged. A clean rebuild reproduced all 581 main private files, and a separate JavaScript recount checked the main totals.

# ORCIRA Core | Development checkpoint 02

**Decision. Keep the 532 questions and 1,404 connections for the first comparison.** Require an explicit answer for each material issue. Keep the original navigation order. The evidence supports testing those choices in a blind trial. It does not yet establish a benefit for investigators.

**Qualification progress is 0 of 3,000.** No blind investigation has been admitted or attempted. The first increment needs 100 independent events. Its 100 prospective leads remain in review. The final 500 have no assignment yet. Draft.11 is unchanged. Draft.12 is a local candidate.

## Why an explicit answer matters

In the old pilot, an investigator could provide the information needed to answer a question without stating the answer. A reader could then reconstruct a correct conclusion that the investigator never wrote down. This matters for a handoff, especially when evidence changes.

| Frozen draft.11 pilot | Alert first | Second reading of alert first | Guided |
|---|---:|---:|---:|
| Objectives directly raised at opening | 22/60 | 24/60 | 60/60 |
| Correct verdict recoverable, including inferred answers | 180/180 | 180/180 | 180/180 |
| Direct and correct | 113/180 | 115/180 | 180/180 |
| Direct, correct and citing every keyed source | 108/180 | 109/180 | 180/180 |
| Reports meeting that last test for all five questions | 3/36 | 3/36 | 36/36 |
| Cases meeting it in all three reports | 1/12 | 1/12 | 12/12 |
| Assessments recorded | 395 | Same records | 153 |

These are 12 previously exposed, paired fictional investigations. The original alert-first planning step preceded graph access. The guided arm received the objectives. Reporting scope differed. The 2.58× assessment ratio cannot fairly measure the 1.25× efficiency target. The second reading reuses the original evidence. The readers agreed on directness 178/180 times (Cohen’s κ 0.976). Agreement cannot establish factual truth.

The first reading recovered 46/74 direct, fully cited Yes answers, 39/68 No answers and 23/38 Unknown answers. Three cases had 6/15 direct and fully cited findings. The best had 15/15. All cases had equal denominators, so the equal-case mean also equals 60%. Keyed citations are a prerequisite for support. Independent evidence sufficiency is still unmeasured.

A separate Python program read the original commands, mappings and keys. It reconstructed all 548 assessments and all 72 report boundaries, checking the active evidence, cited sources and withdrawn dependencies against the frozen records. Across 48 corrections, 134 assessments depended directly and 130 indirectly on withdrawn evidence. All 264 were revisited. **125 answers stayed the same, including 68 indirect findings.** A change-only audit would miss nearly half of this work. The old desk enforced invalidation. This replay is a software check. It cannot establish independent investigator reconstruction.

## What draft.12 changes

The analyst records which issues are material and why. There are 24 named groups of common issues and an option for any individual question. A protected, separate record of those issues lets the reviewer detect a missing answer even when the visible report and plan omit it together. The analyst can give a supported Yes or No, explain what remains unknown and how to reopen it, or document a separately reviewed scope exception.

For instance, a mailbox search with no result raises a coverage question if the issue is whether delivery happened. When coverage is inadequate, delivery remains unresolved. If the assignment asks only what the search returned, the narrower answer is sufficient. The controls exercise all seven primary event types.

| Test on controlled examples | Result |
|---|---:|
| Deliberate missing follow-ups accepted by the underlying receiver alone | 14/14 |
| Same omissions identified with the new review | 14/14 |
| Explicit follow-up results accepted across Yes, No and Unknown | 42/42 |
| Missing binding fields rejected | 1,814/1,814 |
| Different bindings, events and intervals tracked separately | 2,878/2,878 |
| Omitted reassessments rejected after evidence changed | 18/18 |
| Unaffected findings preserved in those tests | 6/6 |
| Structural assertions covering every question and edge | 31,876/31,876 |

All 55 candidate tests passed, including 39 inherited tests. The earlier receiver and the candidate use the same question and route semantics. Their definition hashes differ. The controls check declarations against the supplied trusted scope. They cannot detect an issue omitted from the original scope, authenticate an evidence custodian or establish substantive accuracy. An independent hidden key is essential.

## Easier navigation

Across 1,596 question and outcome combinations, an initial view of up to three optional groups showed 3,887 of 10,738 groups, 63.8% fewer at first glance. All other groups remained accessible. A single initial view could still contain 18 individual options. This is a display count. Investigator time was not measured.

| Historical linked selections | Original top three | Experimental top three |
|---|---:|---:|
| Alert first | 61/86 | 65/86 |
| Guided | 11/17 | 14/17 |
| All | 72/103 | 79/103 |
| Menus with more than three direct links | 29/60 | 36/60 |

The optional ranking moved 17 choices into the first three and 10 out. First-place matches fell from 36 to 34. Mean reciprocal rank changed from 0.551 to 0.566. Of 103 selections, 40 moved up, 31 down and 32 stayed put. The selected option tied another score 19 times. Five paired cases improved on the top-three measure, one declined and six were unchanged. Resampling 12 whole pairs 10,000 times gave a central 95% range of −1.25 to +14.05 percentage points around a +6.80 point observed difference. This describes sensitivity to a small, selected panel. The comparison uses historical direct links, not every optional group or every assessment. Historical choices can be wrong. Ranking remains off by default.

## Calibration and intake

The same two table questions were replayed over 44,891 de-identified GUIDE rows covering 9,169 alerts in 3,000 groups. The original representation passed 2,999/3,000. Group 1,833 exceeded both receiver limits with 181,768 JSON values and 9,037,959 bytes. The receiver stopped on size of the structure first. Grouping by distinct alert preserved the two requested measurements and passed 3,000/3,000. Keep the source rows for other questions. No receiver limit was raised. Only 640 coarse patterns appeared. These exchanges add zero independent investigations.

The first 100 California and Washington notice leads include 94 readable attachments and six without an exact match. We rechecked 11,730 validated VCDB files and verified every earlier sample hash exactly once.

| Leads sharing a normalized organization | Whole archive | Prior sample of 2,500 |
|---|---:|---:|
| Organization alone, regardless of date | 22 | 7 |
| Also an event year | 15 | 4 |
| Also a full event boundary date | 11 | 2 |

These rows are nested. The archive lacks a usable exact date for 6,519 records and a comparable name under this rule for 410. Names can change and providers can connect otherwise unrelated records. No clean bill of independence follows from an unmatched name. VCDB-derived counts and flags adapt the [VERIS Community Database](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad), credited to its contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## What remains open

* **Admission.** Resolve source rights, case boundaries and exposure to prior development. Obtain original, independently checkable evidence and separate keys. Keep both registry families out of the final 500. Reserve the final families before blind trials. No lead currently meets every condition.
* **Blind comparison.** Use separate neutral, baseline, baseline-guided, candidate and candidate-guided contexts. Match evidence, budgets and reporting scope. Record the plan twice before exhibits. Keep the number of hidden objectives private. Preserve failures, corrections and all unknowns.
* **Release decision.** All end-to-end thresholds remain unmeasured on this candidate. They include discovery ≥90%, direct correctness and sufficient support ≥95% each, 100% independent reconstruction and dependency reassessment, zero unsupported definite claims, stale proof or silent scope changes, and matched effort ≤1.25× guided. Failure-free structural examples cannot establish a real-world error bound. Operational source accuracy and task duration require independent validation and timing. No human evaluation, deployment or certification is claimed.

See the [candidate notes](README.md), [frozen comparison design](trial/PLAN.md), [qualification protocol](../qualification3000/PROTOCOL.md) and [FIRST and NIST measurement crosswalk](../qualification11/SOURCES.md). The source register distinguishes established definitions from ORCIRA’s own thresholds.

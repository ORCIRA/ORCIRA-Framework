# Investigations 126–150 • Finish the question

**Keep draft.17 fixed for the comparison through case 500.** The next change I would test is a short reminder when the facts are present but the question is still open. Draft.17 supported 130/141 required answers and every submitted finding could be reconstructed. Only 16/25 cases had all required answers supported through the last correction. Ten required answers were missing. One was marked unknown despite sufficient evidence.

All 25 new offline simulations were attempted, completed in all five conditions and reviewed by separate agents. That gives **150/3,000 events** across both stages, 100 historical and 50 simulated. Four historical review flags remain. The one new [dispute](data/disputes.json) was resolved in favor of the existing key. The original [flag](data/exceptions.json) remains visible. No scores changed, no cases were dropped, no graph has qualified and the unexposed reserve stands at 0/500.

## What I would change and why

1. **Show the exact question until it has an answer.** In cases 130 and 132 the report listed both times and left their order unstated. In 144 it listed a switch and a maintenance window separately. Ask “Did the switch happen during the approved window?” Require a supported yes, no or explicit unknown with the missing evidence. Keep the [existing order rule](../../reliability/TIMING.md). Preserve subject, action and boundaries when scope is narrower than the available records, as in 127 and 150.
2. **Distinguish “at that moment” from “throughout.”** Cases 132 and 134 used an instant test for a claim covering a whole interval. Keep the existing instant test. Trial a separate follow-up when the question requires continuous coverage. One proven interruption settles a negative. To support a positive, cover the interval for that subject, for example with a known initial state and complete change history. A gap without a counterexample leaves it unknown. [Three regression tests](test_interval.py) check 65,536 combinations of state histories and visibility over eight spans. Among 64 histories with the same positive endpoints, only one stays positive throughout. This is a logical counterexample, not a probability estimate.
3. **Use the requested level of proof.** Case 143 had a closed batch, equal submitted and completed counts and zero pending. The investigator left completion unknown because individual confirmations were unavailable. A fresh reader confirmed that the checkpoint settled batch completion. Content identity would require its own evidence. Likewise, a question about any other participant needs a test that can range over a group. Review the existing group questions before adding more.
4. **Remove repeated work before expanding the checklist.** Four of nine initial omissions occurred below the 14-finding limit. In this group 52/53 initial issues on the second plan were supported, compared with 37/46 absent from it. Across both simulation groups the figures are 119/120 and 63/78. Test a brief check for unanswered issues raised by new records and let one conclusion cite both facts. Preserve separate observations and renew dependent conclusions on correction. The association with planning does not establish that prompting will improve results.

These are proposals for the next candidate. The graph, prompts, scoring and reporting limits stayed fixed.

## Results for the same 25 events

The first unguided plan used only the alert. The second preceded the exhibits. Neutral had a second look without Core. Guided investigators received the questions without the answers. One event in each group had two successive replacements. The 125 condition results and 175 report snapshots count as 25 investigations.

| Measure | Neutral | Draft.11 | Draft.17 | Guided .11 | Guided .17 |
|---|---:|---:|---:|---:|---:|
| Early questions, first → second, of 59 | 38 → 43 | 38 → 46 | 42 → 44 | 59 → 59 | 59 → 59 |
| Correct, of 141 | 133 | 132 | 130 | 141 | 141 |
| Supported, of 141 | 133 | 129 | 130 | 141 | 141 |
| Initial support, of 99 | 92 | 89 | 89 | 99 | 99 |
| Revision support, of 42 | 41 | 40 | 41 | 42 | 42 |
| Supported required unknowns, of 26 | 21 | 18 | 21 | 26 | 26 |
| Fully supported cases, of 25 | 17 | 16 | 16 | 25 | 25 |
| Reconstructed findings across snapshots | 413/415 | 444/447 | 451/451 | 306/307 | 331/331 |
| Fully reconstructed cases, of 25 | 23 | 23 | 25 | 24 | 25 |
| Reassessed dependencies | 75/75 | 79/79 | 79/79 | 54/54 | 56/56 |
| Unsupported determinate findings | 1 | 0 | 0 | 1 | 0 |
| Silent scope shifts | 1 | 1 | 0 | 0 | 0 |
| Stale proof | 0 | 0 | 0 | 0 | 0 |
| Mismatched graph questions | N/A | 14 | 16 | 3 | 1 |
| Assessments including resubmissions | 367 | 402 | 405 | 278 | 300 |

**Discovery** was 44/59 (74.6%) against 90%. Draft.17 added three issues and lost one after the alert. It needed ten more to meet the target. Counting any issue either reference reader identified as early yields 50/74 (67.6%). It ultimately supported 58/59 early issues and 31/40 later ones. A late answer does not earn early credit.

**Correctness and support** each reached 130/141 (92.2%), four answers below the 95% minimum. Average support with equal weight per case was 90.3%. Initial determinate support was 75/80 and required unknown support was 14/19. Of nine initial omissions, five required an unknown. One omission recurred on revision in case 126. Only 10/25 met all recorded content checks. Reconstruction measures whether someone can check the submitted findings. It leaves unanswered requirements in the support calculation.

**Reassessment** covered all 64 direct and 15 indirect dependencies. No condition triggered a citation warning. Reviewers still found unsupported claims in two conditions. These runs cannot estimate the check's detection rate.

**Effort** was 405/300 = 1.350× guided against a maximum of 1.25×. There were 78 more initial assessments and 27 more revision assessments, 30 over the combined allowance. Even among the 16 cases fully supported in both conditions the ratio was 272/199 = 1.367×. This secondary subset depends on results. The primary comparison retains every case and the same reporting limits.

## Performance by group

| Cases | .17 discovery | .17 support | .11 support | Neutral support | .17 fully supported | .17 / guided work |
|---|---:|---:|---:|---:|---:|---:|
| 126–130 | 11/12 | 27/31 | 25/31 | 29/31 | 2/5 | 76/61 |
| 131–135 | 8/12 | 24/25 | 25/25 | 24/25 | 4/5 | 86/64 |
| 136–140 | 11/12 | 27/27 | 26/27 | 26/27 | 5/5 | 72/45 |
| 141–145 | 6/10 | 23/27 | 24/27 | 25/27 | 2/5 | 86/63 |
| 146–150 | 8/13 | 29/31 | 29/31 | 29/31 | 3/5 | 85/67 |

The [selection plan](PLAN.md) used 40 proposals screened against earlier work and one another. Ten stayed out for overlap or uncertainty. Five eligible substitutes went unused. Pre-enrollment readers checked the proposed answers without the key. The five groups include substitutions and describe assignments. They cannot establish performance for a population of incidents.

[Structural checks](../../../v17/structure.json) covered all 533 questions and 1,410 connections in 31,997 checks. The [scope suite](../../../v17/scope.json) passed all 31,669 checks. Draft.17 investigators used 48 distinct questions, 32 across multiple groups, and 61 different listed connections. There were 140 uses of listed connections, 193 other follow-ups and one gap marker. A follow-up can start a different line of inquiry. The 16 question mismatches include repeats across revisions. A supported finding can still be linked to an unsuitable graph test.

## Cumulative results for the 500 stage

The [preceding 25](../../evidence/RESULTS.md) and these 25 share the frozen candidate. Keep their totals separate from the first 100 historical reports and the [earlier draft.11 and draft.12 exercises](../../field/RESULTS.md).

| Draft.17 measure | 101–125 | 126–150 | All 50 | Goal |
|---|---:|---:|---:|---:|
| Discovery | 58/63 | 44/59 | 102/122 (83.6%) | ≥90% |
| Correct answers | 131/141 | 130/141 | 261/282 (92.6%) | ≥95% |
| Supported answers | 131/141 | 130/141 | 261/282 (92.6%) | ≥95% |
| Fully supported cases | 19/25 | 16/25 | 35/50 (70%) | Report separately |
| Reconstructed findings | 442/442 | 451/451 | 893/893 | 100% |
| Reassessed dependencies | 76/76 | 79/79 | 155/155 | 100% |
| Unsupported definite claims, stale proof or silent scope shifts | 0 | 0 | 0 | 0 |
| Work relative to guided | 1.288× | 1.350× | 785/595 (1.319×) | ≤1.25× |

Draft.17 and draft.11 each found 102/122 early issues. Neutral found 101. Draft.17 supported 261 answers, draft.11 supported 256 and neutral supported 268. Draft.17 had zero unsupported definite claims compared with 17 and two respectively. Across the 35 fully supported pairs draft.17 used 542 assessments to guided's 402 (1.348×). Total initial support was 156/162 for determinate issues and 26/36 for unknowns. The graph still needs to help investigators recognize what to ask.

**Uncertainty.** Approximate 95% paired intervals use 5,000 resamples. In this panel the support difference against draft.11 was +0.71 percentage points (by case −2.44 to +4.07, by five-case group −2.96 to +4.08). Against neutral it was −2.13 points (−5.30 to +0.76 and −5.67 to +1.48). Across all 50 the differences were +1.77 points against draft.11 (−1.12 to +5.31 and −1.11 to +5.21) and −2.48 against neutral (−5.45 to 0.00 and −5.78 to +0.36). These results do not establish a general advantage.

Separate agents from one model family worked at extra high reasoning. Blinded reviewers saw evidence and masked findings. Wording could reveal a condition. Assignment order repeats across panels. These simulated sources and clustered observations provide no human, cross-implementation, operational, cost or response-time validation. The targets belong to ORCIRA. See the [measurement crosswalk](../../../qualification11/SOURCES.md).

[Reproduction](../README.md) · [Enrollment](data/enrollment.json) · [Scores](data/scores.json) · [Stage totals](data/pooled.json) · [Per-case counts](data/per-case.json) · [Question history](data/questions.json) · [Effort](data/effort.json) · [Paired comparisons](data/comparisons.json) · [Observed graph use](data/observed.json)

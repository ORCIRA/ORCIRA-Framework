# Cases 151–175 • Check the exact claim

**Draft.17 supported 137/143 required answers (95.8%). It still missed six questions and made one unsupported additional claim.** Nineteen cases had every required answer supported. Eighteen also had every finding independently verified. Only eleven passed all recorded content checks, which include discovery.

All 25 investigations ran in five conditions with 175 report snapshots. They add 25 events. All were independently reviewed. No disputed grades remain in this panel. The [ledger](data/enrollment.json) now records 175 attempted, completed and reviewed events, comprising 100 historical reports and 75 offline simulations. The four historical review flags remain. Zero graphs have qualified. The separate final reserve is 0/500. No holdout family was opened.

## What I would change

1. **Separate where a value came from, what the screen said and what someone did.** In case 167 a record traced a name to the person who submitted an item. The investigator concluded the screen did not identify that person as a signer. The record omitted the visible label. Ask for the rendered view of that revision or an equivalent record. Keep the label unknown until then. A label alone would still leave the actual signing action unproven.
2. **Show the exact comparison alongside the evidence.** In 152 a subtotal was given without deciding whether a part exceeded half. In 153 the report established that a value was allowed and skipped whether it equaled the upper limit. In 159 two versions of a wrapper needed a direct comparison. Keep the current strict comparison test for numerical questions. [3,066 bounded examples](COMPARISONS.md) checked a way to use it for majority and equality. Present one conclusion with independently checkable inputs.
3. **Keep the original action and time window visible through the last record.** Case 160 reported readiness without checking preview accuracy. Case 164 covered an assignment and missed withdrawal before a deadline. Case 175 covered a minute and total duration while leaving the first thirty seconds unanswered. Four of the six omissions occurred below the 14-finding cap. Raising it would leave this problem.
4. **Keep the graph fixed for this comparison.** The strongest candidate for a follow-up is to ask which record connects two observations after a transaction reaches a stage. This unlisted transition occurred ten times across seven of the 75 cases. Check whether the relationship matters before adding an edge. An automatic prompt on every stage could increase work. Test changes on separate development material after the frozen increment.

The [case 167 counterexample](meaning.test.mjs) gives two different labels the same field mapping. The existing structured verifier accepts the same reading annotated as explicit or contrary with the matching claimed answer. It verifies the shape of that assertion. An independent reader must still assess whether the cited evidence establishes it. The test characterizes the current limitation. It does not change the graph or the grades.

## Matched results

The first unguided plan used the alert. The second preceded any exhibits. Neutral had a second look without Core. Guided investigators received the questions without the answers. The same record access limits and citation check applied in all five conditions. One event per five received two successive evidence replacements.

| Measure | Neutral | Draft.11 | Draft.17 | Guided .11 | Guided .17 |
|---|---:|---:|---:|---:|---:|
| Early questions, first → second plan, of 55 | 39 → 44 | 36 → 43 | 40 → 44 | 55 → 55 | 55 → 55 |
| Correct, of 143 | 132 | 136 | 137 | 143 | 143 |
| Supported, of 143 | 131 | 135 | 137 | 143 | 143 |
| Initial support, of 99 | 89 | 91 | 93 | 99 | 99 |
| Revision support, of 44 | 42 | 44 | 44 | 44 | 44 |
| Supported required unknowns, of 24 | 19 | 20 | 20 | 24 | 24 |
| Fully supported cases, of 25 | 17 | 19 | 19 | 25 | 25 |
| Fully supported and reconstructed cases | 16 | 17 | 18 | 25 | 24 |
| Reconstructed findings across snapshots | 393/395 | 442/445 | 436/437 | 322/322 | 343/344 |
| Fully reconstructed cases, of 25 | 23 | 22 | 24 | 25 | 24 |
| Reassessed dependencies | 62/62 | 70/70 | 72/72 | 47/47 | 53/53 |
| Unsupported definite claims | 1 | 1 | 1 | 0 | 0 |
| Silent scope shifts | 0 | 0 | 0 | 0 | 1 |
| Stale evidence | 0 | 0 | 0 | 0 | 0 |
| Mismatched graph questions | N/A | 24 | 12 | 9 | 15 |
| Assessments | 333 | 383 | 379 | 276 | 292 |

* **Discovery was 44/55 (80%)** against 90%. Draft.17 added four questions and lost none. If either reference reader could identify an issue early, the score becomes 53/71 (74.6%). The final reports supported 54/55 early issues. A late answer earns no early credit.
* **Correctness and support reached 95.8%** against 95%. Initial determinate support was 81/83. Initial unknown support was 12/16. The revisions supported all 44 answers. Average support with equal case weight was 94.5%. Of 35 snapshots, 29 had every required answer supported and 28 also had every finding reconstructed.
* **Reconstruction was 436/437** against 100%. The extra definite claim in case 167 failed verification despite a current citation. No condition triggered a missing-citation warning or resubmission. The context check found a source, dependency or explicit unknown for all 25 cases per condition. That structural measure cannot verify the meaning of the source.
* **Reassessment reached 72/72.** A separate backward traversal matched the forward dependency calculation for all five conditions. Draft.17 revisited 54 direct and 18 indirect dependencies. Forty-five answers stayed the same after rechecking. No stale proof or silent scope shift was found in this condition.
* **Effort was 379/292 = 1.298× guided** against 1.25×. The difference comprised 66 initial and 21 revision assessments. At this guided workload, draft.17 was 14 over the limit. Among the 19 pairs with all required answers supported the ratio was 311/235 = 1.323×. That secondary comparison depends on the outcome. The primary measure retains all cases under equal reporting rules.

## When the questions appeared

Draft.17 supported 58/58 initial issues in its second plan and 35/41 absent from that plan. Eight more questions were first listed after requested exhibits. All eight were answered. Of 33 issues absent from all three lists, 27 were answered while reporting.

Of 99 initial questions, both reference readers considered 55 visible from the alert and 28 prompted by evidence. They differed on timing for 16. Of the 28 evidence-prompted issues, five were anticipated, six were raised after records and 17 never appeared on the recorded question lists. Four of those 17 went unanswered, including three required unknowns. In all four cases the investigator had already requested and received the exhibit the author identified as the prompt.

The [cumulative timing analysis](data/surfaced.json) is less one-sided. Across 75 cases, 73 issues were classified by both readers as later. Support was 11/11 for anticipated issues, 21/22 for those first raised after records and 28/40 for those never listed. Of the 62 unanticipated issues, support was 34/41 when the prompting exhibit was available before the final list and 15/21 when it arrived afterward. Other records can also prompt the question. Investigators chose what to request, so this comparison does not isolate the effect of access or a reminder.

## Results by group

| Cases | .17 discovery | .17 support | .11 support | Neutral support | .17 fully supported | .17 / guided work |
|---|---:|---:|---:|---:|---:|---:|
| 151–155 | 7/10 | 24/26 | 22/26 | 22/26 | 3/5 | 73/64 |
| 156–160 | 11/11 | 29/31 | 29/31 | 29/31 | 3/5 | 69/53 |
| 161–165 | 7/11 | 29/30 | 30/30 | 29/30 | 4/5 | 72/59 |
| 166–170 | 10/12 | 28/28 | 28/28 | 26/28 | 5/5 | 79/55 |
| 171–175 | 9/11 | 27/28 | 26/28 | 23/28 | 4/5 | 86/61 |

[Selection](PLAN.md) started with 40 fictional proposals screened against 440 earlier summaries and one another. Sixteen passed that screen. Thirty additional proposals supplied another fifteen eligible cases. The final selection retained ten original positions and filled the other fifteen by the predeclared substitution rule. Thirty-nine held proposals and six eligible unused proposals stay excluded. Independent readers checked 274 proposed questions without the expected answers. No material key dispute arose. All source records were created for this offline study. The groups include substitutions and describe assignments, not incident frequencies.

All 533 questions and 1,410 graph connections passed [31,997 structural checks](../../../v17/structure.json) and [31,669 scope checks](../../../v17/scope.json). Investigators on draft.17 used 45 distinct questions and 42 listed connections in these 25 cases. They used 73 questions and 92 listed connections across the current 75. The [route breakdown](data/routes.json) counts appearances, distinct cases and groups separately. An unlisted follow-up can start another inquiry. A correct fact can also carry an unsuitable question label.

## Progress toward case 500

The [101–125](../../evidence/RESULTS.md), [126–150](../150/RESULTS.md) and current panels share the same candidate. Keep the first 100 historical investigations and the original [draft.11 and draft.12 development trial](../../field/RESULTS.md) separate from these estimates.

| Draft.17 measure | Current 25 | All 75 simulations | Goal |
|---|---:|---:|---:|
| Discovery | 44/55 | 146/177 (82.5%) | ≥90% |
| Correct and supported, each | 137/143 | 398/425 (93.65%) | ≥95% |
| Fully supported cases | 19/25 | 54/75 (72%) | Report separately |
| Reconstructed findings | 436/437 | 1,329/1,330 (99.92%) | 100% |
| Reassessed dependencies | 72/72 | 227/227 | 100% |
| Unsupported definite claims | 1 | 1 | 0 |
| Stale proof or silent scope shifts | 0 | 0 | 0 |
| Work relative to guided | 1.298× | 1,164/887 (1.312×) | ≤1.25× |

Across 75 cases, draft.11 supported 391/425 required answers and neutral supported 399/425. They found 145/177 early issues each. Draft.17 supported 237/245 initial determinate answers and 38/52 required unknowns. It had one unsupported definite claim versus 18 on draft.11 and three on neutral. It required 129 more assessments than neutral. A general effectiveness advantage remains unproven.

**Uncertainty.** Using 5,000 paired resamples, the approximate 95% intervals for differences in required answer support are below. Values are percentage points. Resampling whole groups preserves some shared investigator effects.

| Draft.17 comparison | Difference | By case | By five-case group |
|---|---:|---:|---:|
| Current vs draft.11 | +1.40 | −1.23 to +4.62 | −1.37 to +4.48 |
| Current vs neutral | +4.20 | +0.65 to +9.09 | 0.00 to +10.00 |
| All 75 vs draft.11 | +1.65 | −0.48 to +4.21 | −0.49 to +4.18 |
| All 75 vs neutral | −0.24 | −2.82 to +2.26 | −3.46 to +2.86 |

Separate agents used extra high reasoning in the same model family. One reviewer independently reconstructed the masked exports in each group without expected answers. Content may reveal the condition. Assignment order repeats across panels. These results cannot establish human performance, independent implementation, external evidence integrity, elapsed time, operational cost or certification. The [measurement crosswalk](../../../qualification11/SOURCES.md) distinguishes observable quantities from unmeasured operational outcomes.

[Reproduction](../README.md) · [Scores](data/scores.json) · [Stage estimates](data/pooled.json) · [Per-case counts](data/per-case.json) · [Exceptions](data/exceptions.json) · [Planning](data/questions.json) · [Observed measures](data/observed.json) · [Effort](data/effort.json) · [Paired comparisons](data/comparisons.json)

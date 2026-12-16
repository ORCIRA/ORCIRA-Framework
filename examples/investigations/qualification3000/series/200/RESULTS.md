# Cases 176–200 • Where Core helped and what it missed

**Keep the current comparison fixed. Test a shorter way to surface unresolved questions and check causal claims in the next candidate.** In these 25 cases draft.17 identified 60/64 early questions and supported 136/145 required answers. It omitted nine answers and added two unsupported claims. Nineteen cases had every required answer supported. Eighteen also had every finding reconstructed.

The [enrollment record](data/enrollment.json) now covers **200 of 3,000** events attempted, finished in all five conditions and reviewed by separate agents. They comprise [100 historical reports](../../reliability/RESULTS.md) and 100 fictional SOC exercises. The 1,000 results across conditions count once per event. No new review disputes arose. Four earlier historical flags remain. Zero graphs have qualified. The untouched reserve is 0/500.

## The first 100 simulations with draft.17

| Measure | Neutral | Draft.11 | Draft.17 | Guided .17 | ORCIRA target |
|---|---:|---:|---:|---:|---:|
| Early discovery, of 241 | 201 | 203 | 206 (85.5%) | 241 | ≥90% |
| Correct, of 570 | 540 | 534 | 534 (93.7%) | 570 | ≥95% |
| Supported, of 570 | 539 | 526 | 534 (93.7%) | 570 | ≥95% |
| All required answers supported, of 100 cases | 76 | 71 | 73 | 100 | Report separately |
| Reconstructed findings | 1,587/1,597 | 1,686/1,711 | 1,762/1,765 | 1,353/1,354 | 100% |
| Fully reconstructed cases, of 100 | 91 | 90 | 97 | 99 | 100% |
| Dependencies revisited | 271/271 | 273/273 | 286/286 | 215/215 | 100% |
| Unsupported definite claims | 6 | 20 | 3 | 0 | 0 |
| Stale proof | 0 | 0 | 0 | 0 | 0 |
| Silent scope shifts | 4 | 16 | 0 | 1 | 0 |
| Assessments | 1,367 | 1,476 | 1,528 | 1,161 | ≤1.25× guided |

Draft.17 used 1.316× the guided effort. Even among the 73 fully supported pairs, it used 1,112 assessments to 837 (1.329×). Of 140 snapshots, 105 had complete support and 102 also had complete reconstruction. Fifty-three cases met all recorded content checks. The same 100 events provide these measures. No inference about human performance follows.

### What the totals hide

The [matched answer comparison](data/paired-answers.json) pairs the same question and revision for draft.17 and neutral. It credits any sufficient current evidence, even if the investigator used a different route.

| Supported answer | Both | Core only | Neutral only | Neither |
|---|---:|---:|---:|---:|
| Initial, 396 | 361 | 7 | 10 | 18 |
| Corrections, 174 | 164 | 2 | 4 | 4 |
| Total, 570 | 525 | 9 | 14 | 22 |
| Of those, required unknowns, 93 | 65 | 3 | 10 | 15 |

**The largest gap was recognizing what remained unknown.** Core supported 466/477 determinate answers and neutral supported 464. For required unknowns Core supported 68/93 and neutral 75. Every one of the 18 shared initial misses was absent from both second plans. Across the 396 initial requirements draft.17 supported 244/245 that it had planned and 124/151 outside the plan. This association does not establish that adding more prompts would help.

**The same supported answers still produced different audit outcomes.** In 83 cases both groups supported exactly the same set. That includes 15 cases with shared omissions. Core used 1,253 assessments and neutral used 1,132. Both reports were fully reconstructable in 75 of those cases, Core alone in five, neutral alone in one and neither in two. In the other 17 cases Core supported more answers seven times and neutral ten times. The comparison of those 83 cases is descriptive and depends on observed results.

**Core's early lead is small.** Of 39 early questions missed by both alert-only plans, the next plans recovered five in both groups, six in Core only and four in neutral only. Both missed 24 again. Across the full 241 questions Core had 185 before and 206 after seeing the graph. Neutral went from 184 to 201 after a second look. More time to plan can account for some of the improvement.

## What I would change

1. **Show open questions as the evidence changes.** A screen being visible does not establish human viewing (187) or foreground focus (196). A check of one copy leaves other revisions open (189). Access at publication does not establish an earlier grant (197). Ask for the unresolved action, exact scope and observation that would settle it. Keep the question open across corrections.
2. **Compare the exact thing asked.** Finding a common video format left its preference rank unanswered (191). Comparing a measure with a nearby threshold did not resolve the stated threshold (193). Keep the requested value, operator, population and interval attached to the question. Test a single conclusion with cited inputs before adding steps.
3. **Separate expected behavior, observed outcome and cause.** In 184 the investigator derived an incorrect alarm decision from the displayed value and rule. An actual output record was missing. In 191 the investigator attributed a stream drop to incompatible formats. The correction established incompatibility. An event-specific reason or equivalent causal evidence would be needed to establish why the stream dropped. The [counterexamples](DECISION.md) and [5,020 numerical controls](decision.test.mjs) show why a computed result alone cannot settle the observed decision.
4. **Keep supported conclusions concise.** The candidate spent 161 additional assessments against neutral. Of those, 121 occurred in cases with identical required answer coverage. Measure whether removing repeated statements while preserving addressable observations saves work without losing reconstruction. Do not remove the source and correction checks.

These proposals leave the current graph, registered prompts and scoring intact.

## Latest 25 results

| Measure | Neutral | Draft.11 | Draft.17 | Guided .11 | Guided .17 |
|---|---:|---:|---:|---:|---:|
| Early issues, alert → second plan, of 64 | 54 → 56 | 49 → 58 | 52 → 60 | 64 → 64 | 64 → 64 |
| Correct, of 145 | 140 | 135 | 136 | 145 | 145 |
| Supported, of 145 | 140 | 135 | 136 | 145 | 145 |
| Initial support, of 99 | 95 | 92 | 93 | 99 | 99 |
| Revision support, of 46 | 45 | 43 | 43 | 46 | 46 |
| Required unknowns supported, of 19 | 17 | 12 | 12 | 19 | 19 |
| Complete support, of 25 cases | 21 | 18 | 19 | 25 | 25 |
| Complete support and reconstruction, of 25 | 19 | 17 | 18 | 24 | 25 |
| Reconstructed findings | 395/398 | 407/409 | 433/435 | 297/298 | 332/332 |
| Fully reconstructed cases | 22 | 23 | 23 | 24 | 25 |
| Reassessed dependencies | 65/65 | 56/56 | 59/59 | 46/46 | 45/45 |
| Unsupported definite claims | 3 | 2 | 2 | 1 | 0 |
| Mismatched graph questions | N/A | 22 | 13 | 11 | 8 |
| Assessments | 332 | 341 | 364 | 250 | 274 |

* **Discovery reached 93.75%.** If either reference reader identified the question as early, the result was 66/72 (91.7%). The primary measure uses agreement. All 64 early issues were ultimately answered with support. A late answer does not earn early credit.
* **Support and correctness were 93.79%.** Equal case weighting gives 94.0% support. Draft.17 supported 85/86 initial determinate answers and 8/13 initial unknowns. Six initial omissions and three repeated omissions in 191 and 196 explain the nine missing answers. Three initial omissions occurred below the reporting cap. Twenty-six of 35 snapshots had complete support. Twenty-four also had complete reconstruction. Sixteen cases passed all recorded content checks.
* **Reassessment reached 59/59.** A backward trace matched the forward dependency calculation across all five conditions. The candidate revisited 53 direct and six indirect dependencies. Thirty-six verdicts stayed the same. No condition had stale proof or silent scope shifts. No missing-citation warning fired. The independent reviewers still found definite claims the cited records could not establish.
* **Effort was 364/274 = 1.328× guided.** The difference comprised 74 initial and 16 revision assessments, 22 over the allowance in total. Among the 19 fully supported pairs, work was 259/200 = 1.295×. All cases remain in the primary measure.

| Cases | .17 discovery | .17 support | .11 support | Neutral support | .17 complete support | .17 / guided work |
|---|---:|---:|---:|---:|---:|---:|
| 176–180 | 13/14 | 26/26 | 25/26 | 26/26 | 5/5 | 64/45 |
| 181–185 | 12/12 | 30/30 | 29/30 | 29/30 | 5/5 | 68/53 |
| 186–190 | 15/15 | 29/31 | 29/31 | 30/31 | 3/5 | 74/62 |
| 191–195 | 10/12 | 28/31 | 28/31 | 28/31 | 3/5 | 73/55 |
| 196–200 | 10/11 | 23/27 | 24/27 | 27/27 | 3/5 | 85/59 |

## Uncertainty and limits

The intervals are approximate 95% paired estimates using 5,000 resamples of events and of whole five-event groups. Values are percentage-point differences. Groups share a context per condition. None of the cumulative comparisons establish a clear overall advantage.

| Draft.17 measure | Difference | By case | By group |
|---|---:|---:|---:|
| Latest 25 support vs draft.11 | +0.69 | −1.60 to +3.40 | −1.45 to +2.80 |
| Latest 25 support vs neutral | −2.76 | −7.69 to +1.22 | −9.02 to +1.40 |
| All 100 support vs draft.11 | +1.40 | −0.31 to +3.44 | −0.36 to +3.47 |
| All 100 support vs neutral | −0.88 | −3.06 to +1.25 | −3.72 to +1.90 |
| All 100 discovery vs neutral | +2.07 | −1.27 to +5.42 | −0.86 to +5.49 |

[Structural checks](../../../v17/structure.json) covered all 533 questions and 1,410 connections in 31,997 checks. The [scope suite](../../../v17/scope.json) passed 31,669 checks. The latest investigators on draft.17 used 57 distinct questions and 39 listed connections. Across 100 they used 91 questions and 106 listed connections. Unlisted follow-ups can start separate lines of inquiry. A test of a graph connection and its actual use are different measures.

The [plan](PLAN.md) screened 45 original proposals against one another and 510 earlier summaries. A further 15 were screened against the previous 555 summaries and one another. Of 60 proposals, 33 were held, 25 enrolled and two eligible alternates remained unused. Thirteen original slots were retained. Separate readers checked 235 proposed questions without the answers. The five groups contain substitutions. These results cannot estimate the frequency of specific incident families. One event per five received two successive replacements. Conditions had the same evidence, limits and corrections. The guided groups received the required questions without answers. Neutral had a second look without Core.

The study used fictional records for offline research. Separate agents shared one model family and used extra high reasoning. Reviewers reconstructed masked reports without keys. Wording can reveal aspects of a condition. Arm order repeats across panels. The measures do not establish statistical independence, operational custody, elapsed time, cost, cross-implementation behavior, human performance or certification. The [measurement crosswalk](../../../qualification11/SOURCES.md) explains what is observable and which targets belong to ORCIRA.

[Reproduction](../README.md) · [Current scores](data/scores.json) · [Cumulative scores](data/pooled.json) · [Per case](data/per-case.json) · [Exceptions](data/exceptions.json) · [Question history](data/questions.json) · [Timing](data/surfaced.json) · [Routes](data/routes.json) · [Effort](data/effort.json) · [Matched work](data/comparisons.json) · [Observed counts](data/observed.json)

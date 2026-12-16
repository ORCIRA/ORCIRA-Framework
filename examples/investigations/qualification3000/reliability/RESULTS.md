# Checkpoint 100 | Ask what remains unknown

**Keep draft.11 as the baseline. Retain draft.15’s distinction between a source statement and an observed event. Neither version has qualified.** The candidate supported 444 of 494 required answers, compared with 447 for the baseline and 445 without Core. Its advantage was in reconstructing what investigators actually wrote. It did little to help them record everything that mattered.

## What I would change

**Make the unresolved question explicit.** In the 100 original reports, draft.15 supported 284/289 determinate answers (98.3%) and 26/61 required unknowns (42.6%). Missing unknowns explain 35 of the 40 unsupported or absent original answers. Thirty-one were omitted entirely. Guided draft.15 supported 59/61 of the same unknowns. The guidance included the propositions, so this is evidence of an opportunity to improve question discovery and follow-through. It does not establish how much a simple prompt will help.

Test a short question at the point a finding is recorded, **“What important question does this evidence still leave open, and what would settle it?”** Preserve the same subject, item, time window and action in both parts of the answer. Test it at the current limit of 14 findings. Do not force an unknown for every observation.

**Offer a few relevant leads.** Across all four groups, investigators used five common Core tests covering reported statements, order of events, changes in state, reconciling observations and checking every member of a group. After a supported report statement, draft.15 investigators independently went to a distinct count in 43 cases, measured service impact in 43, contributing cause in 37 and event order in 35. The first two leads came from different groups of cases. Try a contextual choice after the statement. No suggested lead confers proof.

**Keep time bounds and component names intact.** In one report the summary dropped the lower end of a recovery window. All five conditions received credit for the reported sequence, but a separate blind challenge found the question ambiguous. Keep the existing evidence rule and fix the summarization. [The counterexample and regression checks](TIMING.md) show why.

**Challenge the dependency chain next.** All 231 required draft.15 reassessments succeeded. All 231 were direct. We have no unguided draft.15 field evidence that an investigator will reconsider a conclusion two steps downstream. [Three synthetic controls](test_dependency.py) confirm the scorer can detect missing dependent checks and stale proof. They add zero cases and provide no evidence of analyst behavior.

## Investigations 76–100

The group comprises 25 historical postmortems from nine operators. Fifteen came from AWS. The evidence consists of four paraphrased sections per report with visible source limits. Five cases had two hypothetical revisions each. No operational actions were performed. [Source inventory](SOURCES.md) · [Protocol](PROTOCOL.md)

| Measure | Neutral | Draft.11 | Draft.15 | Guided 11 | Guided 15 |
|---|---:|---:|---:|---:|---:|
| Early questions found out of 44 | 16 | 18 | 17 | 44 | 44 |
| Original answers supported out of 95 | 84 | 84 | 86 | 94 | 95 |
| Follow-up answers supported out of 38 | 34 | 34 | 34 | 38 | 38 |
| Correct answers out of 133 | 120 | 119 | 121 | 133 | 133 |
| Supported answers out of 133 | 118 | 118 | 120 | 132 | 133 |
| Cases with all required answers supported | 14 | 14 | 16 | 24 | 25 |
| Cases with every finding reconstructed | 19 | 22 | 24 | 23 | 25 |
| Unsupported determinate claims across snapshots | 5 | 2 | 0 | 3 | 0 |
| Scope shifts across snapshots | 3 | 0 | 0 | 3 | 0 |
| Assessments | 386 | 385 | 379 | 342 | 353 |

Draft.15 supported 83/84 determinate original answers and 3/11 required unknowns. The nine initial misses were all issues that emerged later or had disputed timing. The candidate reconstructed 469/470 reported findings and renewed 39/39 direct dependencies. It used no stale proof. It supported 65/69 answers in the largest operator group and 55/64 for the other operators combined. Early discovery was 12/27 and 5/17 respectively. The sample does not separate the effect of operator style from case mix.

The 1.50 percentage point advantage in support over draft.11 has a 95% paired resampling interval of −5.10 to +7.87 by case and −5.93 to +9.09 by group. The five groups are small and share reporting sources. Guided runs received the propositions in advance. Their early discovery score is built into the comparison.

[Batch data](data/076-100.json) · [Case counts](data/cases.csv) · [Reviewer flags](data/exceptions.csv) · [Misses](data/misses.json) · [Plan wording check](data/wording.json)

## The first 100 registered investigations

**100 attempts, 100 completed, 100 independently reviewed, 96 without an unresolved review hold.** The 500 condition results and 700 snapshots represent 100 events. There were 350 initial questions and 144 follow-up answers per condition. Keep the [first 100 draft.11 and draft.12 simulations](../field/RESULTS.md) and all 250 development cases outside these counts. Neither graph is qualified. Zero of the final 500 reserve assignments have been committed.

| Outcome | Neutral | Draft.11 | Draft.15 | Goal |
|---|---:|---:|---:|---:|
| Alert-signaled questions found | 77/178 | 76/178 | 79/178 (44.4%) | ≥90% |
| Correct answers | 448/494 | 451/494 | 448/494 (90.7%) | ≥95% |
| Supported answers | 445/494 | 447/494 | 444/494 (89.9%) | ≥95% |
| Cases with every required answer supported | 64 | 63 | 62 | Track |
| Reconstructed findings across snapshots | 1,900/1,921 | 1,887/1,899 | 1,886/1,892 (99.7%) | 100% |
| Cases fully reconstructed | 84 | 89 | 95 | 100 |
| Dependency checks completed | 220/220 | 237/237 | 231/231 | 100% |
| Indirect checks observed | 6 | 6 | 0 | Exercise both kinds |
| Unsupported determinate claims across snapshots | 14 | 7 | 2 | 0 |
| Silent scope shifts | 15 | 7 | 3 | 0 |
| Stale proof | 0 | 0 | 0 | 0 |
| Assessments | 1,604 | 1,592 | 1,588 | Track |
| Work compared with matched guidance | N/A | 1.208× | 1.161× | ≤1.25× at target quality |

Of the 444 supported answers, 310/350 came from original reports and 134/144 from hypothetical revisions. Equal weighting by case yielded 88.5% supported. Guided draft.15 supported 491/494 answers in 1,368 assessments. Total assessments are an effort proxy. No measured time or cost benefit follows from meeting the effort ratio while missing quality targets.

**Uncertainty.** The pooled draft.15 support difference was −0.61 percentage points against draft.11 and −0.20 against neutral. Resampling 5,000 matched samples produced 95% ranges of −3.88 to +2.52 and −3.45 to +2.87 respectively by case. By groups of five, the ranges were −3.71 to +2.46 and −3.86 to +3.39. A common model family, reused operators and the selected mix of evidence limit generalization.

| Observed source group | Cases | Draft.15 discovery | Draft.15 support |
|---|---:|---:|---:|
| Status notices | 25 | 10/37 | 126/131 |
| Disclosure and custody | 50 | 52/97 | 198/230 |
| Retrospectives | 25 | 17/44 | 120/133 |

**How much is scoring?** The two timing readers agreed on 178 early issues and 75 later ones. They disagreed on 97. Draft.15 found 66/178 early issues before the second plan and 79/178 afterward. A separate masked reading of plans with answer-free questions awarded 53 additional credits and removed nine, giving 123/178 (69.1%). It still missed the 90% target. The first group's alternative wording check was retrospective. It is a sensitivity check throughout and never replaces the primary grade.

**Counting holds.** The [primary data](data/001-100.json) retain three earlier review holds. The [review supplement](data/review-status.json) adds the timing ambiguity in investigation 76. All four stay in all primary scores. Excluding them diagnostically gives 429/474 supported answers. One other case, 96, had no mutually agreed early question. The locked rule counted it as satisfying early discovery by default. Report 22/100 passing all recorded content checks and 21/99 where discovery was measurable. This composite does not include every qualification requirement.

**Breadth of the test.** The structural suite checked all 533 candidate questions and 1,405 connections. Actual unguided candidate runs selected 30 distinct Core questions and followed 19 distinct listed connections. They used 20 questions across at least two groups. The 1,174 unlisted steps include repeats, gaps and independent leads. They are unsuitable as a list of new edges. A structurally valid path can still ask the wrong question. A path with little observed use can still be essential in a different incident family.

[Navigation by group](data/coverage.json) · [Shared questions and repeated leads](data/continuity.json) · [Registration](data/enrollment.json) · [Measurement definitions](../../qualification11/SOURCES.md) · [Reproduction and limitations](README.md)

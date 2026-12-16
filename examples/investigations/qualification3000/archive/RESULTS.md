# First 25 registered investigations

**Keep draft.15 frozen. Change how we test discovery.** A useful plan should ask which users were affected. It should earn credit before anyone knows the answer is first-time visitors.

[Study rules](PROTOCOL.md) · [25 case scores](data/cases.csv) · [All 204 review flags](data/exceptions.csv) · [Verification](README.md)

## What counted

25 historical operator reports entered the first 100 of the 3,000 goal. All 25 finished all five conditions and received independent reconstruction review. Two cases carry scope disputes, leaving 23 without those holds. All 25 remain in the results. Five cases received two additional simulated corrections each. The study counts 25 investigations, 125 reports and 175 snapshots. The earlier [250 development simulations](../connections/RESULTS.md) remain separate. The final 500 have no reserved assignments yet.

The sample concerns availability and service integrity. It tests what investigators can establish from an operator's record. Twenty-one reports came from one operator. The sample does not represent the mix of cases in a SOC.

## What I would change and why

1. **Score questions without revealing the answers.** A loading alert prompted investigators to ask who was affected and what caused the failure. All three unguided groups later identified the affected population and cause. The locked review gave the three plans zero discovery credit on those two issues. The independent wording check credited both in draft.15 and neutral, and the population question in draft.11. Lock the question and its visible trigger separately from the answer before the next group. Keep the original scoring comparison throughout this increment.
2. **Test a link from a reported claim to measured impact.** All 25 draft.15 cases went from a positive `statement` to `service-effect` without a listed connection, 35 separate follow-ups after removing reassessments. No report used the parent as a declared proof dependency in those 35 visits. Offer the next question when a service and affected population are in scope. Require observations, the relevant baseline and the affected population before confirming impact. A report alone can leave the answer unknown. The guided group took this path in only six cases. Test it on a broader sample before changing the graph.
3. **Separate what the report says from what happened.** Two cases asked if a cause had been confirmed. The material review accepted “no confirmation in these notices” and “unknown outside these notices” under different scopes. Keep cases 1 and 5 on hold. Ask one bounded question about the report and another about actual contribution when supported. Maintain the original grades. This distinction affected only guided answers in the alternative scoring.
4. **Make time and uncertainty explicit.** Two cases used the `history` question to test precise downtime. It establishes whether a transition happened in an interval. An exact duration needs two supported endpoints and a common clock. One case explicitly marked a gap for elapsed time. Test this requirement before adding a question. Draft.15 also missed three of six required unknowns. Require a stated gap and the observation that would settle it when closing a material lead.

## Scorecard

| Measure | Neutral | Draft.11 | Draft.15 | Guided 11 | Guided 15 |
|---|---:|---:|---:|---:|---:|
| Discovery before exhibits, locked, of 37 | 9 | 8 | 10 | 37 | 37 |
| Supported original answers, of 91 | 89 | 87 | 86 | 90 | 89 |
| Supported simulated follow-ups, of 40 | 40 | 40 | 40 | 40 | 40 |
| Correct and supported answers, of 131 | 129 | 127 | 126 | 130 | 129 |
| Cases with every answer supported, of 25 | 23 | 21 | 21 | 24 | 23 |
| Reconstructed finding appearances | 458/464 | 452/454 | 462/462 | 390/391 | 389/389 |
| Required revisits completed | 51/51 | 60/60 | 57/57 | 40/40 | 38/38 |
| Unsupported definite findings | 3 | 2 | 0 | 1 | 0 |
| Silent scope changes | 6 | 2 | 0 | 0 | 0 |
| Assessments | 387 | 383 | 389 | 316 | 315 |

**Draft.15 fell short on discovery.** The original evidence score was 94.5%, below the 95% target. Including the correction exercise brought it to 96.2%. Five omissions across four cases explain the difference. They concerned event order, cause confirmation, whether failed requests recovered, fix timing and continuity of an affected function. All 126 explicit answers were correct and supported. Giving each case equal weight yields 95.0% support. The case-level difference in full support between drafts was zero, with a paired 95% resampling range of −16 to +16 percentage points. Neutral supported two more complete cases than either draft.

Reviewers reproduced all 462 draft.15 finding appearances, including repeated findings after correction. There were no stale citations. All 57 required checks were direct dependencies, with 47 retaining the same answer. This panel cannot establish indirect reassessment performance for draft.15. Effort was 389/315 or 1.235 times guided. Five cases met every locked content check. That count excludes the separate checks for question fit and effort. This is an open evaluation increment. No version has qualified.

The largest operator provided 112/117 supported draft.15 answers. The other two provided 14/14 combined. Removing the two held cases changes the overall result to 120/123 and discovery to 9/33. Neither removal changes the primary score.

## Why discovery needs a second measurement

Authors and independent readers agreed on all 131 verdicts. They agreed that 37 issues were visible in the alert and 17 emerged later. They split on the other 37. Draft.15 discovered 10/37 under the common definition, 10/39 under the authors' definition and 15/72 under the readers' definition. The union yielded 15/74.

A separate mapper removed the expected answers from the 37 common questions. Fresh readers then judged 150 anonymous plans without reports, outputs, keys or group labels. This post hoc check did not replace any grades.

| Question-only review | Alert alone | Second plan |
|---|---:|---:|
| Neutral | 16/37 | 18/37 |
| Draft.11 | 18/37 | 18/37 |
| Draft.15 | 15/37 | 23/37 |

Draft.15 gained 15 credits and lost two compared with the locked second-plan score. It still reached only 62.2% against the 90% target. Its lead over draft.11 was 13.5 percentage points, with a paired case resampling range of −5.7 to +31.4 points. Both the reviewer and wording changed. This result warrants a prospective test.

[Full measures and subgroups](data/001-025.json) · [Wording sensitivity](data/wording.json) · [Scope decisions and navigation](data/interpretation.json) · [Registration receipt](data/enrollment.json)

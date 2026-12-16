# Draft.14 | Did the claim checklist help?

**Keep draft.11 as the baseline. Leave the checklist off by default.** Draft.14 investigators found three fewer questions, fully supported one fewer case and submitted 41 additional assessments. Both versions missed the 90% discovery and 95% supported-answer targets in this replay.

The comparison ran cases 26–50 with fresh investigators in all five conditions. Each of five independent reviewers covered five cases across all conditions. Five cases included two consecutive corrections. All 25 completed with 175 reviewed snapshots. No repeat or review adds to the investigation count. The [original results](../qualification3000/field/cases-026-050.md) stand.

| Group | Opening → second plan, of 87 | Correct, of 153 | Supported, of 153 | Fully supported cases | Assessments |
|---|---:|---:|---:|---:|---:|
| Draft.11 | 43 → 56 | 144 | 144 (94.1%) | 18/25 | 369 |
| Draft.14 | 48 → 53 | 142 | 141 (92.2%) | 17/25 | 410 |
| Neutral | 45 → 53 | 138 | 138 (90.2%) | 16/25 | 360 |
| Guided .11 | 87 → 87 | 153 | 152 (99.3%) | 24/25 | 256 |
| Guided .14 | 87 → 87 | 152 | 152 (99.3%) | 24/25 | 325 |

Guided groups were given the objectives. The other three began with the alert alone and had an equal second planning interval. Draft.14 added nine relevant questions and lost four, versus 14 added and one lost with draft.11. Draft.14 began with a five-question advantage. It lost that lead by the second plan.

| Group | Reconstructed cases | Unsupported definite findings | Scope shifts | Dependencies rechecked | Work vs guided |
|---|---:|---:|---:|---:|---:|
| Draft.11 | 24/25 | 3 | 3 | 59/59 | 1.44× |
| Draft.14 | 22/25 | 7 | 4 | 69/69 | 1.26× |
| Neutral | 24/25 | 1 | 1 | 59/59 | — |
| Guided .11 | 22/25 | 7 | 6 | 44/44 | — |
| Guided .14 | 25/25 | 0 | 0 | 42/42 | — |

No group reused withdrawn evidence. Both unguided drafts missed the 1.25× workload target. Draft.14's lower ratio reflects a larger guided denominator. Its guided group made 69 more assessments for the same number of supported answers. All groups included a source reference on every initial report. That is a synthetic context check, not validation of source accuracy.

## Where the extra assessments came from

An assessment is a submitted or reassessed finding. We have no measure of elapsed analyst time. The checklist group made 39 more follow-ups that switched questions without a listed connection, nine more reassessments, six more listed follow-ups and two more repeated tests. It made 15 fewer separate starts or parallel leads. The net increase was 41. Independent leads may be appropriate. Adding every unlisted connection would make the graph harder to navigate.

Reviewers flagged a poor match between a proposition and its graph test on 13 new or revised assessments in draft.14 and four in draft.11. Draft.14 hit the 14-finding initial limit in 18 cases versus four. Six of its 11 omitted answers were in cases at the limit. The other five occurred elsewhere. The study cannot attribute omissions to the limit alone. [Work and planning diagnostic](data/diagnostic.json)

On the 20 cases without updates, draft.14 supported 80/90 versus 85/90. In the five correction cases it supported 61/63 versus 59/63, including the initial reports. Across the eight subject groups, F and G contributed the largest declines at three answers each. Group G included a single case. The shifts are too small and uneven to establish a general benefit or harm.

## Uncertainty

Draft.14's paired mean difference from draft.11 was −4.13 percentage points for discovery and −3.60 points for evidence support. Central 95% ranges from 10,000 whole-case resamples were −11.33 to +3.00 and −10.93 to +2.13. Resampling the five sessions gave −8.00 to −0.40 and −9.60 to +2.40. The additional 1.64 assessments per case had ranges of +1.00 to +2.32 by case and +0.88 to +2.24 by session. These are exploratory ranges for repeated simulations with shared models and reviewers. [Counts, subgroups and comparisons](data/pilot.json)

## Were investigators being asked to anticipate future evidence?

Across the original run and this repeat, three unguided groups in each run made six second plans per case. All six missed the same 17 of 87 alert-signaled questions. Once initial exhibits became available, **all six supported 15 of those 17 answers**. That raised a question about timing.

We mixed the 17 misses with 17 questions all six plans included and the 24 originally classified as requiring exhibits. Five new reviewers each saw one alert and a proposed question at a time, with no graph, reports, answer key, original timing labels or second view of the same event. One review per question used the [timing rubric](TIMING.md). Recognition of a supplied question is easier than spontaneously discovering it.

| Original group | Specific issue prompted by alert | Only broader topic prompted | Later evidence needed |
|---|---:|---:|---:|
| Missed by all six | 11 | 6 | 0 |
| Found by all six, sample | 15 | 2 | 0 |
| Originally deferred | 1 | 19 | 4 |

**Both the graph and the benchmark need work.** Reviewers could point to an alert cue for 11 of the 17 misses. In six instances, the topic was apparent but the exact test needed another fact. Even if we removed those six misses, draft.11 would reach 56/81 (69.1%) and draft.14 would reach 53/81 (65.4%). Both remain well below 90%. This is a sensitivity calculation only. No timing label, key or earlier score changed. [Blind timing counts](data/timing.json)

## Decision

Keep the existing correction and branching behavior. Leave the checklist out of the default. On new, unfamiliar cases, mark the specific alert cue for each opening question before testing. Where the alert only identifies a broader lead, require the investigator to pursue that lead and assess the more specific test when its first trigger arrives. Record both stages separately. Preserve the original strict discovery metric alongside any proposed timing refinement. Avoid another round of general prompts until there is direct evidence of a missing graph connection.

[Design](DESIGN.md) · [Reproduce](README.md) · [Original eligibility review](../qualification3000/field/REVIEW.md)

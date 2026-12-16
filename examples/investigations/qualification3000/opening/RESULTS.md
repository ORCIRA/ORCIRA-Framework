# Cases 176–200 | Leave the general reminder out

**Plain draft.11 found 53 early questions. The prompted version found 52 and took 38 more assessments.** Both groups used the exact same Core graph. The prompt asked investigators to preserve their first questions, separate observations from explanations, and check subject and time. This batch provides little reason to introduce it as a default.

[All 200 cases](BASELINE.md) · [Protocol and exact wording](PROTOCOL.md) · [Numerical comparison](data/176-200.json) · [Failure totals](data/failures.json) · [Offline replay](README.md)

## How much did the second pass help?

Plain draft.11 gained ten early questions and lost four. The prompted investigators gained eight and lost six. Neutral gained eleven and lost one. The two Core groups found the same 49 questions, with four additional questions unique to plain draft.11 and three unique to the prompt. Both missed 16.

The prompted group listed 190 questions on the first pass, before seeing the prompt. Plain draft.11 listed 156. On the second pass they listed 218 and 189. Each broad question could lead to several distinct findings, and multiple questions could cover the same issue. The early count measures coverage of specific objectives. Longer plans alone earned no credit.

The primary measure was the change in discovery between plans, comparing the two groups within each case. The prompt trailed by 5.33 percentage points on average. It gained more in four cases, less in eight and the same in 13. The central 95% ranges from 5,000 paired resamples were −15.67 to +5.67 points by case, −15.33 to +4.67 by session and −16.25 to +6.88 by subject group. The results are inconclusive. No lasting disadvantage has been established.

## Matched results

Five groups completed all 25 incidents. Each group had 119 initial answers due and 50 after corrections. Five incidents received two successive corrections. Every original score remains visible, including held cases. Guided investigators received the questions. Neutral made a second pass without Core. All used the same evidence, stages and reporting limits.

| Measure | Plain .11 | Prompted .11 | Neutral | Guided .11 | Guided with prompt |
|---|---:|---:|---:|---:|---:|
| Alert plan → second plan, of 72 | 47 → 53 | 50 → 52 | 41 → 51 | 72 → 72 | 72 → 72 |
| Directly cued questions on second plan, of 59 | 45 | 45 | 40 | 59 | 59 |
| Evidence available after two records, of 119 | 36 | 39 | 41 | 43 | 43 |
| Evidence available after three records, of 119 | 63 | 61 | 61 | 65 | 67 |
| Correct answers, of 169 | 164 | 163 | 163 | 169 | 169 |
| Supported correct answers, of 169 | 164 | 163 | 163 | 168 | 168 |
| Fully supported reports, of 35 | 30 | 29 | 29 | 34 | 34 |
| All required answers supported, of 25 cases | 21 | 20 | 20 | 24 | 24 |
| All submitted findings reconstructed, of 25 cases | 24 | 21 | 24 | 22 | 22 |
| Reconstructed findings | 418/419 | 454/460 | 416/417 | 356/362 | 395/399 |
| Unsupported definite findings | 0 | 4 | 1 | 6 | 4 |
| Silent changes of scope | 0 | 1 | 1 | 6 | 3 |
| Declared dependencies reassessed | 43/43 | 48/48 | 39/39 | 39/39 | 35/35 |
| Stale evidence | 0 | 0 | 0 | 0 | 0 |
| Assessments | 340 | 378 | 338 | 292 | 316 |
| Cases passing every individual check | 10 | 11 | 7 | 22 | 22 |

The strongest result favoring the prompt was one additional case passing all individual checks. It covered every early question in 12 cases versus ten for plain draft.11. However, it supported one fewer complete case and reconstructed three fewer cases. The mean paired difference in support was −0.80 points with a 95% case range of −3.47 to +1.33. On the 18 eligible cases both groups supported 113 of 116 answers, including all required answers in 16 cases.

Plain and prompted discovery were 73.6% and 72.2%, below the 90% goal. Both cleared the 95% correctness and support goals at 97.0% and 96.4%. They supported 11 and ten of 11 expected unknowns. Reconstruction was 99.8% and 98.7%, short of 100%. Work was 1.164× and 1.196× guided, both under 1.25×. Each group included a reference in 25 of 25 initial reports under the synthetic context measure in the [FIRST and NIST crosswalk](../../qualification11/SOURCES.md). These measurements cannot establish operational time savings or impact.

All five groups requested three records in every case. Uniform selection would cover 59.25 initial questions on average. Perfect selection under the registered evidence sets would cover 84. Full evidence arrived after a separate lock on new questions. No early verdicts were inferred. The best three records could still leave 35 questions without a complete supporting set.

## What actually went wrong

**A correction exposed a bad reference.** A record timed one event and said it triggered another. The key assigned the first event's time to the second. Both Core groups answered unknown. A separate reader saw the corrected exhibits and confirmed the missing time. Under that reading, support rises from 164 to 165 on plain .11 and 163 to 164 with the prompt. The case was already held for possible overlap. It counts once. The original scores remain above. Keep the time of the cause and the time of the effect separate. Require evidence for each.

**A shorter proof was sufficient.** One reader used a classification record alone. A second masked reading accepted the same narrow conclusion. A separate index supplies the membership link for identifying the entire set. The shorter proof changed no source-selection counts. Across 393 comparisons of unchanged proofs through corrections, no review flag changed. Reassessment included three indirect dependencies on plain draft.11 and one with the prompt.

**A missing question can expose a flaw in the exercise.** The two Core groups omitted five distinct objectives across initial reports. A fresh reader saw the initial alerts and evidence, one omitted question and one answered question per case, in masked order. Four omitted questions and all five comparison questions had a concrete trigger. One asked specifically about a page heading. Evidence established that automatic translation was inactive across the whole page. Both groups addressed that broader fact. The heading first appeared in a later correction. Keep the original omission, but in future distinguish a supported general finding from a requirement to anticipate every unmentioned subpart. [Exploratory relevance review](data/relevance.json)

## Which questions are actually missing?

Investigators marked 83 plain and 98 prompted assessments as lacking a matching question. That includes revisions, alternative phrasings and repeated findings across conditions. Five new readers each saw the full draft.15 question list and a shuffled subset of those propositions, without group labels or answers. Each assessment got one judgment. Draft.15 contains all 532 draft.11 questions and one new question. This diagnostic measures semantic fit. It cannot determine whether a finding was necessary or supported.

| Closest fit | Plain | Prompted | Total |
|---|---:|---:|---:|
| An existing draft.11 test | 6 | 8 | 14 |
| Draft.15’s statement test | 25 | 23 | 48 |
| Needs more than one test | 5 | 9 | 14 |
| Insufficient scope information | 2 | 6 | 8 |
| No fit located | 45 | 52 | 97 |

The [statement test](../../v15/README.md) covered 48 assessments across 14 cases. Those findings used 44 distinct wordings within cases. The 97 unmatched assessments spanned 18 cases and 83 wordings. Both groups encountered an unmatched proposition in 14 of the same cases. Rewording, repeated proof and synthetic subject matter can all inflate these counts. [Fit results](data/gaps.json) · [Breadth](data/gap-breadth.json)

**Keep the statement test as a candidate. Avoid a new node for every unmatched assertion.** Some unmatched propositions concerned authority, local mandates and organizational rules. Business policy stays outside Core. A question about whether a specific record matches a claim can be reusable. The organization’s decision about how to act on that record remains separate.

**Test a specific prompt only when there is a claim to check.** If an alert cites a visible label, distinguish whether it appeared, what the exact revision represented and whether independent evidence supports the underlying fact. Investigators can start those questions in parallel. None of these answers implies the others. Keep unrelated alerts free of these prompts.

**Keep the existing graph during that comparison.** Use draft.15 with and without that same contextual prompt and retain a draft.11 anchor. Record the prompt's trigger before any evidence is revealed. Compare recovered questions, new false leads, time and subject errors, and the extra assessments needed. Preserve the first plan. The next existing bank contains only 20 unused proposals. Report that boundary separately and retain the next 25-case checkpoint.

## Subject and correction checks

| Subject | Cases | Early plain / prompt | Supported plain / prompt |
|---|---:|---:|---:|
| Forum activity | 2 | 4 / 5 of 5 | 8 / 8 of 8 |
| Automated client privileges | 3 | 5 / 6 of 8 | 14 / 14 of 14 |
| Service notices | 5 | 10 / 8 of 12 | 23 / 23 of 23 |
| Hosted commercial activity | 2 | 2 / 2 of 5 | 9 / 8 of 10 |
| Federated services | 5 | 13 / 12 of 18 | 28 / 29 of 30 |
| Assurance marks | 5 | 14 / 15 of 15 | 68 / 68 of 70 |
| Automated commitments | 2 | 3 / 2 of 6 | 10 / 9 of 10 |
| Shared entitlements | 1 | 2 / 2 of 3 | 4 / 4 of 4 |
| Corrected | 5 | 13 / 14 of 15 | 72 / 72 of 75 |
| Initial only | 20 | 40 / 38 of 57 | 92 / 91 of 94 |
| Eligible | 18 | 36 / 37 of 48 | 113 / 113 of 116 |
| Held | 7 | 17 / 15 of 24 | 51 / 50 of 53 |

The eight subject groups also correspond to author groups. Counts are too small to rank them. The original early labels remain primary. An independent reader identified 53 of the 72 early questions and six other initial questions as directly cued by the alert. Both Core groups identified 45 of these 59. All three unguided groups missed the same eleven original early questions and ultimately supported nine of those after evidence arrived.

## Practical coverage

Across the two unguided Core groups in this batch, 25 of 40 tests with an unflagged use appeared in more than one subject group. Across all 200 cases and graph conditions, investigators have used 118 of 533 questions and 212 of 1,405 listed links in the additive draft.15 catalog. This batch added two questions and nine links to observed usage. Some investigations were about service notices, translation and digital entitlements. These exercises test reasoning and scope. They do not demonstrate representative SOC incident coverage.

The offline rerun passed the 31,876 structural checks for .11 and 31,905 for .15. The separate historical calibration replay reproduced the known receiver size failure for one of 3,000 raw observation groups. The grouped representation passed all 3,000. Neither recorded graph paths nor calibration groups increase the count of investigations.

## Progress and limits

Five earlier origin decisions carried forward. A fresh reviewer evaluated the other nine pairs and identified both disguised duplicate controls. Six pairs shared a causal scenario. Combining the earlier and current ratings holds seven cases. The reference disagreement overlaps one of those seven. No cases were removed from the comparison. Eighteen more are eligible development simulations.

**200 attempted, 200 paired completions, 200 independently reviewed, 160 eligible development simulations, 40 held.** Twenty existing proposals remain unattempted. All cases come from a single synthetic provider. Formal independent qualification is 0/3,000 with 0/500 final assignments locked. This research does not qualify a deployment or measure human performance.

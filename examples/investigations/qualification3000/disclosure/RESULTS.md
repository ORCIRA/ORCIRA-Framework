# Checkpoint 50 | Where an investigation stops too early

**Draft.15 got every supported yes or no on the 25 new reports. It documented only 13 of the 24 required unknowns.** A reader can reconstruct what the investigator wrote and still miss an important unanswered question.

[Case-level scores](data/cases.csv) · [Every flagged result](data/exceptions.csv) · [Full results](data/026-050.json) · [Evidence and replay](README.md)

## What I would change

1. **Prompt for the next consequence of a disclosure.** A discarded server establishes a loss of custody. It leaves open whether someone obtained the server or saw its contents. Of the eleven misses, ten were omissions. One stated the uncertainty but proposed a follow-up that could establish access without confirming that a person viewed the relevant copy. Seven of the eleven concerned actual reading or viewing.
2. **Test one cross-media question about personal viewing.** The [full comparison against 533 Core questions](data/full-catalog.json) found 21 claims across 14 cases without a direct match. The [proposal](VIEWING.md) explains when existing questions suffice and what remains hard to establish. Keep both trial graphs frozen while completing this increment.
3. **Make room for material unknowns.** Draft.15 used the full 14-finding allowance in 17 cases, including eight of the ten omissions. The limit may contribute to misses. Guided investigators supported all 122 required answers under the same limit. Test prioritizing open questions before optional detail under an unchanged budget. Asking an investigator to predict the correct answer in advance is unnecessary.
4. **Offer context-specific navigation.** Investigators followed a reported claim with an exact count of distinct people in 19 cases. All 19 checks remained unresolved. A report's number can be accurate as a quotation without a roster verifying the distinct count. Preserve the link as an optional lead and require separate support. The [outage study](../archive/RESULTS.md) instead pointed to measured service impact. Neither lead belongs in every investigation.

## Cases 26–50

| Outcome | Neutral | Draft.11 | Draft.15 | Guided 11 | Guided 15 |
|---|---:|---:|---:|---:|---:|
| Early questions found, locked, of 49 | 27 | 30 | 30 | 49 | 49 |
| Original answers supported, of 86 | 73 | 73 | 75 | 86 | 86 |
| Simulated follow-ups supported, of 36 | 31 | 33 | 36 | 36 | 36 |
| Correct answers, of 122 | 104 | 108 | 112 | 122 | 122 |
| Supported answers, of 122 | 104 | 106 | 111 | 122 | 122 |
| Cases with all required answers supported | 12 | 13 | 14 | 25 | 25 |
| Cases with every finding reconstructed | 23 | 21 | 23 | 23 | 24 |
| Unsupported definite findings across snapshots | 2 | 2 | 2 | 2 | 3 |
| Silent scope shifts across snapshots | 1 | 4 | 3 | 0 | 0 |
| Assessments | 409 | 407 | 408 | 308 | 355 |

All five groups used equal reporting rules. The [independent plan check](data/wording.json) used 49 questions written before the exercise without hidden answer values. The first to second plan scores were 35 to 34 for neutral, 33 to 36 for draft.11 and 35 to 35 for draft.15. On this panel draft.15 yielded no net improvement in that measure. The guided conditions received the issues up front, making them useful comparators for execution and effort.

Draft.15 supported 62/62 determinate original answers and 13/24 unresolved answers. Only four of eleven missed issues were judged alert-discoverable by both readers. One of those four had already appeared in the plan. Seven were later or disputed. All five corrected cases supported every required answer. The remaining 20 cases had 57/68 answers supported. The difference cannot establish that receiving a correction improved performance.

The guided score concerns the required answers. It does not clear other claims made in the same report. For example, in unguided case 33 a correction excluded cross-patient viewing. The investigator generalized this to anyone else's information. That unsupported scope change appears in two snapshots of one case. Both flags remain, with one investigation in the denominator. Case 26 also had a scope change.

Independent reviewers agreed on all 122 reference verdicts. One unknown had different supporting records. The original 49 early issues came from agreement between both readers. The authors nominated 50 early issues and the readers nominated 69. The union gave 34/70 discovered on draft.15. No new cases were held. All 25 remain in the analysis.

## Cumulative registered study

**50 started, 50 completed, 50 independently reviewed.** Two earlier cases remain on hold for scope, and 48 have no such dispute. Retain all 50 for every main comparison. They comprise 250 condition reports and 350 snapshots. The earlier 250 development simulations are excluded. No final reserve cases have been assigned.

| Metric | Draft.11 | Draft.15 | Goal |
|---|---:|---:|---:|
| Early discovery | 38/86 | 40/86 (46.5%) | ≥90% |
| Correct answers | 235/253 | 238/253 (94.1%) | ≥95% |
| Supported answers | 233/253 | 237/253 (93.7%) | ≥95% |
| Reconstructed finding appearances | 926/933 | 938/941 (99.7%) | 100% |
| Completed dependency checks | 122/122 | 122/122 | 100% |
| Unsupported definite findings | 4 | 2 | 0 |
| Scope shifts | 6 | 3 | 0 |
| Stale evidence | 0 | 0 | 0 |
| Assessments relative to guided | 1.266× | 1.190× | ≤1.25× |

Draft.15 supported 161/177 answers on original evidence and 76/76 on simulated updates. All 122 of its required checks were direct, leaving indirect reassessment untested in this arm. It supported every answer in 35 cases, the same as neutral and one more than draft.11. Thirteen cases satisfied all locked content checks including discovery. No version has qualified.

The difference in pooled support between draft.15 and draft.11 was +1.6 percentage points. Resampling paired events gave a 95% range of −2.1 to +5.4 points. Equal-case average support on draft.15 was 90.8%. On the latest panel, per-session support ranged from 19/22 to 25/26. These two source families cannot establish a general advantage.

[Cumulative data](data/001-050.json) · [Miss analysis](data/misses.json) · [Progressive registration](data/enrollment.json) · [Design](PROTOCOL.md)

# Draft.13 | Are suggested questions enough?

**Keep draft.11. Do not promote draft.13.** Both groups started with 39 of 97 questions. Draft.11 finished planning with 47 and draft.13 with 45. A second look without Core also found 47. The suggestions cost more work in this run and showed no reliable discovery gain.

These were 25 development repeats of the original cases 1–25 with fresh investigators, controls and reviewers. Both corrections ran in five cases. Five groups returned 175 report snapshots in total. All 25 were independently reviewed across all groups. This adds **zero** new investigations. The original 100 results stand.

| Group | Initial → second plan, of 97 | Correct, of 157 | Sufficient proof, of 157 | Fully supported cases | Assessments |
|---|---:|---:|---:|---:|---:|
| Draft.11 | 39 → 47 | 150 | 150 (95.5%) | 20/25 | 341 |
| Draft.13 | 39 → 45 | 147 | 147 (93.6%) | 19/25 | 374 |
| Neutral | 44 → 47 | 148 | 147 (93.6%) | 18/25 | 356 |
| Guided .11 | 97 → 97 | 156 | 156 (99.4%) | 24/25 | 283 |
| Guided .13 | 97 → 97 | 156 | 156 (99.4%) | 24/25 | 301 |

Guided investigators received all the objectives in advance. The other groups started with alerts alone. All groups had the same scope, budgets, evidence and reporting limits. The comparison uses a new draft.11 run because a fresh set of investigators can perform differently even on the same evidence.

| Group | All findings reconstructed | Unsupported definite findings | Silent scope shifts | Dependencies rechecked | Work vs guided |
|---|---:|---:|---:|---:|---:|
| Draft.11 | 22/25 | 3 | 0 | 49/49 | 1.20× |
| Draft.13 | 20/25 | 6 | 1 | 54/54 | 1.24× |
| Neutral | 23/25 | 2 | 0 | 53/53 | — |
| Guided .11 | 24/25 | 1 | 0 | 46/46 | — |
| Guided .13 | 23/25 | 1 | 0 | 47/47 | — |

No group reused withdrawn evidence. Draft.13 reached the 1.25× guided work threshold, but missed discovery, correctness, support, reconstruction and safety targets. It needed 33 more assessments than draft.11. The two guided groups also differed by 18 assessments. Only the five sessions per condition were independently assigned, and they shared a model family. This small repeat does not establish a causal effect.

## Why stop here?

* Draft.13 added nine alert-signaled questions and lost three. Draft.11 added eleven and lost three. The suggestions did not solve the largest problem in this run.
* The reviewer flagged 24 graph-test mismatches across draft.13 report snapshots versus seven for draft.11. To avoid counting a repeated mistake several times, we also checked only initial findings. Of 18 mismatches there, 13 used a test outside the suggestions. Removing individual suggested tests would leave the larger issue unexplained. [Diagnostic](data/fit.json)
* The two drafts each supported 90/94 answers on cases without a correction. For the five cases with corrections the counts were 60/63 for draft.11 and 57/63 for draft.13, including the initial reports. The difference across eight subject groups was concentrated in group B, with 45/50 versus 41/50. Group C partially offset that difference. Keep the correction process and check the scope of each claim.
* Draft.13 reached the initial 14-finding ceiling in 12 cases versus four for draft.11. Extra prompts may crowd out a more relevant question. Another explanation is normal investigator variation. The trial cannot distinguish those causes.

## Next comparison

Test a short claim checklist before offering graph IDs. When an alert says a message arrived and someone opened its attachment, keep receipt, the exact attachment and an actual opening as separate questions. Link each to the relevant person, system, version and time where known. Ask what evidence would distinguish the remaining possibilities. Permit independent starts and revisits. One branch must never inherit a conclusion from another just because the alert mentions both.

For the next test, measure whether the investigator asks the right question and independently whether the chosen Core test fits it. Preserve the neutral second look and guided controls. Use this pilot as regression evidence only. Do not change the graph topology from it.

## Uncertainty

The paired mean change for draft.13 relative to draft.11 was −3.53 percentage points for discovery and −1.33 for supported answers. Central 95% ranges from 10,000 resamples of whole cases were −12.07 to +4.00 and −5.07 to +1.60 respectively. Resampling whole sessions gave −11.47 to +3.80 and −4.53 to +1.60. The average extra 1.32 assessments per case had a case range of +0.52 to +2.20 and a session range of +0.48 to +2.08. These descriptive ranges are exploratory.

[All counts and subgroups](data/pilot.json) · [Design](DESIGN.md) · [Reproduce](README.md) · [Original 100](../qualification3000/field/RESULTS.md)

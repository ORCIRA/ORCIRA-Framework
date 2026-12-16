# ORCIRA Core | What the first 100 investigations showed

The [targeted review](REVIEW.md) raised eligibility from 60 to 78 of these 100 simulations. The [draft.13](../../v13/RESULTS.md) and [draft.14](../../v14/RESULTS.md) comparisons repeated 25 cases each. The scores below are unchanged.

**Keep draft.11 as the baseline. Make it easier to find the next question.** Draft.12 took 81 more assessments, surfaced 16 fewer questions before evidence arrived and fully supported one fewer case. The small difference in answer quality is inconclusive. I would keep both versions frozen and test a simpler way of navigating the same graph.

100 simulations started, 100 finished on both drafts, and a separate reviewer examined all 100. Each case ran in five conditions and counts once. In 20 cases the evidence changed twice. The 700 report snapshots include the revisions. [Full scorecard](cases-001-100.md) · [Counting rules](PROTOCOL.md)

| Measure | Draft.11 | Draft.12 | Neutral | Target |
|---|---:|---:|---:|---:|
| Alert-signaled questions identified before exhibits | 217/374 (58.0%) | 201/374 (53.7%) | 216/374 (57.8%) | ≥90% |
| Correct answers | 610/637 | 608/637 | 604/637 | ≥95% |
| Correct answers with sufficient evidence | 610/637 (95.8%) | 607/637 (95.3%) | 604/637 (94.8%) | ≥95% |
| Cases with every required answer supported | 78 | 77 | 75 | Track separately |
| Cases with all submitted findings independently reconstructed | 93 | 88 | 88 | 100 |
| Unsupported definite findings across reports | 10 | 17 | 19 | 0 |
| Silent scope changes across reports | 4 | 9 | 8 | 0 |
| Declared dependencies reassessed | 225/225 | 260/260 | 204/204 | 100% |
| Uses of stale evidence | 0 | 0 | 0 | 0 |
| Assessments per case | 14.88 | 15.69 | 13.73 | Compare with guided |
| Work relative to guided | 1.36× | 1.41× | No matched guided group | ≤1.25× |

**The guided investigators were given the questions, never the answers.** Both guided groups fully supported 98 cases, using 1,096 and 1,112 assessments respectively. They still made unsupported extra claims. Across the two unguided drafts, 72 cases had every required answer supported in both. Only 13 cases had every alert-signaled question in both second plans. These are different tests. Later evidence often helped investigators recover.

## What to change next

1. **Show a few concrete questions beside the alert.** Give a reason for each, with the full graph still available. For a reported attachment, ask which copy arrived, what the evidence says about that copy, and whether anyone opened it. Delivery alone never establishes opening. In only 3 of 20 draft.12 sessions did investigators explicitly request a rule or connection before locking their plan. All did afterward. Index reading was unlogged. [Lookup counts](data/lookups-001-100.json)
2. **Keep unresolved questions visible as evidence changes.** Draft.12 gained 28 questions but dropped 24 on its second pass. Draft.11 gained 43 and dropped 11. Of draft.12's 30 unsupported or missing required answers, 14 involved questions absent from the second plan, 14 emerged with the evidence and two were already planned. Keep a short list of relevant open questions. Show what evidence would settle an unknown. Preserve the freedom to pursue parallel leads. [Plans](data/planning-001-100.json) · [Misses](data/patterns-001-100.json)
3. **Carry the subject, revision and interval into each follow-up.** Repeat the same test for another item with fresh evidence. Test an optional link from display to independent corroboration, used without a listed connection in 13 cases. Both drafts took that route without local reviewer flags in five. A copied record cannot corroborate its source. Preserve all correction checks, including the 151 draft.12 reassessments that confirmed the same answer.
4. **Keep one shared graph.** Fifty questions had unflagged uses in multiple subject groups and 13 appeared that way across all eight. Including guided sessions, investigators exercised 104/532 questions and 165/1,404 listed transitions. The other areas need different cases. There is no basis here for deleting unused questions or turning every observed jump into a mandatory edge. [Reuse](data/reuse-001-100.json) · [Observed coverage](data/coverage-001-100.json)

Run a matched development comparison with draft.11, neutral and guided controls. Change the opening suggestions first. Then test question retention and scope separately. Watch missed questions, unsafe claims, total work and the 14-finding limit. Draft.12 reached the initial limit in 52 cases, with 14 of its 27 omissions in those cases. The limit alone cannot explain the omissions. Report any repeated cases as regressions with no new investigation credit. [Work limits](data/effort-001-100.json)

## Decisions every 25 cases

| Cases | Fully supported, .11 / .12 | Decision |
|---|---:|---|
| [1–25](cases-001-025.md) | 18 / 18 | [Offer specific opening questions and test corroboration](changes-025.md) |
| [26–50](cases-026-050.md) | 19 / 19 | [Make repeat checks and new evidence easier to follow](changes-050.md) |
| [51–75](cases-051-075.md) | 19 / 18 | [Keep the exact subject and interval visible](changes-075.md) |
| [76–100](cases-076-100.md) | 22 / 22 | [Retain material questions through replanning](changes-100.md) |

## How much confidence to place in this

* The 637 required answers comprise 459 initial questions and 178 refreshed answers. Draft.12 omitted 27, disagreed with two reference answers and gave one correct answer with insufficient proof. Both disagreements matched earlier proposed reference changes. The original scores stand. Both drafts supported 33/38 expected unknowns. [Reference review](data/conflicts-001-100.json)
* The average paired difference in support was −0.40 percentage points for draft.12. The central 95% resampling range was −1.95 to +1.12 by case and −1.48 to +0.80 by five-case session. Discovery was 3.75 points lower by case on average. Its two ranges were −7.82 to +0.12 and −6.40 to −1.22. These results describe the workshop. They do not establish a general causal effect.
* Both drafts supported 259/267 answers in the 20 correction cases. In the other 80 they supported 351/370 and 348/370. Across eight author and subject groups, whole-case support varied from 5/13 to 14/14 in draft.11 and 5/10 to 14/14 in draft.12. Case mix and author are confounded. [Subgroups](data/001-100.json)
* **Progress toward 3,000** is 100 completed and reviewed simulations. No formal independence credit has been awarded by this trial. All came from one synthetic provider. Seventy-two have earlier source, subject or reference warnings, including nonexclusive warnings. On the 28 without a prior warning, both drafts supported 167/178 answers and 20/28 complete cases each. All 100 are included in the main results. Never count a repeat, group, snapshot or review as an additional investigation.
* The goal remains active. Preserve distinct event, cause and source families across splits, allowing common investigative subjects. Reserve the final 500 progressively before exposure. The current research used separate agent contexts from one model family, a common text interface and authorized fictional records. There were no human subjects or field deployments. [Milestone reconciliation](data/milestone-100.json) · [Method and replay](README.md)

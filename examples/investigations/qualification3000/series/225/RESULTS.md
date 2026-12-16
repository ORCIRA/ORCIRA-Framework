# Cases 201–225 • Where the extra work goes

**Shorten the initial report first. Keep the correction checks.** Across 125 simulations, draft.17 and the group working without Core supported the same set of answers in 102 cases. In those cases Core used 152 extra assessments in the first reports and eight fewer during corrections. Reviewers fully reconstructed 97 of the Core investigations and 91 of the others. The added work may help verification. We need a comparison that preserves those checks while reducing repetition.

[Full results and uncertainty](TABLES.md) · [Scope counterexample](COVERAGE.md) · [Case counts](data/per-case.json) · [Exceptions](data/exceptions.json)

## What I would change and why

1. **Keep unresolved questions separate from recorded findings.** In case 216, the investigator established installation approval and a subsequent start. The required comparison of the boot report with the approval was absent in the original and both corrections. Every recorded dependency was revisited. The missing comparison had no finding to reopen. Show a short list of unresolved questions raised by current evidence and carry them through each correction. Require a conclusion or an explicit unknown with the evidence that would settle it. Keep reminders tied to investigation questions, outside case management.
2. **Keep the subject and cutoff attached to the answer.** In 209, a complete inventory search supported a claim about the list. The report extended the negative result to the actual package and reused it. Ask for evidence that the inventory covers the package before accepting that step. Cases 201, 202, 203, 207 and 218 also show the importance of keeping a stated instant or interval visible. An action before or after the requested time may not settle the state at that time.
3. **Distinguish capability, occurrence and cause.** The same transaction-stage question was used for a lookup capability in 211 and a reason for rejection in 214. Keep the existing transaction question for whether a stage was reached. Offer a different question when the analyst needs proof of capability or cause. Verify the relationship before connecting findings.
4. **Test one concise answer with separate evidence links.** Of 152 extra initial assessments in the matched subset, 129 were findings that no other finding cited and 23 were findings that another conclusion used. A standalone finding can be the result an analyst needs. Inspect repeated descriptions before consolidating any. Preserve independent observations, their evidence versions and the ability to challenge each conclusion. All six initial omissions in this panel occurred below the reporting cap. Increasing that cap alone would leave the problem.

These are proposals for a later comparison. Draft.11, draft.12, draft.17, prompts, scoring and the earlier research remain unchanged.

## Results for this panel

The [ledger](data/enrollment.json) records **225 attempted, 225 completed in all five conditions and 225 separately reviewed events**. The first 100 are historical investigations. The current stage comprises 125 offline simulations. The 1,125 condition results represent 225 investigations. Four historical flags remain. There were no new key disputes or review holds. No graph has qualified. The untouched final reserve is 0/500.

| Draft.17 measure | Latest 25 | Current 125 | Goal |
|---|---:|---:|---:|
| Discovery | 53/62 (85.5%) | 259/303 (85.5%) | ≥90% |
| Correct | 130/138 (94.2%) | 664/708 (93.8%) | ≥95% |
| Supported | 128/138 (92.8%) | 662/708 (93.5%) | ≥95% |
| Fully supported cases | 18/25 | 91/125 | Report separately |
| Reconstructed findings | 421/427 (98.6%) | 2,183/2,192 (99.6%) | 100% |
| Dependencies reassessed | 66/66 | 352/352 | 100% |
| Unsupported definite claims | 4 | 7 | 0 |
| Silent scope changes | 6 | 6 | 0 |
| Stale proof | 0 | 0 | 0 |
| Effort relative to guided .17 | 1.285× | 1.310× | ≤1.25× |

The alert-only plan included 48 early questions. With Core the second plan added six and lost one. If either reference reader identified an issue as early, the result was 58/72 (80.6%). The primary result uses agreement. Initial support was 79/80 for determinate answers and 11/16 for required unknowns. Six missing initial answers and two repeated omissions explain eight misses. In 201, two further answers reached the expected verdict but did not establish the requested cutoff. Safety and scope findings can overlap these errors.

Of 35 snapshots, 25 had complete support and 24 also had complete reconstruction. Of 25 cases, 17 achieved both. Twelve met all recorded content checks. The independent backward trace agreed with forward reassessment of 58 direct and eight indirect dependencies. Forty of the 66 reassessments kept the same verdict. The [answer histories](data/answer-history.json) show that one of this panel's 21 revised questions went unanswered in all three reports. Across 125 simulations, four of 108 revised questions were absent throughout.

## Added effort and uncertainty

In this panel, 19 cases had the same supported answers with and without Core. Core spent 229 assessments initially versus 205, then 40 versus 41 on revisions. Of these 19 pairs, 15 could be fully reconstructed on both sides, two on the Core side alone and two on neither. In all 102 matched pairs to date, these counts were 90 on both, seven on Core alone, one on neutral alone and four on neither. Equal supported answers may include shared omissions. The subset depends on outcomes and cannot establish why work differed.

The primary comparison includes every event. Core used 365 assessments to the guided group's 284, ten above the latest allowance. It also used eleven more than neutral. Across 125 cases, Core used 1,893 assessments to guided's 1,445 and neutral's 1,721. The additional work relative to neutral averaged 1.42 initial assessments per case (approximate 95% group interval 1.06 to 1.78) and −0.05 revision assessments (−0.28 to +0.18). The ratio to guided was 1.31× (1.26 to 1.36). These are paired resamples of five-case groups. Effort counts assessments, not elapsed time or cost.

Across these 125 cases, draft.17 supported 662/708 required answers, draft.11 supported 653 and neutral supported 671. The group interval for the support difference against neutral spans −3.55 to +1.01 percentage points. A general effectiveness advantage remains unproven. Of the 492 initial requirements, draft.17 supported 303/305 present in its second plan and 155/187 absent from it. The next test should measure whether a concise prompt helps discover overlooked issues without increasing unsupported claims or effort.

## Coverage and limits

[Screening](PLAN.md) covered 50 fictional proposals against 570 earlier summaries and one another. The independent reviewer held 21. Of 29 eligible proposals, 17 retained original slots, eight filled vacancies and four went unused. Separate readers assessed 194 proposed questions from the exhibits without answers. The first event in each group received two successive replacements. No event was replaced after registration. The groups include substitutions and cannot estimate incident prevalence. All evidence was simulated for local research in this stage.

The 31,997 [structural checks](../../../v17/structure.json) and 31,669 [scope checks](../../../v17/scope.json) covered 533 questions and 1,410 connections. Draft.17 investigators used 44 distinct questions and 48 listed connections in the latest cases. Across the stage they used 95 questions and 118 listed connections. Reviewers flagged ten mismatched question selections here, including repeated uses after corrections. The [scope controls](scope.test.mjs) illustrate why searching a list does not settle the contents of a separate object. No control adds an event.

Fresh contexts used extra high reasoning in one model family. One masked reviewer per group independently reconstructed reports from exported findings and evidence. Content can reveal the condition. Assignment order repeats across panels. Source lineage and version checks here concern synthetic records. No independent implementation, human performance, operational source integrity or certification has been established. [Measurement crosswalk](../../../qualification11/SOURCES.md) · [Methods and replay](../README.md) · [Effort by finding version](data/reuse.json) · [Work intervals](data/work-intervals.json) · [Matched questions](data/paired-answers.json) · [Route use](data/routes.json)

# The matched investigation series

[125 registered](../evidence/RESULTS.md) · [150 registered](150/RESULTS.md) · [175 registered](175/RESULTS.md) · [200 registered](200/RESULTS.md) · [225 registered](225/RESULTS.md) · [Full goal](../../qualification11/GOAL.md)

The 500 stage began at event 101. Retain the same draft.11 and draft.17 graphs, guided variants, neutral condition, limits, evidence check and independent reconstruction method through event 500. The first 100 registered events retain their original historical comparison. The [progressive gate](../GATE.md) checks every extension. A replay, extra investigator, correction or unused proposal adds no event.

## Why continue the comparison

The first alert plan measures what the agent would ask before opening the graph. An unguided second plan measures discovery after a second look, with or without Core. Guided conditions show how much effort remains when the questions are given. A consistent error in all conditions may reflect the task, reference or reporting instructions. Track complete cases and omissions alongside the pooled scores.

The five-case groups use separate contexts in the same model family at extra high reasoning. The key readers see the proposed questions and underlying records without the proposed answers. The investigators see the simulated alerts and staged records. Reviewers receive the five masked exports for each event with the permitted evidence and propositions, without the expected answers. The wording and graph tests can reveal aspects of the condition. Only material disagreement warrants an additional reader. Keep all primary scores, including failures and holds, when reporting any sensitivity check.

## Reproduce

Run `sh verify.sh 225` here for public checks. For the restricted full replay, supply the absolute path to the corresponding core-225 archive as the second argument, with its previous archives alongside it. The registered definitions, source files, assignments, event list and previous receipts must match. Work only with authorized local copies. Keep the individual proposals, exhibits, keys, records, comments and role mapping private.

* [Intake](intake.py) applies the prior evidence format, independently screened identity, timing and reference checks before any investigation begins. Each panel has a source and selection plan. Proposals not used remain exposed for future source screening.
* [Study runner](series.py) reuses the [existing desk](../evidence/workshop.py), frozen condition settings, grade functions and direct and indirect correction checks. It uses the same internal five group numbers inside each separate archive. Public numbers come from the ordered registration. The arm order within local groups is consequently repeated across panels. Each assignment has its own context. Reconstruct each log against its own frozen records. Never combine archives by private row number alone.
* [Question history](audit_series.py) identifies the earliest recorded mention of each required issue in the opening plan, the second plan or the new questions after requested exhibits. The last category includes questions never listed at those stages, even when the final report answers them. This analysis does not award retroactive discovery credit.
* [Paired work](comparisons.py) includes all sealed assessments and the conservative total of resubmitted findings. Secondary comparisons limited to cases with equal achieved coverage are subject to selection effects. In each pair, the first named condition is the numerator. The score includes all enrolled cases, even when one side was incomplete.
* [Verification](test_replay.py) reconciles the counts by event and by group, including the previous stage totals, and compares each of the five conditions separately. The cumulative analysis orders cases by registration. All intervals use case-level or five-case resampling with paired outcomes, not individual findings. Reordering cases can slightly change finite resampling percentiles. The original panel estimates stay intact.

Time and cost are unmeasured. The simulations cannot validate operational source accuracy or custody. [Measurement crosswalk](../../qualification11/SOURCES.md) · [Current limits of the receiver](../../v17/README.md)

### When did the question come up?

From [case 175](175/RESULTS.md), the [timing breakdown](surfaced.py) separates issues both reference readers identified as early, those both identified as prompted by evidence, and those with disputed timing. For each initial issue, record whether it appeared in either early plan, first appeared on the list after the requested exhibits, or remained unlisted. The investigator may still have answered an unlisted question when all four exhibits were available.

For issues both reference readers classified as later and the investigator had yet to list, compare those for which the author's prompting exhibit was shown before the last question list with those where it remained to be shown. All four exhibits are available before reporting. Another exhibit may independently raise or resolve the same issue. Selection depends on the investigator. This is a descriptive check of question timing. It changes no score or reference answer and uses no revised verdicts.

The [route counts](routes.py) give three numbers for each observed question, listed connection, other follow-up and mismatched question. They count occurrences, distinct cases and distinct groups of five cases, in that order. Count an edge by its starting question, answer and destination. The analysis uses original event order and keeps conditions separate. Repeating a follow-up after corrections does not create an additional case. Frequent use alone cannot establish that a missing link is appropriate.

### What the near-tie hides

From [case 200](200/RESULTS.md), [paired answers](paired_answers.py) align the exact event, question and evidence revision across conditions. A supported answer must match the locked reference and have independent evidence support. The four counts record support in both conditions, draft.17 alone, the named comparison alone or neither. An absent category counts as zero. An event can favor one condition on one question and the other condition on a different question. The event comparison uses the total number of supported answers per case, including revisions.

The opening and second plan comparison covers only mutually agreed early questions. The initial support comparison covers all initial obligations, including later issues. These tables show shared gaps and disagreement. A shared omission cannot by itself distinguish an unclear question from a research design problem, missing evidence or a problem with the graph.

Within the same comparison, work is separated into cases with the very same supported questions, ties with different supported questions, and cases where one condition supported more questions. The same supported set can include shared omissions. It need not imply identical extra claims, audit quality or investigative scope. This is secondary analysis. The primary work limit continues to compare all enrolled cases with their guided counterparts.

### Which assessments support another finding?

Starting at [225](225/RESULTS.md), the [proof work breakdown](proof_work.py) counts a finding version once when it is assessed, even if several conclusions cite it. A correction creates a new version when the investigator rechecks the finding. If an unchanged original version is first cited later, its work still belongs to the original assessment. Links used to navigate do not count as supporting evidence. Findings without another finding depending on them may be necessary conclusions in their own right.

The breakdown shows all cases and the subset with the same supported answers for each comparison. It accounts for corrections that change a verdict, leave a verdict unchanged or add a new finding. Initial and revision assessments plus any resubmitted rows reconcile to the original effort measure. The analysis does not measure elapsed time or establish that any particular finding was unnecessary.

[Work intervals](proof_work.py) pair each event with itself across conditions. Each triple gives the point estimate, the lower and upper limits of an approximate 95% percentile interval from 5,000 paired resamples by individual event or group of five, retaining all members of every sampled group. Ratios are total draft.17 assessments divided by the comparator total. Differences are additional assessments per event. The full sample is used for these intervals. The equal-answer subset remains descriptive.

[Answer histories](225/data/answer-history.json) follow only the requirements in cases that had two corrections. The digits correspond to the original report, first replacement and second replacement. A one means an answer was stated, even if it was weak or wrong. Zero means it was missing. A requirement absent throughout contributes one history of 000 and three missing answers. The dependency score follows recorded findings. The independent answer history also catches questions with no recorded finding to revisit.

[Result tables](result_tables.py) render the public counts from case 225 onward. The restricted replay creates the tables once, then both replays check them against the stored counts.

### Which questions survive both plans?

Starting at case 250, [question paths](question_path.py) trace each original requirement through the alert plan, the second plan and the first report. The two digits record whether the investigator listed the question in each plan. For example, 10 means it appeared only in the alert plan, 01 means it was added on the second pass and 00 means neither plan included it. A question can still appear after the records arrive. Check the [timing breakdown](surfaced.py) for that later list.

For each path, count supported answers, correct answers with weak support, incorrect answers and omissions separately. The unknown subset uses the original reference answers. Timing groups separate the questions both readers could identify from the alert, the ones both judged to arise later and those where they disagreed. The guided groups received questions directly. These totals describe what happened. They cannot establish what an additional prompt would change.

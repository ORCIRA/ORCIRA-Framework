# Cases 226–250 | Investigating two facts together

[Checkpoint](RESULTS.md) · [Study design](PROTOCOL.md) · [Prior comparison](../soc/RESULTS.md) · [Measurement definitions](../../qualification11/SOURCES.md)

The first comparison uses draft.15 twice. One group sees a short question after its first plan and again after its evidence requests. Both use exactly the same graph. The other groups retain the draft.11 baseline, a second planning pass without a graph and three matched guided comparisons. Guided means that the investigator sees the propositions to assess and still must establish each answer. The earlier automatic word trigger is disabled.

## Evidence and limits

Five authors worked in separate contexts. Each wrote five different simulated scenarios and computed observations from in-memory inputs. Each context used only the [author instructions](design.py), adapted from the [previous brief](../soc/AUTHOR.md), and its own subject area. The programs and evidence stay in the restricted archive. The studies use separate sessions within the same model family. Rerunning a program checks reproducibility of its output. It does not provide an independent real-world source or prove an interpretation is correct.

An independent alert reader considered 70 questions directly prompted, 27 plausible with more information and 14 dependent on evidence. The author labels, frozen before scoring, identify 63 early objectives. They agree on 59 directly cued early objectives. We retain both measures. Separate readers independently reconstructed the 155 required answers using current records without the authors' keys. The independent reader of each report saw the permitted evidence, plan and exported findings. The reviewer did not receive graph version labels, investigator dialogue or the answer key. Vocabulary can still suggest the treatment. The reviewer could accept alternative sufficient evidence.

The source review covered the 25 proposals, earlier development cases and fingerprints of historical materials. It flagged 12 proposals in 11 pairs. A masked reader found ten different mechanisms and one shared mechanism, while recognizing both duplicate controls. A correction moved the start of an outage on one of two redundant paths, overlapping the other outage. The earlier case was already held. Both stay out of eligibility counts. Shared investigative questions alone are allowed.

## How to read the files

* [Batch totals](data/226-250.json) include pooled and equal-case measures, the five subject groups, sessions, holds, the correction subset, selected records, assessment counts, observed graph use, masked reviews, classification and intervals. The `cue` group received the time question. `N` is neutral. `G` denotes a guided group.
* [Common baseline](data/baseline-250.json) uses the matched draft.11, neutral and guided draft.11 groups. Seven historical score receipts plus the current one identify the input sets. Each original investigation contributes one row. The interventions, case mix and record-release rules differ across earlier studies.
* [Review flags](data/exceptions.csv) retain one row per issue and assessment or objective at each revision. The [prior column definitions](../soc/README.md) still apply. An unchanged local reference can recur across revisions. A single issue affecting a claim and its reconstruction produces two flags.
* [Exclusion inventory check](data/development.json) covers 250 exposed cases in addition to the five original source exclusions. For each case the test tried to reserve a synthetic item sharing just its event, exhibit set, organization, scenario template, source family or provider. These 1,500 checks contribute no cases. The private snapshot is input to the [prospective checker](../GATE.md). Its receipt establishes content identity only.
* For each yes, no and unknown class, precision is the fraction correct among predicted answers in that class. Recall uses every required member of the class. An omission lowers recall. Macro F1 averages the three class F1 scores. These measures check verdicts. Support is measured separately. A blank indicates that a denominator is missing.
* Classify an objective as needing multiple records if the smallest sufficient set in its original key has two or more current records. This descriptive split can include counts or corroboration as well as changes over time. Alternate sufficient proof remains valid. All timing comparisons are about the order of evidence, with no claimed response time, cost savings, source custody or operational impact.

## Verification

Use Python 3.11 or later and Node.js 24. The first three commands run without private material. Use the final command only with the approved original local archives and reviewed simulation programs. It checks every historical score receipt and replays the current trial including changes of evidence and grading.

```sh
python3 -B -m unittest test_run test_totals
node --test population.test.mjs
(cd .. && python3 -B -m unittest test_progressive test_gate test_qualification)
sh verify.sh "$field" "$expansion" "$retrieval" "$stopping" "$opening" "$contextual" "$soc" "$current" "$seal" "$reconciliation"
```

## Additional checks after plans were locked

[Evidence budgets](data/records.json) enumerate all sets of two through six records in each case. At a budget larger than the available set, use all records. Count an objective once if any originally sufficient proof set is a subset. Report the maximum, the mean for uniform selection and the number of cases whose entire initial key can be supported. Also hold the investigator's actual choices fixed and compute the best possible gain from one or two further records. These are retrospective bounds under the original key. Full reporting allowed alternate sufficient proof and always used all the records.

[Question relevance](data/scope.json) was added after the first reviews because a duration question introduced an arbitrary cutoff. A separate context saw all 48 later objectives with the alert and initial evidence, masked to who had missed them. The task was to judge the reason to ask each one. D denotes a direct need, P a plausible optional question and U an unmotivated test. The separate alert-timing judgments use A for directly suggested, B for a broader cue and E for a question requiring later evidence or another assumption. In paired codes, timing comes first. The relevance reader never saw the investigators' results, key or corrections. Ratings apply to the original evidence. Carrying those labels into later reports is descriptive. They never change eligibility, the key or the primary denominator.

The [population tests](population.test.mjs) check the existing evidence evaluator using independent synthetic inputs. The tests cover the empty population, a genuine exception with partial coverage and the wrong population after a correction. They do not validate every narrative answer as a structured submission. The investigation records use the existing text workshop and separate reconstruction.

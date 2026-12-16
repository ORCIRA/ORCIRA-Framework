# SOC exercise | Cases 221–225

[Checkpoint at 225](RESULTS.md) · [Exercise design](PROTOCOL.md) · [Prior 20](../contextual/RESULTS.md) · [Original 100](../field/RESULTS.md)

Use the same [investigator instructions](../contextual/TASK.md), [question trigger](../contextual/context.py) and [independent review](../contextual/CHECK.md) as the previous 20. These five cases specifically test security operations topics. They come from a separate author session within the same model family. Read their results separately before using the combined totals.

One reviewer compared new alerts and mechanisms against the 220 earlier cases and each other. Two possible repeats mattered to the count. A second reader saw masked exhibits for both pairs plus two repeated controls, independently of graph scores. The reader distinguished different evidence windows from different recorder generations and a recipient assignment at a known point from conflicting rules for resolving a name. Both controls were recognized. Checks against historical fingerprints also found no exact collisions. All of this material stays on the development side. Identity checks alone cannot prove statistical independence.

## Offline verification

Use Python 3.11 or later. Run the public checks here. The second command requires the original restricted research archives.

```sh
python3 -B -m unittest test_counts
sh verify.sh "$soc" "$contextual" "$opening" "$stopping" "$retrieval" "$expansion" "$field" "$seal" "$reconciliation"
```

[Scoring](report.py) retains each initial finding, the two corrections on the designated case, independent judgments and any reference disputes in the restricted archive. [Combined totals](checkpoint.py) derive from one row per case with the original historical holds preserved. The 25-case comparison uses the two latest groups. Across 225 cases only draft.11, its guided comparison and neutral are common. The earlier releases and case mix differ. Use the [measurement definitions](../../qualification11/SOURCES.md) and keep the project's thresholds separate from industry definitions. The exercise measures assessments as work and cannot establish elapsed time, custody, human performance, certification or deployment readiness.

The [exception register](data/exceptions.csv) lists every flagged finding or missed objective for this checkpoint. A row is a review flag. Several flags can refer to one finding. Revision 0 is the initial report, 1 and 2 are successive corrections. A case has one opaque identifier across groups. Objective references are comparable across groups and finding references stay within a group. A repeated finding can appear after a correction. The restricted records preserve the evidence and reasons.

* A missed plan indicates an early objective absent at the second lock. The report may recover it.
* Omitted, opposite and weak mean an absent answer, a conflicting verdict and a matching answer with insufficient proof. These count against the required answer total.
* Failed means reconstruction failed. Unsupported indicates a definite claim without sufficient proof, including extra claims beyond the expected answers.
* Mismatches identify the wrong Core question for an assessment. Separate flags track scope changes, stale proof and missed reassessments. Multiple labels can apply.

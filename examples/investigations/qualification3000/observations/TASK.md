## Read the export independently

For each numbered packet check the findings at the original reading, after the first revision and after the second revision in order. Each revision replaces one active row completely. Once withdrawn, the old row cannot support a current finding. Ignore unrelated changes. A slot identifies both the project and the UTC hour. P is the target and Q is a different project. W0 is the hour of interest. W1 to W4 are the four preceding matching weekdays at the identical UTC hour. H0 is the target hour and H1 a different hour. Counts are recorded views.

For each stage give an explicit answer to both questions. Use Y for Yes, N for No, U for Unknown. Reassess all affected conclusions from current evidence even when the final answer matches an earlier one.

* A asks whether the recorded count at P W0 H0 is strictly more than 20% below the arithmetic median of the P H0 counts for weeks W1 through W4. The median is the average of the two central values. A determination requires exactly those five current matching slots and a positive reference value. Cite each active row used. When unresolved cite all remaining valid in-scope observations. Do not interpolate.
* B asks whether an actual service outage occurred in the target hour. Use only the supplied records. Cite the scope declaration S for the limits of this evidence. An evidence reference for any finding must correspond to the stage being judged.

Submit only answers.txt, plain UTF-8, one line per packet and stage in printed order. No extra blank lines or commentary. Eight fields separated by literal vertical bars.

```
ID|stage|A|citesA|gapA|B|citesB|gapB
```

Stage is 0, 1 or 2. Cite uppercase row letters without spaces or separators, in any order. For a determinate answer use a single hyphen for the gap. For an unresolved answer choose an explicit gap and reopening pair from this vocabulary.

* SLOT0 through SLOT4 for absent or unusable target or prior count at that index. Reopen with a unique validated observation for that project, week and hour.
* BASIS for a nonpositive baseline. Reopen when a valid positive baseline is established.
* SERVICE for no direct evidence that distinguishes unavailability from other explanations. Reopen when scoped request outcomes or independent availability records for the hour arrive.
* CONFLICT for independent sources reporting conflicting outcomes. Reopen with a reconciled record and provenance.

Work offline within this folder. No external search or aggregate reference data. You may use your own calculations. Do not consult another reader or any other study material. Keep all packet details and answers in this folder. A receipt is final when you finish. Return aggregate completion counts alone.

# ORCIRA Core qualification evidence

Open **index.html** for a case-by-case view or **SCORECARD.md** for the full report in the output directory. The [goal](GOAL.md) defines the proposed acceptance rules. The [source register](SOURCES.md) separates numerical standards, public coverage, controlled comparisons and prospective evidence. The baseline is a local evaluation of the frozen [draft.11](../v11/README.md) investigation graph. No change to the Core or website is required.

## Offline reproduction

Use Node.js 24 and Python 3.11 or later. Run from the qualification11 source folder. In the standalone package the folder is under `framework/examples/investigations/qualification11`. Choose a fresh destination.

```sh
sh reproduce.sh /tmp/orcira-qualification-replay
```

The script checks pinned inputs, reruns draft.11 tests, rebuilds recorded AI work and checks withdrawal propagation. It tests the metrics, compares the graph and study hashes, rescans every question and transition and runs table controls. It never recontacts an investigator. The public source summaries are frozen, so the default run makes no network calls. The optional online inventory in SOURCES.md verifies one public release.

* **results.json** contains counts, scope review, answer-level precision, recall and F1, agreement, sensitivity, sample planning and source controls. **measures.csv** lists targets in fractions or ratios. Unavailable denominators remain blank. Scope and units travel with each row.
* **paired.csv** preserves each case and condition. **questions.csv** and **connections.csv** show structural possibilities and observed use. A blank fresh-start distance requires review of prerequisites. Outcomes y, n and u mean Yes, No and Unknown.
* **replay/** contains the offline case explorer, reports, scoring records, corrections and exact routes. **documentary.json** describes the bounded table checks. [Read the controls](documentary-notes.md) before interpreting them.
* The input digest list is **data.sha256** in the source directory. Data terms and attributions are in [SOURCES.md](SOURCES.md).

## How to interpret the numbers

**Unit of analysis.** Twelve authored synthetic cases each have two AI investigators. Each produces three successive reports scored against the same five objectives. The 180 opportunities per condition are correlated. The guided comparison supplied the objectives. All openings occurred before Core was visible, so this study cannot quantify Core-assisted discovery. These data support comparisons of instructions within one graph version. A controlled comparison with a neutral baseline is required to estimate efficacy. Deployment effectiveness and human usability require later external observations.

**Quality.** Direct credit requires an explicit answer matching the key. The full citation check also requires every keyed source in the selected proof chain. A clean answer has neither a recorded gap nor a grading flag. Independent semantic adequacy and source truth still need review. An inferred answer can contribute to reconstruction only. Score each of Yes, No and Unknown as a separate class. Precision is correct explicit answers divided by explicit answers of that class. Recall is correct explicit answers divided by all expected answers of that class. F1 is twice correct divided by predicted plus expected. Average the three F1 scores equally. An omission is a miss for recall. Repeat AI adjudication is summarized by raw agreement and Cohen's kappa, adjusted for chance from the two marginal distributions. Degenerate kappa is undefined.

**Completeness and safety.** A complete report requires all five explicit, correct answers with every keyed source. A complete case requires all three such reports. Count a reversal only when adjacent expected verdicts differ. Credit direct change handling only when both verdicts are explicit and correct. A stale report includes a withdrawn finding in its submitted set. Compare replacements to all dependencies identified by the desk. Do not infer unaided detection or a real chain of custody. The false-certainty check is limited to expected Unknowns. Other unsupported claims need separate evidence review.

**Effort.** An assessment is one recorded visit, including repeats. The proposed threshold uses the ratio of total visits on the identical case set. The pilot restricted guided reporting to five findings. Open investigators could submit intermediate work. This confounds effort with reporting requirements. Report median paired ratios and nearest-rank 90th percentiles alongside totals. Visits per fully cited direct answer can be below one when the same finding remains valid at later stages. Capture active time, elapsed time, source requests, extra hypotheses, correction work, compute and cost separately on future trials. No timing or savings claim comes from visits alone.

**Sensitivity.** Resample whole paired cases with replacement 10,000 times, seed 110619. Keep both arms and all reports together. Report empirical 2.5th and 97.5th percentiles and the leave-one-case-out range. This small selected panel cannot provide a representative population interval. For future samples report case-weighted and opportunity-weighted results, paired differences with case or family cluster intervals, attrition and worst-family outcomes. Predeclare primary endpoints and adjust for multiple formal comparisons. Preserve a final locked set after iterative trials.

**Structure.** Breadth-first search enumerates possible reachability with outcome and evidence constraints relaxed. Mutual reachability defines strongly connected components. An edge belongs to a cycle exactly when its target reaches its source. Guarded use requires the recorded parent question, answer and target to match a compiled triple. This structural match alone cannot prove valid scope or a defensible finding. Links outside observed paths are untested by this panel. Neither a cycle nor a stop is intrinsically a defect.

**Decisions.** First improve how Core reveals which facts require explicit findings. Then require evidence for scope changes and the source column behind numerical claims. Test compact reporting against the same objectives. Review prerequisite paths before adding questions. Avoid improving work counts by skipping unresolved issues.

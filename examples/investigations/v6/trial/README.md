# ORCIRA Core · Independent navigation trial

Four investigators received the same 46 exhibits across ten new synthetic packets. They shared the [Core definition](../shared/core.definition.json) and [task](inputs/task.txt), without titles, expected findings, suggested routes, examples, past conversations or access to one another’s submissions by instruction. Each ran in a fresh context on the same model. The file boundary was instructional. No technical isolation or human calibration is claimed. The submissions remained unchanged after scoring.

**The graph allowed every reported move. The harder problem was showing how several visits support a precise conclusion.** Of 120 reference checks, 114 were supported and six were partial. Only 49 were explicit answers to an equivalent question in one visit. The other 65 supported answers involved synthesis or a separate finding. A multi-step conclusion is appropriate. This compact test did not require a final finding to identify all of its contributing visits.

## Two different tests

1. **Replay.** The [parent digest list](inputs/parents.json) selects the exact 47 histories flagged for missing scope or missing independent searches in the prior 2,620-history comparison. Of those, 36 needed more precise scope and 13 needed an intervening search. Two needed both. The [replay](migrate.py) re-authors 11 original and 36 second-level simulations, keeping historical digests, original visit references, the event clock and 56 record-side entries separate. It preserves all 328 old investigative answers, including 74 Unknowns. It adds 13 positive matches using the same material as the corresponding validation. The 69 directly supported scope fields and five bounded descriptions are recorded with reasons. A description is a local handle, never a newly discovered source identifier. See [original bindings](inputs/old.json), [second-level bindings](inputs/level.json) and [matches](inputs/matches.json).
2. **Blind navigation.** The [exhibits](inputs/evidence.json) and [reference claims](inputs/key.json) were written separately before the trial. Six packets were written by a separate agent and four by the coordinator. A fresh reviewer saw only the exhibits to write the key. [Hashes](inputs/frozen.sha256) fix those inputs and the definition. The [responses](observations/blind) are compact maps with step numbers, parent links, dependencies, citations, findings and friction reports. The [checks](score.py) test earlier references, declared match and validation roles, allowed starts and exact directed transitions conditioned on the parent answer. They cannot prove the identity of the underlying event, authenticity, evidentiary sufficiency, or complete compliance with the exchange format. A loop is a repeated question in the ancestry of a visit. Multiple children of one parent count as a fork. Neither implies simultaneous execution.

The [full replay verifier](verify.mjs) ran the historical exchange, composition and supplementary route checks for all 341 visits. The generated plans preserve declared dependencies from the original scripts. Plan and record share a generator, so these checks do not independently validate the analysis. The verifier also rejected 365 removed prior findings, 74 removed bindings, 13 same-origin substitutions and 13 missing positive matches. The logical replay clock orders new entries. It does not replace source event times. Synthetic material and attribution remain illustrative.

## How the review works

Reviewers worked from the [rubric](rubric.md). Two separate graders per response compared assertions to the prewritten claims. A separate reviewer per response looked for a single equivalent step answer without crediting a rationale or free-text finding. Two other reviewers split the 350 visits to check question fit. These are model judgments. The [review files](observations/review) preserve their reasoning about the evidence. The [manual triage](friction.py) assigns one main theme to each obstacle and verifies the absence of every proposed direct link against the pinned graph. Missing direct links can have valid alternatives.

The two graders agreed on 119 of 120 items. K07 reference 3 assumes an assigned person although the exhibits identify a shared workstation. The disputed grade for D credits explicit uncertainty about the exact session operator, consistent with A and C. Excluding that item across all four runs leaves 110 supported and six partial out of 116. No graph score or accuracy estimate should be inferred from these counts. New trials should replace that proposition. The single-step comparison is deliberately strict. It does not penalize valid combinations.

## Reproduction

From the Framework root with Python 3.11 or newer, assertions enabled, and Node 24, choose an empty output folder. The first two commands need only this repository.

```sh
trial=examples/investigations/v6/trial
python3 -B "$trial/test_score.py"
python3 -B "$trial/report.py" /tmp/orcira-trial-results
python3 -B "$trial/migrate.py" /path/to/reproduce/histories /tmp/orcira-trial-results/replay
node "$trial/verify.mjs" /tmp/orcira-trial-results/replay
```

The last two commands use the original pinned histories in the trial archive. The report recreates the comparison, score tables and reviewed routes from fixed submissions. It does not rerun agents or derive semantic reviews from text automatically. Use only the graph, task and evidence for a new investigator. These packets are now known examples. Use fresh packets for a future blind trial.

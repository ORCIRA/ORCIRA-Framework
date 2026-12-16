# ORCIRA Core | Cases 176–200

[Findings](RESULTS.md) · [Comparison rules](PROTOCOL.md) · [First 100](../field/RESULTS.md) · [Previous 25](../stopping/RESULTS.md) · [All 200](BASELINE.md)

Investigators used the existing frozen draft.11 graph. The only intervention was a reminder and a copy of their first plan before their second planning pass. The prompt never sees case details, labels, exhibits or future outcomes. The first plan is supplied verbatim alongside the static prompt. The private investigator environment exposes the assigned graph index after the initial plan. It enforces the stage order through a local service. Separate review contexts receive anonymized reports after all five conditions have completed. All roles share one model family and use procedural isolation. Earlier tasks can remain visible within a five-case session. These outcomes cannot establish transfer to other sources or models.

## Measures

* [Selection and reports](results.py) reuses the [three-record measures](../retrieval/stage.py). Count sufficient evidence available for each objective once per budget, independently of what was later reported. The full packet arrives after new questions lock. Readers can accept alternative proof. The [review of a shorter proof](alternative.py) measures its effect separately.
* [Numerical comparison](compare.py) counts early objectives at both stages. An investigator's gain per case is the second-plan count minus the first-plan count divided by the number of early objectives. Subtract the other condition's gain on the same case and average over cases. Pooled counts give more weight to cases with more questions. The script also reports central 95% ranges from 5,000 paired resamples by case, by five-case session and by subject and author group. Shared sources, small groups and differences in initial plans limit interpretation.
* [Proof comparison](audit.py) recursively checks cited record contents and dependencies through corrections. It detects when a reader changes their grade for an unchanged proof. Other evidence could change the appropriate decision. These are review signals, never automatic proof of error. [Dispute review](resolve_case.py) isolates material disagreements. It preserves all grades and reports the effect of using the additional judgment separately.
* [Cumulative comparison](cumulative.py) verifies the earlier score files and sums the same baseline, guided baseline and neutral conditions. It preserves the previously recorded holds, including the first expansion's change to opening eligibility. All 200 cases enter the primary descriptive results.

## Offline replay

From this directory use Python 3.11 or later. Public checks need the aggregate files. The full replay requires the authorized local archives in their original order.

```sh
python3 -B -m unittest test_opening test_totals
sh verify.sh "$opening" "$stopping" "$retrieval" "$expansion" "$premises/intake" "$reconciliation" "$field"
```

Keep private records, case submissions, aliases, answer keys and decisions out of shared outputs. Graph and historical replay use Node.js 24 and fresh local output directories.

```sh
sh ../../qualification11/reproduce.sh "$fresh_baseline"
sh ../reproduce.sh "$fresh_calibration"
```

The last command rebuilds the earlier preparation study with its original point-in-time accounting. Its 3,000 observation groups test two questions. They cannot be added to the count of investigations.

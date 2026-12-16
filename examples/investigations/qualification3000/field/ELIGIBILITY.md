# Counting the original development simulations

The [simplified protocol](PROTOCOL.md) allows repeated subjects and equivalent evidence. The original reports did not adjudicate eligibility. This retrospective accounting pass uses only pretrial source and reference decisions to select the records. Investigation success, the pilot and model performance do not select cases. Publish the full results alongside this subset. No change to the original 100, earlier warning list, original answer key or fixed scores.

* Bind every published count to the original registration, local rights record, evidence versions and independent comparisons. Keep all 100 in the development split. Do not use their provider or source families for the final reserve.
* Hold for a prior unresolved event or cause flag, an unresolved active comparison, or a historical group that may link multiple opening events. Keep earlier rejected cases outside the count. A shared subject alone is allowed. An active pair is clear only if the subsequent isolated review covers that exact pair, its repeat controls passed, and the disposition is distinct without an unresolved warning.
* Require the unchanged verdict to have a complete, current proof or a previously accepted equivalent proof. Preserve every proposed answer change and unresolved reference on hold for the entire case, including unused revisions. Stronger proof can replace a proposed support set for eligibility only. Never combine two incomplete sets. Keep reference findings separate from investigator answers.
* Reproduce each eligible original run and review across all five conditions. Tally all eligible investigations once, including misses. Report the count meeting every per-case quality check separately. These are constructed development investigations. Independence here concerns distinct underlying simulated events and causal templates, subject to the available review. The same model and source provider create dependence. This is neither a representative independent sample nor field validation.

Future cases require a fresh source check. Never count a rerun. Do not use this retrospective selection to claim prospective performance.

## First 100 results

**60 meet the local development eligibility rules. 40 remain on hold.** Of the latter, 17 have only unresolved origin concerns, 20 only reference concerns and three have both. All 100 remain in the [original comparison](RESULTS.md). No pilot repeats count.

The 60 include 33 cases with an earlier warning. Nine cases in the 60 have a reviewed alternative proof for at least one question. The check bound all eight previously flagged active pairs to the later independent rulings. In the other direction, a wider review of possible shared origins put one previously unflagged case on hold. The broad links are cautions, not a finding of duplication.

| Measure on the 60 | Draft.11 | Draft.12 | Neutral | Guided .11 | Guided .12 |
|---|---:|---:|---:|---:|---:|
| Found before exhibits, out of 216 | 121 | 112 | 122 | 216 | 216 |
| Supported answers, out of 370 | 348 | 346 | 343 | 370 | 370 |
| Cases with every answer supported | 43 | 43 | 41 | 60 | 60 |
| Cases with every finding reconstructed | 57 | 53 | 55 | 57 | 60 |
| All per-case checks | 5 | 8 | 6 | 57 | 60 |

The final row requires all alert-signaled questions, all due answers supported, complete reconstruction and no safety or reassessment failures. Guided investigators knew the questions. Group effort remains a separate measure. The 60 are an eligibility finding, not 60 successful cases or proof that the independence target of 3,000 has been met. All share a simulated provider. Keep possible historical links and material disagreements in review.

[Aggregate counts](data/eligibility-v1.json) include every held result. From the field directory, replay the independent reference decisions and all original investigation scores with the four restricted folders.

```sh
python3 -B eligibility.py "$field" "$opening" "$reconciliation" "$premises"
```

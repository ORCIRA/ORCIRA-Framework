# Why six similar questions keep their IDs

Keep all six question IDs and their selected routes in draft.5. The 41 existing question aliases and 139 transition aliases stay unchanged. None refers to these six questions.

| Pair | Current routing | Reason to retain both IDs |
|---|---|---|
| Q505 and Q515 | Either Host metric question can exchange places with the other. Both lead to Q579 on yes or no and Q597 on unknown. | The [authored case 13](../../../review/core-investigations/endpoint.json) names Q505 at step 8. Its [binding](../../../review/core-investigations/exchange.mjs) assigns that question to the service process. The [saved record](../v4/shared/13.record.json) instead selects Q426-no-Q493 and mentions Q505 only in a limitation. |
| Q235 and Q291 | A yes at Q235 leads to Q315. A yes at Q291 leads to Q371. | Swapping just the Cloud scope questions changes both selected destinations. |
| Q315 and Q371 | The Cloud timing questions share outgoing routes. Each has a different incoming yes route. | They must move with their scope questions. The [Cloud profile tests](../../../tests/legacy/test_semantic_routing.py) also name Q315 specifically. |

Each pair shared prompt text in [release 0.20260206e](../../../releases/core/graphs/v0.20260206e/tensor.core.graph.json) but had different successors. The [restoration review](../../../drafts/core/reviews/2026-10-12-restoration/analysis.json) tracked every ID separately. Each still has a source reference, a profile ID and three [outcome fixtures](../../../drafts/core/scenarios/entry-evidence-cases.json). No candidate was visited in the 20 saved draft.1 records or selected in the 50 frozen reader paths across rounds, including six transfer submissions. These are overlapping fictional samples. Private mappings and live histories were outside the review.

## Reproduce from the framework root

```sh
python3 -B examples/investigations/v5/aliases.py examples/investigations/v5/shared/core.definition.json
python3 -B examples/investigations/v5/test_aliases.py
```

Across 607 questions, 509 of 183,921 unordered pairs matched on proposition, parameters, applicability, assessment criteria and evidence requirements. Full labels and repeated comparison of incoming and outgoing routes reduced the remaining pairs from 15 to four to three. This bounds the candidates. The final test renames complete ID tokens everywhere, including keys, references and edge IDs. It compares the draft, source graph, criteria, profiles and catalog. Registry order and three restoration membership lists are ignored. Nested order, route multiplicity and outgoing order per source are preserved.

Four of eight combinations pass on both drafts. They are the identity, the Host swap, both Cloud swaps together and all three swaps. Only the identity keeps registry order. A one-to-one rename cannot show that merging IDs would preserve case findings, revisit evidence or historical references.

# What does a complete search establish?

In case 209 the investigator searched a sealed inventory for a specific component version. The record accounted for every row. The report correctly answered whether the inventory listed the component. It also said the package did not contain the component and carried that assertion into another finding. The record did not establish that the inventory covered the package.

## One question at a time

| Question | What the supplied record supports |
|---|---|
| Did the inventory list this exact component version? | No. The complete list search returned no match. |
| Did this exact package contain the component? | Unknown. Seek a complete contents record for that package revision, verified coverage of the inventory, or equivalent evidence. |
| Was the component used in the production environment? | Unknown. Look for observations of the relevant activity in that environment and interval. Keep test activity separate. |

Keep the list question and the package question distinct whenever both matter. Omit unrelated branches. If a package finding relies on the coverage of a particular inventory, record that dependency. If a later correction withdraws coverage, revisit the package finding and any conclusion using it. The original search can remain valid for the original list.

## Why the direction matters

Suppose a complete search found no matching entry. All listed items may be accurate even when a package contains additional items. For a negative inference from an inventory, establish that every actual item of interest would appear under the same identity rule in the searched inventory. For a positive inference, establish that the matching listing corresponds to an actual item. Both need the right object, version and scope. A direct contents observation can settle the question without a list.

The [controls](scope.test.mjs) enumerate 16 inventories and 16 actual sets over four item types. Testing each type gives 1,024 combinations. In 108 combinations every listed entry was accurate and the target was still missing from the list despite being present in the actual set. In 108 others, coverage was complete yet the list included an absent target. These are logical examples, not estimates of how often records are wrong.

The frozen [draft.17 evidence check](../../../v17/evidence.mjs) rejects incomplete region coverage and changed bindings in the scoped statement example. It cannot certify that an inventory represents the contents of another artifact. Test a short follow-up when a conclusion changes subjects.

> What shows that this record covers the item you are making a claim about?

Track new scope errors, omitted unknowns, supporting evidence and work in the same comparison. Require no additional prompt when the original result already answers the requested question. This is a proposal only.

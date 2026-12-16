# When the recorded rule and the result are different questions

In case 184 the report calculated whether a measured value should have exceeded the configured threshold. It also asserted an incorrect alarm decision. The available record showed a plotted input and a rule. The reviewer could not verify how the system evaluated the input or whether it emitted that alarm. The required answers were supported. The additional claim still failed the safety check.

## A smaller example

Consider a service assigned two cores. Its chart says 160%, where 100% means one full core. The rule says load must be greater than 85% of the allocation.

| Question | Answer | What establishes it |
|---|---|---|
| Should this sample exceed the threshold? | No | The two-core allocation makes the threshold 170% on the chart. The observed value was 160%. |
| Did the service emit a warning for this sample? | Unknown | Ask for an output record for this service, sample and interval, or complete coverage that rules out a warning. |
| Did it mishandle the units? | Unknown | Establish which input, rule revision and comparison were actually used. A different input or a different rule could also explain a discrepancy. |

Do not require three new reports on every case. If the investigator only needs the expected result, the first answer settles it. If the actual result matters, keep it open until an output is established. An equivalent source proving the same event is sufficient. If the outcome is revised, reassess claims that used it.

## What the existing Core can do

Use the existing strict comparison on measures with matching population, units, scale and denominator. A separate event observation can support an actual occurrence. Keep their evidence distinct. Test one conditional prompt when a comparison is used to support an assertion about system behavior.

> What did the system actually do for this observation, and which record shows it?

[Three regression controls](decision.test.mjs) exercise the current [evidence verifier](../../../v17/evidence.mjs) and distinguish expected results from actual outcomes. They reject incompatible units and denominators and check equality at the boundary. Exhaustive comparisons use allocations of one through four cores, five percentage thresholds and every integer load in hundredths of a core from zero through capacity, giving 5,020 comparisons. For each fixed input the example admits two possible output records, one consistent with the expected answer and one inconsistent. An observed discrepancy can also have different causes.

The verifier checks the numerical question. The two possible outputs and alternative causes are counterexamples to an inference. They do not prove that the present graph enforces the distinction, or that adding a prompt will improve results. Test the prompt separately with matched effort, omission, support and safety counts. The registered conditions and scores remain unchanged.

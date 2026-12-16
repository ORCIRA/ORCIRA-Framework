# Order and elapsed time answer different questions

One reviewer flagged an investigator's use of the population sum test for elapsed time. The current Core tests answer three nearby questions.

| Test | What it establishes |
|---|---|
| Order | The first event strictly preceded the second. |
| Quantity | The deduplicated sum for a defined population equals a stated number of units at a cutoff. |
| Stable recovery | A continuous series establishes the first sustained recovery interval after a deviation. |

None of these establishes an arbitrary duration between two observations. An acknowledgement can follow a submission by 30 seconds or by 45 seconds. Both timelines give the same answer to the order test.

**Proposed change for a separate comparison.** When elapsed time matters, offer a derived range under the two-event comparison. Keep the time unit visible. Require both events, clocks, current evidence and compatible bounds. A quoted duration can remain a statement until the observations establish it. A new question would be justified if investigators repeatedly need to decide a specific duration claim that cannot be expressed through those existing answers. A confusing label is also a plausible reason the investigator chose the sum test. Keep all registered versions unchanged.

For independent closed bounds, the shortest possible elapsed time uses the latest start and earliest finish. The longest uses the earliest start and latest finish. If the start is between 0 and 10 seconds and the finish is between 30 and 45 seconds, the result is 20 to 45 seconds. A 30-second threshold remains unresolved. A different offset, uncertain order, a missing source or a changed subject can invalidate the calculation. Where the clocks share uncertainty the full range may be conservative.

The [regression exercise](elapsed.test.mjs) compares both limits with exhaustive enumeration of 495 pairs of strictly ordered intervals on a ten-point grid. It also checks equal instants expressed in different time zones and failures of binding and coverage. This calculation is a proposal outside the scored investigation. It contributes no cases or revised answers.

# Prospective qualification checks

For new work, run [gate12.py](gate12.py) as the entry point. It calls the [original validator](../qualification.py) and adds two controls previously dependent on outside review. Keep the [original procedure](../GATE.md) and existing snapshots intact for reproduction. Do not migrate the provisional reserve into the qualification ledger until review, independent custody, rights and eligibility are complete.

## A repeated template can evade event-ID checks

Two synthetic registrations can differ in event, exhibit set, assignment and every receipt while both declare the very same causal template. The original validator accepts this in a single increment and inside the final reserve. It also accepts two different registrations with the same alert commitment in an opening increment. A change of organization or a second trial cannot establish independence in those situations.

Use `template` for aliases of a repeated underlying scenario and `family` for a broader class. Two separate events may share a family within an increment. An exact alert shared by two investigations could describe different events. Hold the ambiguous registrations pending independent event review. Never increment the count on the strength of a new row identifier. Check each alias, not only the first. Validate the application set and the final reserve separately because the last increment mirrors its original reserve projection.

## A current commitment does not establish historical continuity

A changed plan with a newly computed digest can agree with itself. Verify the chain against every previously stored independent pin in order. Each extension appends exactly the next increment and preserves the earlier roster, reserve, development inventory, all prior conditions and other fields. A correctly formed digest cannot establish when, where or by whom it was recorded. Require an independent custodian to provide those records before any exposure.

From this directory, check the present preparation ledger with `python3 -B gate12.py ../data/ledger.json`. For an actual opening use `python3 -B gate12.py "$ledger" "$plan100" "$pin100"` and append the plan and independent pin for each new stage. To grade, call `gate12.graded(ledger, chain, stage, records)` with an ordered list of (plan, pin) pairs. It validates the ledger and plan history first and then delegates to the unchanged matched scorer. A missing or incomplete chain cannot qualify.

[Regression checks](test_prospective.py) reproduce all three false clearances, exercise alias positions and distinguish a shared family from a repeated template. A synthetic full-roster control also verifies that the final 500 are counted once and attempts remain zero. No artificial roster enters the ledger. This supplement can detect collisions in declared aliases. Identification of undeclared links still requires independent review.

## Numerical checks for the eventual matched trial

Use `outcomes12.review(ledger, chain, stage, records)` to run the checks above, obtain the matched measures and compare integer ratios with the [registered targets](../PROTOCOL.md). The output reports the entire denominator, complete reports, complete cases, missing plans, incomplete arms and candidate family groups. Missing safety review produces an unavailable result unless a failure is already observable. Zero applicable dependencies cannot pass a 100% target. An observed effort ratio requires complete identical reporting scope and documented assessments in both arms. Interpret it only after quality, safety and independent review are established. This routine makes no overall qualification decision. In particular, a favorable fraction among attempted cases cannot qualify a stage with open cases. [Numerical tests](test_outcomes.py) use artificial counts, not investigations.

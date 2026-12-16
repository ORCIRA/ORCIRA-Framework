# From research records to a qualification attempt

Use [progressive.py](progressive.py) for new qualification attempts under the [field amendment](field/PROTOCOL.md). It accepts partial increments, protects each new reserve commitment and checks all 500 at final opening. A later snapshot must retain registrations, failed attempts, reserve commitments and prior development exclusions. Keep each signed plan and the prior attempt ledger separately. The tool checks the supplied records. It cannot prove the chronology of an untrusted snapshot or turn a development exercise into an independent sample.

A snapshot contains the original ledger and plan under `ledger` and `plan`. The first command checks an initial snapshot and the second compares the next snapshot to its predecessor. Keep the same plan fields, candidate, matched conditions and ordered registration commitments within an increment. An untouched family can be reserved at any time before exposure. Common investigative subjects are allowed.

```sh
python3 -B progressive.py "$FIRST" "$FIRST_PIN"
python3 -B progressive.py "$NEXT" "$NEXT_PIN" "$PRIOR" "$PRIOR_PIN"
python3 -B -m unittest test_progressive test_gate test_qualification
```

## Original accounting replay

The following describes the earlier design. Its up-front 500-case requirement is superseded for new work. Use [qualification.py](qualification.py) to replay that design. The pinned [cohort.py](cohort.py) remains available to replay the original accounting study and supplies basic eligibility checks. It can report two sets of complete arms even when both contain the same receipt and no final reserve exists. The two-registration counterexample and the remedy are executable in [test_gate.py](test_gate.py).

## Before opening evidence

1. Freeze the [protocol](PROTOCOL.md), analysis plan, source permissions and independent evaluation records. Preserve each role assignment and its exposure history. Keep the external custodian's record of when the plan was frozen. A local digest alone cannot demonstrate chronology, authorization or independence.
2. The plan JSON includes `development`, the canonical digest of the retained development inventory, and `reserve`, the 500 distinct projections defined by `project`. Those capture the event, rights class of origin, alert, key, exhibits, timing and grouping aliases. Separate source records must establish rights. The reserve stays sealed. The projected identities and evidence are fixed before any attempt, while the final candidate version is fixed before exposure.
3. The plan's `increments` object uses the decimal milestone as key. Add increments in order. Every opened increment includes all registration digests, one candidate hash and the nine condition commitments in `CONDITIONS`. Register neutral, baseline, guided baseline, candidate and guided candidate roles separately. The baseline graph is the pinned draft.11. Freeze subsequent increments as append-only extensions. Independently compare each extension with the previous signed record before issuing a new plan digest.
4. Compute `cohort.commit(plan)` over the parsed JSON at registration. Preserve the digest outside the mutable submission store. Supply that previously saved digest during validation. Never regenerate it from the plan under review.

From this directory use the following commands. The first command applies only to an unattempted ledger. The second covers a frozen plan and attempts.

```sh
python3 -B qualification.py data/ledger.json
python3 -B qualification.py "$LEDGER" "$PLAN" "$EXTERNAL_PLAN_DIGEST"
python3 -B -m unittest test_gate
```

The checks preserve every attempted event, failed arm and timeout. An incomplete set of arms keeps the increment open. A complete set of terminal dispositions permits accounting to advance, even if the outcomes include failures. Counts are not a quality approval. The independent measurement, review, exposure, correction and reconstruction requirements still apply. The tool does not retrieve external signatures, validate source truth, judge whether a reported failure was justified, or assign investigation success. Fixture rows in the scale test contain no evidence or incidents and receive no trial credit.

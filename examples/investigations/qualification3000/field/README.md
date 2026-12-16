# ORCIRA | Field trial

[Eligibility after adjudication](REVIEW.md) · [Draft.14 claim checklist](../../v14/RESULTS.md) · [Draft.13 opening comparison](../../v13/RESULTS.md)

**[Read the first 100 results and decisions](RESULTS.md)** or [compare all five groups](cases-001-100.md). All 100 investigations have been completed on both drafts and reviewed independently. The [amended protocol](PROTOCOL.md) supersedes the earlier requirement to collect all 500 final holdouts before starting. The first 100 are simulations. Data and individual decisions are restricted.

## Every 25 cases

| Cases | Results | Decision |
|---|---|---|
| 1–25 | [Five groups](cases-001-025.md) | [Make the opening prompts specific](changes-025.md) |
| 26–50 | [Five groups](cases-026-050.md) | [Simplify repeated checks](changes-050.md) |
| 51–75 | [Five groups](cases-051-075.md) | [Keep the subject and interval visible](changes-075.md) |
| 76–100 | [Five groups](cases-076-100.md) | [Preserve good questions on the second pass](changes-100.md) |

## Read the numbers

* A case starts with its first locked opening plan. It counts once. Paired completion means both unguided drafts have sealed their findings and required corrections. Every stage is eligible for a distinct check, but neither a stage nor an arm creates another investigation.
* A fresh agent sees five anonymized exports per case. It compares the plans with the scoped questions and reconstructs each explicit finding from the exhibits, dependency links and supporting statements. It does not see the expected verdicts. Any sufficient current evidence is acceptable. We compare the reconstruction with the original reference and report discrepancies without changing it.
* Discovery counts the questions signaled by the alert. Support requires both a correct explicit verdict and independent support. Missing answers remain in the denominator. Reconstructing what an investigator actually reported and fulfilling every required question are separate measures.
* An assessment is a submitted or reassessed finding. Equal report scope and budgets apply. Work saved by omission is not a success. A listed link matches the source, outcome and destination in the frozen graph. An unlisted lead may be a sound independent start or an unsuitable shortcut. This test checks navigation and reporting behavior. A matching graph link alone cannot verify all bindings.
* One reviewer handles all five exports for a given case. Reviewers and investigators are different contexts of the same model family. Their isolation is procedural. Findings can reveal the kind of assistance received. These are descriptive workshop results. Prior source and key warnings remain visible. No claims of external custody, independent implementations or human performance.

## Reproduce

Run `python3 -B -m unittest test_field` in this directory. Use the original four private archives only for the restricted replay. Never publish the role folders, answer keys or scores by case.

```sh
python3 -B progress.py "$field" "$opening"
python3 -B score.py "$field" "$opening" "$reconciliation" "$premises" 1 5
```

Block indices are inclusive. Blocks 1 to 5 cover cases 1 to 25. Change the range to review later groups. The score script replays each logged action against original graph and evidence bytes, verifies the projections and recomputes measures. Add `freeze` only to commit or verify completed blocks and private receipts. Previously held material stays separate. Run `python3 -B field.py "$field" "$opening"` only if the local workshop server is stopped and there are remaining cases. It reuses pinned submissions. Never repeat a completed trial as a new investigation.

## Replaying results

With the four private source folders in the same order as above, run `python3 -B results.py "$field" "$opening" "$reconciliation" "$premises" 1 5` for the first 25. It verifies the initial enrollment, pinned procedure, role receipts, aggregate data and rendered scorecard. For a later group change the final block numbers to 6 and 10, 11 and 15, or 16 and 20. Use `python3 -B conflicts.py "$field" "$opening" "$reconciliation" "$premises" 1 25` to check the discrepancy register. This last command takes case numbers. No reviewer sees the expected answers. An earlier suggested amendment is reported separately from the score against the original reference.

The study tests the frozen graph definitions and outcome links through a common text interface. It does not invoke the production validator on every free-text assertion. The score records explicit answers, claims with sufficient current evidence, omissions, work, declared dependencies and transitions by group. This is a local simulation study. Existing reference or origin holds prevent unqualified claims of independence. The report cap of 14 findings and 10 questions per plan may affect coverage. Reviewers share a model family. Neither timing nor cost can be inferred from the submitted assessment count.

## First 100 checks

Run the following after the four quarters and pooled receipt are frozen. The first four arguments select the private workshop, opening, earlier reference review and later premise review archives. Every operation runs locally. A changed receipt or score prevents a match.

```sh
set -e
for first in 1 6 11 16; do
  python3 -B results.py "$field" "$opening" "$reconciliation" "$premises" "$first" "$((first+4))"
done
python3 -B results.py "$field" "$opening" "$reconciliation" "$premises" 1 20
python3 -B conflicts.py "$field" "$opening" "$reconciliation" "$premises" 1 100
python3 -B milestone.py "$field" 100
python3 -B coverage.py "$field" "$opening" 1 20
python3 -B reuse.py "$field" "$opening" 1 20
python3 -B lookups.py "$field" "$opening" 20
python3 -B planning.py "$field" "$opening" 1 20
```

The milestone check matches the same case records and receipts in every quarter against the combined run. It also resamples whole groups of five to account for repeated sessions. The three figures for each paired comparison give the mean difference in percentage points and the central 95% range from 10,000 draws, seed 300012. Equal-sized groups give each case equal weight. These are exploratory checks. One model family and related fictional cases limit generalization.

An independent reviewer checked each case across the five conditions. A case passes the combined report checks only when every alert-signaled question was planned, every due answer had support, every finding could be reconstructed and there were no safety or dependency failures. This tally does not test origin independence or the across-group effort target. A zero in the qualification field records that this trial awards no formal credit by itself. The scorecards show actual performance.

For the [measurement crosswalk](../../qualification11/SOURCES.md), 100/100 initial reports in each condition cited at least one record. This is the synthetic context check corresponding to FIRST 6.2.2.3. The reporting format prompted citations. Their presence alone says nothing about sufficiency. The study measures discovery, correctness, evidence and assessment workload. Operational source accuracy, custody, task duration, cost, downstream impact and human performance remain unmeasured. No certification or deployment is implied.

To check coverage, count distinct question IDs and listed source, outcome and destination triples. Include only a new or revised assessment each time. For reuse by subject, count an appearance when the reviewer raised no local issue on that finding. A question with a clean use in one case may still cause problems elsewhere. The [lookup counts](data/lookups-001-100.json) record explicit rule or connection requests for whole five-case sessions. Reading the supplied question index left no log.

# Local evidence review | 78 eligible, 22 held

**The original 100 simulations still count once each.** Seventy-eight meet the local development eligibility rules after targeted review. Twenty-two stay in the original comparison and remain on hold. None of the reviews, duplicate controls or pilot repeats adds an investigation. The sample comes from one synthetic provider. A broader independent evaluation is still needed.

| Review | Eligible | Held | What changed |
|---|---:|---:|---|
| [Initial accounting](ELIGIBILITY.md) | 60 | 40 | Combined earlier checks while retaining unresolved cases |
| [Reference rulings](HOLDS.md) | 61 | 39 | Two disputed answers cleared. One case still had an origin hold |
| [Origin rulings](ORIGIN.md) | 78 | 22 | 19 origin concerns cleared. Two of those cases still had reference holds |

**What remains.** Twenty-one cases have a reference issue. In 11 the independent reading lacked a complete jointly accepted proof. Six have ambiguous propositions or incompatible readings. Four have proposed verdict changes, two of which also have another unresolved proof. One other case shares a causal scenario with a historical report. Preserve those cases and the misses. Keep the earlier inactive records excluded.

## What supported the decisions

One fresh review covered each of 29 disputed positions in 23 cases. Reviewers saw the question and contemporaneous exhibits alone. Two readings agreed with the original verdict and supplied a complete accepted proof. Fourteen remained open, six were ambiguous and seven supported a different verdict. Only two of those seven changes would affect the 637 originally scored answers. If adopted, they would raise supported answers from 610 to 611 for draft.11 and from 607 to 609 for draft.12. Those figures are a sensitivity check. No answer key or performance score changed. [Counts](data/hold-rulings.json) · [Amendment sensitivity](data/key-sensitivity.json)

The paired review covered 22 earlier links and three pairs connected indirectly. All five split reports were recognized as duplicates. Reviewers judged 24 pairs distinct and identified a shared causal scenario for one historical pair. The reviewers worked in separate contexts of the same model family. The controls test recognition of these particular overlaps. They do not establish independence from unobserved sources.

## Performance on the 78 eligible cases

| Measure | Draft.11 | Draft.12 | Neutral | Guided .11 | Guided .12 |
|---|---:|---:|---:|---:|---:|
| Questions identified before exhibits, of 287 | 163 | 149 | 167 | 287 | 287 |
| Supported answers, of 482 | 457 | 456 | 452 | 482 | 482 |
| Cases with every answer supported | 58 | 59 | 56 | 78 | 78 |
| Cases with all findings reconstructed | 75 | 69 | 71 | 74 | 76 |
| Cases meeting all individual checks | 8 | 10 | 10 | 74 | 76 |
| Unsupported definite findings across snapshots | 5 | 14 | 14 | 7 | 3 |
| Assessments | 1,149 | 1,225 | 1,061 | 837 | 864 |

Eligibility used evidence and origin rulings independently of success. Each guided group knew the scoped questions. Required answers can all be correct while an extra finding lacks support. These retrospective figures describe a subset. The [full comparison](RESULTS.md) remains primary. The [aggregate register](data/eligibility-v2.json) includes outcomes for both subsets.

## Restricted replay

Use the protected folders without copying their contents to the repository. The historical archive folders for origin comparison must be alongside the reconciliation folder in their original arrangement. These checks reconstruct decisions and verify that the subsets reproduce every original aggregate count.

```sh
set -e
python3 -B -m unittest test_field test_holds
python3 -B eligibility.py "$field" "$opening" "$reconciliation" "$premises"
python3 -B holds.py verify "$holds" "$field" "$opening" "$reconciliation" "$premises"
python3 -B origin_review.py verify "$holds" "$field" "$opening" "$reconciliation" "$premises"
python3 -B reconcile_holds.py "$holds" "$field" "$opening" "$reconciliation" "$premises"
```

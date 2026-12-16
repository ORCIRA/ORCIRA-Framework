# Checkpoint 13 | Verification

[Report](RESULTS.md) · [Family comparison](LABELS.md) · [Independent measurement example](../observations/RESULTS.md) · [Enrollment checks](../origins/ADMISSION.md)

## Aggregate audit

Use Python 3.11 or newer and Node.js 24. From an unpacked archive start with `shasum -a 256 -c MANIFEST.sha256`, then enter `methods/examples/investigations/qualification3000/separation`. From the original framework repository enter this directory directly.

```sh
shasum -a 256 -c *.sha256
python3 -B check_summary.py
python3 -B -m unittest test_review
(cd ../observations && shasum -a 256 -c *.sha256 && python3 -B -m unittest test_observations && python3 -B audit.py && node measures.mjs test)
(cd ../origins && python3 -B -m unittest test_policies test_prospective test_outcomes && python3 -B gate12.py ../data/ledger.json)
(cd ../continuity && python3 -B -m unittest test_links test_selection && python3 -B routes11.py)
(cd .. && python3 -B -m unittest test_gate test_matched)
```

The public checks cover matrix arithmetic, paired sensitivity, balance, missing observations and graph fixtures. They cannot authenticate source records, review evidence semantics or establish independence. The [earlier gate](../origins/ADMISSION.md) still applies to every trial. An empty ledger stays in preparation.

## Later intake

Before adding a proposal, review the [updated register](data/register.json). Preserve the seven reopens, 67 pending family decisions, opening review list and all earlier exclusions. Only 19 records have a clear result on both family readings. Keep all blind candidates and any connected proposals away from tuning. Preserve all earlier archives. A future register must commit to the full previous history, including exclusions. Record any genuinely new proposal in a fresh version. Never relabel a held proposal as an independent new one.

In an authorized offline workspace run `python3 -B register.py check "$history/history.json" "$proposal"` on a complete private proposal in the earlier study's format. The first argument is the pinned private history and the second is a JSON file with one original proposal including its source, revision and key fields. Every exact collision requires a hold. A clean result proceeds to independent semantic and rights review. Missing fields stop processing. This check cannot admit a case, detect every unreported link or screen an early alert without its exhibits.

## Restricted evidence replay

The private inputs are kept outside the archive. For the family study use the original framework checkout or restricted mirror of its 30 historical files, the current split directory, the current observations directory and the original stage and reserve archives in the exact order given. The script validates the historical digests then stages a temporary copy. Run on the original filesystem for timestamp comparisons. Local hashes and timestamps cannot prove independent custody.

```sh
set -- "$opening" "$reserve" "$elicitation" "$scope" "$emergence" "$discovery" "$boundaries" "$continuity" "$origins"
python3 -B package13.py verify "$framework" "$split" "$observations" "$@"
(cd ../observations && python3 -B audit.py "$observations")
```

The family replay rebuilds every assignment, score and provisional movement from the 20 submissions, then verifies all 88 private study files and the separate history. The observations replay checks hourly results against a second implementation, runs the two numerical validators and reconstructs both sets of responses against an independently derived key. The independent source checker validates the specified crossing direction. The projection generator separately checks the exact simulated values. Readers knew the question list and the possible gap categories. No private packet, source row, answer, case-level judgment or key is needed to run the public arithmetic checks.

For a separate source edition, [archive.py](../observations/archive.py) serially requests the category and dated aggregate data with a descriptive client identifier. Supply a new private directory. The [source plan](../observations/REGISTER.md) and [receipts](../observations/data/study.json) describe the original edition. A later response may differ. A change of edition requires new analysis, with no substitution for the registered inputs. Repeating a source query cannot reproduce the original model judgments.

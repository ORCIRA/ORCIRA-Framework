# ORCIRA Core | Screening at alert time

[Results](RESULTS.md) · [Prospective design](REGISTER.md) · [Full investigation requirements](../../qualification11/GOAL.md) · [3,000-case design](../PROTOCOL.md) · [Source screen](CATALOG-RESULTS.md)

This checkpoint extends the previous [100-case study](../continuity/RESULTS.md). One hundred new fictional events were proposed. Each received the same full review regardless of its early prediction. Independent contexts performed separate roles. The study cannot demonstrate independence of underlying models or external custody.

For new enrollment and grading, follow the [prospective admission checks](ADMISSION.md).

## Public verification

Use Python 3.11 or newer and Node.js 24. From an unpacked archive verify `shasum -a 256 -c MANIFEST.sha256`, then enter `methods/examples/investigations/qualification3000/origins`. In the framework checkout start in this directory.

```sh
shasum -a 256 -c *.sha256
python3 -B generate12.py
python3 -B -m unittest test_policies test_prospective test_outcomes
python3 -B gate12.py ../data/ledger.json
python3 -B audit12.py
python3 -B catalog12.py
(cd .. && python3 -B -m unittest test_gate test_matched && python3 -B qualification.py data/ledger.json)
(cd ../continuity && python3 -B -m unittest test_links test_selection && python3 -B routes11.py)
```

These checks recompute the early warning comparisons and grouped resampling from public counts, verify screening arithmetic, check selection and correction totals, verify the empty trial ledger and rerun both graph versions in a temporary copy. For the optional source check, use PyMuPDF 2.2 and pypdf 7.4.0 with Python 3.13. Run `python3 -B catalog12.py /absolute/path/to/saved.pdf` on the original edition. A later edition cannot stand in for that input. The [catalog method](CATALOG.md) and [result](data/catalog.json) identify the public source and expected digest.

## Restricted verification

Use only the authorized private research archives. Full replay requires the 30 historical files used to compare the 187 earliest examples. They remain in the original framework checkout outside the package. Set `framework` to that checkout or a restricted mirror containing those original paths. The wrapper verifies the list and each digest before using the files in a temporary copy. The current database, first-stage archive, reserve archives from checkpoints 04 through 09 and 11, and the original intake index are separate. Never provide originals, keyed answers, eligibility or plan matches to investigators. Each role submitted only its own record. Reports do not include those submissions. Check original creation order on the original filesystem. Replay reconstructs the study in an empty temporary directory, then compares all artifacts. It does not replace reader decisions. Local hashes and timestamps cannot guarantee external independence or prevent access by a holder of the same credentials.

```sh
set -- "$opening" "$reserve" "$elicitation" "$scope" "$emergence" "$discovery" "$boundaries" "$continuity"
python3 -B ready.py "$current"
python3 -B verify12.py restricted "$framework" "$current" "$@" "$index"
node recount12.mjs "$current" data check
node reconcile12.mjs "$current" data "$reserve" "$elicitation" "$scope" "$emergence" "$discovery" "$boundaries" "$continuity"
```

One adjudicator saved the output of the assigned display command after locking the opening judgments. The frozen [original replay](replay12.py) in full mode correctly stops on the additional file. All other 619 files matched. Use the [supplement above](verify12.py) in restricted mode to reproduce those same files and separately regenerate the display in a temporary copy. Require all 620 names and hashes to match. No file was dropped, no submission changed and no scoring rule changed. The supplement adds its own source and the four enrollment instructions and checksum lists needed by the restricted replay to the original export allowlist.

Use the [two comparison routines](evaluate.py) and [independent JavaScript tally](reconcile12.mjs) to distinguish three sets. The first contains predictions made before the exhibits existed. The second contains warnings from the full review, adjudicated without the predictions. The third adds precautionary holds from unresolved early concerns, with a second pair of independent readers for newly identified links. The reporting and verification scripts never release the individual links. The [exporter](export12.py) restricts every file to an allowlist and checks directly for withheld text.

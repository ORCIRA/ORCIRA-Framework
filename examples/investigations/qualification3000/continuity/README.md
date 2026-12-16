# ORCIRA Core reference study 11

Read the [results](RESULTS.md), [registered design](REGISTER.md), [nomination exception](DEVIATION.md) and [supplementary selection diagnostic](SELECTION.md). These materials support review of the offline methods. The [3,000 investigation protocol](../PROTOCOL.md) and [matched scoring specification](../MATCHED.md) govern future qualification. The [source crosswalk](../../qualification11/SOURCES.md) distinguishes external guidance from ORCIRA's own targets.

## Public verification

From an unpacked archive use `shasum -a 256 -c MANIFEST.sha256` and enter `methods/examples/investigations/qualification3000/continuity`. From the original checkout start in this directory. Python 3.11 or newer and Node.js 24 are the intended environments.

```sh
shasum -a 256 -c *.sha256
python3 -B derive.py
python3 -B -m unittest test_links test_selection
python3 -B audit11.py
python3 -B selection11.py
python3 -B routes11.py
(cd .. && python3 -B -m unittest test_gate test_matched && python3 -B qualification.py data/ledger.json)
(cd ../scope && python3 -B graph_check.py)
```

These checks compare four derived method files with their pinned inputs, recompute aggregate estimates, verify the reserve arithmetic, test repeated-event handling, check the two graph digests and inspect the empty qualification ledger. The route test executes the original probe on both pinned versions in a temporary copy. It compares digests for each complete ordered output of question witnesses and link trials. The separate scope check verifies earlier arithmetic. Neither runs an investigation. Successful recomputation cannot establish that a particular answer is true.

## Restricted replication

Only a custodian with all the original archives can check the individual submissions. Keep the material separate from graph authors and future investigators. Work on protected local files with no network. Set the variables below to the current restricted archive, opening archive, six prior reference archives in order, and the original intake index. The original file-order test needs original timestamps. The replay reconstructs from the frozen nominations, both final panels and the separate role submissions, using a fresh temporary directory. It compares all expected receipts, private records and published totals byte for byte. It does not ask the same model to recreate its choices.

```sh
set -- "$opening" "$reserve" "$elicitation" "$scope" "$emergence" "$discovery" "$boundaries"
python3 -B preflight.py "$current"
python3 -B audit11.py verify "$current" "$@"
python3 -B selection11.py verify "$current"
node recount11.mjs "$current" data check
node reconcile.mjs "$current" data "$reserve" "$elicitation" "$scope" "$emergence" "$discovery" "$boundaries"
python3 -B replay11.py all "$current" "$@" "$index"
```

The two JavaScript checks independently tally reference outcomes and reconcile the retained archive with earlier decisions. Original file times and local hashes cannot demonstrate external custody or process isolation. The [exporter](export11.py) copies only named sources, aggregate results and known prior dependencies. It checks for private text before creating the archive. Keep all reviewer notes, questions, answers and original evidence outside the package.

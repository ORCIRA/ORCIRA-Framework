# Checkpoint 08 | Question discovery

Start with [the results](RESULTS.md). [Registration](REGISTER.md) and [measures](MEASURES.md) describe how the scope was fixed before the evidence arrived. [Parallel obligations](PARALLEL.md) is a separate graph check. [Matched scoring](../MATCHED.md) is prospective. Neither a reference reader nor a question planner performed the qualification trial.

## Reproduce the shared checks

Use Python 3.11 or later and Node.js 24. In the archive the directory below is `methods/examples/investigations/qualification3000/discovery`. At the archive root first run `shasum -a 256 -c MANIFEST.sha256`. From this directory run

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_discovery
python3 -B public8.py
python3 -B detail8.py
python3 -B screen8.py
node parallel.mjs check
(cd .. && python3 -B -m unittest test_gate test_matched)
(cd ../scope && python3 -B graph_check.py)
```

[The paired study totals](data/discovery.json) separate planning before and after evidence from [recognition](data/timing.json). [Opening counts](data/counts.json) feed [the paired and subgroup estimates](data/estimates.json). [Review totals](data/summary.json), [reviewer agreement](data/detail.json), [independent recount](data/recount.json) and [the reserve comparison](data/carry.json) report the selection losses. [Parallel checks](data/parallel.json) use the unchanged candidate and synthetic declarations. Older checkpoints are included for their pinned calculations and context. The archive does not include every historical dependency, any participant submissions, or the trial material.

## Private reproduction

An authorized custodian also needs each original local archive. Keep all paths outside the shared package. Verify each archive against the previously saved manifest. Pass the checkpoint 08, 03, 04, 05, 06 and 07 archives in that order. The separate screening archive supplies the two supplemental review folders in `$screen`. The source index is the private intake-local directory. Use a fresh, access-controlled destination.

```sh
python3 -B decision8.py check "$wave8" "$first" "$wave4" "$wave5" "$wave6" "$wave7"
python3 -B reserve8.py check "$wave8" "$first" "$wave4" "$wave5" "$wave6" "$wave7"
python3 -B detail8.py check "$wave8"
python3 -B screen8.py check "$screen" "$wave8" "$first" "$wave4" "$wave5" "$wave6" "$wave7"
node recount8.mjs "$wave8" data check
PYTHONHASHSEED=197 python3 -B replay8.py "$wave8" "$first" "$wave4" "$wave5" "$wave6" "$wave7" "$index" "$fresh"
```

The replay rebuilds role views from original submissions, checks keys, exclusions, overlaps and aggregate totals, compares an independent JavaScript calculation and verifies byte identity. It cannot reproduce a judgment from a hash. The local receipts do not attest independent time, model isolation, source ownership, correctness of a key, or the absence of overlooked relationships. Reserve cases are simulations. No participant saw a live system or performed response actions. Humans are reserved for the final evaluation.

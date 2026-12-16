# Checkpoint 14 verification

[Results](RESULTS.md) · [Registered study](REGISTER.md) · [Reopening check](BOUNDARY.md) · [Previous results](../separation/RESULTS.md)

## Aggregate checks

Use Python 3.11 or later and Node 24. In the extracted directory run

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/examples/investigations/qualification3000/families
sh verify.sh
```

The same shell script works in this directory in the framework. The aggregate checks reconcile the selection, sample sizes and totals. The regressions cover protected areas, uncertain classifications, changes of proof, conflicting evidence, expired observations, matched controls, review disagreements, duplicate aliases and the zero-attempt ledger. The earlier suites also replay the structural graph checks. No record is admitted by a passing test.

## Restricted replay

The study uses role-separated local files. This is procedural separation on one machine. Keep material and assignments within the original offline research area. To reproduce, supply the restricted archives in their historical order and the framework containing the 30 required historical inputs. The unpacked methods directory is sufficient for the code. Run against the originals to preserve chronology.

```sh
python3 -B release14.py verify "$framework" "$study14" "$separation13" "$observations13" \
  "$stage" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8" "$wave9" "$wave11" "$wave12"
```

This checks the historical file digests and creates a temporary mirror. It reconstructs all assignments and outcomes from the original submitted files and opening receipts. It compares the tree against the [restricted manifest commitment](data/replay.json) and the three public summaries. A timestamp check and a hash cannot attest independent custody. An exact replay preserves the human-readable judgments as submitted. It cannot validate their truth. For a new methods export use the same arguments with `export "$fresh_directory" "$fresh_zip"` in place of `verify "$framework"` from the original framework tree.

## Continued intake

Start from the restricted `reviewed.json` and `pool.json`. The aligned gap and reopening record is in `conditions.json`. Keep the two original statuses for exclusion and reopening distinct in the history. Preserve previous review links, all repeated or unresolved sources, the retained summaries, control fingerprints, the original and revised keys, the 43 opening records requiring attention, all family restrictions and all earlier refusals. Preserve protected subjects even if another instrument gives a favorable result. No trial release until the [registered conditions](../PROTOCOL.md) are met.

Run `python3 -B close14.py check "$study14/reviewed.json" "$proposed_packet"` on a full, previously parsed private packet. Collisions with archived identifiers, bodies, records or evidence patterns require a hold. A clean result only indicates that exact checks did not match. Manually review common origins, templates, controls, both historical and new evidence, family collisions, source boundaries, permissions and reference sufficiency separately. Use the [eligibility checks](../origins/ADMISSION.md) before any admission.

The initial historical comparison in `links14.py` stopped at a size assertion. Its attempted range of 793 through 892 overlapped the preceding wave. The original is retained solely for the audit. Use `linkage14.py`, which starts at 893 and rejects an overlap before insertion. No records or ratings were issued using the failed range.

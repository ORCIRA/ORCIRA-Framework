# Checkpoint 16 verification

[Results](RESULTS.md) · [Isolated evidence](PROTOCOL.md) · [Active comparison](OVERLAP.md) · [Subsets](SUBSETS.md) · [Timelines](CONTEXT.md) · [Previous register](../distinction/RESULTS.md)

## Public checks

Use Python 3.11 or later and Node.js 24. From an extracted methods package run

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/examples/investigations/qualification3000/reconciliation
sh verify.sh
```

In the source tree run the last command here. It verifies the hash lists, aggregate accounting, reader format and safeguards, then earlier tests including both Core definitions. These checks cannot reproduce anyone's judgment without the private data.

## Restricted checks

Use the original offline research directories. Preserve submission timestamps. Never transfer raw material into a public checkout.

```sh
python3 -B release16.py verify "$framework" "$study16" "$study15" "$study14" "$separation13" "$observations13" \
  "$stage" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8" "$wave9" "$wave11" "$wave12"
```

The verifier copies allowlisted methods and 30 pinned historical inputs to temporary storage. It runs the two previous reconstructions and rebuilds the current roles using only archived submissions and earlier pinned inputs. It checks the whole [restricted inventory](data/replay.json), the input order as recorded by local file times and all new results. Digests and timestamps are local records. External custody remains outstanding. In the framework repository replace `verify "$framework"` with `export "$fresh_directory" "$fresh_zip"` for a methods-only export.

## Continue screening

The new private index is `updated.json`. Keep the full historical index, `trace.json`, `links.json`, `references.json`, `projections.json`, `histories.json` and the smaller `provisional.json`. The evidence commitments distinguish historical identities when local labels recur. The warning list tracks source and subject concerns. The independent evidence review register records all referrals and disputes separately. Include both before any admission decision. The historical roster is immutable.

```sh
python3 -B cross16.py check "$study16/updated.json" "$validated_private_proposal"
```

This screens exact collisions only. Follow the [source and origin requirements](../distinction/ADMISSION.md), including all previous exclusions, the [opening restrictions](../enrollment/DESIGN.md) and the [study registration](../PROTOCOL.md). Keep all 100 opening simulations sealed to investigators. No qualification run is authorized by these results.

# Checkpoint 15 verification

[Study results](RESULTS.md) · [Prospective study design](STUDY.md) · [Admission supplement](ADMISSION.md) · [Prior register](../families/RESULTS.md)

## Public checks

Run with Python 3.11 or newer and Node.js 24. From an extracted package

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/examples/investigations/qualification3000/distinction
sh verify.sh
```

In the framework source run the last command in this directory. This checks public calculations, the controlled comparisons, eligibility and previous graph tests. The tests include deliberately conflicting aliases, repeated causes, changes to registry history and missing evidence. Constructed roster entries are artificial test inputs. They do not enter participant rosters or performance measures. The graph checks are structural. Public code cannot reproduce independent judgments from aggregate counts.

## Restricted checks

To reproduce the review use the restricted inputs and the original timestamps in the offline research area. Do not put source evidence or transcripts in a public checkout. The study directory is separate from its predecessor. The nine earlier inputs are needed in this order.

```sh
python3 -B release15.py verify "$framework" "$study15" "$study14" "$separation13" "$observations13" \
  "$stage" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8" "$wave9" "$wave11" "$wave12"
```

The verifier checks the 30 historical dependencies against the earlier inventory. It uses a temporary mirror with the pinned methods, reproduces the preceding study, regenerates each packet, copies only role submissions and the opening receipts, recomputes the outcomes and compares the entire tree with the [restricted manifest commitment](data/replay.json). Local timestamp order is evidence of sequencing. Independent custody requires separate verification. Run the same command from the original framework with `export "$fresh_directory" "$fresh_zip"` in place of `verify "$framework"` to export a new methods archive.

## Continue intake

The authoritative private index is `final.json`. Run `python3 -B final15.py check "$study15/final.json" "$proposed_packet"` on a previously validated private submission to screen for exact collisions. The preceding `reviewed.json` and `pool.json` preserve the balance before [supplementary review](CONTRAST.md). Keep `provisional.json`, the prior register, both waves of `conditions.json`, all original keys and previous exclusions beside it. The pool prefixes identify the wave of origin. A decision key is local to a wave. The cumulative packet identity is the evidence commitment. Read historical and current warnings together, including earlier reopenings and new warnings that touch prior exclusions. No pending or rejected record can re-enter through a new code. Screening controls and development contrasts are ineligible for every stage.

Compare all active and inactive records, including their earlier versions. Never truncate comparison to ranked leads. Archive the blind semantic review independently of exact signatures. A source, cause or event issue travels with every linked record. Keep family membership separate from common graph questions, and require both checks. Preserve a clear distinction between a record surviving these checks and the source and custody evidence required for [trial admission](ADMISSION.md).

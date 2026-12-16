# Historical service reports | Investigations 76–100

[Findings and decisions](RESULTS.md) · [Study design](PROTOCOL.md) · [Source inventory](SOURCES.md) · [Measures and definitions](../../qualification11/SOURCES.md) · [Earlier 75](../custody/RESULTS.md)

## Sample

We screened 30 primary reports linked from the [AWS post-event index](https://aws.amazon.com/premiumsupport/technology/pes/) and [CollectSEA](https://collectsea.com/dataset). We excluded a possible overlap with an earlier event and a report without a reliable extraction. An independent reader compared 28 initial abstracts with 325 prior case descriptions. Three were excluded because they did not distinguish a specific failure or recovery step clearly enough or overlapped a different mechanism. Of the remaining 25, 15 came from AWS and ten from eight other operators. Reported cause, time, scope and affected units may have been revised by the operators. The sample tests the historical records available here. It does not estimate SOC prevalence or establish independent telemetry.

Five writers created short anonymous descriptions with paragraph references to local copies of the 25 public reports. A separate reader per group compared the paraphrases with the cited material, revising 44 of 125 items. Independent writers and readers prepared and checked the questions. Excerpts from one report share a source. Reference dates help identify the episode. They do not provide an incident timestamp. The private study archive preserves primary material, source references, decisions, keys, plan mapping and assignment logs. Never publish its contents.

The limits of the earlier [archive protocol](../archive/PROTOCOL.md) apply. The agent roles use separate contexts within one model family. A published postmortem could be familiar from training. Each case has one observation per condition. The uncertainty analysis resamples cases and groups of five, without correcting for all possible shared operators or reporting conventions.

## Verify

Run `sh verify.sh` for local tests of public results. Use `sh verify.sh /absolute/path/to/core-reliability` with the private study tree to verify source digests, receipts, score replay, independent reads, observed graph coverage and progressive enrollment against the previous panels. No network is required for replay. Raw documents and investigator decisions are excluded from these public materials.

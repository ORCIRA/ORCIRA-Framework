# ORCIRA Core | free-question study and provisional reserve

[Checkpoint findings](RESULTS.md) · [Qualification protocol](../PROTOCOL.md) · [Registration 04](REGISTER.md) · [Metrics](MEASURES.md) · [Timing exception](CUSTODY.md)

The experiment here is a reference preparation study. It has no scored Core arm. It does not demonstrate that the graph meets the 90% discovery goal or any other qualification threshold. No one received live access or external operational instructions. The graph, original trial ledgers and prior frozen artifacts are unchanged. Draft.12 predates the full reserve. Human validation is deferred.

## Source, independence and blinding

The entire new source is original, fictional material prepared in eight separate commissioning groups, restricted to this offline research. Every alert, record and revision is simulated. No source attribution or permission to release an underlying real incident is inferred. No previous catalog provided any alert text or factual key. The previously frozen historical name screens are used only to exclude overlap. Keep the preliminary and final populations separate. The [primary screen](../reserve/SCREEN.md), [secondary screen](../reserve/SECOND.md) and [missing-value correction](../reserve/MISSING.md) identify the historical inputs and licenses. Maintain the noncommercial restriction on the secondary register. Do not export the source archives, human or organization identifiers, agent assignments, question lists, evidence or answers.

Thirty-four fresh agent contexts used Extra High reasoning when selected. Eight authors supplied the alerts and later returned to create the packets. Eight planners saw the alert alone. Eight readers saw proposed questions and committed a timing judgment before seeing evidence. Four mappers compared question wording. Two reviewers checked earlier exposure and case reuse. Four adjudicators evaluated conflicting reference readings. Each alert was assigned twice within each paired review. A role directory and separate context are procedural barriers. They do not establish independent model lineages, prevent shared prior training or replace controlled human review. Hashes verify saved content. They do not authenticate a person or supply a trusted external timestamp.

The 64 slots, including every exclusion, have a private register. Before an alert can receive any trial credit, complete the 500-case reserve, reconcile all future intake against every previous slot, verify rights and assignments, freeze the evaluator and matched conditions, and bind the actual participants, evidence releases, timings and graph versions. An excluded record must never become an easy replacement. Only the final reserve may use this source. The 100 initial simulations are a separate cohort.

## Public verification

Run with Python 3.11 or later in this folder. The conditions in the original method files and later replay utilities are pinned in separate manifests. The withheld record archive is unnecessary for the count checks.

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_study
python3 -B public.py
python3 -B diagnostics.py
```

[Counts](data/counts.json) include pooled denominators and eight anonymous author groups. Each planner receives one opportunity per reference issue. A match requires both mappers to identify the same nonzero question index. The liberal sensitivity counts either mapper. The complete-list unit is an alert and planner pair. Recognition uses a different pair of readers. The unit of resampling is a whole author group. [Estimates](data/estimates.json) include equal-case and equal-block means, omit-one ranges and paired resampling. The omission audit is a follow-up classification of existing flags and does not change eligibility. Unmeasured fields cannot pass. See the [methods crosswalk](../../qualification11/SOURCES.md) for operational source validation, custody and elapsed time limits.

## Restricted replay

The authorized custodian needs the full repository and four protected directories. Set STUDY to the new sealed directory, FIRST to the original 120-proposal archive, PRIOR to the previous final reserve archive, and INDEX to the prior CA and WA name-screen inputs. Set FRESH to an absent directory under a protected parent. Node 24 and Python 3.11 or later are used. The supplied conditions and responses remain frozen on replay. No model is rerun.

```sh
set -eu
umask 077
(cd "$FIRST" && shasum -a 256 -c PRIVATE.sha256)
(cd "$PRIOR" && shasum -a 256 -c PRIVATE.sha256)
(cd "$STUDY" && shasum -a 256 -c PRIVATE.sha256)
python3 -B replay.py "$STUDY" "$FIRST" "$PRIOR" "$INDEX" "$FRESH"
```

The replay regenerates the role projections, verifies the opening commitment, compares saved decisions and reconstructs all public totals. The original Q4 strings are reconstructed from the saved pre-evidence array and the later version is retained. The supplemental opening fingerprint for the evidence readers was taken after their local commitments, while some were already reviewing exhibits. The first attempt loaded the prior checkpoint's equally named verifier. The replay and package scripts now select this directory first. Two subsequent fresh runs reproduced the same decisions. No case, label or score was changed to fix the import.

The [JavaScript recount](recount.mjs) separately parses the source texts, plans, mapping indices and reader decisions. It checks the primary free and recognition denominators, subgroup totals, verdicts and support. It is a second implementation of that arithmetic by the same project, with no external certification. It does not provide a second independent implementation of the graph or a separate evaluation of the truth of each statement.

## What remains withheld

The package contains the aggregate evidence for the result, protocol, anonymized group totals, redacted commitments, source code and synthetic unit tests. The source archives and case dossiers must stay outside the repository. The full replay requires authorized private storage. A reviewer with the public package can validate arithmetic, inspect the rules and challenge the assumptions. They cannot verify every hidden judgment from public counts.

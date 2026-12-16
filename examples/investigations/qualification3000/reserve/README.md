# ORCIRA Core | final reserve intake

See [Results](RESULTS.md) for the decision and [the preregistered protocol](../PROTOCOL.md) for the 3,000-case goal. These scripts assess whether defensible, distinct cases can be prepared. They leave the qualification ledger unchanged. No human subjects, operational activity or deployment are involved.

## Evidence and rights

* [Initial screen](SCREEN.md) fixes the [Incident Details edition](https://github.com/Incident-Details/incident-details-data/tree/d7d26bfc189a3492539e2e078040243487738d2b), [Public Suffix List](https://publicsuffix.org/list/), earlier disclosure registers and [VERIS Community Database](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad) comparisons. Incident Details is credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Record-level paths and origin attributions stay with the restricted intake. VERIS Community Database contributors are credited for the earlier overlap check under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No linked articles are reproduced or treated as licensed evidence. Aggregate counts are derived here.
* [Secondary screen](SECOND.md) fixes the EuRepoC research team’s [Global Dataset of Cyber Incidents 1.3.2](https://zenodo.org/records/14965395). Aggregate matching only for noncommercial research under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). No underlying rows, scenario prompts, keys or redistribution rights from this source enter the proposed standard. The original counts were withdrawn after a [missing-value correction](MISSING.md). The [influence study](LINKAGE.md) identified the problem. The correction retains alternative valid names on the same record.
* [Origin screening](ANCHORS.md) assigns two independent contexts the same histories in separate orders. [Simulation rules](HOLDOUT.md) link at most one fictional exercise to an accepted premise. [Name checks](independent.md) compare invented names with all available register spellings. Underlying records and fictional exercises may never both receive credit. The evidence and revisions are wholly invented. No operating organization is being investigated.
* Keep all material from these two catalogs out of development and earlier stages while the final reserve is pending. The first 100 were prepared separately. Treat variants, alternative references and different reports on a common event as one family. Complete an additional cross-batch check before any final use.

## Recheck the redacted result

Use Python 3.11 or newer from this directory. The verifier recomputes cohort arithmetic, size histograms, mask counts, phase totals and agreement. The unit tests use inert synthetic examples. Neither can reconstruct withheld names or judge case truth.

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_reserve
python3 -B public.py
```

## Restricted replay

An authorized records custodian needs the original repository, the separately protected source snapshots, the earlier private register inputs, the 120 authored proposals and the frozen response folders. Use a fresh empty directory for replay. Set SRC to the private sources folder containing archive.tar.gz, suffix.dat, veris.tar.gz, global.csv and receiver.csv, IDX to the prior CA and WA inputs, FIRST to the sealed enrollment folder, VAULT to this intake's restricted directory, and RUN to the fresh destination. Never include these folders in a published archive.

```sh
set -eu
umask 077
python3 -B registry.py "$SRC" "$IDX" "$SRC/veris.tar.gz" "$FIRST" "$RUN/screen1"
python3 -B corroboration.py "$SRC" "$IDX" "$SRC/veris.tar.gz" "$FIRST" "$RUN/screen1" "$RUN/eu1"
python3 -B reconcile.py "$VAULT/eu1" "$RUN/eu1" "$RUN/normalized"
python3 -B sensitivity.py "$SRC" "$IDX" "$SRC/veris.tar.gz" "$FIRST" "$RUN/screen1" "$RUN/eu1" "$RUN/stress1"
python3 -B leverage.py "$RUN/stress1/opaque-inputs.json" "$RUN/impact.json"
ln -s "$SRC" "$RUN/sources"
python3 -B corrected.py "$RUN" "$IDX" "$FIRST" "$RUN/revised"
diff -qr "$VAULT/revised" "$RUN/revised"
python3 -B origins.py launch "$SRC" "$RUN/screen1" "$RUN"
for role in X1 X2
do
  cp "$VAULT/$role/decisions.txt" "$VAULT/$role/selected.txt" "$VAULT/$role/premises.txt" "$RUN/$role/"
done
python3 -B origins.py final "$SRC" "$RUN/screen1" "$RUN"
python3 -B assignments.py "$RUN"
for role in A B C
do
  cp "$VAULT/$role/cases.txt" "$VAULT/$role/skipped.txt" "$RUN/$role/"
done
python3 -B projections.py "$RUN" "$FIRST"
python3 -B identity.py "$RUN" "$IDX" "$FIRST"
for role in Y1 Y2 Z1 Z2
do
  for name in opening.txt locked review.txt
  do
    cp "$VAULT/$role/$name" "$RUN/$role/"
  done
done
for role in I1 I2
do
  cp "$VAULT/$role/decisions.txt" "$RUN/$role/"
done
python3 -B consensus.py "$RUN" "$FIRST"
cp "$VAULT/opening-lock.json" "$RUN/"
python3 -B disputes.py issue "$RUN"
for role in J1 J2
do
  for name in opening.txt locked rulings.txt
  do
    cp "$VAULT/$role/$name" "$RUN/$role/"
  done
done
python3 -B disputes.py final "$RUN"
python3 -B aggregate.py "$RUN" "$FIRST" "$RUN/redacted"
diff -qr data "$RUN/redacted"
```

The frozen first join emitted tied pairs in hash-dependent order. Reconciliation checks the original fingerprints, sorts those pairs, then compares every field and cluster. This preserves original artifacts. Replaying recorded decisions verifies their processing. It cannot reproduce independent judgments or establish ground truth. These are local SHA-256 receipts with no independent timestamping or access-control attestation.

[Independent adjudication](RULINGS.md) is kept separate. Each disputed objective receives two rulings with independently ordered masked options. The second analysis applies the correction checks again and retains all event holds. It cannot promote any record in the current round.

## Measures

Cohen’s kappa is the observed agreement minus the agreement expected from the two marginal distributions, divided by one minus that expectation. It is undefined for an expectation of one. Opening judgments are compared per proposed question. Verdicts and complete supporting evidence sets are compared per question and evidence state. A single unsupported or disputed material answer holds the whole simulation. Dropping each of three author groups in turn gives a descriptive range. It cannot characterize uncertainty in the wider incident population. Use the [FIRST and NIST crosswalk](../../qualification11/SOURCES.md) for the subsequent study. Source validation, operational durations, reconstruction, safety and comparative effectiveness remain unmeasured here.

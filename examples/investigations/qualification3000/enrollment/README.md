# ORCIRA | Preparing the first 100 investigations

[Results](RESULTS.md) · [Registration](DESIGN.md) · [Eligibility and progression](../PROTOCOL.md) · [Core objective](../../qualification11/GOAL.md)

Three separate things happen in this study. A proposal can pass reference review. It can then be assigned to a blind trial when all prerequisites are in place. The actual investigation may still fail. This checkpoint covers the first step.

## Access and provenance

This repository contains methods and checks. The original fictional investigation packets, records, keys and context-specific decisions are in a separate local research directory. No observed personal records or product access are required. The role instructions limit use to this study. They do not grant permission to publish the hidden evidence or keys. Case authors, initial readers, reference adjudicators, lineage reviewers and the final relationship reviewer used separate new contexts with Extra High effort. All share one model family. Working directories were assigned by role. This is procedural separation, with local file permissions separating the private archive from ordinary deliverables. It does not establish isolation between processes running as the same user.

The author group is also the subject-area group. A shared measurement convention and common model can induce dependence across groups. The reserve cannot support a representative estimate of SOC prevalence, claims of 100 independent real-world incidents or a human performance result. The public notices and historical calibration data have no intake credit here.

## What the code checks

1. [check.py](check.py) verifies structure, scope, chronology, minimum counts, referenced sources and two whole-source replacements. [intake.py](intake.py) commits the proposals and projects only the permitted fields. No author verdict, proposed opening label or mechanism description goes into the reader packet.
2. [reader.py](reader.py) records the opening judgment before the evidence step. [comparison.py](comparison.py) compares verdict, minimum citation sets, discoverability and ambiguity separately. A complete packet needs agreement across all questions and every phase. Independent readers see the proposed objectives because they are preparing the reference standard. An unguided investigator must never see that list.
3. [lineage.py](lineage.py) compares pairs in the new pool and against 187 earlier development examples. [phrases.py](phrases.py) measures sensitivity to numeric placeholders. The supplemental cue list was made after the initial screen. The original results are retained. The semantic reviewers see all summaries, with detailed evidence available for inspection. The comparison set covers named local panels and cannot exhaust outside training or every earlier artifact.
4. [adjudication.py](adjudication.py) masks the sources of conflicting reference decisions. [relationships.py](relationships.py) handles related scenarios as connected groups. [selection.py](selection.py) applies fixed hash ordering, takes one eligible representative per resolved cluster, selects up to 13 per topic and then fills remaining positions in order. No replacement is permitted after enrollment.
5. [aggregation.py](aggregation.py) recomputes the agreement table, Cohen's kappa and sensitivity. [verify.py](verify.py) checks the counts and conditional pooled success floors. The source table in the redacted package has one row per author and subject group. Within each of 10,000 resamples, sample eight groups with replacement and pool all linked assessments using seed 310017. Report the 250th and 9,750th ordered values. These descriptive ranges do not address common model bias, investigator performance or population generalization. No observations in this study can supply the FIRST operational task duration or source validation measures.

## Reproduction

Use Python 3.11 or later. From this directory run the controls, then check the arithmetic using the extracted checkpoint directory as the argument.

```sh
python3 -B -m unittest test_intake test_resolution
python3 -B verify.py /path/to/redacted-checkpoint
```

The full replay requires the local restricted directory, all earlier framework panels in their original locations and a fresh output directory. Keep this step separate from trial investigators. The replay reads stored assignments and ratings. It never executes the reviewers' working copies of code. For a custodian with those inputs, use the following commands.

```sh
(cd "$RESTRICTED" && shasum -a 256 -c PRIVATE.sha256)
PYTHONHASHSEED=1189 python3 -B internal.py "$RESTRICTED" /tmp/orcira-private-verification-1
PYTHONHASHSEED=8051 python3 -B internal.py "$RESTRICTED" /tmp/orcira-private-verification-2
diff -qr /tmp/orcira-private-verification-1 /tmp/orcira-private-verification-2
```

The original private export iterated one unordered set, producing different object field order on replay. The initial export and earlier selection source were retained. The correction sorts only those fields. The replay verifies the original hash, exact parsed content equality and deterministic bytes against the canonical copy. Other input changes invalidate the registration. The digests are local commitments without third-party signatures or timestamps.

## Before any investigator runs

Reserve the final 500 with separate providers, events, templates and families. Commit their keys without opening them to development. Draft.12 predates this reserve. Record that limitation in any later comparison. Complete role, source-rights, evidence and blinding review, build the five matched conditions and freeze their limits and scoring. Register cases only after verification. The earlier baseline and current candidate stay frozen while this work proceeds. Never expose this intake data to the investigator lanes.

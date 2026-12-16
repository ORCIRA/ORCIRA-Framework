# Checkpoint 10 | What changes when evidence changes?

Read the [report](RESULTS.md), [registered comparison](REGISTER.md), [secondary removal check](FURTHER.md) and [source notes](INVENTORY.md). The [Core objective](../../qualification11/GOAL.md) and [3,000 investigation protocol](../PROTOCOL.md) govern formal qualification. This package contains methods and aggregate results for local research. Only the referenced public materials and dependencies needed for this checkpoint are included. Earlier historical reports refer to their own separate packages.

## What the experimental reviewer compares

[Research profile 1](revision-profile.mjs) is derived from the immutable [draft.12 reviewer](../../v12/revisions.mjs) by [derive.py](derive.py). The only additions are the [proof comparison](snapshot.mjs) and the two basis hashes in returned recheck receipts. The function still calls the full snapshot and history checks. For each material conclusion it compares the scoped claim, expected inputs, report explanation, cited evidence, observations, assessments and their bound questions. An unchanged assessment identifier can refer to different content in successive snapshots. The comparison covers transitive references through the validated proof trail. Reordering object keys preserves the digest. The original snapshots remain required.

The version is confined to a separate module. To evaluate it offline, run the tests below on copies and use the existing independently preserved pins and notes. The experimental rule can require additional notes and exposes extra result fields. Preserve previous receipt versions as issued. Do not rewrite old snapshots. Repeating the original review uses the unmodified module. Do not open the reserve to choose a profile.

Limits include sensitivity to edits in rationale, recording time or attribution fields and to list order. A new note may reflect a wording change. Future work should measure this extra work before adoption. There is no new correction workflow for a standalone reinterpretation without a source withdrawal. The original revision contract still requires a withdrawal. The structural sweep checks the comparator against the frozen routing fixtures. It does not turn them into semantic evidence. No mechanism here proves the truth of a cited record or discovers an undeclared dependency.

## Public replay

Use Python 3.11 or later and Node.js 24 with standard libraries. From the extracted archive root run the following commands.

```sh
shasum -a 256 -c MANIFEST.sha256
cd methods/examples/investigations/qualification3000/proof
sh verify.sh
```

In a source checkout run the second command below from this directory after checking the registered inputs.

```sh
shasum -a 256 -c *.sha256
sh verify.sh
```

[Primary counts](data/results.json) expose the pair table, author blocks in concealed order, eligibility flow, uncertainty and one marginal transition table per method. Each transition shows full-file consensus or split, lead answer, two sorted proof votes and two sorted votes after the original removal. Codes y, n and u mean established, refuted and unresolved. The initial analysis file was hashed before the recovery phase, after proof assignment began. The [predefined outcomes](REGISTER.md) predate all new votes. The [file order checks](data/order.json) cover write order on the original host only. They cannot establish external timing or independent access.

The [supplement](data/removals.json) reports counts and a reconciliation for every possible one-record omission. Fields for unknown answers retain unresolved votes as agreement. In a split with an initially unknown finding, one unresolved vote means agreement by only one reader. Individual failures remain in the aggregate transition counts. A missing result prevents finalizing either table. All responses were present. The original secondary output was written before a console formatting error. Importing the missing print helper allowed the summary to display. The saved output matched the computation before and after that edit.

## Restricted replay

Only the research custodian with the separate held-record archives and permissions can re-create the item-level assignments. Do not request sealed trial material. Use the protected directory of this review as PROOF and the four input archive paths in chronological order as ROUND6 through ROUND9. All regenerated files are temporary. Never issue new assignments over existing folders.

```sh
python3 -B replay.py check "$PROOF" "$ROUND6" "$ROUND7" "$ROUND8" "$ROUND9"
node recount.mjs "$PROOF"
```

The first command checks every file against the original restricted manifest, then rebuilds the 116 private files from the 28 submitted vote files and earlier authorized inputs. It also checks both public result tables. The JavaScript recount uses the private sampling frame and raw assigned texts to identify the questions and evidence, verify scope and recalculate key counts. It does not consume the Python scoring tables as input judgments. Independent implementations check arithmetic. They do not authenticate a participant. The original ballots, keys and case descriptions remain outside this archive.

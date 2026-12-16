# ORCIRA Core 4.0.0-draft.12

**Development candidate, offline only.** The first comparison keeps the [draft.11](../v11/README.md) questions, entry points, edges and outcome guards. The change is how Core shows what still needs an answer, how a reviewer can detect omissions and how a revised finding can be checked against the original. [The 3,000-investigation protocol](../qualification3000/PROTOCOL.md) remains separate from these tests.

[Read the numerical results and unresolved issues](RESULTS.md).

## How it works

Suppose an analyst needs to know whether a message reached a mailbox. A search with no matching record answers one narrow question about the examined records. To rule out delivery the analyst must also show that the source covered that mailbox and the entire interval, and that the search was adequate. A coverage gap leaves delivery unresolved. The next investigator can see what to check when the missing record becomes available.

1. State the particular test, event, subject bindings and interval. Explain which alert or observation brought it into scope. An alert can open a question. Only evidence can support a finding.
2. Work on any eligible branch. Keep outstanding material questions separate from optional leads. Each finding carries the actual sources and the earlier assessments it depends on. A route by itself supplies no evidence.
3. Give a direct answer to each material question. Unknown needs the specific gap and a reopening condition. If the issue no longer applies, record the evidence, reason and independent review separately.
4. After a correction retain the previous snapshot. Link the affected answers to the next snapshot, including answers unchanged after review. Keep independent findings in place.

## Why change this version

| Counterexample | Competing explanation | Decision and regression |
|---|---|---|
| A reader inferred the intended verdict in 67 of 180 prior unguided opportunities. | The old reporting instructions permitted implicit answers. A missing edge is only one possibility. | Record a direct conclusion per scoped question. Verify omissions against a separate commitment even if both visible lists shrink. |
| An empty search could be misread as proof nothing happened. | Sometimes the assignment only asks about the record. | Activate one of 14 existing links only when occurrence itself is material. Exercise both branches and unresolved answers across all seven primary questions. |
| Some menus offered 22 groups. | A different ranking may hide a useful link. | Offer three optional groups initially, preserve access to all and retain original order. Compare the optional ranking on 103 historical selections. |
| A revision may change an exhibit while leaving the conclusion intact. | The later claim may be independent and connected only by chronology. | Project withdrawals through explicit proof. Test sequential and joint corrections, joined evidence, separate findings and renamed copies. |
| Counting the same item in multiple exports can imitate corroboration. | Distinct record names may be valid independent sources. | Try shared origin labels, different labels with different bytes, and different labels over the same bytes. A separate review of actual source independence is still necessary. |

## Integration and trust

* [author.py](author.py) compiles [the definition](shared/core.definition.json) and [the catalog](shared/core.catalog.json) from a pinned parent. New exchanges use the new digest. Keep older exchanges with their original receiver. Migration requires reviewing the original evidence and expressly scoping the new findings. Never rewrite a historical digest or fabricate an answer.
* [findings.mjs](findings.mjs) provides `signalGuide()`, `questionsDue(manifest)` and `reviewFindings(input,expected)`. The 24 issue types offer common groupings. The caller may name any of the 532 questions. A narrow record query uses `question`. Use `occurrence` for the broader event test. The latter adds the matching validation or exclusion question from the actual assessment. The initial list contains declared triggers. Follow-up checks appear in the review result. Use `missing` for outstanding work and `occurrences` to see whether further evidence is needed. The initial list is unconstrained by the size of the navigation menu.
* [focus.mjs](focus.mjs) exposes `choices(record, plan, assessmentId, context, rank=false)`. Preserve `other` and display the outstanding findings alongside `first`. The experimental scorer uses vocabulary overlap. It does not interpret negation or choose an action.
* [revisions.mjs](revisions.mjs) checks a change between complete snapshots. Preserve both exports, notes and external commitments. Entry IDs are local to a snapshot. Use the full digest and entry ID together. [Examples](trial/examples.mjs) and [revision fixtures](trial/revision-fixtures.mjs) demonstrate the shape with artificial evidence. This first comparison covers explicit dependencies. An omitted real-world dependency still needs independent review.
* A trusted custodian must supply the expected manifest digest and review plan independently and check the exhibit hashes against permitted source bytes. Keep the key and the required number of objectives hidden during unguided work. The candidate can surface only the triggers the investigator has actually identified. Use a separate blinded key after submission to detect missing triggers. The codes in these examples are synthetic. Two different hashes do not establish independent origin. The software cannot authenticate a reviewer, verify prose, establish true scope or decide if an exclusion is justified. An `accounted` result only establishes that the declared obligations passed the implemented checks.

## Reproduce locally

Use Node.js 24 and Python 3.11 or later. Run from this directory with a fresh destination. The package includes the needed framework sources. No live connection is required.

```sh
sh reproduce.sh /tmp/orcira-checkpoint-02
```

[The test plan](trial/PLAN.md) and [the overlap plan](trial/OVERLAP.md) have local digests. They establish version consistency. The runner verifies the frozen study digest, stages the old tests and calibration scripts with the candidate imports in a temporary copy, rebuilds the original pilot, reconstructs proof from commands, checks the candidate and recounts the saved overlap flags. The older study and source files stay unchanged. Hashes are local checks, without an independent timestamp.

To repeat the linkage from scratch, supply the two original restricted index snapshots and the pinned VCDB archive locally. Use a fresh file for the regenerated flags. The public replay includes the de-identified flags only. The index snapshots and archive stay outside the package.

```sh
python3 -B trial/overlap.py /path/to/indexes /path/to/VCDB.tar.gz /tmp/rechecked-flags.json
cmp trial/flags.json /tmp/rechecked-flags.json
```

See the [source register and methods](../qualification11/SOURCES.md), [intake rules](../qualification3000/SOURCE-PLAN.md) and [calibration data terms](../qualification3000/data/CDLA-Permissive-2.0.txt). VCDB-derived flags and statistics adapt the [VERIS Community Database contributors' snapshot](https://github.com/vz-risk/VCDB/tree/2c5d47e91c646725835bc9f7bec5b810627561ad) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This work involves no business policy, product integration, automated response, case administration or human trial.

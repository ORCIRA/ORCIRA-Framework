# ORCIRA Core | Investigations 151–175

[Decisions](RESULTS.md) · [Protocol](PROTOCOL.md) · [Previous budget study](../retrieval/EVIDENCE.md) · [Draft.15](../../v15/README.md)

Every case starts with an alert. The investigator locks the opening questions and a second plan. Source labels are then revealed. Investigators select their first two records together and decide separately on each further request. Once they stop or exhaust the available material, they state any newly apparent questions and commit their findings. Withheld records are then released and only changes may be submitted. One case per five has two successive corrections.

Investigators see neither authored answers nor future exhibits. Reviewers receive anonymized exports and contemporaneous evidence. Reports based on all available records have a single review at that stage. A stop with unopened records receives a separate review confined to the approved subset. This prevents crediting an earlier report for information obtained later. A reader of a partial report sees at most one version of that case.

## Verify

Use `python3 -B -m unittest test_stop test_time_scope test_results` here and `sh ../../v15/verify.sh` to check the frozen graph and its receiver. These checks use Python 3 and Node.js 24. On the authorized local archives run the following from this directory.

```sh
sh verify.sh "$stopping" "$retrieval" "$expansion" "$premises/intake" "$reconciliation"
```

Replay verifies evidence ordering, the two plan locks, individual requests and stops, prior submissions, corrections, exports, independent reviews and aggregate figures. The [failure totals](data/failures.json) include the receipt for the private, position-level register. The source data, per-case submissions, identities, reference answers, individual decisions and trial folders must remain private. A local replay offers no external proof of source quality or custody.

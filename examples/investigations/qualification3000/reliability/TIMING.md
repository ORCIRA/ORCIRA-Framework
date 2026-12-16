# Earlier deadline or earlier event?

A report says one component had recovered by 11 and another by noon. Both of these histories satisfy the same description.

| Example | First component | Second component | Actual order |
|---|---:|---:|---|
| 1 | 10:30 | 11:40 | First component earlier |
| 2 | 10:30 | 10:10 | Second component earlier |

An investigator can establish that 11 precedes noon. The two upper bounds alone leave actual recovery order unresolved. If a lower bound for the second event is later than the upper bound for the first, the order follows. Bounds that meet can allow a tie. A reliable explicit sequence in the record can also establish what the source reported.

## Why it matters here

In the last 25 investigations, a retrospective described a primary recovery and a window for processing queued work. The condensed exhibit retained two upper bounds and lost the lower bound for the queued work. The required wording allowed readers to confuse the reported milestones with strict event order. Preserve that ambiguity as a study limitation. Do not use information outside the exhibit to score investigators.

**Keep the existing order rule.** Preserve both time bounds and the affected component in the question and in any handoff. Use the statement test for what the author reported. Only assert strict order when supported. If timing stays unknown, specify which missing observation could settle it.

The [regression checks](timing.test.mjs) demonstrate both possible orders, a shared boundary and a wrong-component observation against the unmodified draft.15 receiver. No new graph node or required sequence is justified by this example.

The [operator’s original retrospective](https://aws.amazon.com/message/061323/) specifies an interval for backlog processing. The shortened account left only its upper end. The locked reviewers accepted the reported milestones, whereas a fresh reader given only the proposition and the four exhibits found the order ambiguous. Investigation 76 is therefore included among the four review holds. Primary scores were preserved.

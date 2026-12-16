# Review the paused ORCIRA Core study

Snapshot of 16 December 2026. The investigation run is paused. Review the existing research only. Leave the graph, records, scoring, case order and reserve unchanged.

## What can another analyst verify?

ORCIRA aims to let independent analysts follow one versioned graph, reach defensible answers and reconstruct how those answers changed. Investigations may branch, run in parallel and revisit a question. Vendor integrations, business rules, response actions and case management sit outside Core.

| Work | State | Public evidence |
| --- | --- | --- |
| Original 100 development simulations | Draft.11 and draft.12 finished. Counted separately from qualification. | [Four 25-case reports](README.md#first-100-simulations--draft11-and-draft12) and [comparison](field/RESULTS.md) |
| Registered 1–100 | Historical reports comparing draft.15 and draft.11. Four flags retained. | [Historical results](reliability/RESULTS.md) |
| Registered 101–225 | 125 completed simulations comparing draft.17, draft.11, both guided versions and neutral. | [Conclusions](series/225/RESULTS.md), [matched tables](series/225/TABLES.md), [cumulative ledger](series/225/data/enrollment.json) |
| Registered 226–250 | All five conditions returned reports. Reviewers finished 226–240. Independent reviews for 241–250 and final scoring are pending. | [Frozen plan](series/250/PLAN.md) and [registration digest](series/250/registration.sha256) only. Status comes from the local logs. |
| Final reserve | 0 of 500 committed. No graph has qualified. | [Counting rules](GATE.md) |

The last finalized total is **225 unique events**. The next 25 have been attempted and reported, with 15 reviewed. Do not add the pending batch to the locked scores. Corrections, repeated reports, comparison conditions and development exercises earn no additional events. A later run needs the original private records and the existing registration. Do not replace or regenerate cases.

## Suggested review

1. Read the [goal](../qualification11/GOAL.md), [field amendment](field/PROTOCOL.md), [matched design](series/README.md) and [measurement definitions](../qualification11/SOURCES.md). Separate numerical targets from external standards.
2. Inspect [draft.17](../v17/README.md), its [definition](../v17/shared/core.definition.json) and [baseline](../v11/README.md). Check whether a permitted route asks the right question, whether the answer requires adequate evidence and whether another analyst can replay corrections. Separate generated checks from [observed use](series/225/data/routes.json).
3. Compare the unguided Core condition with neutral and guided work on the same events. Check omissions, complete cases, unknowns, extra claims, effort, paired uncertainty and possible effects of selection, repeated assignments or one model family.
4. Give the strongest evidence for and against changing Core. For each recommendation, identify a specific question, connection, instruction or scoring rule, a counterexample and a test that could disprove the recommendation. Include any reason to keep the existing design. Distinguish a graph problem from a reporting or evaluation problem.

## Public checks

From the Framework root with Node 24 and Python 3.11 or newer, run the following in a clean checkout with Python assertions enabled.

```sh
npm run check:research
sh examples/investigations/v17/verify.sh
python3 -B scripts/build_current_review.py --check
```

The first command checks public aggregates through 225, the original comparison tests and a standalone scope example. The question-path test begins with a finalized 250 and is skipped at 225. The second command checks the graph and its scope controls. The last checks the source package. For the broader repository checks, follow [CONTRIBUTING.md](../../../CONTRIBUTING.md) in a full-history checkout.

The public files include retired synthetic development fixtures. Never use exposed examples as fresh blind evidence. The current study keeps assignments, source exhibits, expected answers, individual submissions and reviewer files in separate restricted archives. The repository supports a review of counts, code and design. A full independent regrade requires the restricted evidence. No performance claim for humans, certification or deployment follows from this snapshot.

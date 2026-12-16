# ORCIRA Core draft.16 • What does the report establish?

A notice says service has recovered. That establishes the wording of the notice. It leaves two different questions open. Did the service recover for this population? What explains the change? Either can stay unknown. There is no requirement to finish one branch before checking another.

**Research candidate.** [Replay design](trial/PROTOCOL.md) · [Replay findings](trial/RESULTS.md) · [Original observations](../qualification3000/reliability/data/continuity.json). No change to earlier drafts, enrollment or public deployments.

## Five optional connections

The first 100 historical investigations repeatedly put these tests after a confirmed statement. The counts below measure how many draft.15 investigations included that pairing. A case can have several. They show where a shortcut might help. They cannot prove the connection is appropriate for a particular event.

| Next question | Prior events | Why a separate answer matters |
|---|---:|---|
| How many distinct entities? | 43 | Five records may describe one person. Name the unit and the identity rule. |
| Did this service metric change? | 43 | New requests may succeed while an old queue is still delayed. Use comparable measures for a bounded population. |
| Did this factor contribute? | 37 | Two simultaneous changes can have a common cause. Test evidence that distinguishes explanations. |
| Which event came first? | 35 | Two different “by” times leave the actual order uncertain. Retain the limits on both events. |
| Did every qualifying member meet the condition? | 23 | One verified exception can disprove a universal claim. A partial list cannot establish it. |

Only a yes to “does the source state this?” exposes these links. Each needs its own reason for following it and separately scoped evidence. Existing entry points still work when there is no report or the statement is uncertain. An observation within the same document can support a separate answer if it actually meets that test. A distinct publisher is never required by these links.

## What changed

The [authoring file](author.py) adds five links to the same 533 questions. During the replay the desk also carried forward the investigator's questions, reminded them to state material unknowns and their resolution conditions, and displayed findings affected by revisions. This bundled experiment cannot isolate the effect of any single feature. The first unguided plan precedes those prompts.

Preserve each prior record against its original graph. To revisit a report, start a separate draft.16 history, check the subject and interval again, and record the evidence for the new claim. Never turn the earlier quotation into a new answer by changing its version label.

## Verification boundary

Run `sh verify.sh` here with Node.js 24 and Python 3.11 or later. [Structural checks](structure.json) cover every question and transition. [Scope checks](scope.json) alter bindings, times, references and dependencies. These checks test the paths and records. They cannot establish whether an actual reported fact is true.

[Counterexamples](leads.test.mjs) exercise yes, no and unknown on all five links. The checker rejects a missing link, changed subject, changed time and missing statement. It rejects replacing the observed facts with a quotation on count, order and universal claims. **On service effect and contribution this substitution still passes the frozen receiver.** Both lack a dedicated observation check. Treat these two outputs as requiring evidence review even when the record passes. The replay uses independent reading of reports, without relying on receiver acceptance.

# Can two investigators reproduce the same findings?

The [current investigation draft](shared/core.definition.json) is **4.0.0-draft.4**. It has 607 questions and 1,922 answer-dependent transitions. It preserves the public dataset, the live Lab pin and the [original twenty cases](../v4/README.md). Each investigation selects its own visits from one Core. There are no Vendor, Business or case-specific branches in the compiler.

## What changed and why

| Source | Lead | Outcomes | Reason |
|---|---|---|---|
| Q6 | approval | yes | A request can have a ticket without an upload or a technical hypothesis. Check only that ticket’s scope. |
| Q5, read, received | inventory | each | A separately identified roster or manifest needs accounting even when a sampled item is unresolved. Reuse the same population assessment. |
| inventory, operator | sufficiency | each | A fixed evidence requirement can fail while the event stays unknown. A supported negative can count as a known disposition. |
| service-effect | contribution | yes | A measured change and a named candidate warrant testing a cause. Aggregate timing alone cannot attribute an effect to one client. |
| sufficiency, contribution | handoff | each | Preserve unresolved findings with the evidence and limits for every parallel lead. |
| Q85, Q86 | reconciled | yes | Validating a source does not finish the event assessment. Check request handling or file presence against the evidence. |
| commit | history | each | A rejected operation and a later object change can both be real. Check for reversal, a separate operation or a different copy. |

These twelve directed pairs add 28 guarded transitions. Every lead is optional and requires its own evidence. The new questions are **sufficiency** and **contribution**. The existing **history** question now makes a bounded inference explicit. If an object is present and later absent, an enforced rule says only deletion can explain that change, and complete observations exclude deletion outside a gap, at least one deletion occurred inside it. No precise time, count or caller follows. Without the rule, consider the alternatives.

No new first-event, reversal, duplicate-source or specific-vendor question was needed. An established timestamp can bound a stage check. An uncertain clock or a missing predecessor cannot establish a strict order. Distinguish two specified acceptances from the first ever observed in an entire system. A separately recorded restoring commit handles a reversal. Independent origins matter more than the number of display panels.

## How to read the trial

The [results](results.json) include the count of reader answers, linked visits, reviewed findings and the original twenty-case replay. All incidents are fictional. Two AI readers per case independently chose paths without the answer key. They used the same model, separate working folders and instructions restricting them to the packet and definition. Isolation was procedural. No human, external institution or second software implementation certified these findings.

- **First pass** used draft 1. Red and blue covered A–C. Green and yellow covered D–F. A control reader and a language reviewer agreed on all 30 literal answers. The sealed key had conflated three evidence claims with event claims. C5, D4 and F5 changed from unknown to no. Both keys and the raw submissions remain available.
- **Repeat** used [draft 2](shared/blind.definition.json). East and west investigated the same six cases. The [first key](trial/standard.json) scores were 60/60 before and 54/60 after. The adjudicated scores were 54/60 and 60/60. The labels were corrected after the first sample. This comparison is exploratory.
- **Unseen cyber** used that same frozen draft. Alpha and beta investigated J–L, written separately after the design freeze. The three other probes G–I tested transfer to non-cyber settings. Their score stays separate. Price arithmetic, quantity limits and simultaneous display counts did not justify expanding cyber Core.
- **Focused retest** used [draft 3](shared/retest.definition.json). Iris and jade repeated B, C, D, J and L. Each was explicitly told to read the graph's composition guidance. One reader found no direct visit for C5 and L1–L4.
- **Final confirmation** used draft 4. Maple and pine repeated C and L without a prescribed route. These cases informed the changes. The [authored alternatives](followup.py) preserve the other reader’s communication and rejection entries and exercise the five findings independently. They are excluded from blind scores.

**Answer** compares the selected label with the key. **Linked** also requires an identified non-handoff visit with the same answer on a validated history. **Reviewed** additionally screens out mere record matches and provenance checks for these event claims, plus [disputed entry assumptions](trial/path-review.json) on the chosen path. Those exclusions are reviewer judgments, applied to each finding that depends on the disputed visit. The final two cases had 20/20 matching answers and linked visits. Nineteen passed this narrower review. Pine L5 reached the right conclusion about the recovery copy, but passed through a disputed identity question. Maple used object history directly. A workload read or service copy alone is insufficient evidence of a separate identity event. A client name alone need not identify the running process. The log gap in L includes the final 19:39:59 second. Before 19:25 is a strict cutoff. They do not establish semantic correctness of remaining links. The D3 test concerns loading the file as executable code. Evidence references point to packet statements, with no independent raw records. G–I have no in-domain review score.

The adapter generates synthetic identifiers, bounded times, assessment references and a complete index of prior visits at handoff. Only the raw submission shows what a reader supplied. A structurally valid handoff may still contain open questions. The seals detect changes to the recorded files. They provide no external time attestation.

## Reproduce

Run from the framework checkout with Node 24, Python 3.11 or newer and the repository dependencies installed. The normal check includes this replay. Reproduction uses frozen submissions and makes no model calls.

```sh
npm run check:blind
out=$(mktemp -d)
python3 -B examples/investigations/blind/experiment.py --out "$out"
python3 -B examples/investigations/blind/report.py "$out"
```

Open **ORCIRA-blind.html** for the findings, supporting evidence and actual parent visits. **ORCIRA-worksheet.html** is an unscored offline human worksheet for J–L. It contains no key or preferred path. Export each case before closing. Have two analysts work separately and compare their evidence and unknowns before showing the report.

The CSV has one row per submission and claim. The original twenty and the eighteen retained draft 2 cyber histories also replay against the final definition. Their replays do not add independent observations. To verify a record, supply its exact definition pin alongside it. Use [revision.py](revision.py) to regenerate the three versioned definitions. Changing a frozen input requires a new version and separate review.

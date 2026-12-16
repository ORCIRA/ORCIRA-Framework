# ORCIRA draft.17 • Start with the claim and find its evidence

The [previous replay](../v16/trial/RESULTS.md) found nine unsupported definite findings across five cases that began with an uncited assertion taken from the alert. A separate time comparison assumed a missing offset. The error could reflect task wording, a single investigator's approach or the question guide. This version preserves all 533 questions and 1,410 connections and changes the instructions.

| What to do | Counterexample | How to check it |
|---|---|---|
| Use a current record for each yes or no, directly or through a prior finding. | An alert alleges an outage and is later cited as its start time. | With no supporting record, leave the time unknown. Renew both the time and any dependent duration when the record changes. |
| State separately what the record says and what actually happened. | A notice records a delay during maintenance. | Evidence of simultaneous events alone leaves the cause unresolved. |
| Compare the same person, item and time interval. | A second viewer read a message somewhere else. | A claim about viewing in a particular mailbox stays open. Check clock bounds and offsets before ordering events. |
| Retain only material unresolved questions and show how to settle them. | A partial list shows no recipient in a group. | Ask for complete membership or an actual exception before drawing a conclusion about the entire group. |

[Graph changes](author.py) · [Study](../qualification3000/evidence/PROTOCOL.md) · [Prospective proof check](../qualification3000/evidence/workshop.py) · [Regression tests](../qualification3000/evidence/test_desk.py)

## Evidence boundary

The study desk applies the same citation check to every condition. A reasoned answer can rely on one source, several sources, or previous supported findings. A route through the graph is never evidence. An unknown needs a reason and reopening condition. Rejected submissions stay in the local log. A valid reference does not establish that the exhibit actually proves the answer. A separate reader checks support and scope without the key.

The general exchange receiver still lacks a typed observation profile for service change and causal contribution. It can accept structurally linked quotations on those routes. Keep them subject to evidence review. The desk check cannot verify a claim's meaning or infer whether two observations are independent. The unchanged [substitution tests](../v16/leads.test.mjs) exercise this limitation.

## Reproduction and migration

Run `sh verify.sh` here with Python 3.11 or later and Node.js 24. This rebuilds the candidate in memory from the pinned draft.16 input, checks the round trip and receiver, runs the existing regressions, and compares all navigation witnesses and connections across both drafts. [Topology](structure.json) and [scope mutations](scope.json) cover structure only. Keep prior records and graph pins intact. Use the new definition only for a new investigation or a separately identified replay. Recheck cited material and dependencies before carrying any earlier finding forward. No public site or released graph changed.

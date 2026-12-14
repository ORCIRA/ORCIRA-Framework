# ORCIRA Core investigation review

This is the original 3.0 and 3.1 comparison. See the [subsequent v4 implementation and rerun](../../examples/investigations/v4/README.md) for the current results. The routing correction described below is now incorporated in the framework. Keep the historical patches for the exact baseline only.

**Recommendation** Keep one versioned investigative graph. Adopt the rule that an independently evidenced lead stays available even after another hypothesis fails. Separate fresh starts, resumptions and reviews. Hold the review draft for further testing.

This directory contains a local, reproducible experiment against the framework at commit `011c682d7342b5edacbc02aabaa3783fe81dbe96`. It does not change the published Core, the Lab, the dataset, the exchange specification, the released examples or operational policy. The local graph version is `3.1.0-review.1`. It is illustrative and unratified.

## Reproduce

Use the framework checkout with its Node 24 dependencies installed, Python 3.10 or later and a fresh output folder. Run from the framework root. When using the archive, place its review/core-investigations directory at the same location in that checkout. The archive includes results and review sources. The validator and pinned framework source files come from the checkout.

```sh
result="$(mktemp -d)"
python3 -B review/core-investigations/review.py "$result"
npm run check
python3 -B scripts/build_current_review.py --check
```

Open `ORCIRA-review.html` in the output directory. The entire explorer works offline. Only the optional source links navigate to external sites. Print the Findings view on A4 for the brief. The supplied PDF was printed in Chrome with 16 mm horizontal and 14 mm vertical margins. The other two commands test the existing framework and its current review package separately. The proposal lives outside both.

## What the review tests

Nine independent roles covered five incident families, graph structure, question semantics, routing and replay. All cases use fictional observations with no raw incident evidence. The dates of May 13 to 16 use 2026. No incident response actions were executed. The cases are a deliberate sample for variation and overlap, with no claim that they represent the twenty most frequent incidents worldwide. The interactive report includes the rationale and public references.

1. Five JSON files hold the 20 baseline traces. Each step points to a one-based parent or zero for an entry. A fork creates independent children. The cases may retain open findings. A terminal has no outgoing edge, which says nothing about whether the incident is resolved.
2. `candidate.py` builds a new graph without reading any investigation. It adds 13 checks, 120 routes and three eligible starts, retires one unproductive reciprocal route, exposes 440 prerequisite lists and clarifies three labels. No old question IDs were removed. Existing definitions and case histories remain pinned to the old bytes. `trials.py` authors the new traces independently of construction, based on the same observations. This is a paired, authored comparison. It does not measure how independently a machine can choose the next lead.
3. `exchange.mjs` resolves the exact Core artifact and builds typed records with subjects, time, evidence references, assessments and explicit parent selections. It runs the existing exchange validator on historical and current views, then checks composition. Three separate entry probes test a read, effective state and aggregate service performance without a sign-in or sample request. `review.py` checks every saved visit, answer, observation and parent edge. The 20 candidate cases each have one primary entry and use only Core. Baseline cases 06 and 16 start at evidence-qualified resumptions and 13 opens a second root at Q505. Those entries pass exchange validation. The evidence prerequisites require separate assessment, particularly the qualified resumption in case 13.
4. `compare.mjs` checks copies of the unaltered 20 paths and five Lab records in memory under the draft pin. All 25 historical records pass. Current checks pass on 24. Attachment remains indeterminate pending review. It also verifies rejection of a wrong guard, altered definition bytes and a missing destination. It never transfers Business or Vendor rules to a new definition.
5. `topology.py`, `semantic.py` and `routing.py` check directed connectivity, source fidelity, duplicates, entry evidence, route context and optional interpretation profiles. See the companion [topology](topology.md), [meaning](semantic.md) and [routing](routing.md) reports. Counts in those reports refer to the original graph. The routing patch and optional matching pin diff were tested in isolation. The subsequent v4 implementation incorporates the fix and regenerates the pins.
6. `replay.mjs` and `guards.mjs` use the five existing Lab examples to challenge corrections, handoffs and local triggers. Read the [replay findings](replay.md). The stricter checks are opt-in probes limited to the described examples. They do not alter general exchange conformance.
7. `gaps.py` contains a judgment for every original follow-up question. Covered means the draft can ask the question directly with an appropriate scope, including when the evidence warrants unknown. Partial means only part is directly expressed. Open means the review did not demonstrate an adequate direct check. Similar needs can appear in several cases. These judgments are independent of the validator.

## Evidence and release decision

- The baseline SHA-256 is `ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb`. The draft SHA-256 is `dc14750d4063e4a25ec1fe762accc1e6cb295b2c5d10360479b211a079522463`.
- The two output folders each include the exact definition, 20 exchange records, validation results, case summaries, per-question and per-route ledgers and reuse metrics. `gaps.csv` distinguishes 20 covered, 12 partial and 14 open needs. `changes.json` and `route-changes.csv` list the changes. The original 620 questions and 1,814 routes were reviewed programmatically. Only 94 questions and 120 distinct routes received original case visits.
- All 13 additions were used. The draft selected 38 of its 120 added routes. Of the other 82, 39 are handoff options. Route eligibility is weaker than proof of readiness. The metadata lists prerequisites, but the generic exchange validator does not enforce all evidence semantics, source profiles, progress through cycles or cross-branch completeness.
- The draft is intentionally broad for experimentation. Before standardizing, test the remaining outcomes and run independent analyst cases outside this set. For each proposed branch require an explicit evidence reference, exact subject and time, and a reason for opening it. Require changed context for revisits. Consider expressing universal handoff as a record-level operation to avoid multiplying equivalent edges. Preserve stable IDs for historical comparisons and policy triggers.
- The next high-value experiment is a bounded inventory. Start with case 16. Reconcile 240 observed reads with one verified copy and 239 unverified destinations. A late receipt must update that one object, preserve the earlier conclusion and flag dependent handoffs for review. Reuse the mechanism for recipients, grants and software installations. Keep tool mappings and local policy optional.

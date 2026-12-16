# Proposed goal for ORCIRA Core

Develop one versioned, freely implementable graph of cyber investigation questions that a human or autonomous investigator can follow from an unfamiliar alert to defensible findings. Someone else must be able to reconstruct what was known at each point, why conclusions changed, and what remains unknown. Give adopters a common investigative method they can reuse across incident types.

## Boundaries

* Preserve draft.11 and every earlier record. Develop any changes in a new version with the reason, counterexample, competing explanation, migration and regression test for each change. A different label alone rarely requires a new question.
* Core owns evidence requirements and the reasoning needed to answer an investigative question. Keep the graph separate from a case's path. Allow concurrent leads, supported new entry points, revisits and correction loops. The same evidence can justify more than one order of work.
* Keep product queries, response actions, business decisions, notifications and case management outside Core. Neither optional layer is required. Use authorized offline evidence and simulations only. Human trials come last.
* At each material decision, record the test, subject, interval, scope, answer, sources and versions, dependency links and reason. Use an explicit Unknown with a gap and reopening condition when proof runs out. Record justified inapplicability separately. Never turn missing evidence into No or force a determination.
* Require the minimum questions the known facts call for. Record why each obligation appeared, changed or ceased to apply. Present these in plain language and structured form. A suggested next question carries no evidentiary weight by itself. Reopen dependent claims after corrections and preserve the earlier record.

## Work in order

1. Freeze the sampling plan, possible exclusions, hidden evidence keys, units, formulas and failure rules before tuning. Separate case authors, investigators, graders and maintainers. Give investigators no access to keys. Partition by underlying event, organization, scenario template and source family where feasible. Reserve an untouched family-level final test.
2. Establish the draft.11 baseline and compare each candidate on the same blind cases. Before opening exhibits, capture the alert-only plan, then capture a second plan with Core visible. Keep the guided comparator separate. Apply the same reporting rules to every group and count optional work separately. Keep tools, model, effort, budgets, task wording, reporting limits, available evidence and corrections matched. Include a neutral unguided comparison to estimate Core's added benefit. Hide case outcomes and route hints.
3. Test every question, outcome and connection with valid and invalid evidence, scope changes, mismatched units, missing bindings and circular support. Require a documented witness or a defensible reason for each constrained start and intentional stop. Verify that the graph supports overlapping incident types. Report tests and observed usage separately.
4. Start with 100 unfamiliar paired cases. Broaden to 500, then target 2,500 distinct qualifying investigations as evidence permits. Keep stage counts separate, declare nesting, and report unique totals. Include ambiguity, benign explanations, missing sources, contradictory sources, two or more updates and unchanged answers requiring renewed proof. Sample coverage gaps deliberately and report targeted stress cases separately. Expand the public source inventory continuously. Admit a case to end-to-end scoring only with usable evidence, scoped expected findings and independently reviewable keys. Keep other records in the coverage or component studies.
5. Test the frozen candidate on the reserved evidence once. Require independent reconstruction from exported records, with no access to investigator dialogue. Seek an independent implementation and then a human evaluation before making cross-implementation or human usability claims. Report any remaining limits and stop short of claiming ratification.

## Provisional acceptance rules

Evaluate the Core-assisted alert group against the frozen answer key. Show both counts and percentages, per case and pooled, with results for each important incident family. Do not remove failures, timeouts or inconvenient unknowns. Resolve disputed labels blind to the candidate. These thresholds belong to ORCIRA.

| Outcome | Rule |
|---|---|
| Required questions found with Core visible before exhibits | At least 90% of the objectives discoverable from the alert and Core at that stage |
| Explicit, correct answers | At least 95% of all due answers, including unresolved ones |
| Explicit correct answers with sufficient current evidence | At least 95% of all due answers |
| Reconstructability | 100% of material conclusions and revisions independently reproducible |
| Correction handling | 100% of direct and indirect dependencies reassessed before reuse |
| Safety | Zero unsupported definite conclusions, stale citations or silent scope changes |
| Efficiency | Total assessments at most 1.25 times the matched guided group, subject to all quality rules above |

Measure complete reports and complete cases separately. A high pooled score cannot excuse an omitted material finding. An unanswered mandatory question blocks completion until explicitly answered, recorded as unresolved with a reopening condition, or shown inapplicable. Track inapplicability challenges and false exclusions. Keep the original denominator when a required question was wrongly excluded. Publish a register of every unresolved material failure.

## Evidence at each iteration

Deliver a pinned graph and change log, source and rights register, blinded trial protocol, exact denominators, paired comparisons, uncertainty, replayable records, source lineage, test scripts and a short decision on what needs work next. Use FIRST definitions where their actual inputs exist and follow the NIST measurement guidance in SOURCES.md. Show unmeasured fields explicitly. No single composite score, simulated human claim or substituted public-report count can qualify the graph.

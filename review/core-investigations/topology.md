# ORCIRA Core 3.0.0 directed graph challenge

**Keep one graph. Make evidence-qualified entry, continuation and resumption explicit.** A team starting at Identity can reach exactly the same 114 questions as a team starting at Email. That is useful overlap. Neither team can follow a directed route to any of the 506 restored questions. Most of the larger catalog currently feeds a much smaller shared graph in one direction.

## Scope and reproducibility

Run `python3 review/core-investigations/topology.py .` using Python's standard library. The script reads `examples/investigations/v3/core.definition.json` (SHA-256 `ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb`), verifies the pinned original graph 0.20261016a and evidence criteria, and checks the five sibling records against the selected historical answers and endpoints. Results below apply to those bytes. This is a structural audit with decision replay, independent of the separate 20-case review. It makes no claim that a route is evidentially justified.

Directed reachability follows arrows from all specified start IDs, counting the starts once. Unless stated otherwise it permits any guard at each visit. This deliberately generous upper bound ignores required evidence, subject, time and prerequisite constraints. A path ends at a structural terminal, a question without outgoing transitions. A terminal may itself record a missing assessment, an unresolved gap or a failed handoff. Its presence never establishes case resolution. Analysts can also retain an intermediate answer without following a route.

## What the numbers reveal

| Check | Result | Interpretation |
|---|---:|---|
| Unique questions, transition IDs and guarded triples | 620, 1,814, 1,814 | No dangling source, target, entry, duplicate triple or self-loop. All original 1,743 triples survive. |
| Distinct ordered source and target pairs | 1,588 | Guard alternatives to one target inflate raw edge counts. |
| Nonterminals and structural terminals | 528 and 92 | All 528 have yes, no and unknown routes. Terminal archetypes exactly match zero outdegree. |
| From all 374 declared entry IDs | 620 | Includes every zero-inbound question as a start. |
| From Q1 through Q7 individually or together | 114 questions, 373 routes, 29 terminals | 18.4% of questions and 20.6% of routes. Same reachable set from each primary question. |
| From those seven plus all 66 restored entries listing no resume prerequisites | 190 | Only 30.6% even with this broader start set. Material still must match. |
| Weak connectivity, ignoring arrow direction | 605 together, 15 isolated | A connected-looking picture hides direction and the isolated retention checks. |
| Answer groups offering several choices | 118 of 1,584 | 97 yes, 8 no, 13 unknown. Q1 yes offers nine choices. A menu alone cannot identify valid parallel branches. |
| Closest terminal from nonterminals | 527 one hop, one two hops | Only `content` needs two hops. An exit test alone has almost no discriminatory power. |
| Directed domain pairs | 41 of 42 | Only File → Network is missing. Domain coverage says little about reachable investigative questions. |

**Direction explains the discrepancy.** Divide the graph into the 114 questions reachable from Q1–Q7 and the other 506.

| Source → target | Directed guarded transitions |
|---|---:|
| Primary reachable region → itself | 373 |
| Primary reachable region → restored region | 0 |
| Restored region → primary reachable region | 1,215 |
| Restored region → itself | 226 |

Q16 asks about examined content-lineage evidence. Its yes branch can feed Q156. A process investigation starting at Q2 cannot get to Q16 by following any directed path. Opening a new evidence-bound starting point remains possible outside that path. A backward arrow would falsely imply its prerequisites were met. A legitimate new lead must cite what made that examination relevant and supply the required bindings.

The 367 zero-inbound IDs include 66 event-match starts and 301 resumptions with explicit prerequisites in the external criteria (71 with one prerequisite, 52 with two, 178 with three). Fifteen of the 301 are completely isolated retention checks requiring a retained assessment record. They are Q525, Q526, Q527, Q530, Q537, Q540, Q542, Q544, Q547, Q548, Q549, Q576, Q583, Q584 and Q586. The [October routing review](../../drafts/core/reviews/2026-10-16-contextual-routing/README.md) documents this intentional choice. Preserve the ability to resume these checks. Label them clearly and bind them to the exact prior assessments.

## Where a run can mislead

**Prerequisites are external.** The [builder](../../examples/investigations/v3/graph.mjs) pins the original files and retains source edge IDs. Its definition does not inline the 1,743 source context declarations, 283 context adapters, 412 independent discovery options or 301 nonempty entry prerequisites. All 412 discovery options have existing source-target pairs. Restoring them would improve guard semantics but leave structural reach at 114. For example, Q1 yes means a matching identity record exists. Q150 asks about an independent record. If one is already available, bind it explicitly. Otherwise the Q1 answer alone cannot qualify Q150. Test consumers both with and without the external files.

**Convergence needs a reason.** The original graph has 196 ordered pairs shared across two answers and none across all three. V3 has 210 across two and eight across all three. Those eight are Q1 → handoff, Q3 → delivery, approval → delivery, approval → handoff, content → delivery, controller → mail-rule, delivery → handoff and plan → handoff. Preserve distinct historical answers. Classify answer-independent work as separately justified discovery or retention where intended. Both `delivery` and `plan` go only to `handoff` for every answer. In 119 nonterminals the entire no and unknown destination sets coincide, including 116 original questions pointing to unresolved retention. That may be appropriate when the original answer and different limitations survive.

**Loops need progress.** Directed strongly connected components identify sets where each question can reach every other question in the set. V3 has 552 components, only one cyclic, with 69 questions versus 61 in the original. Using only yes edges leaves one cyclic group of 58. No-only paths have no cycles. Unknown-only paths now include `controller → mail-rule → controller`, absent in the original. Each has an optional handoff. A finite exit exists for every question, including under each uniform answer. Existence does not force a scheduler to take it. Repeating an unresolved pair should require a changed context or new evidence, with a fresh linked instance for a new visit and an explicit revision for a corrected assessment. Preserve earlier decisions. Pause the unresolved branch when nothing changed and continue its siblings.

**Hubs are local.** Removing each node in turn, then recomputing reach from surviving entries, gives the number of *other* questions lost. From all 374 entries the largest losses are seven each for Q1 and Q4. Removing Q1 loses Q8, Q150, Q155, Q589, controller, mail-rule and read. Removing Q4 loses Q11, Q83, Q188, Q284, Q592, production and receipt. From the seven primary starts Q4 costs 16, Q1 and Q6 cost 15 each. Q596 has 85 distinct predecessors. The seven unresolved checks Q596–Q602 absorb 518 unknown and 116 no transitions. None of these facts alone justifies removing a hub. Verify that the actual preceding question, evidence limits, interval and subject remain visible after convergence.

## What five historical examples actually exercise

All 32 selected transitions match their recorded source question, selected historical assessment and target question. Across 37 instances and 38 assessments, there are 17 distinct question IDs and 26 distinct guarded triples. Ten IDs and five guarded triples recur across cases. Only five of ten case pairs share a guarded route.

Only six of the original 609 questions appear, all Q1–Q6. Just **two of the original 1,743 routes** are selected, Q2 yes → Q3 and Q2 yes → Q6. They occur once each. The other 24 distinct transitions and every shared transition come from the 71 additions. The sign-in, workload and cloud records select zero inherited transitions. All five reach approval and handoff. Removing both still leaves all other 112 primary-reachable questions structurally reachable. Their apparent universality is a property of this example set.

## Changes and acceptance tests

1. **Separate starts, resumed work, discoveries and guarded continuations.** Offer evidence-matched facets from live context with independently bound leads. Preserve an explicit link to the originating decision. Test a fresh start, a legitimate resumption, missing prior evidence and a context mismatch. Never fabricate reverse arrows to improve reach.
2. **Expose and validate the pinned semantics.** Inline the necessary route and prerequisite records or provide a digest-verified resolver. A missing prerequisite must be visible. Include tests for Q1→Q150 with and without an independently originating record, and Q525 with and without an actual retained assessment.
3. **Keep the graph reusable under parallel work.** Require distinct instance IDs, explicit source decisions and a list of all contributing assessment IDs at joins. Test two subjects at the same question, one corrected assessment after a fork, a late sibling and a failed handoff. Preserve historical selections and flag dependent conclusions for review. Verify the same Core results with both optional layers disabled.
4. **Measure evidence and review outcomes.** For each case record the supported and unresolved propositions, why each branch opened or stopped, the case-specific coverage of original and added questions, and the smallest missing lead. Test inherited validation, hypothesis, scope, measured effect, refutation and unresolved retention. Include cases where approval has no bearing. Require a counterexample for each new guard. Counts are diagnostics, consistent with the [graph assurance policy](../../standards/graph-assurance-policy.md).

A complete audit of the possible histories is unbounded because definitions can recur. The finite checks above examine all definition vertices and guarded edges and replay the five existing records. They do not authenticate evidence or establish operational performance.

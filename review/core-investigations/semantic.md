# ORCIRA question review

**Keep a shared graph. Change what an analyst can conclude from a visit.** The same evidence question can appear on many paths. The graph must preserve which person, object, version, source, interval and specific claim each visit concerns. Otherwise two operators can give different answers to the same visible question and both appear compliant.

This reviews draft 3.0.0, SHA-256 `ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb`. Run `python3 review/core-investigations/semantic.py` from the framework root for the counts. `--rows` prints all 620 checks with their prompts, parameters, outcomes, source rules, resume conditions, profile names and equivalence groups. `--groups` prints all 69 repeated groups and what distinguishes their members. The script uses local JSON only. The review checks every question mechanically and interprets the 28 source rule families, 11 additions and selected historical examples. It cannot establish the truth of an analyst's observations.

## What passes and what gets lost

- All 609 imported prompts, ordered domain fields and 1,827 answer criteria agree exactly with the working graph and evidence criteria. Every question includes yes, no and unknown. Each imported question adds a generic subject and window. Of 609 labels, 602 are carried over. The first seven were shortened.
- There is one applicability sentence across all 620 questions and two evidence requirement templates. The working criteria list nonempty resume prerequisites for 440 questions. **301 of 374 entry points require prior work.** Of these, 56 require a matching record, 52 additionally require a validated event, 178 also require the assessment's own evidence, and 15 need a retained assessment record. Start a new case on one of the 73 remaining entry points with its own inputs. Offer the other 301 as resumes with visible prerequisites. Q144 needs a matching event before corroboration. A missing required binding calls for an unresolved instance. A complete binding with inconclusive evidence can support an applicable unknown.
- The working graph has 16 interpretation profiles containing 567 definitions across 323 base IDs. 491 change subject fields, 485 change the predicate, and 553 change at least one. The v3 definition has no declared dependencies on these profiles. Its source pointers do not turn profile definitions into base predicates. For example, Q1 binds a principal and identity action. The workload-binding profile asks about the principal and workload. Record a versioned interpretation and its exact bindings for any visit relying on a profile. Never transfer that answer by bare Q number. Preserve the separate Q4 control-plane record, object read and Q5 mailbox delivery checks.
- The working routing metadata carries independent context and interpretation requirements. The exported transition retains the source edge ID. A consumer still needs a way to resolve the authored route context. Carry the relevant structured prerequisite and routing metadata, pin the source version and validate it on selection. A linked lead needs a fresh assessment.
- Only 211 exact prompts serve 620 IDs. 500 prompts have 20 or more whitespace-delimited words. This count identifies opportunities to improve presentation, without rating accuracy. Display the resolved claim, time, source, criteria and reason for the next lead. Keep the normative wording one click away. For Q4 ask “Does the audit log record this operation on this resource?” A record alone cannot establish that the change took effect.

## Merge study

The grouping uses the five fields the local TC-05 validator compares for meaning. They are proposition, parameters, applicability criteria, assessment criteria and evidence requirements. These are exact structural comparisons. TC-05 allows multiple IDs for equivalent meanings. Repetition is a design choice to review, not a conformance failure.

| Projection | IDs | Entry IDs | Unique source, outcome and destination triples |
|---|---:|---:|---:|
| Current | 620 | 374 | 1,814 |
| First 40 alias candidates | 578 | 332 | 1,672 |
| All 69 groups | 454 | 295 | 1,462 |

There are 385 singleton meanings and 69 repeated groups covering 235 IDs. The 40 strongest groups cover 82 IDs. These agree on entry eligibility, current inbound and outbound routes, title, working rule metadata except node ID, facet, profile definitions except identity, normalized discovery options and outbound route extensions. Q15 and Q71 are both Identity process-ancestry entry points with identical answers and routes. Q88 and Q144 both ask for corroboration of Host network pivots. Treat these as candidates for one visible question with historical aliases. Keep all original IDs, versions, prior visits and Business and Vendor references resolvable. A Business policy listening for Q144 must never silently begin firing on Q88. Check downstream references before migrating.

The other 29 groups need a case-by-case decision. Across all 69, 18 mix entry eligibility, 27 vary inbound edges, eight have distinct literal outgoing targets, 14 differ by source facet and seven vary by profile or outgoing route metadata. Those sets overlap. After projecting all destinations to the same five-field meanings, no group differs in projected outbound options. This does not prove that merging preserves applicability or historical intent. Q87 follows Q50 and Q143 can start directly. Q245 and Q259 have different primary and independent scope titles. Bind the source role to the visit if retained. The 60 restored metric questions collapse to seven meanings even though the evidence facets differ. Scope and focus need explicit bindings.

## Review of the 28 imported rule families

Counts below are disjoint. The combinations group similar checks, while the script reports each individual rule.

| Rule families | Questions | Keep, change and test |
|---|---:|---|
| Primary match, independent match, restored event match | 80 | Label each as a record search. Bind the source set and scope. A completed search of examined material can be negative even when event exclusion is impossible. A copied source cannot provide independent evidence. |
| Primary and independent validation, restored provenance | 40 | Bind the exact record, originating source, purpose and event interpretation. A rejected record leaves the underlying event open. Preserve which record was evaluated. |
| Bounded exclusion | 7 | Display “Can we rule out this event in this window?” Keep coverage affirmative, known gaps negative and unassessable coverage unknown. Prevent a negative search from pre-filling exclusion. |
| Restored baseline and corroboration | 38 | Require the comparator or independent witness, the exact criterion and assessed fields. Two copies of the same export remain one origin. Conflicting accepted observations remain unknown. |
| Hypothesis test and restored hypothesis | 76 | Bind a versioned claim and criterion. Q233 accepts only domain fields, subject and window as question parameters even though its working record calls for an explicit hypothesis ID, statement, criterion and alternatives. Retain the link to the exact hypothesis. |
| Scope bound and restored scope bound | 36 | Ask whether the declared entity list has a recorded basis for each included, excluded and unresolved entry. Align negative criteria. The base rule addresses any contradicted scope basis, the restored one only exclusion of the hypothesis source. A factual scope can exist without a hypothesis. |
| Restored additional entities | 23 | Distinguish “no other entities in the declared scope” from a scope that excludes its own source. Reassess the source scope first. Never infer population completeness. |
| Restored dependencies | 15 | Require explicit endpoints, relation, direction and scope. A target outside the scope of examination is a different claim from a disproved dependency. |
| Relationship test and restored identifier relation | 48 | Bind both endpoints, each interval and originating record, the typed key and relation criterion. Q379 names a target in text with no dedicated target parameter. Preserve a shared identifier as a bounded finding only. |
| Restored temporal | 24 | Bind both event times and uncertainties, both intervals and a tolerance with units. State the unknown case explicitly when the possible time difference spans the threshold or a clock bound crosses the interval. The working evaluator already does this in `scripts/restored_evidence.py` and `scripts/event_profiles.py`. For a possible distance of 4 to 8 seconds and a 5-second tolerance the result must be unknown. |
| Source test, restored technical source and restored behavior pattern | 70 | Bind the named technical source or pattern, discriminating observation and alternatives. A technical match carries no automatic conclusion about a person, intention or authority. |
| Effect test, restored metric change and additional impact | 68 | Require the effect subjects, comparable metric and units, baseline and observation windows and reference values. Q492 has only principal, identity action, subject and a single window. One unchanged metric leaves other effects open. |
| Refuted stop | 7 | Preserve the exact claim, criterion and refuting assessment. A negative answer to “was it refuted?” cannot prove the claim. Keep the underlying event independent. |
| Unresolved stop, findings stop and restored retention | 77 | Seven domain-specific titles span 77 questions and hide three meanings per domain. Distinguish retained gaps, retained findings and retained assessment focus. Bind the actual scope, evidence focus and history revision. A retained gap may be a successful handoff. |

## Review of the 11 added questions

| ID | Proposed change and reason |
|---|---|
| controller | Distinguish an identified person, confirmed unattended activity and unresolved control. A failed identity lookup cannot establish unattended operation. Bind the session and the proposed person when testing a named person. |
| mail-rule | Explicitly bind mailbox and rule alongside session. A different recorded rule in the same window cannot rule out this rule without evidence that the assessed creation is unique or the relevant search excludes it. |
| read | Keep the completed read separate. Bind the tenant, object version and interpreted operation outcome. A recorded request can leave completion unknown. |
| bytes | Bind each acquired copy, its receipt and the comparison basis. Equal byte content does not prove execution or who opened a file. |
| content | Generalize the restricted report to a specified object and request. Bind the operation, destination and versioned boundary definition. Make the organization's classification an input. A request may contain multiple objects or destinations. A different one does not exclude the proposed one. |
| approval | Preserve the exact source and scope. Distinguish a mismatched ticket from a completed search of a scoped register. Both can answer no about a particular source. Neither result alone determines policy or severity. |
| delivery | Add a required destination. In the three records using this question the generic subject names a rule, request or flow. None is a destination binding. A positive receipt for A must never establish delivery to B. |
| plan | Bind a plan revision, target and proposed action. Preserve the factual plan check. Permission, assignment, execution and verified results remain separate. |
| handoff | Bind the exact snapshot and lead set against which retention was assessed. Preserve historical findings after a correction and require review of affected decisions, including parallel leads. |
| receipt | Rename to “Does the receipt name the log and time window?” The cloud fixture says yes with a known gap after 08:50 UTC. Add a separate test of coverage for a specified search and interval. |
| production | Bind the exact resource, time of change and the dated inventory or classification. Current state alone cannot settle a historical claim. |

### Compatibility and acceptance

Change presentation in place only where it leaves the claim intact. Issue a new question identity for changed meaning under TC-05 and publish a versioned migration map. Do not mutate historical bundles. Require a round trip retaining the old IDs, profiles, subjects, decisions, evidence and original layer triggers. Compare alias-projected routes before and after migration and re-evaluate resume conditions. Test a positive, a supported negative, an uncertainty and an incomplete binding per question family. Verify that switching off both overlays preserves Core answers and paths.

The example files establish what these authored records demonstrate. This review does not certify that a new migration, runtime enforcement or operator testing has occurred.

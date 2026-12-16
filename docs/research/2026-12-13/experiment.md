# What survives a handoff?

**Technical appendix · December 13, 2026** · [Return to the study](README.md)

The question was whether released CASE/UCO vocabulary could carry a useful subset of TENSOR decisions, and where additional rules would be needed. This was a local feasibility test with deliberately limited mappings. It used no real cases, credentials, private evidence, outbound execution or vendor system. No third party authored the receiving implementation.

## Source and scope

The [framework](../../../README.md) checkout was at `8abf4dee5fd4e814df853c541db27c6d43580b07`. The [two candidate bundles](../../../core/v0.1.0-draft.1/examples/README.md) and [five reference investigations](../../../examples/investigations/v1/README.md) contain 246 entries, including 39 question instances, 42 assessments, 42 decisions and seven action records. There are 38 questions across the seven definitions. Each definition's ID, version and exact UTF8 digest were checked against the record. Input file hashes are in [results.json](results.json).

| Fictional case | Questions | Assessments, yes / no / unknown | What the handoff tests |
| --- | ---: | ---: | --- |
| A | 2 | 2 / 0 / 1 | A later finding changes the basis for an earlier precaution. Its review is unresolved. Reported completion does not establish effectiveness. |
| B | 2 | 1 / 0 / 2 | A corrected finding leaves a separate question open and an action planned. |
| Cloud review | 3 | 2 / 0 / 1 | One public question opens distinct vendor and policy checks. A disclosed gap can coexist with a positive finding. |
| Sign in | 7 | 4 / 1 / 2 | A negative and unresolved delivery need to remain distinct through a handoff. |
| Workload and cloud | 7 | 5 / 1 / 1 | Different observations support different parts of a finding. Delivery remains unresolved. |
| Attachment, host and tool | 9 | 7 / 1 / 2 | A revision must retain the earlier judgment and the separate unresolved question. |
| Parallel follow up | 8 | 6 / 2 / 1 | Returning to a question for another subject and time creates a new instance. |

The seven fixtures have nine decisions selecting multiple routes and five supersession links. Nine branching decisions do not imply nine unique playbooks. The fixtures are examples chosen by the project. They do not represent a random operational sample.

## Experiment 1. A restricted CASE profile

[study.py](study.py) writes one RDF graph with seven investigations using the ontology in [case-utils 0.18.0](https://pypi.org/project/case-utils/0.18.0/) for [CASE/UCO 1.5.0](https://caseontology.org/releases/1.5.0/). It serializes to Turtle, checks the graph against the supplied CASE shapes with `case_validate`, parses it back, compares RDF triples, then reads the specific TENSOR facts from the reloaded graph. A shape is a machine check for constraints such as requiring exactly one target for a relationship. The [CASE FAQ](https://caseontology.org/resources/faq.html) discusses serialization. This exercise did not test a production JSON-LD importer.

| Source meaning | Trial representation | Interpretation limit |
| --- | --- | --- |
| Investigation and entries | `investigation:Investigation`, `core:object`, entry IRIs, `core:objectCreatedTime` | Recording time is distinct from event time. No chronology was inferred from serialization order. |
| Human or agent | `identity:Identity` or `tool:Tool`, label and study tags | Only the two kinds present were tested. A software tool is a limited approximation of an investigative agent. Delegation and identity verification remain external. |
| Observation and material | `core:Annotation`, `core:statement`, `core:object` and referenced objects | Evidence descriptions and availability are represented. No original source bytes were retrieved and no chain of custody was synthesized. |
| Assessment | A derived `investigation:InvestigativeAction` also typed `analysis:Analysis`, with `action:performer`, `action:object`, `action:result` and `analysis:AnalyticResult` | The trial treats the attributed assessor as the performer. A record author may differ in real cases. Do not infer agency or authority from authorship. |
| Question and revision | Question prompt and IRI, definition ID, version and digest, supersession link and reason | The digest is a reference. Exact procedure bytes must be supplied separately to check meaning. A generic derivation link would not say which prior judgment was replaced. |
| Evidence roles and choices | Directed `core:Relationship` with `core:source`, `core:target` and study specific `core:kindOfRelationship` values | Each input has a role. Each route carries its own transition ID and selected destination. The receiver needs this convention and the pinned definition. |
| Policy, disposition and review | `core:tag` for scalar values, directed links for selected input, policy, authority and review references | No authority is created. An external policy identifier is a value here. The initial mapping incorrectly treated seven policy identifiers as fully described objects and failed class checks. |
| Hypothesis and action report | Generic objects with descriptive text. Actions retain a stage and decision link | A proposed hypothesis is not asserted to be true. A planned action is not encoded as an executed investigation. Richer alternatives and results remain outside this test. |

**Additional semantics.** The study uses `tensor-study/1/` names inside standard CASE/UCO fields. A generic CASE reader could preserve them without knowing what they mean. The experiment does not establish a native one to one mapping. A fact is a distinct source, role and value triple in this small vocabulary. The metric excludes prose, multiplicity and ordering. The reader and writer share the same local conventions. Comparing against the original is a controlled test, not a method for detecting every error in an isolated import.

### What happened

| Input to CASE validator | Result | Separate comparison to the original |
| --- | --- | --- |
| Initial corrected graph | Passed with 340 informational notices advising UUID endings. The test preserves source IRIs. | The 6,478 RDF triples survived serialization. All 1,381 selected facts were recovered. |
| One graph with seven omissions and two swapped destinations | Passed with informational notices permitted. | Nine expected facts missing and two unexpected route pairings. |
| Same changed graph with one required relationship target removed | Rejected for missing target. | Structural negative control confirmed that the validator was checking the graph. |

The omissions were one definition digest, one unknown reason code, one policy version, one action stage, one supersession role, one supporting input role and one selected assessment role. The two cloud routes still pointed to real objects. They pointed to each other's targets. Removing the role label left the generic relationship intact. The test deliberately removes selected information together. It does not estimate an error rate. The CASE shapes have no reason to enforce this study's private labels.

**Lost even in the first graph.** It cannot reconstruct the full bundle. Missing or incomplete material includes definition bytes and guard logic, subject and parameter bindings, event windows, several methods, complete reason objects, policy content, authority scope, hypothesis status, full action results, redaction context, declared omissions, source metadata and dependency review semantics. A receiver should mark this as a partial projection. The 1,381 count measures only the selected subset. The study neither tests a full extension nor rules one out.

## Experiment 2. What the TENSOR validator can tell

[controls.mjs](controls.mjs) starts from passing bundles. Each change is independent and occurs in memory. One validation sees the edited record by itself. The second also sees the unchanged record under the same snapshot and entry IDs using `previousRecords`. [Exact outcomes](controls.json) · [Binding rules](../../../core/v0.1.0-draft.1/binding.md) · [Scope of checks](../../../core/v0.1.0-draft.1/coverage.md)

| Single edit | Edited record alone | With the original available |
| --- | --- | --- |
| Swap cloud route destinations | Rejected by TC-23 | Rejected |
| Delete the explanation list for an unknown answer | Rejected by TC-20 | Rejected |
| Replace the pinned definition digest on a question instance | Rejected by TC-13, TC-06 and TC-23 | Rejected |
| Change the local policy version without a new identity | Passed | Rejected |
| Replace a rationale with “Looks right to me.” | Passed | Rejected |
| Delete the supersession link on a revised assessment in case A | Passed | Rejected |

All six edits with history triggered TC-07. That proves the supplied records conflict. It does not establish that an earlier record was correct or authenticate the producer. The rationale edit failed because the content changed under an existing identity. A vague original rationale still needs a reviewer. Two independent assessments may legitimately coexist, so a missing supersession link can be ambiguous without history.

These two experiments use different representations and tests. The route swap is the shared example. The second experiment uses the full TENSOR record, including the procedure. The CASE projection lacks those rules. Comparing the results as a score for either standard would be misleading. A fair follow up should supply identical definitions and constraints to both readers and measure the cost of adding them.

## Catalog review

The program compares exact English strings from the [working graph](../../../drafts/core/tensor.core.graph.json) at version `0.20261016a`. Across 609 IDs there are 200 distinct prompts. Of these, 110 are shared by 519 IDs. The median prompt has 22 whitespace separated words, 135 have at least 25, and 330 include the word “bound.” Length and repetition flag review candidates. They do not measure reader comprehension.

A stricter screen grouped questions only when text, label, category, archetype, [evidence criteria](../../../drafts/core/entry-evidence-criteria.json) apart from the node ID, and the sorted outgoing answer and target pairs all match. **56 groups with 114 IDs** meet those conditions. All are listed in [the results](results.json) under `graph.review_groups`.

For example, Q15 and Q71 have the same label and predicate. Each goes to Q108 for yes, Q558 for no and Q596 for unknown. They retain distinct source references. The comparison excludes incoming paths, route annotations, profiles, source history and external uses. Review those before deciding whether to show one reusable question with two historical aliases or whether the context needs to be clearer. Never silently renumber or merge a prior release.

The [earlier inventory](../../graph-coverage-roadmap.md) gives different counts for an older source graph. Do not compare those with the working graph as if they described the same revision.

## Reproduce locally

Run from this study directory within the framework checkout. Node 26.7.0 and Python 3.14.7 were used. The Python environment is temporary and separate from the project's runtime. Installation requires access to public packages. Validation uses the bundled ontology offline.

```sh
work=$(mktemp -d)
uv venv --python 3.14 "$work/env"
uv pip install --python "$work/env/bin/python" --only-binary :all: \
  case-utils==0.18.0 pyshacl==0.40.2 rdflib==7.6.0
"$work/env/bin/python" study.py --graphs "$work/trial" > "$work/results.json"
diff -u results.json "$work/results.json"
node controls.mjs > "$work/controls.json"
diff -u controls.json "$work/controls.json"
```

The optional graphs folder must be new. It will contain `profile.ttl`, `changed.ttl` and `missing-target.ttl`. No graph output is required to rerun the checks. The script permits informational notices and checks their stated reason. The initial informational count includes generated assessment action identifiers as well as source identifiers. Dependency pins cover the three principal packages only.

Separately, `npm run check` at the framework root passed locally with 179 tests, both candidate bundles, five reference bundles and 35 dataset artifacts. The reference validator explicitly skipped three out of scope checks for each candidate case. No independent implementation, external user study, HCIP import, CACAO execution or production deployment was performed.

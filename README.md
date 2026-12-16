# ORCIRA Framework

**Open Reference for Cyber Investigations and Reproducible Analysis**

Say **or-SEER-uh**. Spell it **O-R-C-I-R-A**. The middle letters **R-C-I** stand for **Reference for Cyber Investigations**.

ORCIRA was previously called TENSOR. The repositories have moved to [ORCIRA](https://github.com/ORCIRA). Published artifacts and technical identifiers retain their original names so integrations and citations keep working.

ORCIRA is being developed as a public standard for **all cyber investigations**, with one shared investigative layer for humans and agents. Public domain profiles, Vendor integrations, and Business response playbooks build on that layer without silently changing its meaning.

The project preserves its existing question graphs and introduces a **Core investigation-record candidate, `0.1.0-draft.1`**, for public review. The candidate connects questions, evidence references, observations, assessments, decisions, and revisions in a portable record. It is not a ratified standard or a certification program.

## Public event profiles

[Sixteen draft event profiles](drafts/core/event-profiles/README.md) add credential/workload state, host/network/cloud state, cloud data access, mailbox and collaboration activity, autonomous application actions, file deletion and historical lineage across all seven domains. Their explicitly qualified definitions and 144 authored route scenarios sit above the unchanged working graph and schema. These are author-tested drafts; institutional review and independent exchange remain open.

## Start here

- **Investigators:** read the [founding charter](proposals/founding-core-v0.1.0/00-charter.md) and [two synthetic cases](core/v0.1.0-draft.1/examples/README.md).
- **Implementers:** use the [candidate binding and API](core/v0.1.0-draft.1/README.md), [schemas](core/v0.1.0-draft.1/schemas/), and [check coverage](core/v0.1.0-draft.1/coverage.md).
- **Reviewers:** use the [review packet](docs/reviewer-packet.md), [38 proposed requirements](proposals/founding-core-v0.1.0/01-core-contract.md), and [standards crosswalk](proposals/founding-core-v0.1.0/03-standards-crosswalk.md).
- **Contributors:** see [CONTRIBUTING](CONTRIBUTING.md), [governance status](GOVERNANCE.md), and the [90-day adoption work plan](docs/adoption-plan.md).
- **Everyone exploring, implementing or reviewing ORCIRA:** use the [current public dataset](dataset/current.json) and [current review package](review/current/README.md). The graph, profiles, Lab reference cases and review archive use these same exact artifacts. See [accepted bootstrap stewardship](docs/stewardship.md) and the [next-stage plan](docs/next-stage-plan.md). Earlier releases and review snapshots are historical archives.

The [original TENSOR address](https://tensor-standards.pages.dev) redirects to [ORCIRA.org](https://orcira.org/). The [website repository](https://github.com/ORCIRA/ORCIRA-Website) publishes the site. This repository holds specification source and immutable graph releases. A branch or a passing local test is not proof that a later change has been deployed.

## Run the candidate

Use Node.js 24 LTS and Python 3.11 or later. Run these commands from the framework checkout.

```sh
npm ci
npm run check
node core/v0.1.0-draft.1/cli.mjs core/v0.1.0-draft.1/examples/case-a.bundle.json
node core/v0.1.0-draft.1/cli.mjs core/v0.1.0-draft.1/examples/case-b.bundle.json
```

The CLI emits a scoped JSON report: exit `0` means its bounded checks passed, `1` means failure, `2` means indeterminate interpretation, and `64` means an input or usage error. Reports retain `notRun` checks. They cannot establish evidence truth, actual authorization, safety, or the quality of an investigation. Importing a record does not authorize actions.

The runtime is usable in Node and browsers without third-party runtime dependencies or network retrieval. This package is private in npm: the commands above use the repository, not a published registry package.

## Review the Core investigation research

[Start with the paused study and review instructions](examples/investigations/qualification3000/REVIEW.md). The last finalized checkpoint covers **225 of 3,000** registered investigations. The next 25 await completion of independent review. Draft.17 is a research candidate. The public dataset and the Lab have their own version pins.

## Current artifacts and historical archives

| Track | Current artifacts | Meaning |
| --- | --- | --- |
| Core discovery | [Draft.14 claim checklist](examples/investigations/v14/RESULTS.md) | Review the [draft.13 pilot](examples/investigations/v13/RESULTS.md) and [eligibility of the original 100](examples/investigations/qualification3000/field/REVIEW.md). |
| Core field trial | [First 100 results, draft.11 and draft.12](examples/investigations/qualification3000/field/RESULTS.md) | Track matched investigations and [what counts](examples/investigations/qualification3000/field/PROTOCOL.md) in each group of 25. |
| Core evidence | [Can readers recover the supporting evidence?](examples/investigations/qualification3000/reconciliation/RESULTS.md) | Check the 100 opening keys, active overlap warnings, current reserve and [verification steps](examples/investigations/qualification3000/reconciliation/README.md). |
| Core intake | [When do two reports describe the same incident?](examples/investigations/qualification3000/distinction/RESULTS.md) | Check the previous reserve, [origin review](examples/investigations/qualification3000/distinction/ADMISSION.md) and [replay procedure](examples/investigations/qualification3000/distinction/README.md). |
| Core qualification | [What can an independent reader verify?](examples/investigations/qualification3000/families/RESULTS.md) | Review question discovery, disagreements over evidence, the updated reserve and [replay checks](examples/investigations/qualification3000/families/README.md). |
| Core independence | [Which investigations are independent enough to reserve?](examples/investigations/qualification3000/separation/RESULTS.md) | Review the family definitions, the updated candidate counts and the [historical measurement check](examples/investigations/qualification3000/observations/RESULTS.md). |
| Core screening | [When to review a possible repeat](examples/investigations/qualification3000/origins/RESULTS.md) | Compare alert-time warnings with later evidence and use the [enrollment checks](examples/investigations/qualification3000/origins/ADMISSION.md) before opening a cohort. |
| Core reserve | [Which investigations survive review?](examples/investigations/qualification3000/continuity/RESULTS.md) | Compare unaided discovery with recognition, see which simulations survived independent review and check for selection bias. |
| Core corrections | [When the answer stays the same](examples/investigations/qualification3000/proof/RESULTS.md) | See what other readers could recover from citations and why an unchanged count can still require a recheck. |
| Core proof | [When reviewers agree on the answer](examples/investigations/qualification3000/boundaries/RESULTS.md) | Compare agreement on conclusions and supporting records, then check what changes when a record is corrected or withheld. |
| Core discovery | [Planning before and after exhibits](examples/investigations/qualification3000/discovery/RESULTS.md) | Check what investigators ask unaided, what they catch later, and how the candidate preserves parallel questions. |
| Core evidence | [Opening questions and later discoveries](examples/investigations/qualification3000/emergence/RESULTS.md) | Measure independent discovery, premature assumptions and agreement on support across two corrections. |
| Core scope | [How independent reviewers chose the questions](examples/investigations/qualification3000/scope/RESULTS.md) | Compare unaided discovery, supplied-list recognition and agreement on sufficient proof before testing Core. |
| Core discovery | [Unaided questions and reference review](examples/investigations/qualification3000/elicitation/RESULTS.md) | Compare what investigators ask from an alert with what they recognize in a list. |
| Core reserve | [Blind reference and independence checks](examples/investigations/qualification3000/reserve/RESULTS.md) | See where source counts shrink, why readers disagree and which proposals remain on hold. |
| Core intake | [First 100 constructed investigations](examples/investigations/qualification3000/enrollment/RESULTS.md) | Inspect the reference review, independence checks and open qualification gates. |
| Core development | [4.0.0-draft.12](examples/investigations/v12/README.md) | Test explicit findings, event checks and evidence corrections against the preserved draft.11 baseline. Offline research only. |
| Core qualification | [3,000 independent investigations](examples/investigations/qualification3000/README.md) | Active research target. Separate matched investigation attempts from public records, calibration exchanges and structural tests. |
| Core measurement study | [Draft.11 scorecard and research goals](examples/investigations/qualification11/README.md) | Reproduce the paired trials, examine every question and connection, and distinguish evidence coverage from investigation quality. |
| Core investigation candidate | [4.0.0-draft.11](examples/investigations/v11/README.md) | Explicit scope guidance, four new evidence tests, dependency rechecks and 12 paired alert-only and guided simulations. |
| Core evidence trial | [Progressive evidence on draft.10](examples/investigations/progressive10/README.md) | Five paired synthetic investigations, late corrections, independent reconstruction and a review of which connections preserved scope. |
| Earlier Core candidate | [4.0.0-draft.10](examples/investigations/v10/README.md) | Shared question definitions, explicit evidence for investigative pivots and a blind review of 1,042 previously unexercised links. |
| Core investigation baseline | [4.0.0-draft.9](examples/investigations/v9/README.md) | Evidence-led navigation, independent scope and effect checks, and a per-route audit. Synthetic exercises only. |
| Investigation retest | [4.0.0-draft.8.1](examples/investigations/v8r1/README.md) | Direct attribution for verified operations and a shared handoff checklist. Tested on the original 12 case packets. Human performance remains unmeasured. |
| Investigation experiment | [4.0.0-draft.8](examples/investigations/v8/README.md) | Shorter investigations, evidence handoff, and a comparison that found lower factual coverage. Retain draft.7 as the baseline. |
| Investigation candidate | [4.0.0-draft.7](examples/investigations/v7/README.md) | Evidence-linked conclusions, coverage, stages, inventory, event counts, physical custody and an independent comparison. |
| Prior investigation proposal | [4.0.0-draft.6](examples/investigations/v6/README.md) | Evidence requirements and case-independent routing. The 866-route study is the comparison baseline. |
| Pinned qualification | [4.0.0-draft.5](examples/investigations/v5/README.md) | One Core for the original 20 cases and 100 additional synthetic cases. [Previous blind trials](examples/investigations/blind/README.md) remain pinned. The Lab keeps its v3 pin. |
| Current public graph | `0.20261016a` with 609 questions and 1,743 routes, unchanged schema `0.20260206e` | [Current routing review](drafts/core/reviews/2026-10-16-contextual-routing/README.md), 16 event profiles and 1,791 evidence scenarios. External review and independent exchange remain open |
| Historical graph release | Graph/schema `0.20260206e`; 588 questions and 1,554 routes | Preserved definitions under their original release contract; archive only |
| Founding proposal | `proposals/founding-core-v0.1.0/`; proposal `0.1.0` | Public purpose, logical contract, and proposed governance |
| Core implementation candidate | `core/v0.1.0-draft.1/`; binding `0.1.0-draft.1` | Trial JSON representation, validator, CLI, schemas, and synthetic records |

The graph release numbering convention (`MAJOR.YYYYMMDD[letter]`) remains intact. The candidate binding uses its own explicit draft identifier. Neither implies an upgrade of the other. Published `releases/` bytes are preserved, and a legacy graph does not become an investigation record by relabeling it.

Legacy identifiers such as `Q12` are meaningful only with their source graph version and digest. Use the [migration inventory procedure](docs/legacy-migration.md) before reusing them in a candidate definition. Migration must not invent criteria, evidence, actors, or decisions.

## Repository map

| Path | Purpose |
| --- | --- |
| `core/v0.1.0-draft.1/` | Executable candidate binding, schemas, examples, CLI, and check boundaries |
| `proposals/founding-core-v0.1.0/` | Founding text; proposed requirements TC-01 through TC-38 |
| `drafts/core/source/` | Editable legacy graph questions, edges, and entry nodes |
| [`examples/investigations/v5/`](examples/investigations/v5/README.md) | Reusable questions, evidence checks, case handoff, mathematical audit and two levels of replay |
| [`examples/investigations/v4/`](examples/investigations/v4/README.md) | Shared investigation draft with 20 Core-only histories, scope accounting and correction tests |
| `examples/investigations/v3/` | Five records on the same pinned Core graph, independent Vendor mappings and Business response playbooks |
| `examples/investigations/v2/` | Earlier per-case definitions and the response interpreter |
| `releases/` | Existing immutable snapshots, release catalog, and checksums |
| `standards/` | Existing graph compatibility and authoring policies |
| `tests/`, `scripts/` | Candidate checks and legacy preservation tooling |
| `docs/` | Candidate design decision, reviewer packet, migration, and release preparation |

Every [current reference investigation](examples/investigations/v3/README.md) can be followed with Core alone. Business playbooks respond to a question opening, an answer, a revision or elapsed time. Vendor mappings support collection and authorized work. Either can be used independently. Removing both leaves the same findings, route history and handoff. See the [layer contract](standards/core-vs-overlay-contract.md) and [response replay](examples/investigations/v2/README.md#reproduce-a-preview).

The Core boundary remains vendor-neutral. A business policy or vendor tool may supply context and perform authorized work; it cannot turn `unknown` into `no`, suppress conflicting assessments, or replace Core semantics under the same identity. Public profiles must remain usable without buying a vendor product.

## Legacy graph checks

Use Python 3 from the repository root:

```sh
python3 scripts/validate_release_contract.py
python3 -m unittest discover -s tests/legacy -v
python3 scripts/evaluate_entry_scenarios.py
python3 scripts/lint_core_graph_quality.py --graph-path drafts/core/tensor.core.graph.json --entry-path drafts/core/source/entry_nodes.json --output-dir /tmp/tensor-draft-quality
```

The linter applies [graph assurance policy `tensor-graph-assurance/3`](standards/graph-assurance-policy.md): structural validity, exact evidence cards, safe transitions and scenario agreement/coverage block acceptance. Historical topology scores remain visible diagnostics, with unchanged formulas and thresholds. The canonical draft selects its adjacent evidence package automatically; other artifacts need explicit criteria/scenario paths. `--draft-review` remains a compatibility spelling with the same checks. Reports pin graph, evidence and policy implementation digests and write outside `releases/`. Acceptance does not authorize publication or rewrite historical reports. See the [gate review and counterexamples](drafts/core/reviews/2026-10-11-topology-policy/README.md).

## Public participation and claims

AI security teams governing agents and autonomous systems are the first adoption audience. The contract must also work for conventional identity, cloud, endpoint, network, application, email, and file investigations conducted by humans or mixed teams.

The next gate is reproducible review and exchange by independent implementations, with disclosed losses and limitations. No institutional recognition, partnership, independent council, or stable Core approval is claimed. See the [release checklist](docs/release-checklist.md) for evidence required at each stage.

The existing [Apache License 2.0](LICENSE) remains unchanged. Proposed governance does not create a new legal entity, appoint stewards, or impose additional patent or contributor terms. Citations should identify the exact commit and candidate version; [CITATION.cff](CITATION.cff) supplies project metadata.

## Current dataset publication

The canonical active inventory is `dataset/current.json`. It pins one graph, evidence criteria, profiles, schemas and reference records. The website synchronizes these bytes; historical releases remain separate archives.

After editing source, regenerate the dataset with `node scripts/build_dataset.mjs`, run the checks, update the observed `review/templates/validation.json` record, and commit the source. Build `python3 scripts/build_current_review.py` from that committed source, verify with `python3 scripts/build_current_review.py --check`, then commit the generated package. The archive excludes its own `review/current` output directory to avoid recursion. CI rejects source drift or a different packaged dataset. Synchronize the website from the resulting clean Framework commit.

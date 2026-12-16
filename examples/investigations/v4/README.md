# One Core, twenty investigations

The [catalog](shared/catalog.json) pairs twenty synthetic investigations with [one Core definition](shared/core.definition.json). Each record pins the same version and SHA-256. The definition compiler reads the previous pinned definition and the source criteria. Cases can select routes and supply observations. They cannot create questions or edges. No Vendor mapping, Business policy, outside service or operational action is required.

This is the next investigation draft, **4.0.0-draft.1**. It uses the existing 0.1.0-draft.1 exchange binding. The v3 Lab, the public graph dataset and immutable releases keep their separate version identities. The local draft has not been ratified or deployed.

## Read a case

Start with [case 16](shared/16.record.json). The source describes 240 reports read and one confirmed destination copy. The inventory accounts for one named file and 239 unnamed positions in the source count. Those positions do not create evidence about filenames, recipients or writes. A negative result needs an adequate basis for exclusion. The operator and approval findings remain separate.

Every case starts at one of Q1 through Q7. A decision can open several leads. To see what a later finding actually used, inspect its assessment inputs. Each includes an observation. The final handoff names every assessment, including the unknowns. A positive handoff means the work has been accounted for. It does not close an incident.

| Capability | Where to inspect it |
| --- | --- |
| Parallel inquiry | Cases 08, 13, 17 and 19 assess effects despite failed or uncertain attribution. [Routing](routing.mjs) verifies bindings, selected transitions, repeat progress and resume prerequisites. |
| Bounded scope | [Inventory](inventory.py) handles individual dispositions, source copies, conflicts and revisions. Cases 01, 04, 05, 07, 13, 15, 16 and 20 use the same question with their own populations. |
| Reconciliation | [Evidence](evidence.py) preserves incompatible observations and groups shared sources. Case 14 has one source behind two consoles. [Timeline](timeline.py) rejects incompatible cohorts and handles gaps, reversals and sustained recovery. |
| Corrections | [Replay](replay.mjs) follows explicit reasoning references and requires a selected review. [The receipt test](late-receipt.mjs) updates one inventory position and checks the four affected entries while preserving the independent operator finding. |
| Consolidation | [The reducer](consolidate.py) requires equivalent meanings, boundaries, interpretation profiles and exact unchanged routes. Q144 maps to Q88 for lookup. Q43 and Q76 stay distinct because a new incoming route changes their use. Archives and rules retain their historical pins. |

The starting review draft had 633 questions. Thirteen additions and 41 aliases across 39 groups leave 605 active questions. The draft has 1,894 guarded transitions, 139 route aliases and 150 questions structurally reachable from the primary starts. Other questions support focused entry and evidence-qualified resumption. The strict checker requires an earlier matching record in the supplied history for a gated resumption. It cannot import missing context from an outside case manager.

## Reproduce

Use Node 24 and Python 3.11 or later from the framework root with the repository dependencies installed. The normal framework check includes this suite.

```sh
npm run check:foundation
output="$(mktemp -d)"
python3 -B examples/investigations/v4/build.py --check --out "$output"
python3 -B examples/investigations/v4/report.py "$output"
```

Open `ORCIRA-foundation.html` in the export. The export includes `coverage.csv`, the original case observations extended with new inquiries, the shared graph, the 20 records and two separate snapshots of a hypothetical late receipt. Run the builder without `--check` to intentionally regenerate the files in `shared/`. The report is offline and read-only.

## Acceptance and limits

The [original review](../../../review/core-investigations/README.md) identified 46 follow-up needs. The [fixture expectations](acceptance.py) require specific assessed visits, outcomes and selected scope checks. Each missing or different required outcome is rejected. The test suite also challenges every handoff with a missing branch and every case with an invalid transition. Generated data must match the saved records byte for byte.

All 20 prior checks and the 12 partial and 14 open checks now have an exercised investigative route. New evidence was not assumed to make the results positive. The 20 cases select 204 distinct routes across 119 questions. They cover 312 assessments, 57 decisions with multiple leads, 48 assessments combining earlier findings before handoff, and 89 unknown results. The extra receipt is a counterfactual outside those totals.

These are authored case traces and a strict profile for complete ordered histories with one handoff. The software checks identifiers, structure, selected dependencies and supplied evidence assertions. It does not authenticate raw source material, prove a source was complete, establish that a machine would independently select the same leads, or demonstrate comprehensive coverage of every graph route. Each review of a correction must examine its meaning. A change of conclusion requires an updated assessment and handoff. No local rule is migrated automatically.

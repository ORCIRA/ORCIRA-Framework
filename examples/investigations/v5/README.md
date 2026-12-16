# ORCIRA investigation draft 4.0.0-draft.5

**One Core, two tests.** Can every question be reached with the required evidence? Can an investigator use those questions to record a defensible answer? The mathematical checks cover the first. The case replays demonstrate selected examples of the second. An independent analyst still needs to test how easy it is to find the right questions.

The [definition](shared/core.definition.json) contains 607 questions and 1,922 guarded transitions. The [expected results](shared/results.json) pin the definition and both levels of testing. The [previous draft](../blind/README.md), published graph, Lab, Vendor and Business layers remain separate. Both levels use only Core.

## What changed and why

1. **Start with evidence.** The previous draft asked 158 questions to supply their own prior answer before a first visit. Cite the earlier matching record and validated event for the same domain, subjects and time window. Now the new assessment supplies its own direct observation. This opens 94 more downstream questions. The rule also applies to 72 questions reached only by a transition.
2. **Hand off the whole case.** A stopped lead can have no outgoing edges. Once every selected lead is assessed, open the existing handoff question as a case review, or take an existing handoff transition. Index every active assessment in the decision and cite the prior findings in the handoff assessment. Preserve unknowns and review affected findings when evidence changes. A handoff documents the work and makes no claim of incident closure.
3. **Edit reusable questions once.** The [catalog](TEMPLATES.md) uses 127 bodies and 42 binding shapes. Its migration check regenerates the previous draft byte for byte. Draft.5 changes the entry and evidence rules while preserving the questions and transitions.
4. **Keep six similar IDs.** The [comparison](ALIASES.md) reviewed all 183,921 pairs. Of 509 pairs with the same five meaning fields, three survived comparison of neighboring routes. Historical references distinguish Q505 and Q515. Swapping Q235 with Q291 requires swapping Q315 with Q371 as well. No IDs or aliases were added or retired.
5. **Make the checks repeatable.** The default `npm run check` includes `check:qualification`. It compares the rebuilt definition, topology, duplicate analysis, original records, negative controls and Level 2 totals with the reviewed artifacts. A changed count requires an explanation and a new review. Earlier versions remain available for replay.

## What the math establishes

| Supported starting conditions | Distinct questions | Distinct transitions |
| --- | ---: | ---: |
| Seven primary starts | 152 | 653 |
| Union of 67 fresh starts | 217 | 848 |
| Prior draft with supported resumes | 355 | 1,218 |
| This draft with supported resumes | 607 | 1,922 |

The [audit](math_audit.py) starts from fresh entries, follows directed transitions and adds resumable entries when a prior proof is available. It repeats until no new questions appear. The [structural tests](probes.mjs) construct synthetic histories with concrete bindings and proof references. Each transition has a witness with one fresh start and rejects each of the two other guard answers. The suite checks all 1,545 nonterminal question and answer groups, 1,587 distinct ordered pairs and 5,810 negative controls in the structural probes alone.

- **One versioned graph has several entry points.** From one fresh start, at most 156 questions are reachable by transitions. The upper bound including compatible resumes is 546. The 607 total is a union across supported histories. The handoff question is a conditional case entry and is excluded from the 336 ordinary entries.
- **Fifteen questions have no incident transitions.** They are retained-assessment reviews with explicit resume requirements. Ignoring direction, the other 592 questions form one component. Two components contain directed cycles, one with 82 questions and one with the `relation` self-loop. Repeated assessments of the same question and scope require new evidence. This does not prove termination under an unlimited stream of new evidence.
- **Case transfer is independent of branch topology.** 400 questions have some directed path to handoff. From 48 there is a choice after each answer that guarantees reaching it. From 28 every choice leads there. These counts include handoff itself. At all 91 other terminal questions, a retained finding alone fails case review. A separate inventory with an explicit unknown passes.
- **Concentration deserves review.** Removing Q1 disconnects 23 other questions from the remaining primary starts in the structural deletion test. Individual deletions are diagnostics. They ignore proof loss and do not authorize removal. The generated CSVs include losses per question, guarded edge and endpoint pair.

## How to validate an investigation

Validate the bundle against the exact definition bytes and check composition first. Then call [checkInvestigation](routing.mjs). The historical exchange format alone does not enforce this draft's supplemental rules. Use `checkRoutes` only when evaluating navigation without full handoff readiness.

- At a resumed entry map each required key in `QuestionInstance.metadata.resume` to earlier assessment IDs. Cite those same proofs as assessment context inputs. This makes a correction to the proof propagate to dependent findings. A transition records which lead was selected. It does not transfer the parent conclusion.
- For a visit marked `assessmentEvidence = visit-bound`, link each decisive observation to the visit ID in `metadata.examinedFor`. Supply its method, statement, same event window and earlier evidence references. A yes requires a supporting observation. A no requires a contradicting observation. Retain other evidence and explicitly state why an unknown is unresolved.
- A fresh handoff cannot start a case. The active inventory must include exactly one answer for every visit. Both the handoff's reasoning and decision index are checked independently. A later correction triggers review of affected entries. A later substantive visit needs a refreshed inventory.

The [worked examples](resume.mjs) exercise cloud scope, time uncertainty, incomparable units, process ancestry, a measured change and a retained finding. The revision tests require the validation, its dependents and the handoff to be reviewed while preserving the independent first assessment. These two examples stay outside the 120-case totals.

## Read the results

| Test set | Case records | Assessments | Unknowns | Question IDs | Transition IDs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original investigations | 20 | 312 | 89 | 119 | 204 |
| [Level 2](level2/README.md) | 100 | 513 | 32 | 58 | 92 |
| Combined | 120 | 825 | 121 | 122 | 244 |

The original twenty preserve their recorded entries apart from the definition pin, derived namespace and required observation links. Their 46 follow-up checks include 12 formerly partial and 14 formerly open items. A separate late-receipt test reopens four dependent entries. The reviewed inventory still contains unknowns.

The additional 100 share 55 question IDs and 52 transition IDs with the first 20. They add `content`, `contribution`, `sufficiency` and 40 transitions. All 120 stay inside the primary region. Together they leave 485 questions and 1,678 transitions unvisited by these authored histories. This is evidence of reuse and a strong reason to test discovery of specialist questions before deciding which ones belong in Core.

## Reproduce

Use Node 24 and Python 3.11 or later from the Framework root after installing the locked dependencies. No network requests are made by the qualification suite.

```sh
npm run check:qualification
python3 -B examples/investigations/v5/qualify.py --out /tmp/orcira-draft5-review
```

The second command retains the offline HTML reader, records, ranking, per-case CSV, math tables and controls in a new or empty folder outside the checkout. The offline reader's narrative describes this pinned version. Update it alongside any future reviewed result. The replays check authored judgments, evidence links and routes. They do not establish source authenticity, independent agreement, deployment or standards adoption.

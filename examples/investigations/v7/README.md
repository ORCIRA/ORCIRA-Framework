# ORCIRA Core · 4.0.0-draft.7

This local research candidate keeps one [versioned graph](shared/core.definition.json) separate from investigation records. Business rules and vendor actions are optional. They supply neither investigative arrows nor proof. The public dataset and Lab remain on their existing versions.

## Investigator guidance

Start with the scoped question that fits the evidence. A transition authorizes a question, never its answer. A different source, interval or event needs an explicit link. A separate lead can start while another is unresolved. Keep the earlier visit when new evidence changes an answer.

| Problem | What to do |
|---|---|
| Conclusion combines findings | Preserve the exact proposition, outcome and scope, every required assessment and its role, and the underlying exhibits. A conclusion stays in the record. |
| A match exists | Ask which object version, sources, audience and interval the match covers. Audit collection, retention, query and timing separately. |
| A request reached a queue | Keep commitment, dispatch, receipt and recovery distinct. Repeated stage checks keep the transaction and revision, change the named stage and require fresh supporting material. |
| A group includes missing replies | Keep an individual result for every listed member, including silent, failed, stale or conflicting results. An inventory can be resolved even when some member answers are No. |
| Multiple reports agree | Establish whether a particular assertion was copied. Group occurrences by namespace and event ID. Keep a lower bound when the exact count is unavailable. |
| A person is assigned a device | Test the actual physical transfer using a stable hardware identifier and contemporaneous evidence. Later use is a separate fact. |

The four new questions are **member**, **lineage**, **distinct** and **custody**. The [authoring rules](author.py) retain all 522 existing IDs and all 804 previous answer-dependent arrows. There are now 526 questions, 877 arrows, 72 fresh entries and 254 conditional resumes. Each added link includes its evidence rationale and any fields that must be retained across visits. The definition is pinned to draft.6 SHA-256 `b1e21203703a9c63a0c9caf8242373304292b4ff984f2ac8a347247693b83f21`. The candidate digest is `495c8613b977321f1cadbc9f46946bc60eb69ad654475e21909805cb82e45994`.

## Receiver and limits

Use [validateInvestigation(record, plan)](validate.mjs) with a trusted plan prepared separately. It verifies the pinned historical exchange, sole Core composition, scoped [routes](routing.mjs), [conclusions](conclusions.mjs) and [structured results](evidence.mjs). A pass means the supplied declarations agree. An independent reviewer still checks authenticity, source completeness, the interpretation of observations and whether the plan omitted a necessary premise.

- Each result in [the examples](results.test.mjs) attaches to assessment metadata under `result`. In a full record include the actual visit subject bindings and window. Each contributing exhibit must be present on an active direct observation. A proposed event count also needs the corresponding numerical target in the plan.
- [Integrated tests](evidence.test.mjs) show scoped stage, receipt, inventory, custody and coverage examples. [Conclusion examples](conclusions.test.mjs) show how a join carries supporting, contrary or contextual inputs. A resumed question still needs the earlier scoped evidence required by draft.6.
- The synthetic [routing challenge](challenge.mjs) deliberately exercises navigation separately from the detailed result profile. The two versions share visit checks and the test harness. Their definitions, identifiers and records remain distinct. Prior records must be re-evaluated against the original sources, never simply repinned.
- The [historical replay](replay.py) reuses the original authored scenarios and visit plans. It indexes each scoped assessment as a conclusion, including its prior dependencies. Thirty-two visits have [explicit result mappings](profiles.py). Their historical collection windows describe available resolution. Receipt handles identify local source observations. The replay generator writes both the plan and the record, so it tests consistency, not independent discovery of all necessary premises.

## Fresh comparison

Two independent authors produced ten fictional packets. A separate reviewer selected three claims per packet before the runs. The [protocol](trial/inputs/protocol.md), task, key, exhibits and both definitions were hashed before launch. Four fresh contexts per draft received only their assigned graph, the same task and the same evidence by instruction. This was a same-model comparison with no enforced file isolation. The [eight submissions](trial/observations) were kept unchanged.

[Masking](trial/mask.py) removed investigator labels, question IDs, navigation, arguments and version information from the answer text used for grading. Each of five model reviewers graded two packets for both arms, with the exhibits, key, explicit step claims and findings. Separate reviewers inspected question use in two submissions each. The [ratings](trial/reviews) are judgments. Different reviewers can interpret boundaries differently. No human analyst was enrolled.

| Measure | Draft 6 | Draft 7 |
|---|---:|---:|
| Runs with any reported obstacle | 36 / 40 | 25 / 40 |
| Individual reports | 62 | 34 |
| Visits | 309 | 423 |
| Allowed directed moves | 204 / 204 | 275 / 275 |
| Linked findings | 321 / 418 | 342 / 400 |
| Supported reference claims | 115 / 120 | 115 / 120 |
| Partial reference claims | 5 | 5 |

A linked finding cites at least one admissible step and the union of the cited steps includes every named exhibit. This is a mechanical citation check. It does not establish semantic sufficiency. Compact maps omit full typed bindings and timestamps. Only the full histories went through the exchange receiver. The counts represent ten targeted scenarios, repeated across model contexts. They do not estimate SOC performance or elapsed investigator time.

## Reproduction

Run from the Framework root using Node 24 and Python 3.11 or newer with assertions enabled. The short check verifies the definition, full receiver examples and frozen trial metrics. The structural and exchange checks are separately reproducible.

```sh
npm run check:core7
v=examples/investigations/v7
out=$(mktemp -d)
python3 -B "$v/structure.py" "$v/../v6/shared/core.definition.json" "$v/shared/core.definition.json" "$out/regression"
node "$v/challenge.mjs" --exchange --out="$out/regression"
python3 -B "$v/trial/report.py" "$out"
```

The 47-source archive is included with the study package. To reconstruct those records, use the package's reproduce/histories directory.

```sh
python3 -B "$v/replay.py" /path/to/reproduce/histories "$out/replay"
node "$v/verify.mjs" "$out/replay"
```

Open ORCIRA-draft7.html from the output directory. These commands regenerate results from the retained evidence and judgments. Future independent trials need unfamiliar packets.

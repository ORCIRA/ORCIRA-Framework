# ORCIRA Core 4.0.0-draft.8

**Research candidate. Keep draft.7 as the comparison baseline.** Investigators took fewer steps in the main trial but left more material questions unanswered. A checklist helped in a small follow-up. The [candidate graph](shared/core.definition.json) is separate from an investigation, any product integration and any local decision to act. The graph has 527 questions, 885 guarded transitions and 73 fresh starts. Another 254 entries require earlier evidence. Neither the Lab nor published releases change here.

## One process for people and agents

1. Choose an eligible question. Write one testable claim about a specific subject, event and interval. Record Yes, No or Unknown, a short reason and the exhibits that support it. Keep contrary evidence.
2. Follow a connection only when it opens a distinct material question. Reference the earlier step and any additional premises. Branches can run in parallel. A connection permits asking a question. It supplies no evidence for the answer.
3. For a group, use one inventory per roster, test and time. Retain a dated, cited result for every known member. A supported No for a member is a known result. The group assessment is Yes when the roster is intact and all results are known, No for a proven roster defect and Unknown for an unresolved boundary or result. Open another visit for a changed test, changed snapshot or fresh evidence.
4. Record what the evidence settles, including exclusions. If five members were due and only three have current results, report the shortfall separately from the two unresolved states. The [handoff checklist](review.txt) helps catch missing conclusions without duplicating the investigation.
5. For Unknown, explain what is missing and what evidence would resolve it. Pause that lead. Continue other inquiries and keep the earlier record if the lead reopens.

**Example from P07.** The tool desk released die BD-381. A second transfer was disputed. A clear engraving and a press record showed the same die in use. Neither identified the operator. All four draft.8 investigators independently recorded the same sequence of answers, Yes, Unknown, Yes, Unknown. All twelve reference answers for this packet were supported in each draft. Visits fell from 37 to 16.

## Tools and boundaries

- [Compact format](trial/inputs/task.txt) uses one-based parent, dependency and finding references. A zero parent means entry. Each standalone rehearsal file also carries version `4.0.0-draft.8`. The offline desk opens the twelve synthetic practice packets. Export each case before closing. No server or persistent storage is needed.
- [Shared checker](analyst.mjs) handles entry proofs, reference order, answer guards, local exhibits, row structure, stated gaps and linked findings. The desk offers eligible entries, follow-ups and an editable row summary. The [CLI](agent.mjs) reads the same exported file. Its optional step number selects a lead. It also reports unlinked findings. A partial map with no structural errors can still omit material conclusions. A suggested summary counts reported rows only. Check membership against the external manifest. The row suggestion was added after both trials.
- [Strict receiver](validate.mjs) takes a historical record and an independently supplied plan. It checks the pinned graph digest, exchange and composition, evidence bindings, versioned routes, typed results and conclusion premises. The checker cannot verify the truth of exhibits or protect against jointly fabricated evidence and plans. Compact maps lack full typed histories and must never be treated as receiver passes.
- [Detailed checks](evidence.mjs) require a matching pause on the assessment and planned visit for active Unknowns with gap, reopening condition and direct exhibit IDs. Reopening the same question, event, bindings and interval requires a new visit referencing the earlier pause as context and fresh evidence. A new event keeps its own scope. See [examples and rejection tests](evidence.test.mjs).

## Connections and evidence

The new `asset-use` question asks if a particular physical item participated in a dated operation. All three custody answers allow a separate inquiry into observed use, and all three use answers allow a separate transfer inquiry. Both directions retain the item. Confirmed use allows attribution for the same operation, system and time. Unresolved use permits checking collection coverage. These eight links never require Vendor or Business actions. Earlier guards stay intact.

An observed operation requires a physical identifier or a time-valid unambiguous mapping. A No requires authoritative exclusion or a unique operation tied to another item. Unresolved evidence remains Unknown. Naming a person requires independent direct origins and checking delegation and unattended operation. A negative operator finding requires affirmative evidence of unattended execution. A loan receipt alone settles none of these questions.

## What the comparison measured

[Main protocol](trial/inputs/protocol.md) and [secondary protocol](holdout/inputs/protocol.md) identify which claims were frozen in advance. Investigators could read the assigned version and were blind to the key and competing answers. Graders saw [masked](trial/mask.py) claims, citations, rows and gaps without routing, version or investigator labels. The masking removed basis text. Some answers included context only in their basis. [Scoring](trial/grade-instructions.md) therefore measures explicit reporting quality. The audit separately checks the submitted paths. Four additional reviewers checked the main steps against question criteria and identified two unsupported source descriptions in P05. Neither changes the recorded dispatch outcome.

| AI investigator group | Runs | Visits | Rows | Findings linked | Fully supported reference answers |
|---|---:|---:|---:|---:|---:|
| Main, draft.7 | 48 | 272 | 108 | 304/304 | 136/144 |
| Main, draft.8 | 48 | 153 | 88 | 210/210 | 120/144 |
| Follow-up, draft.7 | 12 | 69 | 30 | 101/101 | 36/36 |
| Follow-up, draft.8 | 12 | 44 | 31 | 78/78 | 35/36 |
| Follow-up, draft.8 with checklist | 12 | 54 | 24 | 106/106 | 36/36 |

The primary efficiency criterion failed because factual support declined. All 12 main packets took fewer aggregate visits. Seven had fewer fully supported answers, four tied and one improved. The six follow-up packets used similar problem types with fresh exhibits. The checklist group received the exact [review text](review.txt) appended to the task. It wrote more findings and cited more exhibits in those findings than the draft.7 group. This follow-up did not rescore the original missed claims. It cannot establish equal accuracy. All sessions used one model family. Neither trial measures human time, effort or real-world response performance.

## Reproduce locally

Run from the Framework root with Node 24 or newer and Python 3.11 or newer, assertions enabled. The npm check regenerates the trial summaries from submitted records and stored judgments in a temporary directory. It does not regenerate investigator choices or reviewer judgments.

```sh
v=examples/investigations/v8
out=$(mktemp -d)
npm run check:core8
python3 -B "$v/desk.py" "$out/ORCIRA-practice.html"
node "$v/trial/study.mjs" "$out"
python3 -B "$v/structure.py" "$out/regression"
node "$v/challenge.mjs" --exchange --out="$out/regression"
```

After exporting a practice record, run `node examples/investigations/v8/agent.mjs path/to/case.json 1`. The last argument is optional. The study bundle additionally includes the 47 original source histories, a complete reconstruction script and a browser export. [Replay](replay.py) applies the scoped [reopening conditions](reopen.json) to new copies and [verifies](verify.mjs) missing-detail, missing-pause and changed-premise controls. These historical annotations were authored with knowledge of the cases. They test compatibility independently of blind performance.

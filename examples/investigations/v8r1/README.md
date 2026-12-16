# ORCIRA Core 4.0.0-draft.8.1

This local revision keeps the [original draft.8](../v8/README.md) and draft.7 definitions intact. Its [pinned definition](shared/core.definition.json) has the same 527 questions and 890 directed links. The five new links and the handoff policy live in one graph used by both the offline desk and the agent CLI. No Vendor or Business layer is required.

## Ask who acted without inventing a session

A record matching an account action starts an inquiry. Confirm the evidence can support the interpretation of that exact action before asking about an operator. For example, [P03](practice-P03.json) follows Q1 → Q155 → operator. Separate branches check assignments. A shared identity and two people on duty leave personal attribution Unknown.

| Eligible source, with a Yes answer | Scope retained |
| --- | --- |
| Q155 or Q150, verified primary or independent account action | The same selected event, verified operation, system and time window |
| Q153 or Q83, verified primary or independent control-plane operation | The same event, operation ID, system and time window |
| commit, confirmed change | The same committed operation, event, system and time window |

The [route checker](routing.mjs) binds the observed operation to the selected record and any required matching proof. The source visit and external plan supply a digitalOperation context with operationId, systemId and observedAt. The observation supporting the link must come from that source. The operator assessment references the prior assessment as context. Local identifiers must resolve to the observed event.

The [receiver](validate.mjs) checks graph digest, exchange, composition, evidence and conclusions. See [attribution examples](attribution.test.mjs) for operationEvidence, source bindings and invalid rewrites. The [evidence rules](evidence.mjs) require two independent sources for a person and affirmative execution evidence for unattended operation. The records must be distinct from the event log. Unknown requires a gap and a reopening condition. The receiver cannot verify the authenticity of external exhibits.

## Use the same review in either direction

Open the offline desk, choose a case or import a single case file, and record findings. Save draft at any time after recording a step. Handoff shows five checks and links each decision to the findings reviewed. A check that does not apply must be marked explicitly. Save the reviewed copy before closing the tab. Importing a new record for an active case asks before replacement. Changing recorded content restarts the review.

For an agent, read metadata.reviewPolicy.handoff, use one-based finding references and apply the [compact task](trial/inputs/task.txt). Scope and evidence always apply. Evidence must include every finding. Inventory requires a coverage review. Possession, use and operator steps require attribution review. The five decisions are scope, coverage, events, attribution and evidence. An empty list records an inapplicable check. Preserve alternative explanations and separate unresolved individual states from a known shortfall in group coverage.

Run from the Framework root with Node 24 or later and Python 3.11 or later.

```sh
v=examples/investigations/v8r1
out=$(mktemp -d)
python3 -B "$v/desk.py" "$out/ORCIRA-desk.html"
node "$v/agent.mjs" "$v/practice-P03.json" 2
node "$v/agent.mjs" "$v/practice-P03.json" --finalize > "$out/P03-handoff.json"
node "$v/agent.mjs" "$out/P03-handoff.json" --check
```

The [shared handoff checker](handoff.mjs) verifies recorded categories and links. Finalization requires a valid compact record with supported paths to every cited exhibit. A digest covers the graph pin, evidence packet, case and review. It detects accidental changes and can be recomputed. It is neither a signature nor proof of human review. A compact handoff is distinct from a full typed record, an authorization to act, or a claim that the case is closed. The 47 historical records were checked as evidence histories without inventing retrospective sign-offs.

## Original twelve cases

Four new AI investigators per group received the same original exhibits and reporting task. The new common instruction asks for any review fields required by each assigned graph. Investigators saw their assigned graph without the key or previous answers. The [protocol](trial/inputs/protocol.md) and [input digests](trial/inputs/frozen.sha256) were recorded before the new submissions.

The [masker](trial/mask.py) mixed eight archived replies with eight new replies per packet. A new reviewer per packet applied the [grading instructions](trial/grade-instructions.md) without author, round, version, navigation or checklist labels. Presentation style can still provide clues. [Recovery analysis](trial/recovery.py) compares four responses per proposition without pairing across trials. [Reporting](trial/study.mjs) independently audits the submitted links and preserves the [secondary review](trial/audit/) of question and source usage.

| Comparison | Draft.7 | Candidate |
| --- | ---: | ---: |
| Original scores | 136/144 | 120/144 |
| Same replies graded again | 136/144 | 124/144 |
| Fresh replies | 134/144 | 143/144 |

All 17 original shortfalls across seven propositions were recovered. One original advantage explains the earlier net gap of 16. The revision earned six additional points elsewhere. The remaining partial was packet P09, question two, investigator F. A negated conclusion about revision 8 did not establish what the recorded action meant for either revision.

The revision used 151 visits versus 299, with zero reported obstacles versus seven. It produced 492 findings versus 371 plus 1,601 checklist references. All 48 revised submissions passed the compact review. Supplemental review flagged three statements in the revised group and four in the baseline. A linked record still requires a substantive review. These are AI results on known synthetic packets. Reusing the cases does not establish generalization or human speed.

```sh
npm run check:core8r1
node "$v/trial/study.mjs" "$out"
python3 -B "$v/structure.py" "$out/regression"
node "$v/challenge.mjs" --exchange --out="$out/regression"
```

The study bundle includes the archived histories, QA files and a reconstruction script. Reproduction recomputes the results from sealed submissions and judgments. It does not resample the investigators.

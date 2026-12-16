# ORCIRA Core 4.0.0-draft.9

Local research candidate. The graph defines investigative questions, evidence and permissible follow-ups. It has one public layer, zero imported definitions and no instruction to execute a response. The reference receiver and simulations exercise the graph separately. Draft.8.1 remains the frozen comparison.

## One investigation

An incomplete mail archive had no delivery record. An independently verified mailbox journal established delivery and identified the attachment. That opened three parallel lines.

| Investigation | What the evidence established |
|---|---|
| Delivery | Q5 No → Q12 Yes → Q147 Yes → part Yes. The first No describes the search in one archive. |
| Capability | part → artifact-risk Yes. Two analyses of this revision met the stated criterion. Execution remains a separate question. |
| Local copy | part → bytes Yes → part-trace No. An identical local file predated the message. |
| Visibility and use | part → display Yes. A preview appeared. Separately, bytes → use Unknown. No process record established that this file was opened. |

See trial/packets.json and trial/retest/R1.json for the exhibits and actual visits. A result permits selecting a lead. It cannot answer that lead. A stop, a pause for additional evidence and a return with a new observation are all legitimate. Branches can proceed independently.

## Changes grounded in investigative practice

- [NIST SP 800-61r3, DE.AE-04 and RS.AN-03](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-61r3.pdf#page=36) describes estimating scope and impact and reconstructing events. Check the affected population and measured impact even while cause, operator or a proposed relationship is disputed. A failed hypothesis should not discard verified observations.
- [Microsoft's phishing investigation playbook](https://learn.microsoft.com/en-us/security/operations/incident-response-playbook-phishing) traces recipients, message delivery, interaction and endpoint behavior. Core separates those facts and omits the implementation instructions. Rule creation alone no longer routes directly to byte equality or process execution.
- [Joint event logging guidance](https://www.cyber.gov.au/publication/best-practices-for-event-logging-and-threat-detection) informed the checks for identifiers, event time and clock differences. Test precedence explicitly. Overlapping uncertainty ranges cannot establish strict order.
- These are design interpretations. The sources do not certify this graph, individual links or frequencies of use. All experiments here use simulated material and AI readers.

| Definition | Frozen baseline | Candidate |
|---|---:|---:|
| Questions | 527 | 524 |
| Directed answer-specific links | 890 | 1,347 |
| Fresh starts | 73 | 83 |
| Starts requiring prior evidence | 254 | 247 |
| Questions reachable from fresh starts by links alone | 200 | 205 |
| Reachable when proof-based starts are included | 527 | 524 |
| Links on directed cycles | 230 | 330 |

Nine redundant questions were consolidated after matching their definitions, entry conditions and destinations. Aliases preserve old identifiers. The response proposal and handoff checklist left Core. The authorization test only asks what an identified source covered at the relevant time. The metric follow-up asks what was measured. No severity, assignments, notifications, remediation, workflow state or vendor actions are selected.

Seven new tests distinguish file origin, bounded harmful capability, visibility, a named person's role, a minimum number of distinct personal actions, event order and receipt of any payload. A partial transfer can establish some bytes arrived while the complete version remains unverified. Direct entry is possible from a final operation record, receipt or grant decision with its own evidence.

All 517 surviving questions received wording or usage changes. Every retained link carries a reason and activation condition. Eight links retired and 465 were added, including 181 after No and 186 after Unknown. Exact identifiers remain fixed on relevant transitions. Changing from a collection to a child resource needs an evidenced relationship. Seven new tests have machine-checked observation profiles. Older rules vary in how much they check mechanically.

## Navigation

Use eligibility.mjs nextQuestions(record, plan, assessmentId, {topic}) on an accepted snapshot. The optional topic is a display preference only. The plan argument is an expected evidence specification supplied to the receiver. It is unrelated to operational response. A passing result offers groups of choices without selecting a next step. Each route retains its own ID, trigger or proof candidates, context and guidance. The caller must supply the actual scoped evidence and validate the resulting record. The lower-level selectors assume an already validated history.

The selector groups 247 specialist starts into 12 types of test across seven domains. A validated event offers at most ten such groups in the fixtures. For example, Q171 and Q227 share a prompt but have different continuations. Both remain accessible. Previously visited questions are marked for deliberate rechecking. All 27 metric questions without ordinary arrows are accessible through proof checks. They cannot be entered from an unrelated event. This grouping was tested separately after the AI trials.

## What the runs show

| Four targeted synthetic packets, five propositions each | Correct verdicts | Directly supported by a cited route | Visits |
|---|---:|---:|---:|
| Draft.8.1 | 20/20 | 13/20 | 30 |
| Initial candidate | 20/20 | 16/20 | 21 |
| Revised draft.9 | 20/20 | 20/20 | 24 |

Separate AI contexts received one packet and one graph. Four additional AI readers graded anonymous maps against the scoped question definitions. A supported answer had to be correct, cite the required exhibits, reach them through eligible visits and receive a direct grade. Compact maps check navigation and cited meaning only. The same four packets informed the revision and were repeated by new readers. Treat this as development evidence. The 20% reduction in visits is specific to this exercise. No claim about elapsed time, general accuracy, humans or live SOCs follows.

| Other checks | Result and scope |
|---|---|
| Structural | All 1,572 source outcomes, 1,347 links, 115,195 nonempty branch selections at individual forks, 660 changed-answer returns, 2,708 exchange checks and 13,983 negative controls. These are local tests. Loops permit unbounded sequences. |
| Archived navigation | 366 compact maps retained 2,329 visits and 1,492 transitions. The old D03 F8 missing citation remains outside navigation credit. |
| Historical projection | 2,620 earlier simulations across 20, 100 and 2,500 cohorts. The projection retains 9,467 investigative visits and 4,953 moves. It compares identifiers, route selection and declared fields. |
| Detailed subset | 47 of those histories were reconstructed. All 336 retained claims passed consistency checks, including 74 unresolved findings. Five terminal response proposals were archived separately. There were 27 identifier reconciliations and two evidenced child-resource links. The replay and its expected evidence specifications share a generator. |
| Other review flags | The projection flagged 63 histories including the 47. For the other 16, history-review.json records a focused reading of the affected observations. Thirteen predicate checks retained their historical answers. Seven scope checks need a verified mapping or separate inquiry, with overlap. These 16 have no new full record or receiver pass. |

The coverage inventory counts the union of the projected histories, compact routes and final four exercises, without double counting the detailed subset. Only 131 questions and 305 links appear at least once. An appearance does not demonstrate the link is necessary or sufficient. The other 393 questions and 1,042 links have structural checks only in this comparison. Of 708 outcomes with no direct continuation, some warrant a separate start or a return when new evidence arrives.

The next trial should use unseen, evidence-only examples. Start with the 236 unused routes that depart from an observed question and are new or follow No or Unknown. Test each with supporting, contradictory and incomplete observations. Compare near-duplicate specialist questions for distinct evidentiary value before adding further links. Treat the 708 stop outcomes as candidates for review alongside existing arrows.

## Reproduce

Requires Node 24 and Python 3.11 or later. In the repository run npm run check:core9 for the pinned definition and unit tests. For the complete package open ORCIRA-Core.html offline. From the extracted draft9-core folder run the following with a fresh output path.

```sh
sh framework/examples/investigations/v9/reproduce.sh ../rechecked histories
```

The script replays archived AI submissions and grades. It does not call a model or obtain new external evidence. To reconstruct the exact agent and grader inputs use python3 -B trial/study.py /new/folder --prepare from v9. The original trial/prepare.py is preserved as a member of the original input hash manifest and reads the version present at execution. Use study.py to reconstruct the earlier pilot by digest.

- questions.csv, outcomes.csv, edges.csv and retired.csv give the full audit. The explorer can filter to items with no examples.
- needs-examples.csv prioritizes the 236 routes described above, then other seen sources, cycles and the remaining links. Priority describes test order only.
- checks/challenge.json reports the fast sample. complete/sweep.json records the separate complete local fork sweep. The two counts overlap.
- historical-review.csv, legacy/, replay/ and compact/ distinguish source diagnostics, projection, strict reconstruction and navigation.
- trial/trial.csv shows individual answers, visit references and grades. Raw materials are under framework/examples/investigations/v9/trial.
- The candidate lives in shared/core.definition.json. Its SHA-256 is d1a4a9c456cf8d101e1acef856345e8eaac430d5668b54c5c4bcc29986766372. The pilot used the same draft label with a different digest. Only the final digest passes validate.mjs.

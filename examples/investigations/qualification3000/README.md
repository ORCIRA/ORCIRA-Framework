# ORCIRA Core | Qualification toward 3,000 independent investigations

**Study paused.** See the [independent review guide](REVIEW.md) for the status of cases 226–250 and the public checks.

**[225 of 3,000 registered investigations finished and independently reviewed](series/225/RESULTS.md)**. The [first 100](reliability/RESULTS.md) used historical reports. The next 125 were offline simulations. Four earlier cases remain flagged and included. No graph has qualified. The [final reserve](GATE.md) stands at 0/500.

| Registered cases | Finding and decision |
|---|---|
| [1–25](archive/RESULTS.md) | Distinguish the issue an investigator should pursue from the answer they cannot know yet. |
| [26–50](disclosure/RESULTS.md) | Preserve material unknowns. Test a [question about personal viewing](disclosure/VIEWING.md) after the frozen comparison. |
| [51–75](custody/RESULTS.md) | Keep the same person, item and action in the question and answer. [Opening a message and reading an attachment](custody/MESSAGE.md) illustrate the gap. |
| [76–100](reliability/RESULTS.md) | Ask what remains unknown and what would settle it. Preserve both ends of [time ranges](reliability/TIMING.md). |
| [101–125](evidence/RESULTS.md) | Keep the requested time and action visible. Identify missing answers before reporting. Nine of ten omissions required an explicit unknown. |
| [126–150](series/150/RESULTS.md) | Ask for the comparison when two times are known. Distinguish a moment from continuous coverage. Draft.17 supported 130/141 answers and fully supported 16/25 cases. |
| [151–175](series/175/RESULTS.md) | Keep the exact comparison visible. Separate the source of a value from the label a person saw. Draft.17 supported 137/143 required answers but made one unsupported additional claim. |
| [176–200](series/200/RESULTS.md) | Separate the expected outcome, actual outcome and cause. Across 100 simulations, Core supported 534/570 required answers. Neutral supported 539/570. |
| [201–225](series/225/RESULTS.md) | Preserve unresolved questions when evidence changes. In 102 cases with identical supported answers, Core used 152 more initial assessments and eight fewer revision assessments. |

Draft.15 supported 444/494 required answers across the first 100, including follow-ups. In the original evidence it supported 284/289 determinate answers and just 26/61 required unknowns. It found 79/178 early questions. Twenty-two cases met all recorded content checks, including one without a measurable early requirement. Keep draft.11 as a baseline and preserve [the original draft.11 versus draft.12 simulations](field/README.md). The 500 stage has 275 additional events to go. Keep [draft.17](../v17/README.md) and the matched conditions fixed across this stage. Preserve separate events, causes and source families across splits.

**[Draft.16 development replay](../v16/trial/RESULTS.md)**. Keep the baseline. Draft.16 and draft.15 each supported 94/120 answers on the same 25 historical cases. Nine unsupported definite findings in draft.16 traced to alert text used as proof. The first 25 simulations of the next stage used a shared citation check. No submitted rows triggered it. The replay adds zero registered investigations.

## First 100 simulations • Draft.11 and draft.12

Each result counts a case only when every required answer has current supporting evidence. These are development exercises, separate from the historical investigations above.

| Cases | Draft.11 | Draft.12 | What to change and why |
|---|---:|---:|---|
| [1–25](field/changes-025.md) | 18/25 | 18/25 | Show a few specific follow-ups. Draft.12 found 46 of 97 early questions. |
| [26–50](field/changes-050.md) | 19/25 | 19/25 | Reuse a test on a new item with fresh evidence. A second display check arose in seven cases. |
| [51–75](field/changes-075.md) | 19/25 | 18/25 | Keep the item, destination and interval visible. Draft.12 had five unannounced scope changes. |
| [76–100](field/changes-100.md) | 22/25 | 22/25 | Carry open questions forward. Draft.12 added seven early questions on its second pass and lost ten. |

[Keep draft.11 as the baseline](field/RESULTS.md). Both versions missed the 90% goal for discovering early questions. Each met 95% pooled support, but both missed the safety and effort targets.

## Earlier development

[Checkpoint 250](connections/RESULTS.md) covered 250 completed and independently reviewed simulations. There were 202 eligible for development and 48 held. None count toward the registered 3,000.

Across the 250 cases, draft.11 supported 1,544/1,606 answers and fully supported 200 cases. Neutral fully supported 194. Draft.11 discovered 464/788 early questions, compared with 469 without the graph. Retain the baseline. The time reminder changed little. The first historical panel then tested the visible basis for required questions and the handling of revisions.

| Cases | Decision |
|---|---|
| [1–100](field/RESULTS.md) | [Draft.11 versus draft.12, every 25 cases](field/README.md) |
| [101–125](expansion/RESULTS.md) | Separate early discovery from questions raised by evidence |
| [126–150](retrieval/RESULTS.md) | Test the new question and measure evidence selection |
| [151–175](stopping/RESULTS.md) | Compare stopping decisions and test proof of time scope |
| [176–200](opening/RESULTS.md) | Leave out the general reminder and examine unanswered questions |
| [201–225](soc/RESULTS.md) | Test when to connect two facts using [20 existing cases](contextual/RESULTS.md) and [five SOC exercises](soc/PROTOCOL.md) |
| [226–250](connections/RESULTS.md) | Require a visible reason for each mandatory question and revisit population scope after corrections |

The [earlier review](field/REVIEW.md) recorded 78 eligible cases at the time. The next source screen reduced this to 77, followed by 22, 21, 22 and 18 eligible cases in the next four groups. [Draft.13](../v13/RESULTS.md) and [draft.14](../v14/RESULTS.md) each repeated 25 cases and added no investigations. The last 20 existing proposals yielded 13 eligible cases and the SOC exercise added five. The [next 25](connections/PROTOCOL.md) contributed 24 eligible cases and one held repeat of an earlier mechanism. Reserve the final 500 progressively, keeping the exposed simulation provider outside the final sample.

The [original protocol](PROTOCOL.md), [source plan](SOURCE-PLAN.md), [earlier register](reconciliation/README.md) and [reference review](reconciliation/RESULTS.md) remain available for historical replay. Earlier procedures required all 500 final assignments before a first attempt. The field protocol supersedes that sequence. Retain the [origin review](distinction/ADMISSION.md), prior exclusions and disputed keys. The public site and frozen graph definitions remain unchanged.

## Original preparation study

## Reproduce offline

Use Python 3.11 or later and Node.js 24. From the source folder, run the following with a fresh destination. The standalone package contains the source under `framework/examples/investigations/qualification3000`.

```sh
sh reproduce.sh /tmp/orcira-checkpoint-01
```

The default is four local validation processes. Use ORCIRA_WORKERS=1 for serial replay. Input hashes check the preregistration, source crosswalk, graph and anonymized projections. Registration hashes check local version consistency. They are not external timestamps. The optional source acquisition steps below are separate from offline verification. The package also supports rerunning qualification11/reproduce.sh from its own directory.

## Files and limits

* **structure.json**, **witnesses.json**, **links.json** and **misses.json** expose the counts and individual routes. The runner checks all three answers for every question, each valid edge, both other guards, applicable binding, event, interval and relationship controls, and conditional starts with missing, false, unresolved, absent or circular proof. Each question uses a constructed history. The menu count applies to that history alone. It is possible to revisit earlier topics. This study does not exhaust all combinations of simultaneous branches or independently validate every question's wording.
* **guide.json** and **guide-receipts.csv** cover one pair of questions on each selected GUIDE group. The first two examples show the record and review plan. The input is an anonymized projection of group-level multiplicities. Hashes bind each exchange to its particular projection. The original individual row IDs are excluded. The SHA-256 receipts are local integrity checks, with no assertion of origin authentication. Raw here means one constructed evidence row per source row in the projection. No raw personal identifiers are present.
* The control removes completeness from the count. Seeing two distinct alert IDs already refutes exactly one even with incomplete evidence. A single visible alert cannot prove exactly one without complete coverage. Each test also removes the required link premise. The comparison control substitutes evidence counts for alerts, tests incompatible units and rejects both definite answers for overlapping intervals. This is a deliberately limited collection of tests.
* **lead-status.csv** and **intake-review.json** describe prospective material. Different file hashes do not establish independent incidents. Attachment availability, a text threshold and a few language cues cannot establish adequacy. Counts remain separate from the technical validation data. Do not use lexical cues as the answer key.
* **ledger.json** counts applications, admissions, attempts, successful report returns and failures separately. A returned report can still be wrong. The ledger verifies structural prerequisites and reviewer declarations. Independent adjudication of their contents and event relationships remains necessary. It cannot recognize dishonest attestations or aliasing that a reviewer missed.

## Intake rules

Each proposed application in data/ledger.json must commit its event, alert, evidence set, key, graph versions, release schedule, assignment and identities using consistent SHA-256 codes. The cohort tests show an illustrative shape. Store confidential source and participant mappings separately. Use matching commitments across records, aliases and source families. The prior-source blocks use the canonical provider labels in the ledger and the function commit(['provider', label]). The development list is a starting exclusion set. It must be supplemented by actual cross-source and historical overlap review before the first admission.

The five scored runs are neutral, Core baseline, guided baseline, Core candidate and guided candidate. The two unguided Core runs each record both the alert-only and Core-visible plans. One event contributes one attempt, even when a condition times out. Missing work remains visible. Repeated submissions, shared key roles, cross-split overlap and duplicated event commitments are rejected or withheld. The data ledger intentionally begins without eligible cases. Before any stage, externally freeze the registration list and check that independent roles and matching conditions are real. The final 500 are reserved in the design. No specific 500 events have been locked.

## Optional source preparation

* [Microsoft GUIDE](https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-prediction) v2, attributed to Microsoft and the [dataset authors](https://arxiv.org/abs/2407.09017). The CDLA Permissive 2.0 text is included with the adapted, de-identified table. Use `python3 -B guide_frame.py /path/to/GUIDE_Test.csv /tmp/guide-audit.json` and compare with data/guide-calibration.json. The two read passes select a deterministic panel and separately count alerts and Impacted markers in SQLite. Incident grade, action fields, detector fields and times do not influence selection. Keeping one case per organization controls organization repetition only.
* The California and Washington index filtering code is in shortlist.py. Its local mapping of row ordinals never enters the shared package. To reproduce, retrieve the exact editions in SOURCE-PLAN.md in an isolated local directory and call `python3 -B shortlist.py INPUT OUTPUT`. Changes to either export should fail its pin check.
* directory.py reads the [Washington public directory](https://www.atg.wa.gov/data-breach-notifications) to match the reporting name and two dates. notice_check.py and notice_retry.py take that same local input folder and optionally inspect linked public attachments in memory. Calls require curl, pypdf, pypdfium2, Pillow and Tesseract English for scans. Only the first eight pages are inspected. The initial 12 MiB retrieval limit was increased to 24 MiB for a single larger notice. The saved metadata includes the initial and final status. The extractable-text threshold is 500 Latin letters total and 200 on at least one inspected page. OCR can introduce errors. Date, investigation and uncertainty language occur in boilerplate. No extracted text or PDF is redistributed. Live pages can change.

## Decision for the next trial

Keep the current connection structure as the controlled baseline. Challenge the 204 examples with no menu option against an independently specified unmet obligation before proposing a new edge. Investigate prominent menus next. Require a scoped reason for surfacing a question, keep optional leads reachable and capture whether a necessary answer was supplied. Preserve a small evidence digest plus an auditable reference to the full records when the investigation calls for counts. Never discard a material distinction merely to reduce size.

# Cases 101–125 | Keep draft.11 and improve question discovery

**Draft.11 supported 166 of 168 required answers, yet found only 34 of 69 expected questions before evidence arrived.** A second look at the same alerts without Core found 35. The next improvement to test is whether the graph can help people ask a missing question early enough to request the right evidence.

[Comparison rules](PROTOCOL.md) · [First 100](../field/RESULTS.md) · [Full numerical results](data/101-125.json) · [Replay](README.md)

## Five groups, 25 investigations

Every group completed the same 25 previously unused simulations. Five cases received two successive corrections. One independent reviewer per case reconstructed all five groups from the exhibits and anonymized reports. That gives 175 reviewed snapshots. Every group faced 116 initial questions and 52 revised answers. The guided groups saw all objectives up front. Neutral had the same second planning pass without the graph.

| Measure | Draft.11 | Draft.12 | Neutral | Guided .11 | Guided .12 |
|---|---:|---:|---:|---:|---:|
| Opening → second plan, of 69 | 24 → 34 | 28 → 29 | 30 → 35 | 69 → 69 | 69 → 69 |
| Directly correct, of 168 | 167 | 164 | 163 | 168 | 168 |
| Correct with sufficient evidence, of 168 | 166 | 163 | 163 | 168 | 168 |
| Reports with all required answers supported, of 35 | 33 | 30 | 30 | 35 | 35 |
| Cases with every answer supported, of 25 | 23 | 22 | 22 | 25 | 25 |
| Cases with every finding reconstructed, of 25 | 23 | 22 | 21 | 23 | 24 |
| Findings reconstructed across snapshots | 441/443 | 453/458 | 405/412 | 358/360 | 357/358 |
| Unsupported definite findings | 2 | 4 | 7 | 2 | 1 |
| Silent changes of scope | 0 | 3 | 1 | 1 | 1 |
| Declared dependencies reassessed | 54/54 | 63/63 | 52/52 | 40/40 | 43/43 |
| Stale proof | 0 | 0 | 0 | 0 | 0 |
| Assessments | 372 | 394 | 342 | 296 | 293 |
| Cases meeting all individual checks, of 25 | 6 | 4 | 7 | 23 | 24 |

**Neither draft met all targets.** Direct correctness was 99.4% and 97.6%. Supported answers reached 98.8% and 97.0%. Both cleared 95% in this batch. Complete reconstruction, zero unsupported claims and 90% early discovery remain unmet. Work was 1.257× and 1.345× guided at equal reporting scope. Draft.11 needed two fewer assessments to meet 1.25× with this guided denominator. Removing a required finding would invalidate that comparison. Work counts exclude planning and elapsed time.

## What the extra question list revealed

Each investigator locked two plans before seeing records. After receiving the records, every group listed any new questions before reporting. Keep the original early score. Even an excellent answer later cannot show that someone would have requested the missing exhibit.

| Question measure | Draft.11 | Draft.12 | Neutral |
|---|---:|---:|---:|
| Opening questions gained / lost on the second pass | 14 / 4 | 6 / 5 | 7 / 2 |
| Expected alert questions found on the second pass | 34/69 | 29/69 | 35/69 |
| Independently judged direct alert cues found on that pass | 30/60 | 25/60 | 27/60 |
| Omitted alert questions newly listed after exhibits | 20/35 | 28/40 | 23/34 |
| Emerging questions anticipated before exhibits | 6/47 | 7/47 | 7/47 |
| Additional emerging questions listed after exhibits | 28 | 20 | 22 |
| Those additions answered with support on first report | 27 | 20 | 22 |
| Total questions written on the additional pass | 73 | 90 | 79 |

The authors marked 69 questions as discoverable early. Before exhibit release, blinded reviewers judged 51 of these directly cued and 18 only broadly suggested. They also found 9 direct cues among the 47 marked later. On either definition, both drafts were far below 90%.

All three unguided plans missed the same 27 opening questions. In 20, reviewers identified a direct alert cue. All three groups eventually answered all 27 with sufficient support. The trial supplied the exhibits automatically. A follow-up should reveal the relevant record only when an investigator asks for it, accepting equivalent requests. Keep a separate measure of which records the investigator would have obtained unaided. [Timing and cross-group checks](data/diagnostics.json)

## What to change in Core

1. **Keep the shared graph and the correction rules.** Both drafts reassessed every declared dependency, including five indirect dependencies on draft.11 and six on draft.12. In 23 and 32 reassessments the verdict stayed the same. A stable answer still needs live proof. The records cannot detect every dependency an investigator failed to declare.
2. **Make two existing routes easier to see.** After a confirmed display, offer a repeat on another revision and a separate check of independent corroboration. Each route appeared without a listed connection and with no local reviewer flag in five fresh cases across four subjects. In the first 100 the corresponding counts were 15 and 13. Both destinations already allow independent starts. Require fresh evidence for each revision. Two copied reports cannot corroborate each other. Test these as optional prompts and allow parallel work.
3. **Separate what a record says from what actually happened.** A displayed notice can claim approval. Visibility, the exact words, actual authority and action taken are separate facts. A missing copy of the relevant revision leaves the wording unresolved. A corrected copy must reopen any conclusion that relied on the old wording. Keep organizational decisions, tool instructions, response and case management outside Core.

## One proposed question, checked against actual gaps

> Did this version of the item explicitly state or represent the specified claim in this context?

A separate reviewer for each group of five read all 532 prompts and their usage notes. Reviewers saw the propositions investigators had marked unmatched, with the draft and verdict removed. [Mapping results](data/gaps.json)

| Disposition | Draft.11 | Draft.12 | Total findings |
|---|---:|---:|---:|
| An existing question fits | 13 | 10 | 23 |
| Split the statement into multiple tests | 11 | 14 | 25 |
| Scope unclear | 0 | 3 | 3 |
| No direct match | 59 | 42 | 101 |
| Total unmatched submissions | 83 | 69 | 152 |

Each draft had at least one gap after review in 16 cases, with 14 cases in common. Counts include repeated assessments and both drafts. They cannot be read as 101 different missing nodes. Eleven of the 23 existing fits involved an all-members question. Try making that question easier to find before adding another population test.

A fresh reviewer compared the proposed wording with the 101 unmatched statements. **24 fit exactly across 11 distinct cases and six subjects**, 14 fit partially and 63 fell outside its scope. Exact matches included 17 draft.11 findings and 7 draft.12 findings. Five cases had a match on both drafts. This [exploratory check](data/wording.json) concerns semantic fit on material that inspired the proposal. It cannot establish better investigation results. Questions about who held a role or actually made a decision need separate evidence. Keep local escalation rules outside Core.

**Test before adoption.** On unfamiliar cases, compare draft.11 with one additional question available as a direct start or optional lead. A notice that says “approved” can support a finding about its wording. Approval itself requires separate evidence. A complete copy that explicitly says “pending” refutes the proposed approval wording for that revision. An unreadable excerpt leaves it unknown until the relevant version is recovered. A subsequent correction should reopen the wording and only the findings that relied on it. Leave the older record bound to its original graph version. Test whether better labels on existing questions alone would achieve the same gain, and count any extra work.

## Coverage and uncertainty

The unguided versions used 37 questions and 41 listed transitions. In 28 questions, reviewers saw unflagged use in more than one subject group. Including guided work, this batch exercised 42 questions and 47 listed transitions. Across the 125 simulations the union grew from 104 to **108 of 532 questions** and from 165 to **173 of 1,404 transitions**. Observed use alone cannot validate or eliminate any of the remaining graph.

Draft.12 minus draft.11 averaged −8.0 percentage points in early discovery and −0.42 points in support when each case received equal weight. The central 95% ranges from 10,000 paired case resamples were −20.67 to +3.33 and −3.22 to +2.18 points. Both include zero. Resampling eight author groups 5,000 times gave draft.11 an early discovery range of 35.9–63.9% and draft.12 20.7–59.1%. These descriptive ranges reflect this small synthetic sample. One model family, shared investigators within groups of five and the added planning prompt limit generalization.

| Subject | Cases | Early .11 / .12 | Supported .11 / .12 |
|---|---:|---:|---:|
| Forum activity | 3 | 2 / 1 of 7 | 14 / 14 of 14 |
| Automated client privileges | 1 | 2 / 0 of 2 | 4 / 4 of 4 |
| Service notices | 5 | 6 / 8 of 12 | 22 / 22 of 22 |
| Hosted commercial activity | 3 | 2 / 0 of 9 | 13 / 14 of 14 |
| Federated services | 3 | 5 / 4 of 10 | 27 / 27 of 28 |
| Assurance marks | 3 | 7 / 7 of 8 | 24 / 24 of 24 |
| Automated commitments | 5 | 8 / 7 of 14 | 38 / 35 of 38 |
| Shared entitlements | 2 | 2 / 2 of 7 | 24 / 23 of 24 |

The five corrected cases had 78/78 and 74/78 supported answers across their three snapshots. The other 20 cases had 88/90 and 89/90. All groups attached a source reference on 25/25 initial reports under the [FIRST and NIST measurement crosswalk](../../qualification11/SOURCES.md). This measures synthetic context only. External accuracy, real custody, analyst time, human usability and incident impact remain unmeasured.

## Count each event once

The first 25 of the original 120 unused proposals ran in their fixed order. The independent reference check agreed on all 168 due answers and included sufficient current sources. The 180 possible answers from unused correction stages were outside this comparison. New eligibility applies to the evidence actually released. A separate screen checked all 120 proposals against 1,224 earlier entries and one another. The 95 unrun proposals add no investigations.

Eight fresh records and one earlier eligible record were implicated by initial review. A separate reviewer examined 11 material pairs and recognized both disguised duplicate controls. Seven pairs were distinct. Four involved distinct events with repeated causal scenarios. Hold three current cases and one earlier case. Keep the unrelated historical exclusions and the flagged preliminary reserve candidate aside. Eligibility is independent of performance. In the 22 eligible new cases, support was 151/153 and 148/153. Both drafts supported all 15 answers in the three held cases. No misses were discarded.

| Count | Earlier 100 | Current 25 | Total |
|---|---:|---:|---:|
| Attempted, completed on both drafts and independently reviewed | 100 | 25 | 125 |
| Eligible development simulations after the new screen | 77 | 22 | 99 |
| Held | 23 | 3 | 26 |

The [earlier 78/22 decision](../field/REVIEW.md) stays available as originally recorded. Its performance figures are unchanged. This wave belongs to the same synthetic provider. It is excluded from the final reserve. No final sample has been locked. Formal independent qualification remains **0/3,000**. No deployment or certification conclusions follow.

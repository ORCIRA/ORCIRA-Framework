# ORCIRA Core draft.10 · Progressive evidence

**Keep the evidence dependencies. Improve the guidance before adding more links.** The graph group reached the same conclusions as the catalog group and took 13 extra visits. When a fact changed, evidence dependencies reliably identified which other answer to recheck in these trials. The path taken through the questions was less reliable for that purpose.

Open **ORCIRA-Progressive.html** in the generated results. Start with P5, choose the graph and open **Which answers need a second look?** Switch between the graph and the catalog to compare the same claim. Each numbered visit shows its test, answer, evidence and links.

## What changed when evidence arrived

The storage monitor in P5 reported revision V8. A corrected ledger identified V7. That changed whether the caller had permission to read the selected revision. It left two other answers alone. The surviving byte count could not show that any content crossed the boundary, and it ruled out delivery of the whole range.

In the graph run the analyst navigated from selection to transfer. Following that path alone would have reopened both transfer answers and missed the permission answer. Following the recorded dependence on the selected revision identified just the permission answer. **A correction should trigger a fresh test of dependent findings. It should never flip them automatically.**

## Trial results

Five synthetic alerts, two runs each, five claims per run, two reports. The 100 observations include repeated claims and both conditions. They represent 25 distinct case questions. Every figure below is descriptive.

| Measure across five cases per group | Graph visible | Questions only |
|---|---:|---:|
| Correct preliminary verdicts | 25/25 | 25/25 |
| Correct final verdicts | 25/25 | 25/25 |
| Changed answers correct at both stages, with an explicit revisit and the correction in the evidence chain | 10/10 | 10/10 |
| Unchanged answers retaining their original supporting visits | 15/15 | 15/15 |
| Verdicts with every required source and no superseded finding in their cited chain | 50/50 | 50/50 |
| Verdicts reconstructed with direct support by a separate reader | 50/50 | 50/50 |
| Verdicts whose cited chain also avoided declared gaps and reader-flagged visits | 38/50 | 36/50 |
| Recorded use of a designated prerequisite across both stages | 15/16 | 15/16 |
| New exhibits requested | 39 | 38 |
| Visits before and after the correction | 51 + 15 | 42 + 11 |
| Independent starts, declared leads, explicit revisits | 30 / 19 / 17 | 7 / 32 / 14 |
| Declared missing-test visits, including revisits | 5 | 6 |
| Other visits flagged by a reader | 4 | 5 |

In both omitted prerequisite pairs, the original V8 rule denied everyone. A parent-level entitlement was irrelevant until V7 was identified. Both investigators reused the entitlement after that correction. Making every potential dependency compulsory would create extra work.

| Alert | Graph visits | Catalog visits | What changed |
|---|---:|---:|---|
| P1 · Mail attachment | 15 | 10 | A corrected lease moved the preview to another workstation. Identical bytes no longer proved co-location. |
| P2 · Signage edit | 18 | 12 | The target panel was in North Arcade. Its recording showed the revision for 43 seconds. The person who submitted the edit remained unknown. |
| P3 · Lodging report | 11 | 10 | Fifteen rows represented 12 households after correction, up from 11. The entire roster was then accounted for. |
| P4 · Feed recovery | 10 | 11 | Completions outside the new worker pool went from 1,100 to 1,260 against 1,180 arrivals. Three overdue readings still refuted recovery. |
| P5 · Cloud read | 12 | 10 | The newly identified revision inherited the parent entitlement. The amount of content delivered remained unresolved. |

P1 and P2 accounted for 11 of the 13 extra visits. Twelve of the 13 extra visits, in aggregate, involved evidence already in hand. Some visits documented separate relationships or checked a competing explanation. A visit is a question assessment, not a measure of elapsed time or quality.

## What the links did

All 19 declared leads in the graph group matched a source question, answer and target in the pinned definition. Only eight accompanied a new request. In the catalog group, 3 of 32 stated leads happen to match a graph triple. Readers in that group had no route map. These figures cannot establish that a displayed suggestion caused a choice.

The post-trial review in `leads.csv` found 13 consistent transitions, four apparent scope changes and two unclear transitions. This is a reading of the recorded propositions. The desk captured no typed bindings and displayed the lead text without the full carry-over conditions. A match on IDs alone is insufficient to verify a legal transition.

| Graph record | Scope problem | Better guidance |
|---|---|---|
| L1 · 8 to 11 | A session and a workstation became a preview and a file write. | Start the new comparison using both prior findings. |
| L5 · 2 to 3 | An inbox identity rule was replaced with a household identity rule. | Start from the received row register and name the new unit. |
| L7 · 14 to 17 | Evidence for East Lobby was replaced with footage of North Arcade. | Use the corrected mapping to identify the new pair explicitly. |
| L9 · 2 to 8 | A revision-specific link led to a transaction-wide byte test. | Use the transaction meter identified by the request journal. |

Only two of 30 independent starts in the graph group had even a possible incoming link from an earlier unsuperseded result. That measure ignores compatibility of subjects. Many separate starts are appropriate. One start was at a linked-only question. In P2 visit 8 the investigator could not reach the field comparison from an earlier result. The other investigator independently wanted the same comparison after a commit. **The first candidate link to test is a successful commit to a field comparison, only when an identified journal supplies or locates comparable revisions of the same object.** A commit alone cannot establish a difference.

## Changes to test next

1. **Show exactly what must stay the same before a step is chosen.** Record the source of a lead, the evidence used to answer and the prior result being revised separately. When the endpoint changes, keep the dependency and open a new scoped comparison. The post-trial preview in `proposed-guidance.csv` covers all 1,376 links, including the 128 with named retained fields and seven requiring a separate independent match. This preview has mechanical tests only.
2. **Support distinct entities and participation by groups.** P3 readers counted households with an event-count question. Keep event deduplication distinct from counting stable household keys. For P4, an exclusive worker pool, complete attribution and one completer per receipt proved participation without naming a worker. A mixed pool or incomplete attribution must still leave the result unresolved.
3. **Support bounded numerical comparisons.** P4 needs strict greater-than with comparable units, intervals and corrections. The corrected count exceeds arrivals. A wait of 11 to 19 seconds out of 30 cannot establish a majority. A difference test or an exact sum cannot answer both questions.
4. **Ask about content actually present in a specific version.** Both P3 runs needed to distinguish an optional field in the layout from an address included in production. Test a worked composition from a complete field inventory before adding a new primitive. For human viewing, the connected run already used coverage and reconciliation to preserve Unknown.
5. **Test the smallest missing routes on fresh material.** Start with the P2 comparison. Then test operation to transaction stage, selection to applicable permissions and permission rule to group membership. Require the transaction, revision or membership snapshot each connection actually needs. Keep independent entry available for genuinely separate observations.

## Rechecking a withdrawn fact

In a separate simulation after collection, `followup.py` withdrew the supporting visits for the first changed claim in each preliminary report. It traversed earlier findings cited as evidence, then separately traversed only stated navigation links. The seed was given by the key. The algorithm did not receive the dependent claim. Evidence dependencies selected precisely the other changed claim in 10/10 records. Navigation alone did so in 5/10. See `withdrawals.csv`. This tests propagation with a known withdrawal, not automatic detection of inaccurate records. A legitimate review can also leave an answer unchanged.

## Method and limits

Five author contexts created the unfamiliar synthetic alerts without seeing the graph. The cases, advance keys, protocol, desk and Core digest were recorded before dispatch. Each of ten fresh AI investigators saw one alert, five propositions, four starting source labels and the same 528 questions. For each pair one received the route map and lead suggestions, the other only the catalog. Investigators selected a test and requested one exhibit or used prior evidence. Records unlocked additional sources. The desk sealed preliminary answers before releasing a correction and one newly available source. Independent starts and explicit gaps were permitted. No starting node was provided.

Ten other AI readers received separate records stripped of submitted verdicts, answer keys, route maps and condition labels. They saw the individual assessments, their explanations, prior links and the released exhibits. Both phases were available in one packet, with instructions to assess the initial record first. Reconstruction measures recoverability from this detailed record. It does not establish that an analyst starting from a bare alert would discover all five questions. The runs shared a model and filesystem, with procedural separation. There was no human validation, external incident data, live environment or statistical test. Route compliance and completeness outside these cases remain open.

`claims.csv` follows only the cited visits and transitive evidence dependencies. The reader screen excludes a chain with a declared gap or flagged step. It does not include the separate later scope review. The 26 excluded verdicts overlap across stages and repeat underlying problems. A source listed in the key can be cited without being interpreted correctly. `steps.csv` retains exact propositions, citations, declared parents, replacements and reopening conditions. `gaps.csv` collects the 11 gap visits and nine visits flagged by readers. `dependencies.csv` distinguishes direct use, indirect use, shared visits and separate work. `cases.csv` summarizes each record. `study.json` drives the offline explorer.

## Reproduce

Use Python 3.11 or newer. From this directory run the following with a fresh output directory.

```sh
sh reproduce.sh /tmp/orcira-progressive-results
```

The script checks the three input and observation manifests, the pinned Core definition, successful command order, evidence-release hashes, review references and negative controls. It rebuilds the results from preserved records. It does not rerun the AI participants. Status queries and rejected commands are outside the ledger. The hashes support comparison with the archived data, without independent signing or time attestation.

`blind.py` can regenerate the ten review packets into a fresh directory. `broker.py` is the original local exercise desk for Unix systems. Neither a running server nor a model is needed to replay the completed work. The research files leave Core draft.10, the website and all other layers unchanged.

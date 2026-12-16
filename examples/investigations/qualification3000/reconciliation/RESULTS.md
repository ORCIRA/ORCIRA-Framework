# ORCIRA Core | Can another reader recover the evidence?

**Keep the trial closed.** We have 100 opening simulations sealed to investigators, 20 provisional reserve candidates, zero locked reserve assignments and **zero qualifying investigations toward 3,000**. We reviewed the evidence keys before using them to grade investigators. Both graphs remain unchanged.

Four separate readers, two seeing isolated records and two seeing the timeline, gave definite answers in the same seven places where the reference said unknown. Three decisions went to yes and four to no. A grading rule that assumes the key is infallible could reward an omission or penalize a supported answer. The next decision is whether the cited records actually establish those claims.

## What the readers reproduced

Two panels read every current evidence state without the alert, the graph, the order of corrections or prior answers. Success required both readers and the frozen reference to agree on the verdict and share at least one complete minimal set of records. Partial sets could not be combined. This checks reproducibility of the reference. It cannot establish correctness or show how well a Core investigator performs.

| Unit requiring agreement throughout | Verdict | Verdict and complete supporting set |
|---|---:|---:|
| One question at one point | 1,369/1,377 (99.42%) | 1,293/1,377 (93.90%) |
| All questions at one point | 292/300 | 227/300 |
| One question across all three points | 455/459 | 407/459 |
| All questions and revisions in a case | 96/100 | 61/100 |

The two panels agreed on all 1,377 verdicts, including the eight that differed from the key. Cohen's kappa was 1.000 between readers and 0.9894 for either reader against the key. The latter macro F1 was 98.46%. Separate contexts using the same model can share assumptions. Agreement cannot resolve which interpretation is correct.

* **Unknowns were hardest to reproduce.** Exact support agreement was 71/104 for unknown, 485/507 for no and 737/766 for yes. An unknown requires a precise gap and an observation that could settle it within the same scope.
* Matches fell from 435/459 initially to 432/459 and 426/459 after the two corrections. Readers matched 241/262 changed answers and 144/153 unchanged answers whose every prior proof used a withdrawn record. They matched 473/503 other unchanged answers. These are isolated readings. An actual dependency reassessment still needs a timed investigation record.
* Equal weighting per case gave 94.20% agreement on individual answers with proof. Whole-case agreement ranged from 5/14 to 10/13 across eight author groups. For the 45 previously watched cases it was 25/45, versus 36/55 elsewhere. The difference was −9.90 percentage points with a descriptive resampling interval of −31.65 to +13.91. Keep both groups.
* Resampling the eight author groups gave central 95% ranges of 92.43–95.21% per question-state and 51.43–69.57% per complete case. There were 10,000 draws with seed 160041 and no undefined draws. The groups confound author and subject. The ranges describe sensitivity within this constructed sample.

[Design](PROTOCOL.md) · [Confusion matrices, subgroups and denominators](data/reference.json)

## Review the disagreements before using a key

Two more panels considered 169 referred findings, including all 104 unknowns. Each accepted or rejected entire proposed proofs. Unknowns required agreement on the very same gap and reopening condition. Of 84 original misses, 22 had a jointly accepted original answer and support after review. The original 84 misses remain in the results.

| Original type | Referred | Original answer and support jointly accepted | Same answer, other support only | Changed answer | No shared option |
|---|---:|---:|---:|---:|---:|
| Definite | 65 | 33 | 21 | 1 | 10 |
| Unknown | 104 | 74 | 22 | 7 | 1 |
| Total | 169 | 107 | 43 | 8 | 11 |

The remaining 62 differences span 40 objectives in 33 cases. For 27 unknowns neither isolated reader supplied the original proof with a gap and reopening condition. Reviewers therefore never saw that exact option. Only 77/104 unknowns had such an option to judge. Treat all 27 absent options as unresolved for the original proof.

### Do additional records matter?

For 51 jointly accepted alternatives we showed separate readers the original records alone and the proposed records alone. In 41, the proposed evidence contained every original record plus more and the expected answer stayed the same. Each got a comparison from a different account. Across all 51, the controls matched on verdict and phase, 37 on source count and 26 on author group. Controls added an uncited record. These comparisons were selected after the initial review.

| Both readers | Original set | Expanded set | Expanded control |
|---|---:|---:|---:|
| Reached expected verdict | 36/41 | 40/41 | 41/41 |
| Used entire displayed set for that verdict | 36/41 | 32/41 | 1/41 |
| Recovered original support for that verdict | 36/41 | 3/41 | 39/41 |

Readers used all expanded records in 15/20 definite and 17/21 unknown findings. Their exact matches covered every targeted comparison in 21/24 accounts with the original records and 17/24 with expanded records. The same answer can rely on different proof when more evidence appears. The expanded versus control difference in full citation was 75.61 percentage points. A paired resampling of the 24 affected accounts with their controls gave a range of 55.26 to 91.49 points. The corresponding within-target change in verdict recovery was +9.76 points with a range of −2.63 to +25.58. These diagnostic comparisons cannot prove necessity or establish that any added record is irrelevant.

Of the other ten alternatives, two used fewer records for the same answer. Eight changed the answer, six using the same records, one using fewer and one using more. Across those eight, both readers recovered the original answer with its citations in 1/8 original projections and the proposed answer with its citations in 6/8 alternative projections. The two projections asked different evidentiary questions. Do not score that difference as a performance gain.

[Subset design](SUBSETS.md) · [All paired results](data/subsets.json) · [Additional paired contrast](data/balance.json)

### Does the timeline resolve it?

Two fresh panels received the alert and all three snapshots in order. They recovered the frozen answer and support together at **17/62** disputed positions, including 6/30 unknowns. At the 58 other positions on those trajectories, matches went from 55 to 49. Across all 40 affected objectives, complete matches went from zero to 14. All 40 comparison objectives matched throughout both displays. In 13 of the 27 previously absent unknown options at least one reader now supplied the original support. Those reasons still need independent review.

The seven persistent definite answers warrant examination first. In the remaining verdict dispute, one timeline reader retained yes and one chose unknown. None of the eight achieved full agreement with the original key in the timeline test. Timing, context, selection, readers and the visible later information all changed. No causal effect can be assigned to the timeline alone.

[Timeline design](CONTEXT.md) · [All timeline results](data/context.json)

## Independence and the reserve

The original 45 warnings comprised 31 subject concerns alone, 11 linkage concerns alone and three with both. All 22 historical links behind the 14 linkage concerns ended at inactive submissions. The 72 recorded links and exact comparisons produced no group spanning opening and reserve. Including older review cautions yielded 516 links and three groups containing multiple opening cases. These are sensitivity checks. Similarity does not establish a common origin.

Two panels then checked each of the 7,260 pairs among the active 121 simulations. Both identified all six planted repeats. Seven of 4,950 opening pairs and one of 2,100 cross-group pairs raised a concern. None of 210 reserve pairs did. Both panels flagged only two of the eight. Binary agreement was 7,254/7,260, but positive agreement was just 40% (twice the two joint flags divided by ten individual flags). Two further concerns involving renamed controls mapped to existing warnings. No extra cases were created.

**One reserve candidate was set aside.** The 909 full submissions now comprise 612 historical exclusions, 135 reopened records, 100 sealed opening cases, 42 pending and 20 provisional candidates. Keep all 52 opening warnings. Of those, 19 also have unresolved reference differences. In total 66 opening cases have one or both concerns, rising to 69 if every primary miss is included. No roster was replaced.

The remaining 20 candidates provide 40 simulated corrections and 170 question-update comparisons. In 86, all previous proof alternatives included a withdrawn record. In 25 of those 86 the answer stayed the same. All 500 reserve assignments remain to be locked. The conditional shortfall is 480 only if all 20 qualify.

[Historical reconciliation](data/history.json) · [Comparison protocol](OVERLAP.md) · [Active register totals](data/active.json)

## Decision and limits

1. Test the exact missing premise on each of the eight verdict disputes and 11 findings with no common option. Record what observation would make the opposing answer defensible. Keep all corrections separate from the original key.
2. Identify essential evidence versus useful context in the 43 support-only disputes. Require explicit reviewer agreement on scoped gaps and reopening conditions. Finish the eight origin comparisons and preserve exclusions.
3. Continue intake across distinct providers and causes before any graph tuning. The initial candidate predates the final reserve. Freeze the reserve and all five matched conditions before exposing investigators. Never turn screens, duplicated reports, corrections or repeated readers into cases.

The 64 role contexts used Extra High reasoning and fictional offline records. They were isolated by instructions and separate folders. They share a model family and local custody. A control selection lookup failed before subset assignment. The corrected version was pinned before distribution. The [replay](README.md) reproduced 342 files. The public checks passed 140 tests plus 31,876 structural checks per graph version covering 532 questions and 1,404 transitions.

The [measurement crosswalk](../../qualification11/SOURCES.md) distinguishes context from validated accuracy and custody. Operational source quality, field efficacy, investigation discovery, guided effort, independently reconstructed investigator reports, time, cost and human usability remain unmeasured here. This is local research. No deployment or standards approval is claimed.

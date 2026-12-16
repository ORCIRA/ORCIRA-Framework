# Checkpoint 250 | Which questions actually need an answer?

**Keep the graph unchanged. Give every required question a reason an investigator could see.** On the latest 25 cases, plain draft.15 and draft.15 with the time reminder both supported **140 of 155** required answers. Every miss in these groups was an omission. A separate relevance review found that 13 of the 15 omissions in each group concerned optional follow-ups or tests without a clear reason. The original scores stand.

[Design](PROTOCOL.md) · [Combined results](data/baseline-250.json) · [Latest 25](data/226-250.json) · [All 224 review flags](data/exceptions.csv) · [Replay and limitations](README.md)

## What I would change

1. **Require a visible reason for a mandatory question.** An exercise asked if a revision remained current for at least five minutes. The evidence supplied the start and end. Nothing in the visible case called for that cutoff. Every unguided group missed it three times, once per report. For the next test, write down the visible fact, the question it raises, when that fact appears and what the answer changes. Show investigators the same underlying facts. Keep the question itself hidden in unguided groups. Freeze which questions are mandatory before the run. Preserve optional findings and safety checks.
2. **Make investigators revisit the exact subject after a correction.** In one case the audience was fixed later than initially reported. Using a missed member of that later audience to refute delivery to the earlier audience changed the question. If the original population cannot be established, preserve that uncertainty. Open a separate assessment for the revised audience. [Four checks](population.test.mjs) confirm that the current structured evidence rules distinguish these situations. The text workshop did not enforce those bindings. Test the existing rule at the point of revision before considering another node or edge.
3. **Leave the time reminder off by default.** It helped one investigator compare two recorded delays. Elsewhere it did not prompt a needed determination about membership at the event time. Both groups gained two early questions overall and ended with 17 fully supported cases each. The prompted group used four more assessments. No measurable advantage justifies adding it everywhere.
4. **Allow evidence requests to follow unanswered questions.** With just three records, even an investigator who knew the key could cover at most 68 of the 111 initial objectives. A fourth could raise that to 94. Test one more request when an important question is still open. Keep the reporting evidence and the budget identical between comparison groups.

## What happened in the latest 25

Twenty-five distinct proposed exercises ran in seven conditions. Five received two successive corrections. Each group therefore produced 35 reports. Reference readers independently confirmed all 155 scheduled answers with sufficient current evidence. One proposal repeated a causal pattern from a previously held case. The 24 eligible exercises and the held one remain in the original analysis.

| Condition | Early questions, first → second out of 63 | Supported answers / 155 | Complete reports / 35 | Complete cases / 25 | Reconstructed findings | Unsupported definite findings | Assessments |
|---|---:|---:|---:|---:|---:|---:|---:|
| Draft.11 | 45 → 49 | 141 | 21 | 15 | 457/462 | 4 | 405 |
| Draft.15 | 44 → 46 | 140 | 21 | 17 | 448/456 | 8 | 402 |
| Draft.15 with time reminder | 46 → 48 | 140 | 21 | 17 | 460/466 | 5 | 406 |
| Neutral | 44 → 45 | 138 | 19 | 15 | 442/443 | 1 | 388 |
| Guided .11 | 63 → 63 | 155 | 35 | 25 | 366/366 | 0 | 321 |
| Guided .15 | 63 → 63 | 155 | 35 | 25 | 371/371 | 0 | 324 |
| Guided .15 with time reminder | 63 → 63 | 154 | 34 | 24 | 377/378 | 0 | 323 |

Complete means every required answer had current support, including revisions. Direct correctness and support matched in all groups. Extra claims can still fail verification. The eight and five unsupported findings in the two unguided draft.15 groups were concentrated in the same two cases. They represent four and two distinct local findings respectively, including repeated flags after corrections. Draft.11 had one silent scope change. All groups rechecked every declared dependency and used zero stale evidence. The three unguided Core groups rechecked 74, 71 and 76 dependencies.

* Discovery was 77.8% for draft.11, 73.0% for draft.15 and 76.2% with the reminder. All fell short of 90%. On the independent reader's 70 directly cued questions they found 51, 50 and 50. All four unguided groups missed the same nine early questions and recovered all nine at reporting.
* Plain and prompted draft.15 both reached 90.3% support, below 95%. Giving each case the same weight produces 92.7% and 93.0%. Both supported 131/140 objectives whose original key required multiple records. The neutral and baseline groups also supported 131/140. On the 24 eligible cases alone, both draft.15 groups supported 131/143. On the held case each supported 9/12.
* Work relative to guided was 1.262× on draft.11, 1.241× on draft.15 and 1.257× with the reminder. Only plain draft.15 met the 1.25× effort target. None of the unguided conditions met the full quality targets.
* The primary case-weighted difference in discovery gain was −0.67 percentage points for the reminder. Five cases improved more, five improved less and 15 tied. The central 95% ranges from 5,000 paired resamples were −11.33 to +9.33 points by case, −2.00 to 0 by session and −6.00 to +4.67 by author. The difference in fully supported cases was zero, with a range of −12 to +12 points by case. These simulations do not justify a claim of equivalence.

### A problem with the answer list

The [additional review](data/scope.json) considered all 48 questions the authors expected to emerge after the alert. The reader saw no investigator results. It identified 25 directly motivated questions, 14 plausible optional ones and nine with no clear investigative purpose. The table keeps every originally required answer. Counts include corrections. A later rating describes the reason to ask the original question and does not establish that its relevance stayed unchanged after correction.

| Original group or later relevance | Due | Draft.11 supported | Draft.15 supported | With reminder | Neutral |
|---|---:|---:|---:|---:|---:|
| Alert-signaled | 89 | 89 | 88 | 88 | 89 |
| Directly motivated later | 33 | 31 | 32 | 32 | 31 |
| Plausible optional | 18 | 11 | 12 | 12 | 10 |
| No clear reason | 15 | 10 | 8 | 8 | 8 |

All four unguided groups omitted seven of the same distinct questions, accounting for 11 missed answers per group across revisions. One was judged directly motivated. This is evidence for reviewing how the test is written. The classifications are retrospective and rely on a single reader. Removing those questions now would bias the result.

### Evidence choices

The [record budget calculation](data/records.json) enumerated possible selections. Every group took the maximum of three records in every case. Those selections covered 50 initial objectives in draft.11, 50 in draft.15, 51 with the reminder and 53 in neutral. A uniform random three-record choice would average 32.95. Guided draft.15 reached 65.

| Records available per case | Best possible coverage of initial key / 111 | Entire cases covered / 25 |
|---|---:|---:|
| 2 | 38 | 0 |
| 3 | 68 | 0 |
| 4 | 94 | 9 |
| 5 | 108 | 22 |
| All | 111 | 25 |

Holding the original choices fixed, an optimally chosen fourth record could have raised coverage to 90/111 in either draft.15 group. This bound uses the answer key after the fact. Investigators may find other sufficient evidence. All groups received all evidence before reporting, so this budget cannot explain the final omissions on its own.

### Five subjects, five cases each

Each cell gives early discovery followed by supported answers. Each subject used a different author, and the correction schedule gave the groups different numbers of revised findings. These small groups cannot rank incident types.

| Subject | Draft.11 | Draft.15 | With reminder | Neutral |
|---|---:|---:|---:|---:|
| Service health | 11/13 · 39/45 | 10/13 · 39/45 | 8/13 · 39/45 | 10/13 · 38/45 |
| File integrity | 11/13 · 21/22 | 10/13 · 22/22 | 11/13 · 22/22 | 10/13 · 22/22 |
| Permissions | 11/12 · 20/23 | 10/12 · 21/23 | 10/12 · 22/23 | 9/12 · 19/23 |
| Messages and notices | 10/13 · 28/31 | 10/13 · 28/31 | 11/13 · 28/31 | 10/13 · 28/31 |
| Audit records | 6/12 · 33/34 | 6/12 · 30/34 | 8/12 · 29/34 | 6/12 · 31/34 |

## Where the project stands

**250 simulations attempted, 250 completed across matched groups, 250 independently reviewed.** Of those, **202 are eligible for development and 48 are held**. Formal independent qualification is **0/3,000**. The progressive reserve has **0/500** assignments. The [amended accounting tool](../GATE.md) allows partial increments and protects reserve assignments as they arrive. These exercises were developed with the same model family. [All 250 are excluded](data/development.json) from future independent evaluation. No human performance or deployment claim is warranted.

Draft.11, guided draft.11 and neutral are the only common conditions across all 250. The [historical totals](data/baseline-250.json) cover different evidence-release designs. The first [100-case draft.11 and draft.12 comparison](../field/RESULTS.md) is unchanged.

| Across 250 | Draft.11 | Neutral | Guided .11 |
|---|---:|---:|---:|
| Early discovery | 464/788 (58.9%) | 469/788 | 788/788 |
| Direct correctness | 1,546/1,606 (96.3%) | 1,525/1,606 | 1,604/1,606 |
| Supported answers | 1,544/1,606 (96.1%) | 1,523/1,606 | 1,601/1,606 |
| Fully supported cases | 200 | 194 | 245 |
| Fully reconstructed cases | 229 | 223 | 235 |
| Reconstructed findings | 4,278/4,305 (99.4%) | 4,025/4,064 | 3,424/3,446 |
| Unsupported definite findings | 25 | 38 | 20 |
| Silent scope shifts | 8 | 15 | 12 |
| Rechecks | 562/562 | 518/518 | 431/431 |
| Stale proof | 0 | 0 | 0 |
| Assessments | 3,642 | 3,426 | 2,894 |

Draft.11 fully supported 15 cases neutral missed, and missed nine neutral supported. The difference is +2.4 points with a paired 95% resampling range of −1.2 to +6.4 points. Overall effort is 1.258× guided. In the 202 eligible cases alone, draft.11 discovered 365/625 early questions and supported 1,237/1,290 answers. The underlying discovery gap remains.

This batch added four observed question IDs and 14 listed transitions. Investigations across versions have exercised 144 questions and 255 listed transitions. The [structural checks](../../v15/README.md) and the practical usage counts answer different questions. The remaining connections still need targeted cases.

# ORCIRA Core | When do two reports describe the same incident?

**21 provisional simulations, up from seven. No final reserve assignments are locked and there have been zero qualifying attempts toward 3,000.** The opening 100 remain sealed to investigators. The review list grew from 43 to 45, including two newly linked opening cases. Neither frozen graph changed.

| Final disposition | Earlier 42 | New 80 | Total |
|---|---:|---:|---:|
| Provisional | 5 | 16 | 21 |
| Pending | 31 | 11 | 42 |
| Reopened | 6 | 53 | 59 |

The previous group contains the seven provisional and 35 pending records carried into this checkpoint. Two previously provisional and four pending cases were reopened. No earlier exclusion was reversed. The supplemental review added holds on one pending case and three records already withheld. It did not change the 21. Across all 909 full submissions there are 612 historical exclusions, 134 reopened, 100 sealed, 42 pending and 21 provisional. This leaves a conditional gap of 479 if every candidate passes the remaining eligibility checks. All 500 still need independent custody and a frozen assignment. [Final register totals](data/contrast.json)

**Keep three decisions separate.** Establish whether accounts trace back to one event, whether they repeat a causal scenario, and whether they ask the same investigative question. The third answer cannot settle the first two. This distinction lets ORCIRA reuse a Core question without losing the history of each case.

## What happened in a controlled comparison

We constructed 80 pairs across eight mechanism groups with known relationships, including missing receipts, conflicting receipts and indirect aliases. Sixteen pairs concerned one event, 16 distinct events repeated a causal scenario, 16 were different events with different causes and 32 could not be resolved. Each group included both shared and different questions. The four actual Core tests were Q4, Q5, Q6 and Q7, which concern a resource operation, delivery to a mailbox, an application handling a request and file presence. Both versions contain the same four prompts. These comparisons do not evaluate whether investigators can find the questions or use them well.

| Decision rule | Correct event judgment | Correct event and cause disposition | Incorrectly treated as separate causes |
|---|---:|---:|---:|
| Match local report numbers alone | 24/80 | 16/80 | 32 |
| Match Core question alone | 24/80 | 16/80 | 32 |
| Assume a shared cause means one event | 32/80 | 32/80 | 32 |
| Use the complete root registry when available, assume no template repeats | 80/80 | 64/80 | 16 |
| Check root evidence and independently compare causes | 80/80 | 80/80 | 0 |

The question-only rule missed 8 of 16 repeated events, merged 16 of 32 known distinct events and forced all 32 unresolved pairs to a conclusion. It would also have excluded eight of the 16 distinct events with different causes. Both masked readers independently identified all three dimensions in all 80 pairs. The combined check used the registry, both origin judgments and both mechanism judgments. All eight constructed groups passed. The labels and registry rules are deliberately crisp, the scenarios recur and the observations are dependent. This proves counterexamples exist. It cannot estimate real-world error rates. [Design](STUDY.md) · [Controlled comparisons](data/controls.json)

## Admission checks

We reproduced a gap in the earlier validator. It correctly kept organizations within one split but allowed an organization to recur inside the opening group or the final reserve without separate evidence of distinct causes. This behavior matters because a common organization can report separate events and a single event can have several local numbers.

The [additional admission checks](ADMISSION.md) require a pinned origin review, resolve chains of equivalent identities, check declared exclusions and withhold conflicting or incomplete receipts. A shared organization within one increment requires a documented review of each pair of events and their distinct causes. Aliases of a common causal scenario cannot add cases. The checks preserve the original subject protections and require an independent record of earlier decisions. They cannot discover an alias omitted by the source reviewer. The synthetic ledger tests carry zero credit.

## The next 80 fictional proposals

Eight isolated author roles each supplied ten original proposals with 380 initial exhibits, two corrections per proposal and a total of 355 proposed findings. We screened the subject and origin before commissioning independent reference work. Each assignment is restricted to offline simulation research. No public records were mixed in.

* Two short-account readers considered 31 proposals outside the protected subjects. Two full-account readers did so for 32. They lost two from the first set and added three. All four agreed on 29. The subject screen alone found 26 protected and 25 pending. All four correctly classified each of 48 simple calibration controls. These contrast examples have no exhibits of their own.
* The program evaluated 91,520 historical comparisons against 829 prior full submissions, 187 partial summaries, 48 procedural controls and 80 new pair controls. It also checked 3,160 pairs within the new batch. Two exact evidence patterns matched. Independent reviewers read the full comparison index and prioritized plausible full records. The two panels raised concerns on 20 and 19 incoming proposals respectively, with 15 in common. Warning propagation and mechanical checks implicated 28 new records in total.
* Nineteen of those 28 already lacked unanimous subject clearance. Another nine came from the group of 29. This left **20 of 80** for detailed key review. No rejected record was substituted. The two earlier provisional candidates implicated by links stay out, as do four earlier pending records. Earlier exclusions remain in force.

### Could a fresh reviewer reproduce the warnings?

After the initial screen, two new panels each read the full 31 flagged pairs mixed with 31 previously unflagged near comparisons. They had no labels identifying which pairs had been flagged. The comparison group was deliberately selected for similarity. There is no ground truth for either group.

| Independent review | Flagged originally | Comparison |
|---|---:|---:|
| Both readers found a repeated scenario | 13 | 1 |
| One reader found a repeated scenario | 5 | 1 |
| Both judged the causes distinct | 13 | 29 |
| Same underlying event alleged | 0 | 0 |

Both readers agreed on 56/62 classifications. The two new warnings trigger additional holds, including linked endpoints. Keep the 13 earlier warnings even where both new readers disagreed with them. These are checks for possible repeats, not estimates of how often incidents really recur. [Supplementary procedure](CONTRAST.md) · [Decision totals](data/contrast.json)

## Evidence and questions in the selected group

The two unaided planners asked 73 questions before seeing evidence and 25 additional questions after initial exhibits. The median was five questions per case, range four to seven. Two separate reviewers compared each proposed fact with the exact question sought. A match requires the same positive question index in both mappings. Each fact earns at most one credit. There was no Core-assisted or guided run.

| Original reference timing | Issues | Sought at alert | Added later | Still missing |
|---|---:|---:|---:|---:|
| Alert signaled the issue | 53 | 36 | 6 | 11 |
| Expected to emerge later | 38 | 11 | 17 | 10 |
| All | 91 | 47 | 23 | 21 |

The planners found 36/53 opening issues (67.9%, resampling range 52.9–77.4%) and 70/91 overall (76.9%, range 67.1–86.1%). Giving each case equal weight yields 68.3% and 78.2%. Six of 20 covered all opening issues and six of 20 covered all issues after exhibits. Complete final coverage ranged from 0/1 to 4/6 across the seven represented author groups. One group had no selected case. The complete-case resampling range was 5.9–52.6%. Accepting a match from either reader would have raised total coverage to 76/91. All original denominators remain in the primary analysis.

Both independent readers and the authors agreed on all 273 verdicts. The readers shared a sufficient evidence set in 261/273 instances. Including authors yielded 255/273. Two adjudicators assessed 19 disputed timing decisions and ten proof disputes concerning 27 unique objectives. Three objective-level disputes across two accounts lacked a common supporting set. A third account no longer had an unchanged finding needing fresh proof after adjudication. The omission review flagged four cases, including those three accounts. The fact that the same records were flagged is exploratory.

Within the 17 complete keys, 16 timing judgments changed. The same alert-only plans covered 32/44 under author timing and 42/60 after adjudication. These keys contain 52 changes of answer and 24 instances needing replacement support despite an unchanged verdict. No investigator has been scored on correction handling. [Full intake results](data/intake.json)

Two independent readers separately identified all 18 unknowns and their 18 determinate controls in nine complete references. Sixteen controls matched both account and phase. The other two required a less exact match. Two independent reviewers accepted at least one specific gap and reopening condition for each of the 18, approving 34 of 36 proposed pairs in common. This was a retrospective test. No future finding was assumed.

The 21 provisional candidates offer 42 simulated corrections and 178 issue-update comparisons. In 90 comparisons every accepted evidence alternative relied on the withdrawn record. In 27 of those 90, the verdict stayed the same while the proof had to change. All 21 candidates include such an opportunity. Missing a mandatory recheck will fail the future dependency test even if the final answer remains correct.

## What the numbers can support

New candidate yield was 16/80 (20%, resampling range 8.75–31.25%). The eight assignments yielded 1, 0, 4, 2, 2, 5, 0 and 2 candidates out of ten. The two leading assignments supplied 9/16. Ranges use 10,000 draws of whole author groups with replacement, seed 150031 and empirical percentile ranks rounded up. No draws were undefined. Few groups, prior subject selection, uneven concentration and common model dependence prevent population inference. The 20 reviewed references came through a filter. Their findings do not estimate investigation accuracy under Core.

The roles were separate contexts using the same model family. Separation was procedural. The restricted replay reproduced 232 files across 44 roles. The source index retained earlier rejected material and withheld all 104 negative controls made by changing labels on archived proposals, accepted reference versions and the previous pool. Digests can detect changes but cannot establish truth or external custody. The first supplementary sealing command stopped on a missing receipt. We corrected how it initialized the receipt before running it on unchanged submissions. [Verification](README.md)

The measurement approach follows the [study protocol](../PROTOCOL.md) and its FIRST and NIST crosswalk. All 80 proposals carried context by construction. Context presence gives no assurance of accuracy. Source accuracy and custody, operational impact, time, cost, matched guided effort, independent reconstruction of actual investigative reports and human usability remain unmeasured. The initial candidate already existed before the final reserve. The work is local, with no deployment, certification or performance claim.

## Next priorities

1. Screen a larger range of truly distinct causes and source families. Preserve every known link, including links to rejected cases. Reuse of an investigative test alone must never be the evidence of a shared origin.
2. Check the 45 opening warnings against the source register and the earlier development material. Isolate any newly implicated record and preserve the original roster. No silent replacement.
3. Validate each new source receipt against the ledger before the matched comparison. Preserve the five arms, identical budgets and original measures. Keep the 500-case reserve, independent review, graph freeze and human validation sequence intact.

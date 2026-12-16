# Cases 201–220 | Keep the question, skip the automatic prompt

**Both draft.15 groups found 30 of 56 early questions.** They also chose enough records to address 51 of 88 initial objectives each. The optional question about what a specific item actually said was useful in both groups. Automatically showing three suggestions when a word matched the alert gave no clear improvement.

[Trial rules](PROTOCOL.md) · [Totals and intervals](data/201-220.json) · [Misses](data/failures.json) · [Relevance check](data/targeting.json) · [Verification](README.md)

## What changed

| Group | First → second plan out of 56 | Correct and supported out of 126 | Complete cases out of 20 | Reconstructed findings | Unsupported definite findings | Assessments |
|---|---:|---:|---:|---:|---:|---:|
| Draft.11 | 28 → 29 | 123 | 17 | 331/335 | 4 | 278 |
| Draft.15 | 28 → 30 | 122 | 16 | 341/345 | 2 | 283 |
| Draft.15 with prompt | 30 → 30 | 123 | 17 | 315/321 | 6 | 266 |
| Neutral | 22 → 29 | 119 | 18 | 334/338 | 4 | 273 |
| Guided .11 | 56 → 56 | 126 | 20 | 273/274 | 1 | 229 |
| Guided .15 | 56 → 56 | 126 | 20 | 282/283 | 1 | 233 |
| Guided .15 with prompt | 55 → 56 | 126 | 20 | 230/230 | 0 | 191 |

Direct correctness and supported correctness were identical in each group. Complete cases require all due objectives at every required revision. Extra findings can still be unsupported. For example, plain draft.15 supported 96.8% of answers, yet fully supported only 80% of cases. Work relative to the corresponding guided group was 1.21×, 1.21× and 1.39×. Only the last exceeded 1.25×. Its investigators made fewer assessments than plain draft.15, and its guided comparison group used fewer still.

The two draft.15 groups found the same 26 questions and four unique ones each. Both missed 22. All four unguided groups missed 17, including eight considered directly signaled by a separate reader. All four recovered 16 of the 17 in their reports. Using only the 44 questions rated directly signaled, discovery was 27/44 on plain draft.15 and 28/44 with the prompt. Both measures fall well short of 90%.

The prompt changed the gain between plans by **−4.17 percentage points** on average relative to plain draft.15. Four cases improved more, six improved less and ten tied. The central 95% ranges from 5,000 paired resamples were −16.67 to +7.50 points by case, −10.00 to +1.67 by session and −13.04 to +8.33 by subject. The starting plans differed before either group received assistance.

* The prompt appeared on 13 alerts. On those, first-to-second coverage went from 18 to 18 of 37 with the prompt and 19 to 17 without it. On the seven remaining alerts, it went from 12 to 12 of 19 and 9 to 13. Session carryover and different starting plans limit interpretation.
* The independent reader saw direct relevance in 11 alerts. The word rule fired on eight of them, one borderline alert and four without a clear reason. A word match cannot reliably decide whether an item makes a claim worth checking.
* The 13 eligible simulations yielded 81/84 supported answers without the prompt and 82/84 with it. Both groups achieved 41/42 on the seven held because of possible overlap. All 126 reference answers had independently confirmed support. The 196 reviewed reports, including two replacements on four cases, count as 20 completed and independently reviewed attempts. The running total is 173 eligible for development and 47 held, with zero formal qualifications.

## What belongs in Core

1. **Keep the optional link from visibility to the item's statement.** Both draft.15 groups used the statement question in 16 cases. Seven of 36 uses in plain draft.15 and five of 35 with the prompt followed that exact link. All 71 uses passed local review. Other routes matter. The claim still needs independent evidence.
2. **Make the time limit explicit in the existing effective-state and authorization questions.** One simulation established when a temporary assignment started. It ended when a session closed. The closing time was missing. Several reports assumed the assignment was still active at a later observation. Ask what proves coverage at that instant. A start time alone leaves the later state unknown. This same case accounts for four of six unsupported findings in the prompted group across revisions. The count is sensitive to one event.
3. **Keep correction tracking.** The three unguided Core groups reassessed 40/40, 36/36 and 41/41 declared dependencies. Nobody relied on stale proof. Across all seven groups no unchanged proof changed its review flags. Draft.11 had one silent scope change and neutral two. Revisiting a finding cannot fix a premise the investigator never supported.
4. **Test broader subject coverage.** This batch added seven observed questions and 12 observed links. The running union across conditions is 125 questions and 224 listed transitions. The remaining graph needs other evidence. Lack of use alone is insufficient grounds for deletion.

These are offline simulations using separate contexts within one model family. No professional, organizational or human performance inference follows. The [measurement crosswalk](../../qualification11/SOURCES.md) distinguishes project targets from external definitions. No elapsed response-time metric is available.

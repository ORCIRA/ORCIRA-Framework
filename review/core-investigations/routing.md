# Core routing and evidence review

I compared framework commit `011c682` and the exact v3 definition `ab61b5283978fa4bc3bd4620b0748cdbbac2169215aa5e55239bda88278393bb`. Run `python3 -B review/core-investigations/routing.py .` in the framework root. The audit checks the local definitions and fictional records. It cannot confirm real-world evidence or the sufficiency of every natural-language criterion.

## Results

| Check | Result |
| --- | --- |
| Projection identity | All 609 source questions preserve prompts, domains, criteria and required source subject fields. All 374 entry IDs survive. All 1,743 source IDs and their source, outcome and target triples survive. The graph and criteria pins match. |
| Target families | All 1,554 continuations match the independently enumerated outcome and target-role families in routing.py. All 168 cross-domain source leads start from yes and target an entry. The 21 same-domain leads cover independent validation after yes, independent search after no and gap retention after unknown in each domain. |
| Context | Every inherited arrow requires a fresh independently assessed target with explicit context. 283 carry an additional focus adapter. 189 specify lead readiness. The v3 projection retains a sourceEdgeId and global source pins. The detailed contracts are in the source rather than the portable arrow itself. |
| Discovery | 412 options open new leads independently of the source answer. 168 cross domains and 244 stay within a domain. No answer-guard duplication is needed to represent this. |
| Profiles | 16 optional event profiles supply 567 qualified definitions across 323 distinct source IDs. 491 definitions change binding fields and 485 change predicate text. All 434 advertised profile target choices resolve to the expected qualified ID and bindings. All same-domain source transitions starting in a profile have a target defined in it. |
| Five v3 records | 32 selections use 26 distinct arrows. Just Q2-yes-Q3 and Q2-yes-Q6 are inherited. The other 24 distinct arrows are from the 71 additions. Each of 23 transition decisions lists only its selected source assessment in selectedInputIds. Evidence may be cited transitively in an assessment, but the decision does not separately identify the discovery basis for each target. |

## Correction against the original 011c682 baseline

The offline answer-route evaluator checked the source node and profile-qualified question, yet omitted the equality check for unprofiled source question IDs. The same inconsistent source record was accepted by all 189 answer leads and rejected by all 412 discovery options. For example, a Q1 yes source with the identity action context and a mismatched questionId still qualified for independent validation under Q1-yes-Q150. This concerns the offline readiness function in `scripts/semantic_graph_review.py` around line 263. The Core exchange validator handles different objects.

The v4 implementation already includes this correction. The commands below reproduce the original experiment only in an isolated 011c682 checkout.

```sh
git apply --check review/core-investigations/source-id.patch
git apply review/core-investigations/source-id.patch
python3 -B scripts/build_event_profiles.py
node scripts/build_dataset.mjs
python3 -B tests/legacy/test_semantic_routing.py
python3 -B scripts/build_event_profiles.py --check
python3 -B review/core-investigations/routing.py .
npm run check
```

For a clean `011c682` archive, `source-id-pins.patch` is the exact output of the two regeneration commands. Use regeneration for a combined change. README.md line 98 describes updating observed validation, building the current review package after the source commit and synchronizing the site from clean committed source. No source commit, package or deployment was made in this review.

I verified the patches using a separate `git archive` snapshot with local dependencies. The new test failed its 28 domain/family subcases on unchanged code. After applying both diffs, all 23 semantic tests, 144 event-profile variants, 202 Node tests, three investigation builds and the 71-file dataset check passed. All 189 initially eligible leads still pass. Zero conflicting IDs pass. All 412 independently eligible discoveries retain their behavior. The test checks missing, wrong bare and profile-qualified IDs without a declared profile.

## Changes for a new graph revision

1. Distinguish starting a new inquiry from resuming one. Of 374 entries, only 73 omit resume prerequisites, including seven general domain questions and 66 focused record searches. 56 need a matching record, 52 also need validation, 178 additionally need separate assessment evidence, and 15 terminal resumptions require a retained assessment record. For instance Q525 cannot establish a starting fact. Keep historic entry IDs and expose prerequisites in the projection or a pinned companion index. Recheck at selection. The source also has required assessment fields for each question. Preserve 13 mandatory hypothesis identities and 48 conditional ones. The 63 restored hypothesis questions need the named hypothesis too, despite their shorter source record field list.
2. Make each pivot explainable. A guard match gives a candidate. Record an explicit reason and evidence reference for each selected target, its own subject, interval and profile if used. Carry the 283 focus adapters and recheck prerequisites so Q16 yes to Q156 preserves the content-lineage focus and the same process and host. Prevent an implicit jump into the validation of an unrelated process. For repeated visits bind a fresh instance.
3. Keep independent discoveries available across outcomes. 28 of 71 additions reach handoff. Among the remaining 43, 12 cross domains from no or unknown. Examine these as independent leads, especially approval-no-Q1, bytes-unknown-Q2 and Q5-unknown-bytes. In the parallel case a separate gateway receipt in P7 motivates a new sign-in inquiry even if the approval register later changes. Cite it separately, allow an independent Q1 start and keep the original register answer. An unresolved comparison neither establishes nor rules out execution. Four non-handoff pairs recur after all three answers. Q3, content and approval each lead to delivery, and controller leads to mail-rule. A single evidence-motivated discovery per pair can represent these independently of outcome. Preserve historical decisions and IDs.
4. Distinguish bound evidence profiles from a bare question. Of 434 advertised profile targets, 57 share binding names with the base. Q4 asks about a control-plane record. Qualified cloud-data-access Q4 asks about a data-plane record using the same field names. The v3 read check requires a completed object read. These three claims differ. Carry a profile-qualified identity, version, exact predicate and dependency digest when selected. If unavailable, leave the claimed interpretation unresolved. Current v3 dependencies are empty. Keep these profiles optional and external unless explicitly selected.
5. Make the reusable checks portable. Bind controller to an explicit session and distinguish evidence of human control from an account owner. Bind both delivery content and destination, and generalize content beyond a single restricted report. Rename Q4's short title to “Control-plane operation record” and receipt to “Receipt scope” because identifying a log and window cannot establish continuous coverage. Retain yes/no/unknown for the source and target independently. Handoff evaluates completeness of the retained record, never permission, remediation or closure.

## Preserve

Keep same-domain convergence where the target retains the distinct original answer. Preserve bounded exclusion as its own proposition, separate independent validation, loops with fresh contexts, parallel and revised findings, as well as targeted resumption. Avoid blanket graph pruning or adding all-answer arrows for mere topical links. Leave source and release history pinned. Business and Vendor remain optional. Evidence that a register contains an approval and whether local policy requires a call or response are different questions.

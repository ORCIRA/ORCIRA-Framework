# Checkpoint 09 | Defining scope before assigning a verdict

Start with [the decision and evidence](RESULTS.md). The [registered design](REGISTER.md) sets out what changed since [checkpoint 08](../discovery/RESULTS.md). The [interval comparison](INTERVALS.md) and [Canadian reporting tables](INVENTORY.md) use no reserve cases. All material is for local research. Keep formal qualification and the [matched scoring procedure](../MATCHED.md) separate.

## Verify the shared package

Use Node.js 24 and Python 3.11 or later. From the unpacked archive root, run `shasum -a 256 -c MANIFEST.sha256`. Enter `methods/examples/investigations/qualification3000/boundaries`. From the source checkout begin in this directory.

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_boundaries
python3 -B public9.py
python3 -B publish9.py
python3 -B comparison9.py
python3 -B detail9.py
python3 -B corrections.py
python3 -B -m unittest test_corrections
python3 -B opc.py
node --test windows.test.mjs
node intervals.mjs check
python3 -B intervals.py
(cd .. && python3 -B -m unittest test_gate test_matched)
(cd ../scope && python3 -B graph_check.py)
```

[Summary](data/summary.json) contains selection losses, prior holds, proof and timing disputes and authorship of later questions. [Opening](data/counts.json), [sensitivity](data/estimates.json) and [combined plans](data/discovery.json) retain author blocks and subset counts. The historical category `deviation` in the combined plans denotes three or more later issues. No number was required this round. [Reader comparison](data/detail.json), [timing](data/timing.json), [separate recount](data/recount.json) and [reserve verification](data/carry.json) show evidence behind the retained totals. Current [graph comparisons](data/intervals.json) and [external report arithmetic](data/opc.json) have independent inputs.

## Restricted reproduction

Only a custodian with the separately preserved submissions, registered research checkout, prior archives, unpublished intake index and authorized local access can replay the full procedure. Each directory is a separate input. Verify PRIVATE.sha256 in each archive first. Set `$fresh` to an absent path in a private location.

```sh
python3 -B decision9.py check "$wave9" "$first" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8"
python3 -B reserve9.py check "$wave9" "$first" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8"
python3 -B detail9.py check "$wave9"
python3 -B chronology.py check "$wave9"
python3 -B citation.py check "$wave9" "$citations"
python3 -B comparison9.py check "$wave9" "$citations"
python3 -B followup9.py check "$wave4" "$wave5" "$wave6" "$wave7" "$wave8" "$wave9"
python3 -B corrections.py check "$wave9" "$first" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8"
node recount9.mjs "$wave9" data check
PYTHONHASHSEED=197 python3 -B replay9.py "$wave9" "$first" "$wave4" "$wave5" "$wave6" "$wave7" "$wave8" "$index" "$fresh"
```

[Preparation](stage9.py) and [review](route.py) reconstruct the assignment order. Use the original archive only for the [local write-order check](data/order.json). File dates on a copy do not establish when a participant saw material. The scope, source texts, updates, supplements and keys are separate commitments. [The private replay](replay9.py) rebuilds every derived file from the locked role submissions. Replay verifies calculations and preservation of submitted judgments. The public archive intentionally omits the cases, reader outputs and full historical research inputs. Digests cannot prove actual isolation, legal rights, factual truth or external chronology.

## Supplementary calculations and correction record

The private `$citations` directory contains a second, separate archive. [The selection script](citation.py) takes one nested disagreement per eligible proposal by the lowest hash of the case code, issue index, stage and two evidence sets. Four new reviewers alternate shorter and longer conditions by rank parity. Each sees every selected issue once. The smaller and larger sets are separately shuffled and relabelled. No answer or role in the main eligibility decision is supplied. The [comparison](comparison9.py) checks all assignments and reports the two-by-condition matching counts. All results are descriptive. [The secondary timing calculation](followup9.py) also reconciles every addition and reopening across six reserve rounds. Its field `remaining` refers to the retained provisional balance in that round.

The first aggregate calculation stopped when the inner mapping loop reused the name of the alert collection. No selection output had been generated. [The original source](registered/decision9.py) and [original list of input hashes](registered/calculation.sha256) are preserved. The current [calculator](decision9.py) uses the name `by_alert` at initialization and iteration. [The verification routine](publish9.py) checks the exact two-line transformation and the original hashes. The independent JavaScript recount and full rebuild cover the corrected program.

## Using the time comparison

From this directory import `relatedWindows` from [hints.mjs](hints.mjs) and pass a valid draft.12 manifest. The function returns lists of two or more active obligation keys in that manifest that differ in the rendering of time. Keep the original manifest and priors. Compare the keys to the existing obligations and inspect the original subject, precision, time zone, origin and supporting evidence before considering shared work. A similar window never supplies an answer or a dependency edge. Unresolved offset, differing precision or time resolution, reviewed exclusions and inactive triggers do not qualify. Invalid receiver input fails validation. The candidate and its exchange format remain unmodified.

## A parallel path can ask the same question twice

**Finding.** The draft.12 obligation record keeps two otherwise identical questions separate when the interval strings use different time zones. For example, a branch reporting February 29, 2024 from 17:45 to 18:15 at UTC−06:00 and a branch reporting 23:45 UTC on February 29 through 00:15 UTC on March 1 refer to the same instants. The two original records may have different local meanings. It is worth surfacing the coincidence for review.

[The controlled comparison](INTERVALS.md) used the existing receiver with all 532 questions. Each pair had two independent fictional origins. No case contents or answer keys were used. Every variant ran in both declaration orders.

| Second declaration | Pairs | Pairs creating two duties | Potential overlaps identified |
|---|---:|---:|---:|
| Same declaration or reordered subject fields | 1,064 | 0 | 0 |
| Equivalent time in three other offset representations | 1,596 | 1,596 | 1,596 |
| Different event or subject | 1,064 | 1,064 | 0 |
| Different start or finish | 1,064 | 1,064 | 0 |
| Different declared precision, fractional width or uncertain offset | 1,596 | 1,596 | 0 |

The [read-only comparison](hints.mjs) returns groups of obligation keys. It requires matching scope, subject, event, precision, clock resolution and exact UTC endpoints. Historical entries stay intact. Exclusions, lost triggers and unknown offsets are skipped. This avoids carrying a conclusion from one branch to another when provenance or local interpretation differs. A branch with no reviewed shared proof still owes its own answer.

[Node.js](intervals.mjs) ran six preservation checks per pair, covering 38,304 assertions across 6,384 examples. [Independent Python arithmetic](intervals.py) reconstructed the expected counts and the hash of the ordered question-by-variant trace. [Seven additional tests](windows.test.mjs) exercised overlapping groups, loss and restoration of evidence, uncertain resolution and invalid input. [Aggregate data](data/intervals.json) include the exact clock fixtures.

**Decision for the next comparison.** Keep the pinned receiver unchanged. Counting two verbatim records as distinct is defensible for an audit and can still duplicate review effort. Test showing a possible overlap beside both entries in a future development comparison. Preserve both obligation keys and both rationales. To compare an enabled and disabled version, freeze its instructions and indicator first, retain the same reporting scope, and compare repeated assessments and erroneous shared conclusions. No historical rewrite or key migration is needed for this read-only option. Its effect on effort remains unmeasured.

# ORCIRA Core | When new questions become necessary

[Findings](RESULTS.md) · [Sampling rules](REGISTER.md) · [Cross-stage rule](BOUNDARIES.md) · [Trial requirements](../PROTOCOL.md) · [Enrollment controls](../GATE.md)

This is checkpoint 07, intake design 06. The next qualification experiment needs cases where an analyst has to notice a new issue. We commissioned a separate stratum of 100 fictional alerts for that challenge. Prior selections, exclusions and graph pins are unchanged. Provisional eligibility can be lost if a later overlap review flags a related case.

## Who saw what

| Task | What the reviewer saw | What was kept separate |
|---|---|---|
| Two nomination groups and a third measurement group | Only the alert and its scope | Evidence, graph and labels |
| Editor and challenger | Alert, two anonymous lists and then the proposed scope | Third list, exhibits and answers |
| Returning author | Own original alert, fixed questions and assignment | Planner lists and later reviews |
| Language matching | Alert, third list and opening questions | Evidence and eligibility |
| Two evidence readers | First the alert and independently shuffled questions, then evidence | Author answers, timing labels, each other's votes |
| Two late-question reviewers | Opening scope, original exhibits and proposed new issues | Corrections, suggested triggers and verdicts |
| Event reviewers | Earlier and current event accounts | Answer keys and scores |
| Pair reviewers | Two anonymized accounts in masked order | Prior decisions and assigned increments |
| Adjudicators | Timing disputes before evidence, then proof disputes with alternatives | Suggested winner, identities and previous ratings |

All roles used new agent contexts at requested Extra High effort, except that the same alert writers returned to prepare the exhibits. Separation is procedural on a shared filesystem. Local commitments and byte comparisons cannot independently establish authorship, chronology, or hidden information access. Common model ancestry can produce correlated errors. Future trial investigators must be new.

## Verification

In the extracted package, first run `shasum -a 256 -c MANIFEST.sha256` at the top level. Then change to `methods/qualification3000/emergence`. In the repository use this folder directly. The public calculations use Python 3.11 or later. All listed paths are relative to this directory.

```sh
shasum -a 256 -c *.sha256
python3 -B -m unittest test_emergence
python3 -B public7.py
python3 -B detail.py
python3 -B source7.py
python3 -B cues.py
(cd .. && python3 -B -m unittest test_gate)
(cd ../scope && python3 -B graph_check.py)
```

[Counts](data/counts.json) includes complementary subsets and ten masked author blocks. [Estimates](data/estimates.json) gives the original estimates, block resampling sensitivity and one-block omissions. [Timing](data/timing.json) distinguishes proposed opening and later questions from reader labels. In a cell name the first letter is the reference, the second the reader. The letter a means signaled by the alert and e means emerging. Divide aa by aa plus ae for opening recall. Divide ea by ea plus ee for premature inclusion. Balanced accuracy averages opening recall and one minus premature inclusion. The rule retains missing denominators as null. Sparse count fields are zero if absent.

[Review](data/summary.json) includes all holds and the pair audit. [Additional checks](data/detail.json) cover order, reader agreement, proof, missed questions and overlapping holds. [Independent recount](data/recount.json) comes from a separate Node implementation reading submissions and undoing the ordering by recomputing the hashes. [Reserve progress](data/carry.json) uses cross-checked selections from all increments. [Admission](data/admission.json) describes the actual trial ledger. Eligibility for future trial use does not count as an investigation.

## Restricted reconstruction

A custodian with the protected original submissions can also verify the judgments, generated assignments and private commitments. The repository must contain the historical development inputs. Node 24 is used for the separate recount. Supply this intake, first proposals, initial reserve, prior elicitation, scope round, historical index and a fresh private output path in that order.

```sh
PYTHONHASHSEED=197 python3 -B inspect7.py "$ROUND" "$FIRST" "$RESERVE" "$ELICITATION" "$SCOPE" "$INDEX" "$FRESH"
python3 -B detail.py check "$FRESH"
python3 -B cues.py check "$FRESH"
python3 -B reserve7.py check "$FRESH" "$FIRST" "$RESERVE" "$ELICITATION" "$SCOPE"
```

The reconstruction replays the original ballots and checks every file. It does not generate new ballots or run new investigators. The export contains methods and aggregates only. Excluding examples from the export preserves their use for unfamiliar tests.

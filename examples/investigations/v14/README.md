# ORCIRA draft.14 | Claim checklist

This development candidate tests whether investigators can find more relevant questions by separating the claims in an alert, preserving the scope of each, and checking those questions again when the exhibits are available. [Trial design](DESIGN.md) · [Results](RESULTS.md)

## What an investigator sees

An alert might say a mailbox received a message and someone opened the attachment. Split the assertions. Did the message reach that mailbox? Was the attachment present on the delivered revision? Was that exact file opened? Is there evidence identifying a particular person? An automatic preview alone cannot answer that last question. If a record covers only one system or interval, keep the other scopes open.

Draft.14 uses the original draft.11 routing and evidence rules. All 532 questions and 1,404 guarded links are unchanged. The candidate adds a versioned checklist under the graph's metadata. After an investigator records the first plan, it shows the alert and the investigator's own questions. At the first evidence review, it displays their second plan. Neither display creates an obligation or authorizes a route. A separate test is still required for a separate subject. A parallel lead need not wait for a sibling branch, and an updated exhibit can reopen a finding.

The [earlier suggestions](../v13/RESULTS.md) did not improve discovery. One competing explanation is that the benchmark asks about issues which an alert alone cannot identify. Another is that reviewers require more specific wording than a practitioner initially uses. A new graph edge cannot settle either issue. The matched comparison tests the checklist as a whole. It cannot isolate the effect of the wording from seeing the investigator's own plan again.

## Reproduce locally

Use Python and Node.js 24. Keep historical exports on their exact original graph pins. This is a separate branch of the research graph. No conversion of old records or site change is required.

```sh
sh verify.sh
python3 -B -c "from opening import render; print(render('beforeEvidence')); print(render('withEvidence'))"
```

The check regenerates the catalog in memory, verifies the receiver and compares all structural question, link and failure traces with draft.11. Tests cover first-plan blinding, corrections, changed scope, unsupported starts, guard outcomes and evidence requirements. Structural evidence is separate from how an agent interpreted a fictional exhibit.

The restricted trial used fresh isolated role folders and the existing [field instructions](../qualification3000/field/TASK.md). To replay all recorded outputs locally, supply the private trial, original cases and two review archives. Do not publish exhibits, answer keys, individual outputs or role folders. A replay adds zero investigations.

```sh
python3 -B compare.py "$trial14" "$opening" "$reconciliation" "$premises"
```

The local commitments are hashes, with no independent timestamp or external custody. The [measurement crosswalk](../qualification11/SOURCES.md) applies. Assessment counts describe recorded work. They do not measure elapsed time, cost, field impact or human performance.

## Additional diagnostic

The exploratory timing check was added after scoring. It deliberately selected questions missed by all six plans and comparison questions. It cannot establish an overall error rate in the key. A preflight count had considered only the 20 unchanged cases when counting later questions. All 24 later questions from all 25 cases were already in the review set. We fixed the expected count before reviewers saw the materials and verified that no assignment changed.

```sh
python3 -B diagnostic.py "$trial14" "$opening" "$field"
python3 -B timing.py verify "$trial14" "$opening" "$field"
```

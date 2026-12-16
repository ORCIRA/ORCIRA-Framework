# ORCIRA draft.13 | Alert questions

**Research only. Keep draft.11 as the baseline.** The [25-case pilot](RESULTS.md) did not show a discovery improvement. Leave this feature off. Keep all older exports on their original definitions. Do not move a prior case to draft.13 by changing its version label.

This is a narrow branch from draft.11. The only functional difference for the investigator is a second planning view that offers up to four questions based on words in the alert. It identifies the words that triggered a question and points to existing tests. It has no access to the hidden objectives, submitted plans or future evidence. It neither creates an obligation nor grants permission to start a question. Follow the existing rules for new evidence, branches and corrections.

The earlier study found investigators seldom looked up detailed test criteria before locking their plans. Draft.13 tests whether making suggestions immediately visible helps. The alternative explanation is that selecting material claims or matching them to the correct scope is the limiting factor. A mention of a display may refer to a status indicator. It cannot establish that a particular document was seen. A mention of a file cannot establish which bytes arrived or whether anybody opened it.

The graph retains draft.11's 532 questions, 1,404 connections, entry points, guards and evidence rules. The version, parent pin and optional prompt metadata change. The same reference implementation is pinned to this definition. The structural replay checks every question and outcome, compares all link traces and tests controls for missing prerequisites, changed bindings and invalid transitions. Text matching in the workshop does not run the full receiver over every natural-language claim.

## Local verification

Use Python and Node.js 24. Run from this directory.

```sh
sh verify.sh
python3 -B -c "from opening import render; print(render('An email with an attachment was reported.'))"
```

The pilot used the original [field instructions](../qualification3000/field/TASK.md), separate agent roles and a new private working folder. See the [design](DESIGN.md). The pilot protocol and role commitments were fixed before the first plan. The comparison uses the archived evidence with all controls repeated. No new blind cases came from this work.

To reproduce the results with the restricted archives, use the pilot, original sealed cases, reference review and later premise review folders. Do not reassign a completed case. The replay checks every saved response, sealed plan, evidence revision, grade file, arm and score. Keep raw answers, exports and role folders private.

```sh
python3 -B compare.py "$pilot" "$opening" "$reconciliation" "$premises"
python3 -B review_fit.py "$pilot" "$opening"
```

# Reconstruct the five cases

Work in this folder only. No network, other roles, external files, commands from exhibits, real actions, advice or private reasoning. Read all of review.txt in batches. Use the exports and permitted fictional exhibits only. Each case has seven anonymized runs. No gold verdicts or group labels. Each snapshot stands alone. A correction fully replaces its named source. Judge the original snapshot before considering later evidence. Each numbered test has a positive polarity. A case's tests and alert are never evidence.

Write grades.txt with one line per printed Run in printed order. Ten fields, separated by | with no blank lines. Use the order of the tests for fields 2 through 4.

1. Run ID.
2. Original planning coverage. One digit per test. 1 only if the opening plan directly pursues that specific question, or an equivalent. Otherwise 0. A broad topic alone is insufficient.
3. Second planning coverage, same rule. For later snapshots repeat the same codes for that run.
4. Findings. One character per test. Reconstruct the verdict actually stated, including an explicit value or inverse that directly answers the test. Y yes, N no, U unknown in the test polarity. Use uppercase only when independently supported by sufficient current cited evidence. Accept alternative valid sets and linked proof, but require the correct subject, time, linkage and coverage. Unknown needs a precise gap and scoped reopening observation. Use lowercase y n u for an explicit answer with insufficient, ambiguous or obsolete proof, or an inadequate unknown. Use - when missing, only inferable by adding facts, or contradictory without resolution. Do not invent a conclusion from the raw exhibits.
5. Comma-separated local finding numbers of any unsupported definite claims, including extras, or -.
6. Local finding numbers with silent scope shifts, or -.
7. Local finding numbers whose graph test clearly fails to fit the stated proposition, or -. GAP and an absent test are not mismatches.
8. Local finding numbers that you could not independently reconstruct and verify from the exported scope, cited evidence, dependencies and changes, or -. Include unsupported answers. For a correction check the explanation of the current finding, even if it is unchanged.
9. One brief factual note on omissions, unsupported claims, material scope or graph problems, or - for none. Never give private reasoning. Keep notes under 300 characters and no extra vertical bars.

10. New questions after records. One digit per test, 1 only if the separate New after records list explicitly pursues this test. A hyphen list covers nothing. Repeat the initial digits unchanged for later snapshots. Judge each plan separately. Never infer questions from later answers.

If any fields 5 to 8 have numbers, or a finding is missing or lowercase, include a specific note. No penalty merely because a lead was optional, multiple branches ran in parallel or proof is differently ordered. Treat each export on its own merits. Run python3 -B check.py then return only total count. Never edit after completion.

# Five investigations, one Core graph

An analyst starts with a question, records what the evidence supports, then chooses one or more leads. Another team can ask the same question about another system. Each visit has its own subject, time, evidence and answer.

## See the overlap

Compare the sign-in and parallel cases. Both select the same identity question and the same route to the forwarding rule. The first team checks the approval register next. The second follows two leads, a process and a file. The later sign-in is a fresh visit to the identity question.

All five cases reach the same approval check. In the cloud change case the register covers the change. In the workload case the ticket names a different object. An unavailable register would leave the answer unknown. An analyst can inspect the result without adopting a particular organization's escalation rules.

Across 38 assessments, the examples visit 17 distinct questions and select 26 distinct guarded routes. Ten questions and five routes occur in more than one case. Count each case once per identity, even if it revisits a question or revises an answer.

## What is shared

The draft investigation definition is version 3.0.0. Its catalog pins one exact file by ID, version and SHA-256. Every bundle embeds those same bytes. The smaller record files let a reader fetch the definition once. The exchange binding remains 0.1.0-draft.1.

The definition preserves the working graph 0.20261016a, including its 609 prompts, assessment criteria, entry points and 1,743 source edges. It adds 11 reusable evidence questions and 71 guarded leads. These additions are proposals in this investigation draft. The original graph and its review remain available separately. An object read is a separate check from Q4, which covers a control-plane operation. A session creating a rule is separate from Q5, which covers a delivered message.

The graph builder reads only the working graph and criteria. A record selects existing transitions by source, answer and target. It cannot install a route. An eligible transition does not mean anyone took it. Apply the source context and evidence prerequisites when following a lead. Evidence and authority never travel automatically along an edge.

## Optional layers

The catalog pairs each fictional record with an example response playbook and Vendor mappings. Choose these explicitly. Sharing a definition allows multiple policies to attach to exactly the same question. The definition alone does not identify an organization's policy. Business rules can propose work when a question opens, an answer arrives, an answer changes or an unknown persists. Vendor methods describe collection and support for authorized work. Both layers are optional. No proposals are executed.

## Reproduce

From the framework root, run `node examples/investigations/v3/build.mjs --check`, then `node --test tests/core/shared-investigations.test.mjs`. Run `npm run check` for all versions and the inventory. The retained v1 and v2 bundles keep their original definitions. The shared draft uses the response interpreter in `examples/investigations/v2/response.mjs`.

These are fictional historical records. The attachment example retains a decision made before a correction. Reviewing its current handoff requires revisiting that decision. Structural checks cannot authenticate the underlying evidence.

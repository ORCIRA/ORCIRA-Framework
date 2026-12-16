# One investigation, different responses

Start with the [catalog](catalog.json). Each fictional 2.0.0 bundle stands alone. Core records which questions opened, who assessed them, the evidence, decisions, revisions and handoff. The definition identifies direct graph reuse, related predicates and local questions. A case step number has no meaning as a public graph ID.

**Business defines what your organization wants done and when.** A recorded question opening can trigger a call. An answer can trigger multiple parallel tasks. **Vendor describes how tools can help** with collection or approved work. Both layers are optional. A responder can follow a Business playbook manually. A tool can help gather evidence without a Business playbook. Neither owns a required investigation step.

## Try the sign-in example

Open [the Core record](soc-signin.bundle.json) and [the optional layers](soc-signin.layers.json). The approval check returns **no** because a complete register has no matching entry. The example SOC proposes messaging Zac, preparing a draft for Communications review and opening a war room in parallel. A separate rule proposes calling the CISO when the plan question opens. This happens in the same recorded step, before anyone assesses the plan. Actual delivery outside the organization remains unknown. None of these proposals establishes that anyone acted.

These are fictional local choices. They set no ORCIRA-wide escalation threshold. Keep your organization's contacts, policy and integration configuration private.

## Draft response profile

The optional file uses `orcira-response-layers` version `1.0.0`. A layer has an independent name, owner and version. Change its version when its meaning changes. The catalog's `overlays` field locates the file. The dataset and manifest pin its bytes. Earlier annotation-only files remain descriptive. The [v1 composed records](../v1/README.md) retain their original identifiers, policies and hashes.

The file binds to a specific Core definition ID, version, artifact and SHA-256. Resolve the question within that definition. Its metadata pins the source graph and any profiles. Never bind by screen position, similar wording or a merely related public question. Reject a changed definition until the layer has been reviewed and rebound. Discard unsupported optional layers independently and continue in Core.

The Business layer uses the existing `company` identifier. Each rule has an ID, a `when` event and an array of independent actions. The event names a required `questionId`.

| Event | Trigger |
| --- | --- |
| `entered` | A new QuestionInstance appears in the record, including a parallel lead. Selecting a step in a viewer does nothing. |
| `assessed` | An applicable Assessment records the exact outcome, including a later revision. Only `yes`, `no` and `unknown` match. An unanswered lead has no outcome. |
| `revised` | A replacement Assessment explicitly supersedes the prior assessment on that instance. Both `from` and `outcome` must match. |
| `unknownFor` | A specified number of whole minutes have elapsed since an explicit unknown assessment. A correction by the deadline cancels the timer. |

Optional `requires` conditions on assessments are conjunctive. Each needs one explicitly cited, active assessment with the named question and outcome, same primary subject and identical bounded time window. Conditions are checked at the trigger. No guess or automatic join across parallel leads is allowed. Optional `context` requires a single matching, sourced fact bound to the exact occurrence. Facts are separate, fixed replay inputs with instanceId, key, value and source. An absent, conflicting or mismatched prerequisite or context skips the proposal. Preserve that reason for review.

Each action has a stable ID, kind, task, responsible role and intended mode (manual, assisted or automatic). Optional `approvalBy` names a required reviewer. Drafting never includes publishing. Vendor annotations identify collection help. Vendor methods map action kinds to example tools. Tool labels are inert. Local systems remain responsible for authorization, conflict resolution, assignments, delivery, retries and checking effects.

## Reuse a rule across definitions

The [cloud change rule](cloud-change.rule.json) is authored once against the shared base question Q4. Its organization wants the cloud lead notified when the log confirms a change. In this illustrative rule the public node ID is paired with the exact graph version, graph and criteria digests and a fingerprint of the reviewed question semantics. The fingerprint covers the prompt, proposition, parameters, applicability, assessment criteria and evidence requirements. A display label or a matching number alone is insufficient.

At build time, [bindGraphRule](graph-rule.mjs) accepts one direct, unambiguous base question with matching source bytes, criteria, subject fields and reviewed meaning. It adds the local question identity to a copy of the rule. Pin the resulting layer to the receiving definition and verify the complete pack before use. This example supports a single public trigger. Profile-specific questions, related predicates, new evidence requirements and multi-question joins need separate review. A valid record alone cannot authenticate a Business file.

Run `node --test tests/core/graph-rule.test.mjs` to compare two synthetic definitions with different identifiers. The test reuses the cloud rule in both and rejects the related cloud data access question. This is a same-implementation exercise. Independent tool exchange remains untested.

## Reproduce a preview

After verifying the dataset and bundle bytes, use Node 24 from the Framework root.

```sh
node --input-type=module <<'JS'
import {readFileSync} from 'node:fs';
import {validateBundle} from './core/v0.1.0-draft.1/index.mjs';
import {replayResponses} from './examples/investigations/v2/response.mjs';
const read = name => JSON.parse(readFileSync('examples/investigations/v2/soc-signin.'+name+'.json'));
const bundle = read('bundle');
if ((await validateBundle(bundle)).status !== 'pass') throw Error('Check the bundle first');
const definition = JSON.parse(bundle.definitions[0].content);
const through = bundle.record.metadata.walkthrough.frames[3].through;
console.log(JSON.stringify(replayResponses(bundle.record,definition,read('layers'),{through}),null,2));
JS
```

[The reference interpreter](response.mjs) accepts validated example records with one definition and ordered UTC timestamps with milliseconds. It reads only the first `through` entries. By default the replay clock ends at the last retained entry. Supply an explicit later `asOf` to test elapsed time assuming no further evidence. The cloud case includes a 30-minute escalation. The attachment case preserves an earlier match for review when the content finding changes. The parallel case needs a separate account classification for each occurrence. The workload case combines a ticket mismatch with an observed read.

A preview is a derived replay. Preserve its dataset, rule and layer versions, source inputs, occurrence, clock and action keys. A correction flags affected earlier proposals for review. It cannot retract work. Stable keys prevent a viewer from creating a fresh identity for a replayed task. A real integration needs durable deduplication and authorization before dispatch.

Keep previews separate from attributed decisions and ActionRecords. A real response requires independently verified authority, a record of each attempt or result, and separate evidence of its effect. A historical validation pass cannot establish that a handoff is current. No action runs in this demonstration.

Regenerate with `node examples/investigations/v2/build.mjs` then `node scripts/build_dataset.mjs`. Run `npm run check` to verify both generations, composition and response behavior.

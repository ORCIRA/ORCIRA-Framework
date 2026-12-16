// One Core definition, built without importing any scenario, rule or tool mapping.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

function load(file) {
  const path = 'drafts/core/' + file;
  const bytes = readFileSync(new URL('../../../' + path, import.meta.url));
  return {
    data: JSON.parse(bytes),
    pin: { path, sha256: createHash('sha256').update(bytes).digest('hex') },
  };
}
const graph = load('tensor.core.graph.json');
const criteria = load('entry-evidence-criteria.json');
const base = graph.data;
assert.equal(criteria.data.graphSha256, graph.pin.sha256);
assert.equal(criteria.data.graphVersion, base.version);

export const version = '3.0.0';
export const key = (id) => 'urn:orcira:core:' + id;
const subject = (field) => ({ type: 'URI', required: true, bindsTo: 'subject:' + field });
const parameters = (fields) => ({
  ...Object.fromEntries(fields.map((field) => [field, subject(field)])),
  subject: subject('subject'),
  window: { type: 'timeContext', required: true, bindsTo: 'timeContext' },
});
const applicabilityCriteria = 'Requires a resolved subject, time interval and evidence scope.';
const titles = {
  Q1: 'Identity activity',
  Q2: 'Process execution',
  Q3: 'Network connection',
  Q4: 'Resource change',
  Q5: 'Email delivery',
  Q6: 'Application request',
  Q7: 'File presence',
};
const questions = base.nodes.map(({ id, text, label, category, archetype }) => {
  const { predicate, boundSubjectFields, rule } = criteria.data.nodes[id];
  assert.equal(text, predicate);
  const reference = { nodeId: id, predicate, boundSubjectFields, rule };
  return {
    id: key(id),
    prompt: text,
    proposition:
      text +
      ' Apply only to the resolved subject and interval; a different context requires a separate question instance.',
    parameters: parameters(boundSubjectFields),
    applicabilityCriteria,
    assessmentCriteria: criteria.data.rules[rule],
    evidenceRequirements: [
      'Identify the examined material, subject and interval. Apply the source criteria for this question. A missing record in the examined material cannot by itself exclude the event.',
    ],
    metadata: {
      title: titles[id] || label,
      displayId: id,
      domain: category,
      archetype,
      layerId: 'public',
      layerVersion: base.version,
      source: {
        relationship: 'direct',
        scope: 'The question and all three answer criteria come from the named source.',
        references: [reference],
      },
    },
  };
});
const transitions = [];
function route(source, guardOutcome, target, sourceEdgeId) {
  transitions.push({
    id: key([source, guardOutcome, target].join('-')),
    sourceQuestionId: key(source),
    targetQuestionId: key(target),
    guardOutcome,
    ...(sourceEdgeId ? { metadata: { sourceEdgeId } } : {}),
  });
}
for (const edge of base.edges) route(edge.source, edge.decision, edge.target, edge.id);

// Reusable fact checks. In particular, object reads are not control-plane
// changes, and delivery and origin cannot be inferred from a connection.
function check(id, domain, title, prompt, fields, yes, no, unknown) {
  questions.push({
    id: key(id),
    prompt,
    proposition: prompt,
    parameters: parameters(fields),
    applicabilityCriteria,
    assessmentCriteria: { yes, no, unknown },
    evidenceRequirements: [
      'Identify the source, subject, time and discriminating fields. Retain conflicting material and coverage limits.',
    ],
    metadata: {
      title,
      displayId: id,
      domain,
      archetype: id === 'handoff' ? 'terminal' : 'correlate',
      layerId: 'public',
      layerVersion: version,
      source: {
        relationship: 'shared',
        scope:
          'Additional evidence check in the shared Core draft. Each visit needs its own evidence and bindings.',
        references: [],
      },
    },
  });
}
check(
  'controller',
  'Identity',
  'Session owner',
  'Does the evidence identify the person controlling this session?',
  [],
  'Independent evidence links the person to the session at the relevant time.',
  'Authoritative evidence establishes unattended operation without a human controller.',
  'An account, device or authentication factor alone cannot establish control.',
);
check(
  'mail-rule',
  'Email',
  'Forwarding rule',
  'Did this session create the forwarding rule?',
  ['sessionId'],
  'The mailbox change and sign-in share a discriminating session identifier and matching time and field meanings.',
  'Complete change records identify a different session or rule.',
  'Session provenance or the link to the mailbox change is missing or ambiguous.',
);
check(
  'read',
  'Cloud',
  'Object read',
  'Was the specified object read in this cloud context?',
  ['objectId', 'accessContext'],
  'An interpreted completed read identifies the object and access context within the interval.',
  'A complete authoritative search covers the object, context and interval and excludes the proposed read.',
  'Coverage, object identity, access context or the operation result is unresolved.',
);
check(
  'bytes',
  'File',
  'Attachment match',
  'Do the retained file and the original attachment have the same bytes?',
  ['attachmentId'],
  'Independent receipts establish matching size and strong digest or direct byte equality.',
  'Comparable authenticated bytes, sizes or strong digests differ.',
  'One copy, acquisition basis or reliable comparison is unavailable.',
);
check(
  'content',
  'Application',
  'Request content',
  'Did this request specify an external upload of the restricted report?',
  ['reportId'],
  'The request body identifies the report digest and a destination outside the internal set.',
  'The complete body identifies a different object, operation or internal destination.',
  'The request body, report or destination cannot be resolved.',
);
check(
  'approval',
  'Application',
  'Approval record',
  'Does the specified approval record or register cover this activity?',
  ['activity', 'approvalSource'],
  'A matching entry covers the subject, operation, scope and time.',
  'The complete specified ticket names a different scope, or a complete scoped register search found no matching entry.',
  'Access, completeness or scope is unresolved. An inaccessible register cannot support a negative answer.',
);
check(
  'delivery',
  'Network',
  'Delivery proof',
  'Did the specified content reach the destination?',
  ['contentId'],
  'A destination receipt or complete trace ties the content to successful delivery.',
  'A complete trace excludes delivery for this content and interval.',
  'Only a request, rule, read or connection is available, or receipt coverage is incomplete.',
);
check(
  'plan',
  'Application',
  'Response plan',
  'Does the plan identify the affected subject and proposed action?',
  [],
  'The plan names the subject and proposed action. Permission and execution remain separate.',
  'The complete plan omits the subject or proposed action.',
  'The plan is missing or its scope is unclear.',
);
check(
  'handoff',
  'Application',
  'Handoff',
  'Does the handoff preserve the findings, evidence references, revisions and open questions for each lead?',
  [],
  'The handoff accounts for each lead, its evidence, changes of assessment, scope and limitations.',
  'The complete handoff omits a known lead, revision, reference or material gap.',
  'The handoff or comparison record is incomplete or unavailable.',
);
check(
  'receipt',
  'Cloud',
  'Log coverage',
  'Does the audit receipt identify the source and collection window?',
  [],
  'The receipt identifies the source and collection window.',
  'An authenticated receipt explicitly omits one or both fields.',
  'The receipt or its link to the log is missing.',
);
check(
  'production',
  'Cloud',
  'Environment',
  'Was this resource in production at the time of the change?',
  [],
  'A reliable inventory identifies the resource as production at that time.',
  'A reliable inventory places the resource outside production at that time.',
  'The classification is unavailable or ambiguous.',
);

// Explicit guard table. Selection is optional and never carries an answer.
// Edges already in the working graph (such as Q2-yes-Q3) are not repeated.
for (const [source, yes, no = [], unknown = []] of [
  ['Q1', ['controller', 'mail-rule', 'read', 'Q3', 'handoff'], ['handoff'], ['controller', 'handoff']],
  ['Q2', ['plan'], ['handoff'], ['handoff']],
  ['Q3', ['approval', 'delivery'], ['delivery'], ['delivery']],
  ['Q4', ['receipt', 'production', 'approval']],
  ['Q5', ['bytes'], ['handoff'], ['bytes', 'handoff']],
  ['Q6', ['content'], ['handoff'], ['content', 'handoff']],
  ['controller', ['mail-rule'], ['mail-rule'], ['mail-rule', 'handoff']],
  ['mail-rule', ['approval', 'delivery', 'Q2', 'bytes'], ['handoff'], ['controller', 'handoff']],
  ['read', ['approval', 'Q3'], ['handoff'], ['approval', 'handoff']],
  ['bytes', ['Q2'], ['handoff'], ['Q2', 'handoff']],
  ['content', ['approval', 'delivery'], ['delivery'], ['approval', 'delivery']],
  ['receipt', ['approval'], ['handoff'], ['handoff']],
  ['production', ['approval'], ['approval'], ['handoff']],
  ['approval', ['delivery', 'handoff'], ['delivery', 'plan', 'Q1', 'handoff'], ['delivery', 'handoff']],
  ['delivery', ['handoff'], ['handoff'], ['handoff']],
  ['plan', ['handoff'], ['handoff'], ['handoff']],
]) {
  for (const [guard, targets] of Object.entries({ yes, no, unknown }))
    for (const target of targets) route(source, guard, target);
}
export const definition = {
  id: key('investigation'),
  version,
  publicationStatus: 'draft',
  title: 'ORCIRA shared investigation graph',
  contractRef: { proposal: '0.1.0', bindingVersion: '0.1.0-draft.1', status: 'candidate; unratified' },
  questions,
  transitions,
  entryQuestionIds: base.entryNodeIds.map(key),
  dependencies: [],
  metadata: {
    illustrative: true,
    sources: { graph: { ...graph.pin, version: base.version }, criteria: criteria.pin },
    layers: [
      {
        id: 'public',
        sourceId: key('investigation'),
        label: 'Shared Core graph',
        owner: 'ORCIRA',
        version,
      },
    ],
    composition:
      'Explicitly select eligible leads. Apply the pinned source criteria and route context to base questions and routes. Rebind every target independently. Selection supplies no finding, action or authority.',
  },
};

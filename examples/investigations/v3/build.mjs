import assert from 'node:assert/strict';
import { buildCases } from '../build-cases.mjs';
import { cases, describeLayers } from '../v2/build.mjs';
import { definition, key, version } from './graph.mjs';

// Reuse the authored observations, limitations and selections. No case can
// define a predicate or add an edge. Each visit binds fresh context.
const visits = {
  'soc-signin': [
    ['Q1', 'morgan', 'successful-sign-in'],
    ['controller'],
    ['mail-rule', 'session-s42'],
    ['approval', 'external-forwarding', 'mailbox-register'],
    ['delivery', 'forwarded-mail'],
    ['plan'],
    ['handoff'],
  ],
  'workload-cloud-egress': [
    ['Q1', 'job-17', 'token-request'],
    ['read', 'object-obj9', 'workload-token'],
    ['Q3', 'job-runtime', 'external-service', 'flow-f8'],
    ['approval', 'report-read', 'workload-ticket'],
    ['delivery', 'object-obj9'],
    ['plan'],
    ['handoff'],
  ],
  'attachment-host-tool': [
    ['Q5', 'message-m31', 'finance-mailbox'],
    ['bytes', 'invoice-attachment'],
    ['Q2', 'host-h17', 'process-p204'],
    ['Q6', 'report-gateway', 'request-req42'],
    ['content', 'restricted-report'],
    ['approval', 'external-upload', 'exception-register'],
    ['delivery', 'restricted-report'],
    ['plan'],
    ['handoff'],
  ],
  'parallel-followup': [
    ['Q1', 'morgan', 'successful-sign-in'],
    ['mail-rule', 'signin-morgan'],
    ['read', 'report-object', 'reporting-tenant'],
    ['Q2', 'finance-host', 'host-process'],
    ['bytes', 'mailbox-attachment'],
    ['Q3', 'finance-host', 'report-gateway', 'network-flow'],
    ['approval', 'report-request', 'exception-register'],
    ['Q1', 'reporting-workload', 'successful-sign-in'],
    ['handoff'],
  ],
  'cloud-review': [
    ['Q4', 'example-tenant', 'archive-bucket', 'change-17'],
    ['receipt'],
    ['production'],
    ['approval', 'change-17', 'change-register'],
    ['handoff'],
  ],
};
function extendCloud(scenario, plan) {
  scenario.description = scenario.purpose =
    'Check the settings change, log coverage, environment and approval record. Hand off the open question.';
  scenario.steps.push(
    {
      title: 'Check the change register',
      actor: 'analyst',
      subject: 'archive-bucket',
      outcome: 'yes',
      evidence:
        'Register entry 17 names the archive bucket, settings change and change window. Its resource and operation identifiers match the audit record.',
      limitation:
        'The entry covers the change. It does not identify the environment or prove that the change was safe.',
    },
    {
      title: 'Hand off the open classification',
      actor: 'analyst',
      subject: 'archive-bucket',
      outcome: 'yes',
      evidence:
        'The shift review lists audit event 17, receipt 17 and its gap, the missing inventory and register entry 17 separately.',
      limitation:
        'The resource classification is still unknown. The handoff leaves the investigation open.',
    },
  );
  plan.selected[2] = [4];
  plan.selected[4] = [5];
  plan.context[4] = [1, 2];
  plan.context[5] = [1, 2, 3, 4];
}
const records = cases.map(({ scenario: input, plan: { selected, earlySelected, context } }) => {
  const scenario = structuredClone(input);
  const plan = structuredClone({ selected, earlySelected, context });
  const { id } = scenario;
  if (id === 'cloud-review') extendCloud(scenario, plan);
  if (id === 'workload-cloud-egress')
    scenario.steps[0].evidence +=
      ' The issuance log identifies the reporting workload as the token requester.';
  if (id === 'attachment-host-tool')
    scenario.steps[3].evidence +=
      ' The application audit records the report gateway handling that request.';
  assert.equal(visits[id].length, scenario.steps.length);
  for (const [i, [name, ...values]] of visits[id].entries()) {
    const q = definition.questions.find((item) => item.id === key(name));
    const fields = Object.keys(q.parameters).filter((k) => !['subject', 'window'].includes(k));
    assert.equal(fields.length, values.length);
    const step = scenario.steps[i];
    for (const value of values) scenario.subjectLabels[value] ??= value.replaceAll('-', ' ');
    const bindings = Object.fromEntries(fields.map((field, j) => [field, values[j]]));
    Object.assign(step, {
      questionId: q.id,
      question: q.prompt,
      domain: q.metadata.domain,
      layer: 'public',
      criteria: q.assessmentCriteria,
      bindings,
      policyBound: false,
      response: false,
    });
    // Retain the specific basis for this finding even when the shared
    // predicate describes several ways in which it might be supported.
    if (name === 'approval' && step.outcome === 'no')
      step.criteria = { ...step.criteria, no: step.evidence };
  }
  const { sources, layers } = definition.metadata;
  return { scenario, plan, sources, layers };
});
function playbooks(scenario, graph, pin) {
  const pack = describeLayers(scenario, graph, pin);
  for (const layer of pack.layers) layer.version = version;
  return pack;
}
await buildCases(new URL('./', import.meta.url), version, records, playbooks, definition);

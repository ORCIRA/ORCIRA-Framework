import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
function load(path) {
  const bytes = readFileSync(new URL('../../../' + path, import.meta.url));
  return { data: JSON.parse(bytes), pin: { path, sha256: digest(bytes) } };
}
const graph = load('drafts/core/tensor.core.graph.json');
const criteria = load('drafts/core/entry-evidence-criteria.json');
const profiles = load('drafts/core/event-profiles/definitions.json');
assert.equal(criteria.data.graphVersion, graph.data.version);
for (const source of [criteria, profiles]) assert.equal(source.data.graphSha256, graph.pin.sha256);
const foundation = {
  graph: { ...graph.pin, version: graph.data.version },
  criteria: criteria.pin,
};
const publicLayer = { id: 'public', sourceId: 'urn:tensor:graph:working', label: 'Public investigation graph',
  owner: 'TENSOR Standards Consortium', version: graph.data.version, sha256: graph.pin.sha256 };

function reference(nodeId, profileId) {
  const base = criteria.data.nodes[nodeId];
  assert.equal(graph.data.nodes.find(n => n.id === nodeId)?.text, base.predicate);
  const def = profileId ? profiles.data.profiles[profileId][nodeId] : base;
  assert.equal(def.graphNodeId || def.nodeId, nodeId);
  if (profileId) {
    assert.equal(def.profileId, profileId);
    assert.equal(def.profileVersion, profiles.data.version);
  }
  return { nodeId, ...(profileId ? { profileId, profileVersion: def.profileVersion, definitionId: def.id } : {}),
    predicate: def.predicate, boundSubjectFields: def.boundSubjectFields, rule: def.rule };
}

// Map only the point of comparison. Authored case criteria and routes have their own meaning.
const local = scope => ({ relationship: 'local', scope, references: [] });
const related = (scope, ...references) => ({ relationship: 'related', scope, references });
const signIn = related('A negative answer here requires exclusion. Q1 alone reports a search result. Incomplete coverage can leave this case unresolved.', reference('Q1'), reference('Q589'));
const forwarding = related('The mailbox rule operation also needs an independent link to the session.', reference('Q5', 'email-mailbox-rule'));
const read = related('This case also checks who or what made the data access.', reference('Q4', 'cloud-data-access'));
const process = related('The case also binds execution to the attachment.', reference('Q2'));
const flow = related('Origin attribution requires additional evidence beyond the communication record.', reference('Q3'));
const bytes = related('Presence alone cannot establish equality of attachment bytes.', reference('Q7'));
const request = related('The case separately checks request origin or content.', reference('Q6'));
const delivery = local('Successful delivery requires its own receipt or equivalent evidence.');
const handoff = local('This case defines its own handoff requirements.');
const approval = local('The organization defines approval and scope in its named policy.');
const mappings = {
  'soc-signin': [signIn, local('Identifying the person controlling a session requires separate discriminators.'), forwarding, approval,
    related('The delivery must be tied to this forwarding rule.', reference('Q5')), approval, handoff],
  'workload-cloud-egress': [related('The case binds token issuance to the workload.', reference('Q1')), read, flow, approval, delivery, approval, handoff],
  'attachment-host-tool': [related('The case also assesses delivery evidence and coverage.', reference('Q5')), bytes, process, request, request, approval, delivery, approval, handoff],
  'parallel-followup': [signIn, forwarding, read, process, bytes, flow, approval, signIn, handoff],
};

export function caseSources(scenario) {
  if (scenario.sources) return scenario.sources;
  const questions = mappings[scenario.id];
  assert.equal(questions.length, scenario.steps.length);
  const usesProfiles = questions.some(q => q.references.some(r => r.profileId));
  const policy = { id: 'urn:tensor:example:policy:' + scenario.policyCode, version: scenario.policyVersion,
    sha256: digest(scenario.policy) };
  assert.ok(scenario.policy.startsWith(scenario.policyCode + ' '));
  const layer = (id, label, owner, version) => {
    const prompts = scenario.steps.filter(s => s.layer === id).map(s => [s.question, s.criteria]);
    return { id, label, owner, version, sourceId: 'urn:tensor:example:' + scenario.id + ':' + id,
      sha256: digest(JSON.stringify(prompts)) };
  };
  const layers = [publicLayer, layer('vendor', 'Example telemetry checks', 'Fictional telemetry vendor', scenario.vendorVersion),
    layer('company', 'Example policy checks', 'Fictional company', scenario.businessVersion)];
  return { questions, layers, sources: { ...foundation, ...(usesProfiles ? { profiles: { ...profiles.pin, version: profiles.data.version } } : {}), policy } };
}

const pack = load('examples/layers/cloud-investigation.layers.json');
const vendor = load('examples/layers/vendor-cloud.layer.json');
const organization = load('examples/layers/organization-cloud.layer.json');
assert.deepEqual(pack.data.layers, [vendor.data.layer, organization.data.layer]);
for (const file of [pack, vendor, organization]) {
  assert.equal(file.data.metadata.baseGraphVersion, graph.data.version);
  assert.equal(file.data.metadata.baseGraphSha256, graph.pin.sha256);
}
const [product, business] = pack.data.layers;
const policy = business.nodes.find(n => n.id === 'Q4').extensions['example.organization:policy'];
const mapping = product.nodes.find(n => n.id === 'Q4').extensions['example.vendor:collection'];
const layer = (id, file) => {
  const { id: sourceId, name: label, owner, version, enabled } = file.data.layer.metadata;
  assert.ok(enabled && version);
  return { id, sourceId, label, owner, version, ...file.pin };
};
const layers = [publicLayer, layer('vendor', vendor), layer('company', organization)];
const base = reference('Q4');
const nodes = [graph.data.nodes.find(n => n.id === 'Q4'), product.nodes.find(n => n.id === 'Q9001'), business.nodes.find(n => n.id === 'Q9002')];
const questions = nodes.map((node, i) => ({ relationship: 'direct', scope: 'The question and all three answer criteria come from the named source.',
  references: [i ? { nodeId: node.id, layerId: layers[i].sourceId, layerVersion: layers[i].version } : base] }));
const fields = { tenantId: 'example-tenant', resourceId: 'archive-bucket', operationId: 'change-17' };
assert.deepEqual(Object.keys(fields), base.boundSubjectFields);
const steps = [
  { title: 'Find the resource change', actor: 'agent', subject: 'archive-bucket', outcome: 'yes', bindings: fields,
    evidence: 'Audit event change-17 records a settings change on archive-bucket in example-tenant at 08:42 UTC. The operation, resource, tenant and interval match.',
    limitation: 'A matching change record leaves export coverage and review duties open.', criteria: criteria.data.rules[base.rule] },
  { title: 'Check the vendor export', actor: 'agent', subject: 'audit-export', outcome: 'yes',
    evidence: 'Receipt 17 identifies the tenant audit export, the matching file digest and collection from 08:35 to 09:00 UTC. The export reports a gap after 08:50. Mapped fields include ' + mapping.requiredFields.join(', ') + '.',
    limitation: 'The export documents a gap. Its provenance does not establish continuous coverage.', criteria: nodes[1].extensions['example.vendor:criteria'] },
  { title: 'Determine whether review is required', actor: 'analyst', subject: 'archive-bucket', outcome: 'unknown', policyBound: true,
    evidence: 'The production resource register is unavailable. The reviewer cannot establish whether archive-bucket is in scope.',
    limitation: 'Obtain the resource classification before applying the policy. The recorded change remains supported.', criteria: nodes[2].extensions['example.organization:criteria'] },
].map((s, i) => ({ ...s, question: nodes[i].text, domain: nodes[i].category, layer: layers[i].id, archetype: nodes[i].archetype }));

export const cloudScenario = {
  id: 'cloud-review', title: 'A cloud change under local review', domains: ['Cloud'],
  description: 'Trace Q4 through the vendor export check and the organization’s review policy. The change is recorded while the review obligation stays open.',
  purpose: 'Determine whether a recorded cloud change requires review.', policy: policy.purpose + ' Scope: ' + policy.resourceScope + '. Review owner: ' + policy.reviewOwner + '.',
  subjectLabels: { 'archive-bucket': 'Archive bucket', 'audit-export': 'Cloud audit export',
    'example-tenant': 'Example tenant', 'change-17': 'Settings change 17' },
  steps, sources: { questions, layers, sources: { ...foundation, layerPack: pack.pin, policy: { id: policy.id, version: policy.version } } },
};
const position = id => nodes.findIndex(n => n.id === id) + 1;
const routes = pack.data.layers.flatMap(l => l.edges.map(e => [position(e.source), e.decision, position(e.target), e.id]));
assert.deepEqual(routes.map(r => r.slice(0, 3)), [[1, 'yes', 2], [1, 'yes', 3]]);
export const cloudPlan = { routes, selected: { 1: [2, 3] }, context: { 2: [1], 3: [1, 2] } };

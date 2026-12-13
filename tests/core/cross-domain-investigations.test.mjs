import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { validateBundle } from '../../core/v0.1.0-draft.1/index.mjs';
const root = new URL('../../examples/investigations/v1/', import.meta.url);
const read = async name => JSON.parse(await readFile(new URL(name,root),'utf8'));
const catalog = await read('catalog.json');
const bundles = await Promise.all(catalog.scenarios.map(s=>read(s.bundle)));
test('cross-domain examples validate with exact artifact pins and span all seven domains', async () => {
  const manifest=await read('manifest.json');
  for(const f of manifest.files) assert.equal(createHash('sha256').update(await readFile(new URL(f.path,root))).digest('hex'),f.sha256);
  assert.deepEqual(new Set(catalog.scenarios.flatMap(s=>s.domains)),new Set(['Identity','Email','Cloud','Network','File','Host','Application']));
  for(const bundle of bundles) {
    const report=await validateBundle(bundle);assert.equal(report.status,'pass');
    assert.ok(report.transitions.every(t=>t.status==='pass'));
    assert.deepEqual(new Set(bundle.record.entries.filter(e=>e.type==='Actor').map(e=>e.kind)),new Set(['human','agent']));
    const def=JSON.parse(bundle.definitions[0].content);
    assert.deepEqual(new Set(def.questions.map(q=>q.metadata.layerId)),new Set(['public','vendor','company']));
    assert.ok(bundle.record.entries.filter(e=>e.type==='ActionRecord').every(e=>e.stage==='planned'));
    assert.ok(bundle.record.entries.some(e=>e.type==='Assessment'&&e.outcome==='unknown'));
    for(const frame of bundle.record.metadata.walkthrough.frames) {
      assert.equal(bundle.record.entries.find(e=>e.id===frame.assessmentId)?.type,'Assessment');
      assert.ok(bundle.record.entries.slice(0,frame.through).some(e=>e.id===frame.assessmentId));
    }
  }
});
test('cross-domain route selection cannot conceal a mismatched outcome or target', async () => {
  for(const original of bundles) {
    const wrongGuard=structuredClone(original), decision=wrongGuard.record.entries.find(e=>e.type==='Decision'&&e.selections);
    decision.selections[0].transitionId=decision.selections[0].transitionId.replace(/-(yes|no|unknown)$/,'-unknown');
    assert.equal((await validateBundle(wrongGuard)).status,'fail');
    const wrongTarget=structuredClone(original), d=wrongTarget.record.entries.find(e=>e.type==='Decision'&&e.selections);
    d.selections[0].targetInstanceId=wrongTarget.record.entries.filter(e=>e.type==='QuestionInstance').at(-1).id;
    assert.equal((await validateBundle(wrongTarget)).status,'fail');
  }
});
test('evidence and pinned policy definitions cannot be silently replaced', async () => {
  for(const original of bundles) {
    const missing=structuredClone(original);missing.record.entries=missing.record.entries.filter(e=>e.type!=='EvidenceReference');
    assert.equal((await validateBundle(missing)).status,'fail');
    const changed=structuredClone(original);changed.definitions[0].content+=' ';
    assert.equal((await validateBundle(changed)).status,'fail');
  }
});
test('the attachment case retains a content revision without turning unknown delivery into a finding', async () => {
  const bundle=bundles[2], entries=bundle.record.entries;
  const revised=entries.find(e=>e.type==='Assessment'&&e.supersedes);
  assert.equal(revised.outcome,'yes');
  assert.equal(entries.find(e=>e.id===revised.supersedes.entryId).outcome,'unknown');
  assert.notDeepEqual(revised.inputs,entries.find(e=>e.id===revised.supersedes.entryId).inputs);
  assert.equal(entries.find(e=>e.id.endsWith(':assessment-7')).outcome,'unknown');
  const earlier=entries.find(e=>e.type==='Decision'&&e.selectedAssessmentId===revised.supersedes.entryId);
  assert.equal(earlier.selections.length,2);
  const definition=JSON.parse(bundle.definitions[0].content);
  assert.ok(earlier.selections.every(s=>definition.transitions.find(t=>t.id===s.transitionId).guardOutcome==='unknown'));
  assert.equal(entries.find(e=>e.type==='Decision'&&e.selectedAssessmentId===revised.id).disposition,'retain');
});

test('examples record actual multiple selections under yes, no and unknown answers',async()=>{
  const found=new Set();
  for(const bundle of bundles) {
    const report=await validateBundle(bundle), entries=new Map(bundle.record.entries.map(e=>[e.id,e]));
    for(const route of report.transitions) {
      const decision=entries.get(route.decisionId),assessment=entries.get(decision.selectedAssessmentId);
      assert.ok(route.selectedPairs.every(p=>route.eligibleTransitionIds.includes(p.transitionId)));
      if(route.selectedPairs.length>1)found.add(assessment.outcome);
    }
    assert.ok(bundle.record.entries.some(e=>e.type==='Decision'&&e.disposition==='retain'&&!e.selections),'No automatic route selection for every assessment');
    const def=JSON.parse(bundle.definitions[0].content);
    const selected=new Set(bundle.record.entries.flatMap(e=>(e.selections||[]).map(s=>s.transitionId)));
    if (def.metadata.sources.layerPack) {
      assert.deepEqual([...selected], def.transitions.map(t => t.id), 'The cloud pack offers exactly two selected checks');
      continue;
    }
    assert.ok(def.transitions.some(t=>!selected.has(t.id)),'Eligible and other-outcome alternatives remain unselected');
  }
  assert.deepEqual(found,new Set(['yes','no','unknown']));
});


test('example subjects have declared readable properties while stable IDs remain distinct', () => {
  const opaque = /\b(?:s-42|r-7|job-17|tx-71|obj-[89]|f-8|m-31|f-31|h-17|p-204|req-42)\b/;
  for (const bundle of bundles) {
    const definition = JSON.parse(bundle.definitions[0].content);
    for (const q of definition.questions) {
      assert.doesNotMatch(q.prompt, opaque);
      for (const criterion of Object.values(q.assessmentCriteria)) assert.doesNotMatch(criterion, opaque);
    }
    for (const e of bundle.record.entries) {
      if (e.type === 'QuestionInstance') {
        assert.match(e.subjectBindings.subject, /^urn:tensor:example:/);
        for (const subject of Object.values(e.subjectBindings)) assert.ok(e.metadata.subjectLabels[subject]);
        assert.doesNotMatch(e.metadata.subjectLabels[e.subjectBindings.subject], opaque);
      }
      for (const key of ['statement', 'description', 'rationale', 'operationDescription']) {
        if (typeof e[key] === 'string') assert.doesNotMatch(e[key], opaque);
      }
    }
  }
});

test('source declarations resolve against the exact dataset at every layer', async () => {
  const inventory = await read('../../../dataset/current.json');
  const byPath = new Map(inventory.files.map(f => [f.source, f.sha256]));
  const criteria = await read('../../../drafts/core/entry-evidence-criteria.json');
  const profiles = await read('../../../drafts/core/event-profiles/definitions.json');
  for (const bundle of bundles) {
    const def = JSON.parse(bundle.definitions[0].content);
    const { sources, layers } = def.metadata;
    assert.deepEqual(bundle.record.metadata.sources, sources);
    assert.deepEqual(bundle.record.metadata.layers, layers);
    assert.equal(sources.graph.version, inventory.graphVersion);
    for (const file of [sources.graph, sources.criteria, sources.profiles, sources.layerPack, ...layers.filter(l => l.path)].filter(Boolean)) {
      assert.ok(byPath.has(file.path));
      assert.equal(file.sha256, byPath.get(file.path));
    }
    const policy = bundle.record.entries.find(e => e.type === 'PolicyReference');
    assert.equal(policy.version, sources.policy.version);
    assert.equal(policy.policyIdentity, sources.policy.id);
    for (const q of def.questions) {
      const { layerId, layerVersion, source } = q.metadata;
      assert.equal(layerVersion, layers.find(l => l.id === layerId).version);
      assert.equal(source.relationship === 'local', source.references.length === 0);
      for (const ref of source.references) {
        if (ref.layerId) continue;
        const card = ref.profileId ? profiles.profiles[ref.profileId][ref.nodeId] : criteria.nodes[ref.nodeId];
        assert.equal(ref.predicate, card.predicate);
        if (ref.profileId) {
          assert.equal(ref.definitionId, card.id);
          assert.equal(ref.profileVersion, sources.profiles.version);
          assert.notEqual(ref.predicate, criteria.nodes[ref.nodeId].predicate);
        }
      }
    }
  }
});

test('cloud Q4, product provenance and policy use separate pinned questions and decisions', async () => {
  const bundle = await read('cloud-review.bundle.json');
  const def = JSON.parse(bundle.definitions[0].content);
  const pack = await read('../../layers/cloud-investigation.layers.json');
  const criteria = await read('../../../drafts/core/entry-evidence-criteria.json');
  const entries = bundle.record.entries;
  const q4 = criteria.nodes.Q4;
  assert.equal(def.questions[0].prompt, q4.predicate);
  assert.deepEqual(def.questions[0].assessmentCriteria, criteria.rules[q4.rule]);
  const instance = entries.find(e => e.type === 'QuestionInstance');
  for (const field of q4.boundSubjectFields) assert.ok(instance.subjectBindings[field]);
  for (const [index, layer] of pack.layers.entries()) {
    const question = def.questions[index + 1], node = layer.nodes.find(n => n.id !== 'Q4');
    assert.equal(question.prompt, node.text);
    assert.deepEqual(question.assessmentCriteria, Object.values(node.extensions)[0]);
    assert.equal(question.metadata.source.references[0].nodeId, node.id);
    assert.equal(def.transitions[index].metadata.sourceEdgeId, layer.edges[0].id);
  }
  assert.deepEqual(entries.filter(e => e.type === 'Assessment').map(e => e.outcome), ['yes','yes','unknown']);
  assert.equal(entries.some(e => ['AuthorityAssertion','ActionRecord'].includes(e.type)), false);
  for (const pin of ['graph','policy','vendor','company']) {
    const changed = structuredClone(bundle);
    const edited = JSON.parse(changed.definitions[0].content);
    const target = edited.metadata.sources[pin] || edited.metadata.layers.find(l => l.id === pin);
    target.version = 'next';
    changed.definitions[0].content = JSON.stringify(edited, null, 2) + '\n';
    assert.equal((await validateBundle(changed)).status, 'fail', pin);
    assert.deepEqual(edited.questions[0], def.questions[0]);
  }
});

test('active inventory introductions cite the current graph and route count', async () => {
  const inventory = await read('../../../dataset/current.json');
  for (const path of ['docs/legacy-migration.md','docs/graph-coverage-roadmap.md','drafts/core/event-profiles/README.md']) {
    const text = await readFile(new URL('../../../' + path, root), 'utf8');
    const intro = text.split('Inventory checked on')[0];
    assert.ok(intro.includes(inventory.graphVersion), path);
    if (path.startsWith('docs/')) assert.ok(intro.includes(inventory.counts.routes.toLocaleString('en-US') + ' routes'), path);
  }
});

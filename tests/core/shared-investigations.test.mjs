import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { validateBundle } from '../../core/v0.1.0-draft.1/index.mjs';
import { checkComposition } from '../../examples/investigations/v2/composition.mjs';
import { replayResponses } from '../../examples/investigations/v2/response.mjs';

const source = (path) => readFileSync(new URL('../../' + path, import.meta.url), 'utf8');
const load = (file) => source('examples/investigations/v3/' + file);
const read = (file) => JSON.parse(load(file));
const catalog = read('catalog.json');
const definition = read(catalog.core.artifact);
const records = catalog.scenarios.map((c) => read(c.id + '.record.json'));
const byId = (list) => new Map(list.map((q) => [q.id, q]));
const questions = byId(definition.questions);
const routes = byId(definition.transitions);
const digest = (bytes) => createHash('sha256').update(bytes).digest('hex');
const key = (name) => 'urn:orcira:core:' + name;
test('the single definition includes every base node, criterion, entry and source edge', () => {
  const { graph, criteria } = definition.metadata.sources;
  for (const pin of [graph, criteria]) assert.equal(digest(source(pin.path)), pin.sha256);
  const base = JSON.parse(source(graph.path)),
    cards = JSON.parse(source(criteria.path));
  assert.deepEqual(definition.entryQuestionIds, base.entryNodeIds.map(key));
  for (const { id, text } of base.nodes) {
    const q = questions.get(key(id));
    assert.equal(q.prompt, text);
    assert.deepEqual(q.assessmentCriteria, cards.rules[cards.nodes[id].rule]);
    for (const field of cards.nodes[id].boundSubjectFields)
      assert.equal(q.parameters[field].bindsTo, 'subject:' + field);
  }
  const all = definition.transitions.filter((t) => t.metadata?.sourceEdgeId);
  assert.equal(all.length, base.edges.length);
  const edges = byId(base.edges);
  for (const t of all) {
    const e = edges.get(t.metadata.sourceEdgeId);
    assert.deepEqual(
      [t.sourceQuestionId, t.guardOutcome, t.targetQuestionId],
      [key(e.source), e.decision, key(e.target)],
    );
    edges.delete(e.id);
  }
  assert.equal(edges.size, 0);
  assert.equal(questions.size, catalog.questions);
  assert.equal(routes.size, catalog.routes);
});
test('all five complete records use identical definition bytes, with no unselected jumps or required overlays', async () => {
  assert.equal(records.length, 5);
  const content = load(catalog.core.artifact);
  assert.equal(digest(content), catalog.core.sha256);
  for (const [i, c] of catalog.scenarios.entries()) {
    const b = read(c.bundle),
      r = records[i],
      pack = read(c.overlays);
    assert.deepEqual(b.record, r);
    assert.deepEqual(r.definitionReferences, [catalog.core]);
    assert.deepEqual(b.definitions, [{ path: catalog.core.artifact, content }]);
    assert.ok(Buffer.byteLength(load(c.bundle)) <= 2 * 1024 * 1024);
    assert.equal((await validateBundle(b)).status, 'pass');
    checkComposition(b, pack);
    const instances = r.entries.filter((e) => e.type === 'QuestionInstance');
    assert.equal(instances.filter((e) => e.origin.kind === 'entry').length, 1);
    assert.equal(instances.length - 1, r.entries.flatMap((e) => e.selections ?? []).length);
    for (const enabled of [[], ['company'], ['vendor'], ['vendor', 'company']]) {
      const replay = replayResponses(r, definition, {
        ...pack,
        layers: pack.layers.filter((l) => enabled.includes(l.id)),
      });
      assert.equal(Boolean(replay.matches.length), enabled.includes('company'));
      assert.deepEqual(r, b.record);
    }
  }
});
test('the same question can produce different answers, parallel leads, revisions and repeat visits', () => {
  const uses = new Map(),
    edges = new Map();
  const outcomes = [];
  for (const r of records) {
    const entries = byId(r.entries);
    for (const e of r.entries) {
      if (e.type === 'QuestionInstance') {
        if (!uses.has(e.questionId)) uses.set(e.questionId, new Set());
        uses.get(e.questionId).add(r.investigationId);
      }
      if (e.type === 'Assessment' && entries.get(e.targetInstanceId).questionId === key('approval'))
        outcomes.push(e.outcome);
      for (const s of e.selections || []) {
        const edge = routes.get(s.transitionId);
        assert.equal(edge.sourceQuestionId, entries.get(e.targetInstanceId).questionId);
        assert.equal(edge.targetQuestionId, entries.get(s.targetInstanceId).questionId);
        assert.equal(edge.guardOutcome, entries.get(e.selectedAssessmentId).outcome);
        if (!edges.has(edge.id)) edges.set(edge.id, new Set());
        edges.get(edge.id).add(r.investigationId);
      }
    }
  }
  assert.equal(uses.get(key('approval')).size, 5);
  assert.equal(uses.get(key('handoff')).size, 5);
  assert.deepEqual(new Set(outcomes), new Set(['yes', 'no']));
  assert.equal([...uses.values()].filter((s) => s.size > 1).length, 10);
  assert.equal([...edges.values()].filter((s) => s.size > 1).length, 5);
  assert.equal(edges.get(key('Q1-yes-mail-rule')).size, 2);
  assert.equal(edges.get(key('Q1-yes-read')).size, 2);
  assert.equal(edges.get(key('plan-yes-handoff')).size, 3);
  const ids = records[3].entries.filter((e) => e.questionId === key('Q1'));
  assert.equal(ids.length, 2);
  assert.notDeepEqual(ids[0].subjectBindings, ids[1].subjectBindings);
  assert.notDeepEqual(ids[0].timeContext, ids[1].timeContext);
  assert.ok(edges.has(key('content-unknown-approval')));
  assert.ok(!edges.has(key('content-yes-approval')));
});
test('an otherwise valid edge cannot be substituted at the wrong question or answer', async () => {
  const b = read('soc-signin.bundle.json');
  const decision = b.record.entries.find((e) =>
    e.selections?.some((s) => s.transitionId === key('approval-no-delivery')),
  );
  decision.selections[0].transitionId = key('approval-yes-delivery');
  assert.equal((await validateBundle(b)).status, 'fail');
});

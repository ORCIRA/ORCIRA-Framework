import { checkLayers } from './response.mjs';
import assert from 'node:assert/strict';

// Reference-case authoring profile. Run after validating the bundle itself.
// A response may request work, never supply an investigative transition.
export function checkComposition(bundle, extensions) {
  const definition = JSON.parse(bundle.definitions[0].content);
  const ids = new Set(definition.questions.map(q => q.id));
  assert.deepEqual(definition.metadata.layers.map(l => l.id), ['public']);
  assert.ok(definition.questions.every(q => q.metadata.layerId === 'public'));
  assert.deepEqual(definition.dependencies, []);
  assert.deepEqual(bundle.record.dependencies, []);
  const available = new Set(definition.entryQuestionIds);
  for (let size = -1; size !== available.size;) {
    size = available.size;
    for (const edge of definition.transitions) {
      if (available.has(edge.sourceQuestionId)) available.add(edge.targetQuestionId);
    }
  }
  assert.deepEqual(available, ids, 'Every question must be reachable from Core');
  const instances = new Set();
  for (const item of bundle.record.entries) {
    if (item.type === 'QuestionInstance') {
      assert.ok(ids.has(item.questionId));
      if (item.origin.kind === 'entry') instances.add(item.id);
      assert.ok(instances.has(item.id), 'A recorded visit requires a Core entry or selection');
    }
    if (item.type === 'Decision') {
      // TC-28 review decisions attach to an investigation, not an individual visit.
      if (item.reviewedEntryIds) {
        assert.equal(item.targetInvestigationId, bundle.record.investigationId);
        assert.ok(!item.targetInstanceId && !item.selections?.length);
        continue;
      }
      assert.ok(instances.has(item.targetInstanceId));
      for (const selection of item.selections || []) instances.add(selection.targetInstanceId);
    }
  }
  if (extensions) checkLayers(bundle.record,definition,extensions);
}

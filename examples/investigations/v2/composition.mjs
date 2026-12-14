import assert from 'node:assert/strict';

// Reference-case authoring profile. Run after validating the bundle itself.
// Optional annotations may explain how to do work, never define that work.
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
      assert.ok(instances.has(item.targetInstanceId));
      for (const selection of item.selections || []) instances.add(selection.targetInstanceId);
    }
  }
  if (!extensions) return;
  const shape = (value, fields) => assert.deepEqual(Object.keys(value).sort(), fields.sort());
  shape(extensions,['format','version','definition','layers']);
  assert.equal(extensions.format,'orcira-example-annotations');
  assert.equal(extensions.version,'1.0.0');
  assert.deepEqual(extensions.definition,bundle.record.definitionReferences[0]);
  const seen = new Set();
  for (const layer of extensions.layers) {
    assert.ok(['vendor','company'].includes(layer.id) && !seen.has(layer.id));
    seen.add(layer.id);
    shape(layer,['id','version','owner','annotations',...(layer.id==='company'?['policy']:[])]);
    if (layer.id==='company') {
      shape(layer.policy,['id','version',...('sha256' in layer.policy?['sha256']:[])]);
    }
    const anchors = new Set();
    for (const note of layer.annotations) {
      shape(note,['questionId','text']);
      assert.ok(ids.has(note.questionId) && !anchors.has(note.questionId));
      assert.ok(typeof note.text==='string' && note.text.trim());
      anchors.add(note.questionId);
    }
  }
}

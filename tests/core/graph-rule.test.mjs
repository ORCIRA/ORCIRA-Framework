import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {validateBundle} from '../../core/v0.1.0-draft.1/index.mjs';
import {bindGraphRule} from '../../examples/investigations/v2/graph-rule.mjs';
import {replayResponses} from '../../examples/investigations/v2/response.mjs';

const read = file=>readFileSync(new URL('../../'+file,import.meta.url));
const example = name=>JSON.parse(read('examples/investigations/v2/'+name+'.json'));
const graph = read('drafts/core/tensor.core.graph.json');
const criteria = read('drafts/core/entry-evidence-criteria.json');
const rule=example('cloud-change.rule');

test('one shared Q4 rule follows the same predicate across two valid case definitions', async()=>{
  for (const alternative of [false,true]) {
    const bundle=example('cloud-review.bundle');
    const pack=example('cloud-review.layers');
    const old=JSON.parse(bundle.definitions[0].content);
    if (alternative) {
      const bytes=bundle.definitions[0].content
        .replaceAll(old.id,'urn:example:other:definition')
        .replaceAll(old.questions[0].id,'urn:example:other:question');
      bundle.definitions[0].content=bytes;
      const pin={...pack.definition,id:'urn:example:other:definition',sha256:createHash('sha256').update(bytes).digest('hex')};
      bundle.record.definitionReferences=[pin];
      pack.definition=pin;
      for (const e of bundle.record.entries.filter(e=>e.type==='QuestionInstance')) {
        e.definitionRef=pin;
        if (e.questionId===old.questions[0].id) e.questionId='urn:example:other:question';
      }
    }
    const definition=JSON.parse(bundle.definitions[0].content);
    assert.equal((await validateBundle(bundle)).status,'pass');
    const bound=bindGraphRule(rule,definition,graph,criteria);
    pack.layers=[{...pack.layers[1],rules:[bound]}];
    const {matches}=replayResponses(bundle.record,definition,pack);
    assert.equal(matches.length,1);
    assert.equal(matches[0].source.nodeId,'Q4');
    assert.equal(matches[0].when.questionId,definition.questions[0].id);
    assert.equal(matches[0].actions[0].task,rule.actions[0].task);
  }
  assert.equal(rule.when.questionId,undefined);
});

test('do not transfer a rule on a profile, related question, ambiguous match or changed meaning',()=>{
  assert.throws(()=>bindGraphRule(rule,example('workload-cloud-egress.definition'),graph,criteria));
  for (const change of [
    (q,d)=>d.questions.push({...q,id:'urn:another:question'}),
    q=>q.metadata.source.references[0].profileId='cloud-data-access',
    q=>q.metadata.source.relationship='related',
    q=>q.proposition+=' Extra condition.',
    q=>q.assessmentCriteria.no='No data available.',
    q=>q.parameters.tenantId.required=false,
    q=>q.evidenceRequirements=[],
    (q,d)=>d.metadata.sources.graph.version='0.0',
  ]) {
    const definition=example('cloud-review.definition');
    change(definition.questions[0],definition);
    assert.throws(()=>bindGraphRule(rule,definition,graph,criteria));
  }
  assert.throws(()=>bindGraphRule(rule,example('cloud-review.definition'),Buffer.from('changed'),criteria));
  assert.throws(()=>bindGraphRule(rule,example('cloud-review.definition'),graph,Buffer.from('changed')));
});

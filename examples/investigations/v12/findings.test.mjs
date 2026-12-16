import test from 'node:test';
import assert from 'node:assert/strict';
import {example,source} from './trial/examples.mjs';
import {reviewFindings,commitment,questionsDue,signalGuide} from './findings.mjs';
import {graph,questions} from './fixtures.mjs';
import {digest} from './validate.mjs';
import {focus,choices} from './focus.mjs';

const inspect=(d,pin=commitment(d.manifest))=>reviewFindings(d,pin);
const first=d=>d.manifest.events[2];
const scope=d=>Object.values(first(d).scopes)[0];
const reject=async(d,why,pin)=>{
  const r=await inspect(d,pin);
  assert.equal(r.status,'review');
  if(why)assert.match(r.reasons.join(' '),why);
};
const issue=(key,window,token='x')=>({
  eventId:'urn:event:1',window,
  bindings:Object.fromEntries(Object.keys(questions.get(key).parameters).filter(k=>k!=='window').map(k=>[k,'urn:'+token+':'+k]))
});

test('every activated question has a structured scope and a readable prompt',()=>{
  const window=scope(example()).window;
  const guide=signalGuide();
  assert.equal(guide.length,24);
  assert.equal(new Set(guide.map(x=>x.id)).size,guide.length);
  for(const s of guide){
    const item={id:'i',kind:'signal',signal:s.id,reason:'Declared material',sources:['a'],
      scopes:Object.fromEntries(s.targets.map(id=>[id,issue(id,window)]))};
    const manifest={pin:digest,investigationId:'sample',events:[source('a',[],'alert'),item]};
    const items=questionsDue(manifest);
    assert.equal(items.length,s.targets.length);
    assert(items.every(x=>x.prompt&&x.origins[0].reason));
    delete item.scopes[s.targets[0]];
    assert.throws(()=>questionsDue(manifest),/complete set/);
  }
  for(const [id,q] of questions){
    const manifest={pin:digest,investigationId:'sample',events:[source('a',[],'alert'),
      {kind:'question',questionId:id,id:'i',reason:'Named material question',sources:['a'],scopes:{[id]:issue(id,window)}}]};
    assert.equal(questionsDue(manifest)[0].prompt,q.prompt);
    for(const key of ['yes','no','unknown'])assert(q.metadata.findingPolicy[key]);
  }
});

test('direct answers, pauses and simultaneous issues survive full validation',async()=>{
  for(const verdict of ['yes','no','unknown'])for(const two of [false,true]){
    const d=example(verdict,two);
    const r=await inspect(d);
    assert.equal(r.status,'accounted',r.reasons.join(' '));
    assert.equal(r.findings.length,two?2:1);
    assert.equal(r.findings.at(-1).outcome,verdict);
    if(verdict==='unknown')assert(r.findings.at(-1).gap&&r.findings.at(-1).reopen);
  }
});

test('the alert can create a question but cannot support the outcome',async()=>{
  const d=example();
  d.manifest.events[1].kind='alert';
  await reject(d,/alert-only/);
  const u=example('unknown');
  delete u.record.entries.find(e=>e.type==='Assessment').metadata.pause.reopen;
  await reject(u);
});

test('commitments prevent shrinking the scope, even if both visible lists change',async()=>{
  const d=example();
  const earlier=commitment(d.manifest);
  first(d).reason='New excuse';
  await reject(d,/commitment/,earlier);
  d.manifest.pin=graph.metadata.derivedFrom.sha256;
  await reject(d,/versioned/);
});

test('extra, missing, reused and contradictory declarations fail closed',async()=>{
  const d=example('yes',true);
  d.report.pop();
  await reject(d,/one declaration/);
  d.record.metadata.conclusions.pop();
  d.plan.conclusions.pop();
  const checked=await inspect(d);
  assert.equal(checked.status,'review');
  assert.equal(checked.missing.length,1);
  const v=example();
  v.report.push(v.report[0]);
  await reject(v);
  const altered=example();
  for(const c of [altered.plan,altered.record.metadata])c.conclusions[0].proposition='An unrelated claim';
  await reject(altered,/widening/);
  const flipped=example();
  for(const c of [flipped.plan,flipped.record.metadata])c.conclusions[0].outcome='no';
  await reject(flipped);
});

test('same question with new event, bindings or interval remains independently due',async()=>{
  for(const edit of [s=>s.eventId+='-new',s=>s.bindings.subject+='-new',s=>s.window.end='2026-01-02T00:00:00Z']){
    const d=example();
    const next=structuredClone(first(d));
    next.id='new';
    d.manifest.events.push(next);
    assert.equal(questionsDue(d.manifest).length,1);
    assert.equal(questionsDue(d.manifest)[0].origins.length,2);
    edit(Object.values(next.scopes)[0]);
    assert.equal(questionsDue(d.manifest).length,2);
    await reject(d,/Missing direct/);
    d.report[0].key=questionsDue(d.manifest)[1].key;
    await reject(d,/Changed event/);
  }
});

test('non-applicability requires a separate current source and trusted review',async()=>{
  const d=example();
  const extra=structuredClone(first(d));
  extra.id='second';
  Object.values(extra.scopes)[0].eventId='urn:second';
  d.manifest.events.push(extra);
  const key=questionsDue(d.manifest)[1].key;
  const exception={kind:'exception',id:'ex',obligation:key,sources:['alert'],reason:'Outside the incident interval',
    review:commitment('independent record of exclusion')};
  d.manifest.events.push(source('scopeCheck'),exception);
  await reject(d,/exception/);
  exception.sources=['scopeCheck'];
  const verdict=await inspect(d);
  assert.equal(verdict.status,'accounted');
  assert.equal(verdict.exclusions.length,1);
  assert.equal(verdict.findings.length,1);
  d.manifest.events.push(source('correction',['scopeCheck']));
  await reject(d,/Missing direct/);
});

test('withdrawn evidence stays retired through successive corrections',async()=>{
  const d=example();
  d.manifest.events.push(source('update',['E0']));
  await reject(d,/superseded/);
  d.manifest.events.push(source('update2',['update']));
  await reject(d,/superseded/);
  d.manifest.events.push(source('E0'));
  await reject(d,/repeated/);
});

test('changing an exhibit in place or withdrawing the trigger forces review',async()=>{
  const d=example();
  d.manifest.events[1].sha256=commitment('other bytes');
  await reject(d,/changed/);
  const u=example();
  u.manifest.events.push(source('newalert',['alert'],'alert'));
  await reject(u,/corrected material/);
});

test('one direct assessment plus a second premise must both retain their sources',async()=>{
  const d=example('yes',true);
  for(const c of [d.plan,d.record.metadata]){
    const [first,second]=c.conclusions;
    second.inputs.push({...first.inputs[0],role:'context'});
  }
  const response=await inspect(d);
  assert.equal(response.status,'accounted',response.reasons.join(' '));
  assert.deepEqual(response.findings[1].sources,['E0','E1']);
  d.plan.conclusions[1].independent=[['E0','E1']];
  await reject(d,/missing independent origins/);
  const visit=d.record.entries.filter(e=>e.type==='QuestionInstance')[1];
  const ref=d.record.entries.filter(e=>e.type==='EvidenceReference')[1].metadata;
  for(const origin of [visit.metadata,ref,d.plan.visits[visit.id]]){
    origin.recordId+='-alternate';
    origin.sourceFamily+='-alternate';
  }
  assert.equal((await inspect(d)).status,'accounted');
  ref.sourceSha256=d.manifest.events[3].sha256=d.manifest.events[1].sha256;
  await reject(d,/Copies do not count/);
});

test('scoped menus require a valid record and preserve an opt-out',async()=>{
  const d=example('yes');
  const menu=await choices(d.record,d.plan,d.report[0].assessmentId);
  assert.equal(menu.status,'pass');
  assert.equal(menu.mode,'original order');
  assert.equal(menu.autoSelect,false);
  assert.deepEqual(focus({status:'review'}),{status:'review'});
  d.record.definitionReferences[0].sha256=graph.metadata.derivedFrom.sha256;
  assert.equal((await choices(d.record,d.plan,d.report[0].assessmentId)).status,'review');
});

import {occurrence} from './trial/examples.mjs';

test('all 14 occurrence rules demand the matching guarded evidence check in the same event',async()=>{
  const rules=graph.metadata.investigationRequirements.materialOccurrence;
  assert.equal(rules.length,14);
  const sourceIds=new Set();
  for(const rule of rules){
    const edge=graph.transitions.find(e=>e.id===rule.edge);
    sourceIds.add(edge.sourceQuestionId);
    const initial=occurrence(edge,edge.guardOutcome,false);
    const open=await inspect(initial);
    assert.equal(open.status,'review');
    assert.equal(open.missing.length,1);
    assert.equal(open.missing[0].scope.questionId,edge.targetQuestionId);
    assert.equal(open.missing[0].lead.from,initial.report[0].assessmentId);
    assert.deepEqual(open.missing[0].scope.window,scope(initial).window);
    for(const answer of ['yes','no','unknown']){
      const finished=occurrence(edge,edge.guardOutcome,true,answer);
      const result=await inspect(finished);
      assert.equal(result.status,'accounted',JSON.stringify({edge:edge.id,answer,why:result.reasons}));
      assert.equal(result.findings[1].outcome,answer);
      assert.equal(result.occurrences[0].requiresFurtherEvidence,answer!=='yes');
      assert.equal(result.occurrences[0].followUp,result.findings[1].key);
      assert.equal(result.findings[0].limit,questions.get(edge.sourceQuestionId).metadata.findingPolicy[edge.guardOutcome]);
    }
    first(initial).kind='question';
    assert.equal((await inspect(initial)).status,'accounted');
    if(edge.guardOutcome==='yes'){
      const paused=occurrence(edge,'unknown',false);
      const r=await inspect(paused);
      assert.equal(r.status,'accounted');
      assert.equal(r.findings[0].outcome,'unknown');
      assert(r.occurrences[0].requiresFurtherEvidence);
      assert(r.findings[0].gap&&r.findings[0].reopen);
    }
  }
  assert.equal(sourceIds.size,7);
});

test('renaming a withdrawn source does not restore its status',async()=>{
  const d=example();
  d.manifest.events.push(source('new',['E0']),source('newer',['new']));
  d.manifest.events.at(-1).sha256=d.manifest.events[1].sha256;
  await reject(d,/withdrawn material/);
  const b=example('yes',true);
  b.manifest.events[3].sha256=b.manifest.events[1].sha256;
  b.manifest.events.push(source('update',['E0']));
  await reject(b,/Active copy/);
});

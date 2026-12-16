import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {auditCase,leadOptions,entryOptions,inventoryCounts,rowFinding} from './analyst.mjs';
const load=f=>JSON.parse(readFileSync(new URL(f,import.meta.url)));
const graph=load('shared/core.definition.json');
const packets=load('trial/inputs/evidence.json');
const observations=load('trial/observations/E.json');
const audit=r=>auditCase(graph,packets.find(p=>p.id===r.id),r);
const example=(i=0)=>({...structuredClone(observations[i]),version:graph.version});

test('one dated snapshot keeps every individual answer including missing ones',()=>{
  const r=example(),s=r.steps[0],a=audit(r);
  assert.equal(a.steps,1);assert.equal(a.memberChecks,5);
  assert.deepEqual(a.issues,[]);
  const options=leadOptions(graph,r,1);
  assert.equal(options.default,'pause-lead');
  assert.equal(options.autoSelect,false);
  assert.equal(options.reopen,s.reopen);
  assert.deepEqual(audit(JSON.parse(JSON.stringify(r))),a);
  for(const k of ['member','time','basis','refs','a']){
    const changed=example();
    delete changed.steps[0].rows[0][k];
    assert(!audit(changed).linked,k);
  }
  for(const k of ['gap','reopen']){
    const changed=example();
    delete changed.steps[0][k];
    assert(!audit(changed).linked,k);
  }
  s.a='yes';assert(!audit(r).linked);
});
test('a compact finding needs valid ancestors and the declared exhibits',()=>{
  for(const modify of [s=>s.from=1,s=>s.deps=[2],s=>s.refs=['E99'],s=>s.rows[0].refs=['E99'],s=>s.q='not-a-question']){
    const r=example();modify(r.steps[0]);assert(!audit(r).linked);
  }
  const r=example();r.findings[0].via=[];
  assert(!audit(r).findings[0].linked);
  r.findings[0].via=[99];assert(audit(r).issues.length);
  r.version='wrong';assert.match(audit(r).issues[0],/mismatch/);
});
test('confirmed use offers an operator lead and never auto-selects a person',()=>{
  const r=example(1);
  const n=r.steps.findIndex(s=>s.q==='asset-use')+1;
  assert(n>0);
  const options=leadOptions(graph,r,n);
  assert(options.eligible.some(o=>o.q==='operator'&&o.retain.includes('operationId')));
  for(const a of ['no','unknown']){
    r.steps[n-1].a=a;
    assert(!leadOptions(graph,r,n).eligible.some(o=>o.q==='operator'));
  }
});
test('an entry that needs an earlier proof cannot start by itself',()=>{
  const r=example();
  const q=graph.questions.find(q=>q.metadata.resumePrerequisites?.length&&graph.entryQuestionIds.includes(q.id));
  r.steps[0].q=q.id.split(':').at(-1);delete r.steps[0].rows;
  assert(audit(r).issues.some(i=>i.includes('Missing proof')));
});

test('entry menu hides conditional starts and counts rows separately',()=>{
  const r=example();
  const entries=entryOptions(graph,r);
  assert.equal(entries.length,73);
  assert(entries.includes('urn:orcira:core:asset-use'));
  assert.deepEqual(inventoryCounts(r.steps[0].rows),{total:5,distinct:5,unresolved:2});
  r.steps[0].reopen=r.steps[0].gap;
  assert(audit(r).issues.some(x=>x.includes('reopen')));
});

test('the optional summary distinguishes known coverage from unknown member states',()=>{
  const r=example();
  const before=structuredClone(r);
  const f=rowFinding(r.steps[0],1);
  assert.deepEqual(r,before);
  assert.equal(f.a,'yes');
  assert.match(f.claim,/3 of 5 rows across 5 distinct IDs/);
  assert.match(f.claim,/P14, P15/);
  r.findings=[f];
  assert.equal(audit(r).linked,1);
  assert.equal(r.steps[0].a,'unknown');
});

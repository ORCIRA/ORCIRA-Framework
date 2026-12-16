// Structural tests of the comparison function only. The mock conclusions below
// are deliberately kept outside the route receiver and are not trial reports.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {proofIndex} from './snapshot.mjs';
import {build,questions,edges,pathTo,check,pin} from '../../v12/fixtures.mjs';
import {commitment} from '../../v12/findings.mjs';

function projection(input,source) {
  const record=input.record;
  const index=new Map(record.entries.map(e=>[e.id,e]));
  const tip=record.entries.findLast(e=>e.type==='Assessment');
  const question=index.get(tip.targetInstanceId);
  const todo=[tip.id],trail=new Set();
  if(source)todo.push(source);
  while(todo.length){
    const id=todo.pop();
    if(trail.has(id))continue;
    trail.add(id);
    const e=index.get(id);
    if(e.type==='Assessment')todo.push(...e.inputs.map(i=>i.entryId));
    else if(e.type==='Observation')todo.push(...e.evidenceRefIds);
    else assert.equal(e.type,'EvidenceReference');
  }
  const inputs=[{entryId:tip.id,role:tip.outcome==='yes'?'supports':tip.outcome==='no'?'contradicts':'context'}];
  if(source)inputs.push({entryId:source,role:'context'});
  const claim={claimId:'test',outcome:tip.outcome,inputs};
  const view={record:{...record,metadata:{conclusions:[claim]}},plan:{...input.plan,conclusions:[structuredClone(claim)]}};
  const finding={key:commitment([question.questionId,question.subjectBindings,question.timeContext]),claimId:'test',
    assessmentId:tip.id,reason:'Structural check only',trail:[...trail].sort()};
  return {view,finding,hash:()=>proofIndex(view)(finding),index,tip,question,trail};
}
function alter(obj,key,read,expected=true){
  const original=obj[key],prior=read();
  obj[key]=original+' (changed)';
  try {assert.equal(prior!==read(),expected)} finally {obj[key]=original}
}

const counts={pin:pin.sha256,questions:0,answers:0,edges:0,validRoutes:0,assessment:0,observation:0,reference:0,
  binding:0,keptNavigation:0,explicitParent:0,alreadyLinked:0,syntheticJoin:0,reordered:0};
for(const id of questions.keys()){
  counts.questions++;
  for(const end of ['yes','no','unknown']){
    const t=build('probe',{root:id,path:pathTo(id),end});
    assert.equal(check(t).status,'pass'); counts.validRoutes++;
    const {view,hash,index,tip,question,trail}=projection(t);
    assert.equal(question.questionId,id);assert.equal(tip.outcome,end);
    counts.answers++;
    const entries=[...trail].map(k=>index.get(k));
    const o=entries.find(e=>e.type==='Observation');
    const r=index.get(o.evidenceRefIds[0]);
    alter(tip,'rationale',hash);counts.assessment++;
    alter(o,'statement',hash);counts.observation++;
    alter(r,'description',hash);counts.reference++;
    alter(question.subjectBindings,'subject',hash);counts.binding++;
    const digest=hash();
    view.record.entries=view.record.entries.map(e=>Object.fromEntries(Object.entries(e).reverse()));
    assert.equal(digest,hash());counts.reordered++;
  }
}
for(const edge of edges){
  const path=[...pathTo(edge.sourceQuestionId),edge];
  const t=build('probe',{path,end:'unknown'});
  assert.equal(check(t).status,'pass');counts.validRoutes++;
  const original=projection(t);
  const via=t.plan.visits[original.tip.targetInstanceId].lead;
  assert.equal(via.edge,edge.id);
  const parent=original.index.get(via.from);
  assert.equal(original.index.get(parent.targetInstanceId).questionId,edge.sourceQuestionId);
  assert.equal(original.question.questionId,edge.targetQuestionId);
  const linked=original.trail.has(parent.id);
  alter(parent,'rationale',original.hash,linked);
  counts[linked?'alreadyLinked':'keptNavigation']++;
  const joined=linked?original:projection(t,parent.id);
  if(!linked)counts.syntheticJoin++;
  alter(parent,'rationale',joined.hash,true);
  counts.explicitParent++;counts.edges++;
}
assert.equal(counts.questions,532);
assert.equal(counts.answers,1596);
assert.equal(counts.edges,1404);
const url=new URL('./data/sweep.json',import.meta.url);
if(process.argv[2]==='seal')writeFileSync(url,JSON.stringify(counts,null,2)+'\n',{flag:'wx'});
assert.deepEqual(counts,JSON.parse(readFileSync(url)));
console.log(counts);

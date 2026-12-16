import assert from 'node:assert/strict';
import test from 'node:test';
import {build,graph,questions,edges,byName,short} from './fixtures.mjs';
import {exampleFacts as historical} from '../v9/observation-examples.mjs';
import {exampleAggregate} from '../v10/totals.mjs';
import {checkIdentity} from '../v10/identity.mjs';
import {exampleMeasure} from './measures.mjs';
import {validateInvestigation} from './validate.mjs';
import {checkEvidence} from './evidence.mjs';
import {scopedLeads,navigation} from './eligibility.mjs';

const measures=['entity-count','exceeds','field-present','partition'];
function exampleFacts(key,a,b,w,refs){
  if(measures.includes(key))return exampleMeasure(key,a,b,w,refs);
  if(['quantity','overlap','all-members'].includes(key))return exampleAggregate(key,a,b,w,refs);
  if(key!=='same-entity')return historical(key,a,b,w,refs);
  if(a==='unknown')return {status:'unresolved'};
  const row=(observationId,canonicalId)=>({observationId,canonicalId,namespace:'catalog',authoritative:true,
    identityRule:b.identityRule,entityKind:b.entityKind,subject:b.subject,observedAt:w.start,exhibitId:refs[0].metadata.exhibitId});
  return {left:row(b.leftId,'key-A'),right:row(b.rightId,a==='yes'?'key-A':'key-B')};
}

const keys=['part-trace','artifact-risk','actor-test','display','threshold','order','payload','same-entity','quantity','overlap','all-members',...measures];
const roles={yes:'supports',no:'contradicts',unknown:'context'};
function fixture(key,end,path=[]){
  const {record,plan}=build('evidence-'+key+'-'+end,{root:'urn:orcira:core:'+key,end,path});
  record.metadata={conclusions:[]};
  plan.conclusions=[];
  const visits=record.entries.filter(e=>e.type==='QuestionInstance');
  const results=visits.map((v,i)=>bindResult(record,plan,v,i+1));
  return {record,plan,...results.at(-1)};
}

function bindResult(record,plan,v,n){
  const key=short(v.questionId);
  const a=record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id),end=a.outcome;
  const o=record.entries.find(e=>e.id===a.inputs[0].entryId);
  const ref=record.entries.find(e=>e.id===o.evidenceRefIds[0]),req=plan.visits[v.id],refs=[ref];
  ref.metadata.exhibitId='E'+n;
  if((key==='actor-test'&&end==='yes')||(key==='artifact-risk'&&end!=='unknown')){
    const extra=structuredClone(ref);
    extra.id+='-independent';
    for(const k of ['recordId','materialId','sourceFamily','exhibitId'])extra.metadata[k]+='-independent';
    record.entries.splice(record.entries.indexOf(o),0,extra);
    refs.push(extra);
    o.evidenceRefIds.push(extra.id);
  }
  const exhibitIds=refs.map(r=>r.metadata.exhibitId);
  const result={basis:'Synthetic observation for '+key,bindings:v.subjectBindings,window:v.timeContext,
    exhibitIds,facts:exampleFacts(key,end,v.subjectBindings,v.timeContext,refs)};
  a.metadata={result};
  req.result=structuredClone(result);
  if(end==='unknown'){
    a.metadata.pause={gap:'Missing observation for '+key,reopen:'Obtain the original scoped record for '+key,exhibitIds};
    req.pause=structuredClone(a.metadata.pause);
  }
  const claim={claimId:'C'+n,proposition:questions.get(v.questionId).prompt,outcome:end,
    scope:{subject:v.subjectBindings.subject,interval:v.timeContext}};
  const input={entryId:a.id,role:roles[end]};
  record.metadata.conclusions.push({...claim,recordedAt:record.recordedAt,inputs:[input]});
  plan.conclusions.push(structuredClone({...claim,inputs:[{...input,visitId:v.id,expectedOutcome:end,exhibitIds}]}));
  return {req,a,v,refs};
}
for(const key of keys)test(key+' requires a bound result at the pinned receiver',async()=>{
  for(const end of Object.keys(roles)){
    const {record,plan,req,a}=fixture(key,end);
    assert.deepEqual(await validateInvestigation(record,plan),{status:'pass',reasons:[]},key+' '+end);
    const r=a.metadata.result;
    delete a.metadata.result;
    assert.equal((await validateInvestigation(record,plan)).status,'review');
    a.metadata.result=r;
    req.result.basis+=' alteration';
    assert.equal(checkEvidence(graph,record,plan).status,'review');
    req.result=structuredClone(r);
    r.bindings={...r.bindings,subject:'urn:unrelated:object'};
    req.result.bindings=structuredClone(r.bindings);
    assert.equal(checkEvidence(graph,record,plan).status,'review');
  }
});

test('matching display labels are insufficient across namespaces, observation kinds or lifetimes',()=>{
  const r=fixture('same-entity','yes').a.metadata.result;
  const refs=[{metadata:{exhibitId:'E1'}}];
  const accepts=f=>checkIdentity('yes',r.bindings,r.window,f,refs);
  assert.equal(accepts(r.facts),true);
  for(const k of ['namespace','observationId','subject','entityKind','identityRule','observedAt','authoritative','exhibitId','canonicalId']){
    const f=structuredClone(r.facts);f.right[k]='other';
    assert.equal(accepts(f),false,k);
  }
});

test('live menu withholds ambiguous joins, including an uncited source discriminator',async()=>{
  const {record,plan,a}=fixture('quantity','yes');
  const edge='urn:orcira:core:quantity-yes-overlap';
  const discriminator={namespace:'urn:ledger',key:'K',resolved:true,exhibitId:'E1'};
  const observation={questionId:'urn:orcira:core:overlap',linkExhibitId:'E3',
    bindings:{subject:'urn:s',leftSetId:'urn:A',rightSetId:'urn:B',identityRule:'urn:keys'},
    discriminator:{...discriminator,exhibitId:'E2'}};
  const menu=await scopedLeads(record,plan,a.id,[
    {edge,discriminator,observation},
    {edge,discriminator:{...discriminator,namespace:'collision'},observation},
    {edge,discriminator:{...discriminator,exhibitId:'other'},observation}
  ]);
  assert.deepEqual([menu.candidates.length,menu.unbound.length,menu.autoSelect],[1,2,false]);
});

test('reject an earlier definition or review plan even for a retained question',async()=>{
  const {record,plan}=fixture('quantity','yes');
  const old=graph.metadata.derivedFrom;
  const wrong=structuredClone(record);
  wrong.definitionReferences[0].sha256=old.sha256;
  assert.equal((await validateInvestigation(wrong,plan)).status,'review');
  assert.equal((await validateInvestigation(record,{...plan,version:old.version})).status,'review');
});

for(const key of measures)test(key+' recomputes the outcome even when both copies of the facts agree',async()=>{
  for(const end of Object.keys(roles)){
    const {record,plan,req,a,refs,v}=fixture(key,end);
    const other=end==='yes'?'no':'yes';
    a.metadata.result.facts=exampleMeasure(key,other,v.subjectBindings,v.timeContext,refs);
    req.result=structuredClone(a.metadata.result);
    const verdict=await validateInvestigation(record,plan);
    assert.equal(verdict.status,'review');
    assert.match(verdict.reasons[0],new RegExp('observation for '+key));
  }
});

test('the live menu preserves each guarded link and its guidance',()=>{
  let count=0;
  for(const q of graph.questions)for(const outcome of Object.keys(roles)){
    const v={type:'QuestionInstance',questionId:q.id,id:'v',metadata:{}};
    const a={type:'Assessment',id:'a',targetInstanceId:v.id,outcome};
    const menu=navigation([v,a],'a');
    const routes=menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes)).filter(r=>r.edge);
    const expected=edges.filter(e=>e.sourceQuestionId===q.id&&e.guardOutcome===outcome);
    assert.deepEqual(routes.map(r=>r.edge).sort(),expected.map(e=>e.id).sort());
    for(const route of routes){
      const m=byName.get(short(route.edge)).metadata;
      assert.ok(route.guidance);
      assert.equal(route.guidance,m.guidance);
      assert.equal(route.prerequisite,m.leadTest?m.leadBasis:null);
      count++;
    }
  }
  assert.equal(count,edges.length);
});

test('every comparison lead keeps its population and interval in the menu and at the receiver',async()=>{
  const comparisons=edges.filter(e=>e.targetQuestionId.endsWith(':exceeds'));
  assert.ok(comparisons.length);
  for(const edge of comparisons){
    const {record,plan,v,req,a,refs}=fixture('exceeds','yes',[edge]);
    assert.equal(edge.metadata.retainWindow,true);
    assert.deepEqual(await validateInvestigation(record,plan),{status:'pass',reasons:[]},edge.id);

    const discriminator={namespace:'urn:counts',key:'roster',resolved:true,exhibitId:'E1'};
    const target={questionId:v.questionId,window:v.timeContext,bindings:v.subjectBindings,
      linkExhibitId:'E3',discriminator:{...discriminator,exhibitId:'E2'}};
    const moved={...v.timeContext,end:'2026-01-01T00:20:00Z'};
    const proposals=[target,{...target,window:moved},{...target,window:undefined},
      {...target,bindings:{...target.bindings,populationId:'urn:other:population'}}];
    const menu=await scopedLeads(record,plan,req.lead.from,
      proposals.map(observation=>({edge:edge.id,discriminator,observation})));
    assert.deepEqual([menu.candidates.length,menu.unbound.length,menu.autoSelect],[1,3,false]);
    assert.equal(menu.candidates[0].guidance,edge.metadata.guidance);

    // Change the interval consistently in the target and all its citations.
    // The source interval alone now distinguishes this from a valid record.
    const entry=id=>record.entries.find(e=>e.id===id);
    v.timeContext=v.parameterBindings.window=req.window=moved;
    entry(a.inputs[0].entryId).eventTime=moved;
    entry(req.lead.basis).metadata.links[0].interval=moved;
    refs[0].metadata.pivots[0].window=moved;
    const result=a.metadata.result;
    result.window=result.facts.left.window=result.facts.right.window=moved;
    req.result=structuredClone(result);
    record.metadata.conclusions.at(-1).scope.interval=plan.conclusions.at(-1).scope.interval=moved;
    const verdict=await validateInvestigation(record,plan);
    assert.equal(verdict.status,'review',edge.id);
    assert.match(verdict.reasons[0],/changed the measurement interval/,edge.id);
  }
});

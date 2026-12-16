import assert from 'node:assert/strict';
import test from 'node:test';
import {build,graph,questions} from './fixtures.mjs';
import {exampleFacts as historical} from '../v9/observation-examples.mjs';
import {exampleAggregate} from './totals.mjs';
import {checkIdentity} from './identity.mjs';
function exampleFacts(key,a,b,w,refs){
  if(['quantity','overlap','all-members'].includes(key))return exampleAggregate(key,a,b,w,refs);
  if(key!=='same-entity')return historical(key,a,b,w,refs);
  if(a==='unknown')return {status:'unresolved'};
  const row=(observationId,canonicalId)=>({observationId,canonicalId,namespace:'catalog',authoritative:true,
    identityRule:b.identityRule,entityKind:b.entityKind,subject:b.subject,observedAt:w.start,exhibitId:refs[0].metadata.exhibitId});
  return {left:row(b.leftId,'key-A'),right:row(b.rightId,a==='yes'?'key-A':'key-B')};
}
import {validateInvestigation} from './validate.mjs';
import {checkEvidence} from './evidence.mjs';

const keys=['part-trace','artifact-risk','actor-test','display','threshold','order','payload','same-entity','quantity','overlap','all-members'];
const roles={yes:'supports',no:'contradicts',unknown:'context'};
function fixture(key,end){
  const {record,plan}=build('evidence-'+key+'-'+end,{root:'urn:orcira:core:'+key,end});
  const entry=type=>record.entries.find(e=>e.type===type);
  const v=entry('QuestionInstance'),a=entry('Assessment'),o=entry('Observation');
  const ref=entry('EvidenceReference'),req=plan.visits[v.id],refs=[ref];
  ref.metadata.exhibitId='E1';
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
  const claim={claimId:'C1',proposition:questions.get(v.questionId).prompt,outcome:end,
    scope:{subject:v.subjectBindings.subject,interval:v.timeContext}};
  const input={entryId:a.id,role:roles[end]};
  record.metadata={conclusions:[{...claim,recordedAt:record.recordedAt,inputs:[input]}]};
  plan.conclusions=structuredClone([{...claim,inputs:[{...input,visitId:v.id,expectedOutcome:end,exhibitIds}]}]);
  return {record,plan,req,a};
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

import {scopedLeads} from './eligibility.mjs';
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

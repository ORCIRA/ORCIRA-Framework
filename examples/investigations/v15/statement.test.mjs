import assert from 'node:assert/strict';
import test from 'node:test';
import {graph,short,build,byName,questions} from './fixtures.mjs';
import {exampleFacts} from '../v9/observation-examples.mjs';
import {validateInvestigation} from './validate.mjs';
import {checkStatement} from './statement.mjs';
import {withdrawalImpact} from '../v11/impact.mjs';
const roles={yes:'supports',no:'contradicts',unknown:'context'};
const cases={yes:{status:'explicit',form:'text',region:'notice header',reading:'Approved'},
  no:{status:'contrary',form:'text',region:'notice header',reading:'Approval pending'},
  unknown:{status:'unresolved',gap:'The header is illegible',reopen:'Recover this exact revision with a legible header'}};
function fixture(end,linked=false){
  const path=linked?[byName.get('display-yes-statement')]:[];
  const {record,plan}=build('statement-'+end,{root:'urn:orcira:core:'+(linked?'display':'statement'),end,path});
  record.metadata={conclusions:[]};plan.conclusions=[];
  let last;
  for(const [i,v] of record.entries.filter(e=>e.type==='QuestionInstance').entries()){
    const key=short(v.questionId);
    const a=record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id);
    const o=record.entries.find(e=>e.id===a.inputs[0].entryId);
    const ref=record.entries.find(e=>e.id===o.evidenceRefIds[0]);
    const req=plan.visits[v.id],bindings=v.subjectBindings,window=v.timeContext;
    const exhibitId=ref.metadata.exhibitId='Evidence'+i;
    const facts=key==='statement'?{bindings:structuredClone(bindings),exhibitId,at:window.start,...cases[end]}:
      exampleFacts(key,a.outcome,bindings,window,[ref]);
    if(key==='statement')ref.metadata.statement=structuredClone(facts);
    const result={basis:'Scoped reading of correct revision',bindings,window,exhibitIds:[exhibitId],facts};
    a.metadata={result};req.result=structuredClone(result);
    if(a.outcome==='unknown'){
      a.metadata.pause={gap:facts.gap,reopen:facts.reopen,exhibitIds:[exhibitId]};
      req.pause=structuredClone(a.metadata.pause);
    }
    const claim={claimId:'C'+i,proposition:questions.get(v.questionId).prompt,outcome:a.outcome,scope:{subject:bindings.subject,interval:window}};
    const input={entryId:a.id,role:roles[a.outcome]};
    record.metadata.conclusions.push({...claim,recordedAt:record.recordedAt,inputs:[input]});
    plan.conclusions.push(structuredClone({...claim,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds:[exhibitId]}]}));
    last={record,plan,ref,req,result,facts,bindings,window,a};
  }
  return last;
}
const verdict=async t=>(await validateInvestigation(t.record,t.plan)).status;
const match=t=>checkStatement(t.a.outcome,t.bindings,t.window,t.facts,[t.ref]);
function sync(t){
  t.ref.metadata.statement=structuredClone(t.facts);
  t.req.result=structuredClone(t.result);
}
test('standalone and after display, the statement has an independent answer',async()=>{
  for(const linked of [false,true])for(const outcome of Object.keys(cases)){
    const t=fixture(outcome,linked);
    assert.equal(await verdict(t),'pass',outcome+' linked '+linked);
    delete t.ref.metadata.statement;
    assert.equal(await verdict(t),'review');
  }
});
test('missing or mismatched revision, item, subject, claim and context fail even if the plan repeats the error',async()=>{
  for(const k of Object.keys(fixture('yes').bindings))for(const mode of ['missing','changed']){
    const t=fixture('yes');
    if(mode==='missing')delete t.facts.bindings[k];else t.facts.bindings[k]='urn:scope:wrong';
    sync(t);assert.equal(await verdict(t),'review',k);
  }
});
test('incomplete absence, unreadable text and confirmation of display alone cannot prove the claim',()=>{
  const t=fixture('no');
  delete t.facts.reading;delete t.facts.form;
  Object.assign(t.facts,{status:'absent',complete:false});sync(t);assert.equal(match(t),false);
  t.facts.complete=true;sync(t);assert.equal(match(t),true);
  for(const patch of [{status:'visible'},{status:'unresolved'},{at:'2070-01-01T00:00:00Z'},{reading:' '},{status:'contrary'},{proofOfAuthority:true}]){
    const v=fixture('yes');Object.assign(v.facts,patch);sync(v);assert.equal(match(v),false);
  }
  const u=fixture('unknown');delete u.facts.reopen;sync(u);assert.equal(match(u),false);
});
test('symbol requires a separately cited context-specific convention',()=>{
  const t=fixture('yes');
  Object.assign(t.facts,{form:'symbol',convention:'legend'});sync(t);
  const legend={metadata:{exhibitId:'legend',interpretation:{contextId:t.bindings.contextId,claimId:t.bindings.claimId,
     at:t.facts.at,reading:t.facts.reading}}};
  assert.equal(match(t),false);
  const ok=()=>checkStatement('yes',t.bindings,t.window,t.facts,[t.ref,legend]);
  assert.equal(ok(),true);
  legend.metadata.interpretation.contextId='urn:unrelated';assert.equal(ok(),false);
});
test('a new revision cannot silently replace the cited statement',async()=>{
  const t=fixture('yes',true);
  const affected=withdrawalImpact(t.record,[t.ref.id]);
  assert.deepEqual(affected.assessments,[t.a.id]);
  t.ref.metadata.statement.bindings.revisionId='urn:later:revision';
  assert.equal(await verdict(t),'review');
});

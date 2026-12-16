import assert from 'node:assert/strict';
import test from 'node:test';
import {graph,short,build,byName,questions} from './fixtures.mjs';
import {exampleMeasure} from '../v11/measures.mjs';
import {exampleAggregate} from '../v10/totals.mjs';
import {exampleFacts} from '../v9/observation-examples.mjs';
import {validateInvestigation} from './validate.mjs';
const roles={yes:'supports',no:'contradicts',unknown:'context'};
const cases={yes:{status:'explicit',form:'text',region:'notice header',reading:'Approved'},
};
function fixture(keyName,end){
  const path=[byName.get('statement-yes-'+keyName)];
  const {record,plan}=build('statement-'+end,{root:'urn:orcira:core:statement',end,path});
  record.metadata={conclusions:[]};plan.conclusions=[];
  let last;
  for(const [i,v] of record.entries.filter(e=>e.type==='QuestionInstance').entries()){
    const key=short(v.questionId);
    const a=record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id);
    const o=record.entries.find(e=>e.id===a.inputs[0].entryId);
    const ref=record.entries.find(e=>e.id===o.evidenceRefIds[0]);
    const req=plan.visits[v.id],bindings=v.subjectBindings,window=v.timeContext;
    const exhibitId=ref.metadata.exhibitId='Evidence'+i;
    const generic=['service-effect','contribution'].includes(key);
    const facts=generic?{status:'untyped'}:
      key==='all-members'?exampleAggregate(key,a.outcome,bindings,window,[ref]):
      key==='entity-count'?exampleMeasure(key,a.outcome,bindings,window,[ref]):
      key==='statement'?{bindings:structuredClone(bindings),exhibitId,at:window.start,...cases[a.outcome]}:
      exampleFacts(key,a.outcome,bindings,window,[ref]);
    if(key==='statement')ref.metadata.statement=structuredClone(facts);
    const result={basis:'Scoped reading of correct revision',bindings,window,exhibitIds:[exhibitId],facts};
    a.metadata={result};req.result=structuredClone(result);
    if(a.outcome==='unknown'){
      a.metadata.pause={gap:facts.gap??'Missing scoped observation',reopen:facts.reopen??'Obtain an observation of '+key,exhibitIds:[exhibitId]};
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
for(const name of ['entity-count','all-members','order','service-effect','contribution']){
  test('A recorded statement only raises the question of '+name,async()=>{
    const paths=graph.transitions.filter(e=>short(e.sourceQuestionId)==='statement'&&short(e.targetQuestionId)===name);
    assert.deepEqual(paths.map(e=>e.guardOutcome),['yes']);
    for(const answer of ['yes','no','unknown']){
      const t=fixture(name,answer);
      assert.equal(await verdict(t),'pass',name+' '+answer);
      assert.equal(t.a.outcome,answer);
      const mutations=[
        v=>delete v.req.lead.premise,
        v=>delete v.ref.metadata.pivots,
        v=>v.ref.metadata.pivots[0].window.start='2026-02-01T00:00:00Z',
        v=>v.ref.metadata.pivots[0].bindings.subject='urn:other:subject',
        v=>delete v.record.entries.find(e=>e.metadata?.statement).metadata.statement,
        v=>{v.req.result.facts=v.result.facts=structuredClone(v.record.entries.find(e=>e.metadata?.statement).metadata.statement);}
      ];
      // Only three targets have a typed result profile. The generic paths
      // enforce evidence linkage but do not verify the observation itself.
      if(!questions.get(paths[0].targetQuestionId).metadata.resultProfile){
        assert.ok(['service-effect','contribution'].includes(name));
        const weak=structuredClone(t);
        mutations.pop()(weak);
        assert.equal(await verdict(weak),'pass','Known gap: circular support reaches the receiver');
      }
      for(const change of mutations){
        const v=structuredClone(t);
        change(v);
        assert.equal(await verdict(v),'review',String(change));
      }
    }
  });
}

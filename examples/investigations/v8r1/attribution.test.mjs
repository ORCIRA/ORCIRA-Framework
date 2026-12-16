import assert from 'node:assert/strict';
import test from 'node:test';
import {build,graph,byName,short,pathTo,exchange,check} from './fixtures.mjs';
import {checkEvidence} from './evidence.mjs';
import {matchingAssessment} from './routing.mjs';
import {validateInvestigation} from './validate.mjs';

const typed=(t,type)=>t.record.entries.filter(e=>e.type===type);
const visit=(t,n=-1)=>typed(t,'QuestionInstance').at(n);
const answer=(t,n=-1)=>typed(t,'Assessment').at(n);
const observation=(t,n=-1)=>typed(t,'Observation').at(n);
const req=(t,n=-1)=>t.plan.visits[visit(t,n).id];
const ref=(t,n=-1,j=0)=>t.record.entries.find(e=>e.id===observation(t,n).evidenceRefIds[j]);
const review=t=>checkEvidence(graph,t.record,t.plan);
const fresh=()=> 'urn:example:changed';
const observedAt='2026-01-01T00:08:00Z';
const links=['Q155','Q150','Q153','Q83','commit'];
const role={yes:'supports',no:'contradicts',unknown:'context'};

// Complete histories for the strict receiver. The route challenge separately
// checks navigation without treating a structural fixture as attribution proof.
function example(k,end='unknown',viaMatch=false){
  const last=byName.get(k+'-yes-operator');
  const match=k==='Q150'?'Q8':'Q11';
  const path=viaMatch?[...pathTo('urn:orcira:core:'+match),byName.get(match+'-yes-'+k)]:
    pathTo(last.sourceQuestionId);
  const t=build('digital-'+k,{path:[...path,last],end});
  const {record,plan}=t;
  const source=visit(t,-2),scope={...source.metadata.context.digitalOperation,eventId:source.metadata.eventId};
  const proof=matchingAssessment(graph,source,plan);
  record.metadata={conclusions:[]};
  plan.conclusions=[];
  for(const [i,v] of typed(t,'QuestionInstance').entries()){
    const a=answer(t,i),o=observation(t,i),e=ref(t,i);
    const field={...v.subjectBindings,window:v.timeContext};
    const exhibitIds=['E'+(i+1)];
    e.metadata.exhibitId=exhibitIds[0];
    a.metadata={};
    if(v===source||a.id===proof){
      e.metadata.operationEvidence=structuredClone({...scope,kind:'operation',bindings:v.subjectBindings});
      if(k==='commit')a.metadata.result={...field,status:'committed',basis:'Final entry of the change record.',exhibitIds};
    }
    if(short(v.questionId)==='operator'){
      v.metadata.recordId=e.metadata.recordId=req(t,i).recordId='urn:example:operator-record';
      if(end==='unknown'){
        a.metadata.pause={gap:'Shared desk has no individual release log.',
          reopen:'A dated independent observation identifying who made this release.',exhibitIds};
        req(t,i).pause=structuredClone(a.metadata.pause);
      }else{
        const status=end==='yes'?'identified':'unattended';
        const identity=end==='yes'?{personId:'urn:example:editor'}:{executionId:'urn:example:scheduled-task'};
        e.metadata.operationEvidence={...scope,kind:status,...identity};
        a.metadata.result={...field,status,observedAt,...identity,exhibitIds,
          basis:end==='yes'?'Independent observation and signed work record agree.':'Timed automatic execution record.'};
        if(end==='yes'){
          Object.assign(a.metadata.result,{delegationResolved:true,unattendedExcluded:true});
          const second=structuredClone(e);
          second.id+='-other';
          second.description='Independent record identifies the same editor.';
          for(const name of ['sourceFamily','recordId','materialId','exhibitId'])second.metadata[name]+='-other';
          record.entries.splice(record.entries.indexOf(o),0,second);
          o.evidenceRefIds.push(second.id);
          exhibitIds.push(second.metadata.exhibitId);
        }
      }
    }
    const input={entryId:a.id,role:role[a.outcome]};
    const header={claimId:'C'+i,outcome:a.outcome,proposition:graph.questions.find(q=>q.id===v.questionId).prompt,
      scope:{subject:v.subjectBindings.subject,interval:v.timeContext}};
    record.metadata.conclusions.push({...header,inputs:[input],recordedAt:record.recordedAt});
    plan.conclusions.push(structuredClone({...header,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds}]}));
  }
  return t;
}

async function pass(t){
  await exchange(t);
  assert.deepEqual(review(t),{status:'pass',reasons:[]});
  assert.deepEqual(await validateInvestigation(t.record,t.plan),{status:'pass',reasons:[]});
}
async function reject(t,change,reason){
  const bad=structuredClone(t);
  change(bad);
  const result=review(bad);
  assert.equal(result.status,'review',change.toString());
  if(reason)assert.match(result.reasons.join(' '),reason);
  assert.equal((await validateInvestigation(bad.record,bad.plan)).status,'review',change.toString());
}

test('five attribution links require a positive validated action or commitment',async()=>{
  const added=graph.transitions.filter(e=>e.metadata.digitalAttribution);
  assert.deepEqual(added.map(e=>short(e.id)).sort(),links.map(k=>k+'-yes-operator').sort());
  assert(!graph.entryQuestionIds.includes('urn:orcira:core:operator'));
  for(const k of links){
    const t=example(k);
    assert(!typed(t,'QuestionInstance').some(v=>v.subjectBindings.sessionId));
    await pass(t);
    for(const outcome of ['no','unknown']){
      const other=structuredClone(t);
      answer(other,-2).outcome=outcome;
      assert.equal(check(other).status,'review');
    }
    await reject(t,b=>delete answer(b).metadata.pause,/Unknown/);
  }
});

test('both independent proofs require the selected matching observation',async()=>{
  for(const k of ['Q150','Q83'])for(const via of [true,false]){
    const t=example(k,'yes',via);
    await pass(t);
    const proof=matchingAssessment(graph,visit(t,-2),t.plan);
    const at=typed(t,'Assessment').findIndex(a=>a.id===proof);
    await reject(t,b=>delete ref(b,at).metadata.operationEvidence,/direct evidence/);
    await reject(t,b=>ref(b,at).metadata.operationEvidence.systemId=fresh(),/direct evidence/);
    await reject(t,b=>delete ref(b,-2).metadata.validationRef,/direct evidence/);
    await reject(t,b=>req(b,at).context.digitalOperation.systemId=
      visit(b,at).metadata.context.digitalOperation.systemId=fresh(),/matching record/);
  }
});

test('a caller-supplied independent match cannot replace a selected primary match',()=>{
  const t=example('Q155');
  req(t,-2).lead.independentMatch='urn:example:unselected';
  assert.equal(matchingAssessment(graph,visit(t,-2),t.plan),answer(t,0).id);
});

test('changing target and local plan together cannot replace the event',async()=>{
  for(const k of ['Q155','Q153','commit']){
    const t=example(k,'yes');
    await pass(t);
    for(const key of ['systemId','operationId']){
      await reject(t,b=>{
        const v=visit(b);
        v.parameterBindings[key]=v.subjectBindings[key]=req(b).subjects[key]=answer(b).metadata.result[key]=fresh();
        observation(b,-2).metadata.links[0].subjects[key]=fresh();
      },/same event|retained binding/);
    }
    await reject(t,b=>{
      const v=visit(b),time={...v.timeContext,end:'2026-01-01T00:29:59Z'};
      v.timeContext=v.parameterBindings.window=req(b).window=answer(b).metadata.result.window=time;
      observation(b).eventTime=observation(b,-2).metadata.links[0].interval=time;
    },/same event/);
    await reject(t,b=>{
      visit(b).metadata.eventId=req(b).eventId=observation(b).metadata.eventId=fresh();
      observation(b,-2).metadata.links[0].eventId=fresh();
    },/same event/);
    await reject(t,b=>{
      const scope={...req(b,-2).context.digitalOperation,sessionId:'unsupported'};
      req(b,-2).context.digitalOperation=visit(b,-2).metadata.context.digitalOperation=scope;
    },/same event/);
    await reject(t,b=>answer(b).metadata.result.observedAt='2026-01-01T00:13:00Z',/different operation time/);
    await reject(t,b=>delete ref(b,-2).metadata.operationEvidence,/direct evidence/);
    await reject(t,b=>{
      req(b).findings=[];
      answer(b).inputs=answer(b).inputs.filter(i=>i.entryId!==answer(b,-2).id);
    },/source operation as context/);
  }
});

test('an account, copied operation or witness for a different person cannot identify an operator',async()=>{
  const t=example('Q155','yes');
  await pass(t);
  await reject(t,b=>answer(b).metadata.result.personId=visit(b,-2).subjectBindings.principalId,/account identifier/);
  await reject(t,b=>ref(b).metadata.operationEvidence.kind='assigned',/operation-specific/);
  await reject(t,b=>ref(b,-1,1).metadata.operationEvidence.personId=fresh(),/operation-specific/);
  await reject(t,b=>ref(b).metadata.materialId=ref(b,-2).metadata.materialId,/operation-specific/);
  await reject(t,b=>ref(b).metadata.recordId=req(b).recordId=visit(b).metadata.recordId=ref(b,-2).metadata.recordId,/operation-specific/);
  await reject(t,b=>ref(b,-1,1).metadata.sourceFamily=ref(b).metadata.sourceFamily,/Unsupported operator/);
  await reject(t,b=>answer(b).metadata.result.delegationResolved=false,/Unsupported operator/);
  await reject(t,b=>answer(b).metadata.result.unattendedExcluded=false,/Unsupported operator/);
});

test('unattended requires an affirmative execution record for this operation',async()=>{
  const t=example('commit','no');
  await pass(t);
  await reject(t,b=>delete ref(b).metadata.operationEvidence,/operation-specific/);
  await reject(t,b=>ref(b).metadata.operationEvidence.executionId=fresh(),/operation-specific/);
  await reject(t,b=>delete answer(b).metadata.result.executionId,/Unsupported operator/);
  await reject(t,b=>{
    req(b,-2).context.digitalOperation.observedAt=visit(b,-2).metadata.context.digitalOperation.observedAt=
      '2026-01-01T00:31:00Z';
  },/same event/);
});

test('receiver pins this exact revision and rejects the original draft',async()=>{
  const t=example('Q155');
  t.record.definitionReferences[0].sha256='0'.repeat(64);
  assert.equal((await validateInvestigation(t.record,t.plan)).status,'review');
  assert.equal(checkEvidence({...graph,version:'4.0.0-draft.8'},t.record,t.plan).status,'review');
});

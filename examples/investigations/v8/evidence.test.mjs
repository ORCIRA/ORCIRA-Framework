import assert from 'node:assert/strict';
import test from 'node:test';
import {build,graph,byName,short,check,exchange} from './fixtures.mjs';
import {checkEvidence} from './evidence.mjs';
import {validateInvestigation} from './validate.mjs';

const typed=(t,type)=>t.record.entries.filter(e=>e.type===type);
const visit=(t,i)=>typed(t,'QuestionInstance')[i];
const answer=(t,i)=>typed(t,'Assessment')[i];
const result=(t,i)=>answer(t,i).metadata.result;
const plan=(t,i)=>t.plan.visits[visit(t,i).id];
const review=t=>checkEvidence(graph,t.record,t.plan);
const accept=async t=>{
  await exchange(t);
  assert.deepEqual(review(t),{status:'pass',reasons:[]});
  assert.deepEqual(await validateInvestigation(t.record,t.plan),{status:'pass',reasons:[]});
};
async function reject(t,damage,reason){
  const bad=structuredClone(t);
  damage(bad);
  const outcome=review(bad);
  assert.equal(outcome.status,'review',damage.toString());
  if(reason)assert.match(outcome.reasons.join(' '),reason);
  assert.equal((await validateInvestigation(bad.record,bad.plan)).status,'review',damage.toString());
}

const observedAt='2026-01-01T00:08:00Z',serialId='recorder-381';
const observed={status:'observed',serialId,observedId:serialId,observedAt,basis:'Timed operation report includes physical serial.'};
const unresolved={status:'unresolved',basis:'The desk booking alone supplies no operation record.'};
const identified={status:'identified',personId:'reviewer-80',observedAt,delegationResolved:true,unattendedExcluded:true,
  basis:'An attended record and a separate witness identify the operator at this operation.'};
const unattended={status:'unattended',executionId:'job-71',observedAt,basis:'Verified autonomous execution recorded for this operation.'};

// Simulate one conclusion per visit, including unresolved intermediate leads.
// The structural fixture normally creates one local observation per visit.
function example(path,end,details){
  const t=build('handoff',{root:'urn:orcira:core:asset-use',path:path.map(k=>byName.get(k)),end});
  const {record,plan}=t;
  record.metadata={conclusions:[]};
  plan.conclusions=[];
  for(const [i,v] of typed(t,'QuestionInstance').entries()){
    const a=answer(t,i),o=typed(t,'Observation')[i],id='E'+(i+1);
    const ref=record.entries.find(e=>e.id===o.evidenceRefIds[0]);
    ref.metadata.exhibitId=id;
    const exhibitIds=[id];
    if(details[i]?.status==='identified'){
      const second=structuredClone(ref);
      second.id+='-witness';
      second.description='An independent witness identifies the operator.';
      for(const k of ['sourceFamily','recordId','materialId','exhibitId'])second.metadata[k]+='-witness';
      record.entries.splice(record.entries.indexOf(o),0,second);
      o.evidenceRefIds.push(second.id);
      exhibitIds.push(second.metadata.exhibitId);
    }
    a.metadata={};
    if(a.outcome==='unknown'){
      const pause={gap:'No direct record for '+short(v.questionId),reopen:'Dated observation identifying the relevant event.',exhibitIds};
      a.metadata.pause=structuredClone(pause);
      plan.visits[v.id].pause=structuredClone(pause);
    }
    const fields={...v.subjectBindings,window:v.timeContext};
    if(short(v.questionId)==='custody'){
      const {transferId,fromParty,toParty}=fields;
      const fact=a.outcome==='unknown'?{kind:'assignment',detail:'A booking was made.',exhibitIds}:
        {kind:'witnessed',serialId,transferId,fromParty,toParty,transferTime:'2026-01-01T00:02:00Z',witnessId:'clerk-54',exhibitIds};
      a.metadata.result={...fields,hardware:{serialId,exhibitIds},facts:[fact]};
    }else if(details[i])a.metadata.result={...fields,...structuredClone(details[i]),exhibitIds:[...exhibitIds]};
    const role={yes:'supports',no:'contradicts',unknown:'context'}[a.outcome],input={role,entryId:a.id};
    const header={claimId:'C'+i,outcome:a.outcome,proposition:graph.questions.find(q=>q.id===v.questionId).prompt,
      scope:{subject:v.subjectBindings.subject,interval:v.timeContext}};
    record.metadata.conclusions.push({...header,inputs:[input],recordedAt:record.recordedAt});
    plan.conclusions.push(structuredClone({...header,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds}]}));
  }
  return t;
}

test('pinned receiver rejects another draft and a changed digest',async()=>{
  const t=example([],'yes',[observed]);
  await accept(t);
  t.record.definitionReferences[0].sha256='0'.repeat(64);
  assert.equal((await validateInvestigation(t.record,t.plan)).status,'review');
  assert.equal(checkEvidence({...graph,version:'4.0.0-draft.7'},t.record,t.plan).status,'review');
});

test('an uncertain handoff can coexist with observed use and an unresolved operator',async()=>{
  const t=example(['custody-unknown-asset-use','asset-use-yes-operator'],'unknown',[null,observed,null]);
  await accept(t);
  for(const i of [0,2]){
    await reject(t,x=>delete answer(x,i).metadata.pause,/Unknown/);
    await reject(t,x=>delete plan(x,i).pause.reopen,/Unknown/);
    await reject(t,x=>answer(x,i).metadata.pause.reopen='Something new.',/Unknown/);
    for(const change of [{gap:' '},{reopen:''},{gap:'same',reopen:'same'},{exhibitIds:['E2']}]){
      await reject(t,x=>{
        Object.assign(answer(x,i).metadata.pause,change);
        Object.assign(plan(x,i).pause,change);
      },/Unknown/);
    }
  }
  await reject(t,x=>answer(x,1).metadata.pause=answer(x,0).metadata.pause,/Pause/);
  await reject(t,x=>answer(x,2).metadata.result={...result(x,1),...identified},/operator/);
});

test('an assignment or tag alone cannot become use',async()=>{
  const t=example(['custody-yes-asset-use'],'unknown',[null,unresolved]);
  await accept(t);
  await reject(t,x=>delete answer(x,1).metadata.result,/unbound/);
  await reject(t,x=>Object.assign(result(x,1),observed),/Unsupported/);
  const known=example(['asset-use-yes-custody'],'yes',[observed,null]);
  await accept(known);
  await reject(known,x=>result(x,0).status='assignment',/Unsupported/);
  await reject(known,x=>result(x,0).personId='borrower',/Unsupported/);
  await reject(known,x=>result(x,0).serialId=result(x,0).observedId='other',/Physical/);
  await reject(known,x=>result(x,1).facts[0].toParty='someone-else',/transfer/);
  await reject(known,x=>typed(x,'EvidenceReference')[1].metadata.materialId=typed(x,'EvidenceReference')[0].metadata.materialId,/distinct/);
});

test('observed use requires the exact scope, physical ID, time and direct exhibits',async()=>{
  const t=example([],'yes',[observed]);
  await accept(t);
  for(const change of [{observedId:'another'},{operationId:'job-2'},{assetId:'other'},{systemId:'system-9'},
    {exhibitIds:['missing']},{observedAt:'2026-01-01T00:31:00Z'},{observedAt:'2026-01-01T00:08:00'},
    {basis:' '},{window:{}}])await reject(t,x=>Object.assign(result(x,0),change),/asset-use/);
  const row={tagId:'A',serialId,window:visit(t,0).timeContext,exhibitIds:['E1']};
  Object.assign(result(t,0),{tagId:'A',tagHistory:[structuredClone(row)]});
  await accept(t);
  await reject(t,x=>result(x,0).tagHistory.push({...row,serialId:'second'}),/Unsupported/);
  await reject(t,x=>result(x,0).tagHistory[0].window.end='2026-01-01T00:07:59Z',/Unsupported/);
  await reject(t,x=>result(x,0).tagHistory[0].exhibitIds=['missing'],/Unsupported/);
});

test('a negative requires a complete authoritative exclusion or a unique different item',async()=>{
  const t=example([],'no',[{status:'excluded',serialId,complete:true,authoritative:true,basis:'Complete equipment journal excludes the item.'}]);
  await accept(t);
  await reject(t,x=>result(x,0).complete=false,/Unsupported/);
  await reject(t,x=>result(x,0).authoritative=false,/Unsupported/);
  Object.assign(answer(t,0).metadata,{result:{...visit(t,0).subjectBindings,window:visit(t,0).timeContext,
    ...observed,exhibitIds:['E1'],observedId:'other',status:'other-item',uniqueOperation:true,basis:'Only one recorder was used.'}});
  await accept(t);
  await reject(t,x=>result(x,0).uniqueOperation=false,/Unsupported/);
  await reject(t,x=>result(x,0).observedId=serialId,/Unsupported/);
});

test('a human attribution needs independent material and resolution of alternatives',async()=>{
  const t=example(['asset-use-yes-operator'],'yes',[observed,identified]);
  await accept(t);
  for(const change of [{personId:''},{unattendedExcluded:false},{delegationResolved:false},
    {observedAt:'2026-01-01T00:09:00Z'},{exhibitIds:['E2']},{status:'assignment'}])
    await reject(t,x=>Object.assign(result(x,1),change),/operator/i);
  for(const key of ['recordId','sourceFamily','materialId'])
    await reject(t,x=>typed(x,'EvidenceReference')[2].metadata[key]=typed(x,'EvidenceReference')[1].metadata[key]);
});

test('No to human operation requires an affirmative unattended execution',async()=>{
  const t=example(['asset-use-yes-operator'],'no',[observed,unattended]);
  await accept(t);
  await reject(t,x=>delete result(x,1).executionId,/operator/);
  await reject(t,x=>result(x,1).status='unresolved',/operator/);
  await reject(t,x=>result(x,1).personId='account',/operator/);
});

test('even synchronized rewrites cannot change a retained operation, asset or time window',async()=>{
  const t=example(['custody-yes-asset-use','asset-use-yes-operator'],'yes',[null,observed,identified]);
  await accept(t);
  for(const [i,key] of [[1,'assetId'],[2,'operationId'],[2,'systemId']]){
    await reject(t,x=>{
      const v=visit(x,i),other='urn:example:other';
      v.parameterBindings[key]=v.subjectBindings[key]=plan(x,i).subjects[key]=result(x,i)[key]=other;
      typed(x,'Observation')[i-1].metadata.links[0].subjects[key]=other;
    },/retained/);
  }
  const interval={...visit(t,2).timeContext,start:'2026-01-01T00:01:00Z'};
  const v=visit(t,2);
  v.timeContext=v.parameterBindings.window=plan(t,2).window=result(t,2).window=interval;
  typed(t,'Observation')[2].eventTime=typed(t,'Observation')[1].metadata.links[0].interval=interval;
  assert.match(check(t).reasons.join(' '),/Operator window/);
  assert.equal((await validateInvestigation(t.record,t.plan)).status,'review');
});

test('reopening the same transfer preserves the earlier gap and cites a fresh observation',async()=>{
  const t=example(['custody-unknown-asset-use','asset-use-yes-custody'],'yes',[null,observed,null]);
  assert.equal(check(t).status,'pass');
  assert.match(review(t).reasons.join(' '),/Reopening/);
  const context={entryId:answer(t,0).id,role:'context'};
  answer(t,2).inputs.push(context);
  plan(t,2).findings.push({...context});
  t.record.metadata.conclusions[2].inputs.push({...context});
  t.plan.conclusions[2].inputs.push({...context,visitId:visit(t,0).id,expectedOutcome:'unknown',exhibitIds:['E1']});
  await accept(t);
  await reject(t,x=>delete answer(x,0).metadata.pause,/Unknown/);
  await reject(t,x=>typed(x,'EvidenceReference')[2].metadata.materialId=typed(x,'EvidenceReference')[0].metadata.materialId,/fresh/);
  await reject(t,x=>{
    plan(x,2).findings[0].role='supports';
    answer(x,2).inputs.at(-1).role='supports';
  },/Reopening/);
});

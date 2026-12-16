import {validateInvestigation} from './validate.mjs';
import assert from 'node:assert/strict';
import test from 'node:test';
import {build,check,exchange,graph,byName,pathTo} from './fixtures.mjs';
import {checkEvidence} from './evidence.mjs';

function route(name,end){
  const edge=byName.get(name);
  return build('case',{path:[...pathTo(edge.sourceQuestionId),edge],end});
}
const of=(t,type)=>t.record.entries.filter(x=>x.type===type);
const visits=t=>of(t,'QuestionInstance');
const answers=t=>of(t,'Assessment');
const detail=(t,n)=>answers(t)[n-1].metadata.result;
const review=t=>checkEvidence(graph,t.record,t.plan);
// Build explicitly cited visit examples. A different status must not silently change a conclusion.
function example(edge,end,details){
  const t=route(edge,end), scope=new Set(), inputs=[];
  const role={yes:'supports',no:'contradicts',unknown:'context'};
  for(const [i,v] of visits(t).entries()){
    const a=answers(t)[i], exhibit='E'+(i+1);
    of(t,'EvidenceReference')[i].metadata.exhibitId=exhibit;
    scope.add(v.subjectBindings.subject);
    if(details[i]){
      const result={...v.subjectBindings,window:v.timeContext,...details[i](v.subjectBindings,v.timeContext,[exhibit],t.plan.visits[v.id])};
      a.metadata={...a.metadata,result};
    }
    inputs.push({entryId:a.id,visitId:v.id,expectedOutcome:a.outcome,role:i===details.length-1?role[end]:'context',exhibitIds:[exhibit]});
  }
  const core={claimId:'C1',proposition:graph.questions.find(q=>q.id===visits(t).at(-1).questionId).prompt,outcome:end,
    scope:{subject:[...scope],interval:visits(t)[0].timeContext}};
  t.plan.conclusions=[structuredClone({...core,inputs})];
  t.record.metadata={conclusions:[{...core,inputs:inputs.map(({entryId,role})=>({entryId,role})),recordedAt:t.record.recordedAt}]};
  return t;
}
const status=(stage,basis,extra={})=>(_,window,exhibitIds)=>({status:stage,basis,exhibitIds,...extra});
const scenarios=[
  ['read-yes-coverage','no',[null,status('gap','The export excluded one edge.',{checks:{collection:'verified',retention:'verified',query:'gap',time:'verified'}})],
   t=>detail(t,2).checks.query='verified'],
  ['commit-yes-stage','unknown',[null,status('committed','A queue item was committed.'),status('pending','The journal ends at pending.')],
   t=>detail(t,3).status='completed'],
  ['received-yes-recoverable','unknown',[null,status('exact-receipt','The destination attests to exact content.',{verified:true,receiptId:'receipt-5'}),
    status('untested-copy','There was no readback.')],t=>detail(t,2).verified=false],
  ['stage-yes-received','no',[null,status('completed','The dispatch is in the register.',{authoritative:true}),
    status('excluded','Full destination history excludes the item.',{complete:true})],t=>detail(t,3).complete=false],
  ['inventory-unknown-member','yes',[
    (f,w,e,req)=>({manifest:{complete:true,memberIds:req.members,exhibitIds:e},members:req.members.map((memberId,i)=>({
      memberId,sourceId:f.sourceId,answer:i?'unknown':'yes',status:i?'silent':'positive',collection:w,exhibitIds:e}))}),
    (f,w,e)=>({collection:w,exhibitIds:e,status:'positive'})],t=>detail(t,1).members[1].answer='no'],
  ['lineage-yes-distinct','yes',[
    (f,w,e)=>({assertion:'Dispatch',traces:[{kind:'derivation',assertionId:f.assertionId,path:[f.sourceRecord,f.derivedRecord],exhibitIds:e}]}),
    (f,w,e,req)=>({target:(req.targetCount=1),lowerBound:1,exactCount:1,coverage:{complete:true,sourceIds:['L'],exhibitIds:e},
      observations:[{kind:'event',recordId:'original',sourceId:'L',namespace:'press',occurrenceId:'9',exhibitIds:e},
        {kind:'copy',recordId:'copy',sourceId:'L',copyOf:'original',exhibitIds:e}]})],t=>detail(t,2).lowerBound=2],
  ['assignment-yes-custody','unknown',[null,null,null,null,null,(f,w,e)=>({
    facts:[{kind:'assignment',detail:'Only the account was assigned.',exhibitIds:e}]})],t=>detail(t,6).facts[0].exhibitIds=['missing']]
];
for(const [edge,outcome,details,damage] of scenarios)test(edge+' checks the cited result',async()=>{
  const t=example(edge,outcome,details);
  assert.equal(visits(t).length,details.length);
  await exchange(t);
  assert.deepEqual(review(t),{status:'pass',reasons:[]});
  assert.equal((await validateInvestigation(t.record,t.plan)).status,'pass');
  damage(t);
  assert.equal((await validateInvestigation(t.record,t.plan)).status,'review');
  assert.equal(review(t).status,'review');
});

for(const [edge,k] of [['Q4-yes-commit','operationId'],['member-yes-inventory','populationId'],
  ['inventory-unknown-member','memberId'],['stage-yes-stage','stageId'],['custody-yes-custody','transferId']]){
  test('block silent binding drift on '+edge,()=>{
    const t=route(edge,'unknown');
    assert.equal(check(t).status,'pass');
    const v=visits(t).at(-1),p=visits(t).at(-2);
    const newId=['transferId','stageId'].includes(k)?p.subjectBindings[k]:'urn:test:other';
    v.parameterBindings[k]=v.subjectBindings[k]=t.plan.visits[v.id].subjects[k]=newId;
    of(t,'Observation').at(-2).metadata.links[0].subjects[k]=newId;
    assert.equal(check(t).status,'review');
  });
}

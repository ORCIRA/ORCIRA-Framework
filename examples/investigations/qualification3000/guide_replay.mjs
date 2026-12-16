// Replay de-identified table facts through real draft.11 rules. This is calibration.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {build,byName,short,questions,graph} from '../v11/fixtures.mjs';
import {checkMeasure} from '../v11/measures.mjs';
import {checkEvidence} from '../v11/evidence.mjs';
import {inspectJSON,DEFAULT_LIMITS} from '../../../core/v0.1.0-draft.1/json.mjs';
import {content,validateInvestigation} from '../v11/validate.mjs';
const sha=s=>createHash('sha256').update(s).digest('hex');
const data=JSON.parse(readFileSync(new URL('data/guide-calibration.json',import.meta.url)));
assert.equal(sha(readFileSync(new URL('PROTOCOL.md',import.meta.url))),data.protocol_sha256);
const output=process.argv[2];
const start=Number(process.argv[3]),end=Number(process.argv[4]);
assert(Number.isInteger(start)&&start>0&&start<=end&&end<=3000);
const all=data.sample;
assert.equal(all.length,3000);
const field=kind=>kind==='Impacted';
const observed=[];
const yes=b=>b?'yes':'no';
function bind(t,v,number,exhibitId,basis,makeFacts){
  const {record:r,plan:p}=t;
  const index=new Map(r.entries.map(e=>[e.id,e]));
  const a=r.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===v.id);
  const ref=index.get(index.get(a.inputs[0].entryId).evidenceRefIds[0]);
  ref.metadata.exhibitId=exhibitId;
  ref.source.label='Anonymized GUIDE test projection in synthetic exchange';
  ref.description=basis;
  const b=v.subjectBindings, w=v.timeContext;
  const exhibitIds=[exhibitId];
  const facts=makeFacts(b,w,exhibitIds);
  a.metadata={result:{basis,bindings:b,window:w,exhibitIds,facts}};
  p.visits[v.id].result=structuredClone(a.metadata.result);
  const claim={claimId:'C'+number,proposition:questions.get(v.questionId).prompt,outcome:a.outcome,
    scope:{subject:b.subject,interval:w}};
  const input={entryId:a.id,role:a.outcome==='yes'?'supports':'contradicts'};
  r.metadata.conclusions.push({...claim,recordedAt:r.recordedAt,inputs:[input]});
  p.conclusions.push(structuredClone({...claim,inputs:[{...input,visitId:v.id,expectedOutcome:a.outcome,exhibitIds}]}));
  return {a,v,ref};
}

function route(item,one,allMarked,grouped=false){
  const edge=byName.get('entity-count-'+yes(one)+'-all-members');
  const fixture=build('guide-'+item.ordinal,{path:[edge],end:yes(allMarked)});
  const t=JSON.parse(JSON.stringify(fixture).replaceAll('urn:orcira:count:2','urn:orcira:count:1'));
  const {record,plan}=t;
  record.metadata={conclusions:[]};
  plan.conclusions=[];
  const [v1,v2]=record.entries.filter(e=>e.type==='QuestionInstance');
  const id='urn:projection:'+sha(JSON.stringify(item));
  const key=i=>'urn:local:alert:'+i;
  bind(t,v1,1,id+':rows','Count each alert group once in this projection.',(b,window,exhibitIds)=>{
    const common={...b,window,exhibitIds};
    const rows=[];
    for(const [i,alert] of item.groups.entries()){
      const nRows=alert.reduce((sum,[,,n])=>sum+n,0);
      const n=grouped?1:nRows;
      for(let j=0;j<n;j++)
        rows.push({...common,rowId:'urn:row:'+rows.length,observedAt:window.start,stable:true,entityKey:key(i)});
    }
    return {rows,coverage:{...common,complete:true,rowCount:rows.length}};
  });
  bind(t,v2,2,id+':roles','Check for an Impacted marker within each exported alert.',(b,window,exhibitIds)=>{
    const members=item.groups.map((alert,i)=>({...b,exhibitIds,memberId:key(i),qualifies:true,
      met:alert.some(([,role,n])=>field(role)&&n>0)}));
    return {members,coverage:{...b,window,exhibitIds,complete:true,memberCount:members.length}};
  });
  return t;
}

function comparison(item){
  const [rows,alerts]=item.summary;
  const window={status:'bounded',start:'2000-01-01T00:00:00Z',end:'2000-01-01T00:00:01Z'};
  const subject='urn:projection:group:'+item.ordinal;
  const scope={subject,unitId:'urn:unit:alerts',populationId:subject};
  const b={...scope,leftMetricId:'urn:metric:alerts',rightMetricId:'urn:metric:one'};
  const refs=[{metadata:{exhibitId:subject}}];
  const metric=(metricId,n)=>({...scope,metricId,window,exhibitIds:[subject],scale:1,denominator:1,lower:n,upper:n});
  const check=(value,answer)=>checkMeasure('exceeds',answer,b,window,
    {left:value,right:metric(b.rightMetricId,1)},refs);
  const actual=metric(b.leftMetricId,alerts);
  const substituted=metric(b.leftMetricId,rows);
  assert(check(actual,yes(alerts>1)));
  assert(!check(actual,yes(alerts<=1)));
  assert(!check({...substituted,unitId:'urn:unit:rows'},yes(rows>1)));
  for(const a of ['yes','no'])assert(!check({...actual,lower:0,upper:Math.max(2,alerts)},a));
  const flip=(alerts>1)!==(rows>1);
  if(flip){
    assert(check(substituted,yes(rows>1)));
    assert.notEqual(substituted.lower,item.groups.length);
  }
  return flip;
}

for(const [i,item] of all.entries()){
  if(i+1<start||i+1>end)continue;
  assert.equal(item.ordinal,i+1);
  const types=new Set();
  let rows=0,marked=0;
  for(const group of item.groups){
    let has=false;
    for(const [t,r,n] of group){
      assert(Number.isSafeInteger(n)&&n>0);
      rows+=n;types.add(t);
      has||=field(r);
    }
    marked+=Number(has);
  }
  // SQL aggregates are the independent calculation, compared with collapsed evidence.
  assert.deepEqual([rows,item.groups.length,marked,types.size],item.summary);
  const alerts=item.groups.length;
  const flip=comparison(item);
  const t=route(item,alerts===1,alerts===marked);
  const verdict=await validateInvestigation(t.record,t.plan);
  const failure={};
  if(verdict.status!=='pass'){
    const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
      record:t.record,definitions:[{path:'core.definition.json',content}]};
    function size(x,depth=0){
      failure.nodes++;
      failure.depth=Math.max(failure.depth,depth);
      if(x&&typeof x==='object')for(const v of Object.values(x))size(v,depth+1);
    }
    failure.nodes=0;failure.depth=0;
    size(bundle);
    failure.bytes=Buffer.byteLength(JSON.stringify(bundle));
    try{inspectJSON(bundle)}catch(err){failure.reason=err.message}
    failure.receiver=verdict.reasons;
    failure.limits=DEFAULT_LIMITS;
    assert(failure.reason && failure.nodes>DEFAULT_LIMITS.maxNodes && failure.depth<DEFAULT_LIMITS.maxDepth,
      'Unexpected failure '+JSON.stringify({i,failure}));
  }
  const projected=route(item,alerts===1,alerts===marked,true);
  const projectedDecision=rows===alerts?verdict:await validateInvestigation(projected.record,projected.plan);
  if(rows===alerts)assert.deepEqual(projected,t);
  assert.equal(projectedDecision.status,'pass',JSON.stringify({i,projectedDecision}));
  assert.deepEqual(projected.record.metadata.conclusions,t.record.metadata.conclusions);
  assert.equal(checkEvidence(graph,t.record,t.plan).status,'pass');
  const compactReceipt=sha(JSON.stringify(projected));
  if(i<2)writeFileSync(join(output,'example-'+(i+1)+'.json'),JSON.stringify(t,null,2)+'\n');
  const signature=sha(JSON.stringify(t));
  const tests=t.record.entries.filter(e=>e.type==='QuestionInstance');
  const first=t.record.entries.find(e=>e.type==='Assessment');
  const firstPlan=t.plan.visits[tests[0].id];
  const last=t.plan.visits[tests[1].id];
  const rejected=()=>checkEvidence(graph,t.record,t.plan).status==='review';
  const original=first.metadata.result.facts.coverage.complete;
  first.metadata.result.facts.coverage.complete=firstPlan.result.facts.coverage.complete=false;
  // A second distinct alert already disproves exactly one even under partial coverage.
  assert.equal(rejected(),alerts===1);
  first.metadata.result.facts.coverage.complete=firstPlan.result.facts.coverage.complete=original;
  const premise=last.lead.premise;
  delete last.lead.premise;
  assert(rejected());
  last.lead.premise=premise;
  observed.push({ordinal:i+1,shape:sha(JSON.stringify(item.groups)),rows,alerts,marked,
    entityTypes:types.size,unitFlip:flip,receipt:signature,compactReceipt,
    raw:verdict.status,grouped:projectedDecision.status,failure});
}
assert.equal(observed.length,end-start+1);
writeFileSync(join(output,'checks-'+start+'-'+end+'.json'),JSON.stringify(observed)+'\n');
console.log({start,end,rawFailures:observed.filter(v=>v.raw!=='pass').map(v=>[v.ordinal,v.failure])});

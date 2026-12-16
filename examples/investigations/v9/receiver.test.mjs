import assert from 'node:assert/strict';
import test from 'node:test';
import {build,graph,questions} from './fixtures.mjs';
import {exampleFacts} from './observation-examples.mjs';
import {validateInvestigation} from './validate.mjs';
import {checkEvidence} from './evidence.mjs';

const keys=['part-trace','artifact-risk','actor-test','display','threshold','order','payload'];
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

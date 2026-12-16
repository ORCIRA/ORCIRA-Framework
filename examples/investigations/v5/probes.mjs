// Exercise every guard independently, then validate complete synthetic histories.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {checkRoutes,checkInvestigation} from './routing.mjs';
import {checkComposition} from '../v2/composition.mjs';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
const content=readFileSync(process.argv[2],'utf8');
const graph=JSON.parse(content);
const pin={id:graph.id,version:graph.version,artifact:'core.definition.json',sha256:createHash('sha256').update(content).digest('hex')};
assert.equal(pin.version,'4.0.0-draft.5');
assert.equal(pin.sha256,'1aacd8c89992c1caacf57a8fd785014206f138491d965f90867c9a1b3c16acb2');
const Q=new Map(graph.questions.map(q=>[q.id,q]));
const T=graph.transitions, H='urn:orcira:core:handoff';
const pre=id=>Q.get(id).metadata.resumePrerequisites??[];
const rule=id=>Q.get(id).metadata.source?.references?.[0]?.rule;
const shape=id=>JSON.stringify([Q.get(id).metadata.domain,Object.values(Q.get(id).parameters).map(p=>p.bindsTo).sort()]);
for(const q of Q.values())for(const [key,p] of Object.entries(q.parameters)){
  assert.equal(p.required,true);
  assert.equal(p.bindsTo,key==='window'?'timeContext':'subject:'+key);
}
const seeds=graph.entryQuestionIds.filter(id=>id!==H);
const bound=id=>Q.get(id).metadata.assessmentEvidence==='visit-bound';
const first=seeds.filter(bound);
assert.equal(first.length,158);
assert.equal(seeds.length,336);
function proofs(id){
  const m=seeds.find(x=>!pre(x).length&&shape(x)===shape(id)&&rule(x)==='primary-match');
  assert(m);
  const v=T.find(t=>t.sourceQuestionId===m&&t.guardOutcome==='yes'&&shape(t.targetQuestionId)===shape(id)&&rule(t.targetQuestionId)==='primary-validation');
  assert(v);
  return {m,v};
}
for(const id of seeds) if(pre(id).length) proofs(id);
const paths=new Map(seeds.map(id=>[id,[]]));
for(const [q,path] of paths)for(const t of T)if(t.sourceQuestionId===q&&!paths.has(t.targetQuestionId))
  paths.set(t.targetQuestionId,[...path,t]);
const routes=T.filter(t=>paths.has(t.sourceQuestionId));
assert.equal(paths.size,607);
assert.equal(routes.length,1922);
assert.equal(routes.filter(t=>!paths.has(t.targetQuestionId)).length,0);
const closing=routes.filter(t=>t.targetQuestionId===H);
const ordinary=routes.filter(t=>t.targetQuestionId!==H);
assert.equal(closing.length,115);
const uid=(n,key)=>'urn:orcira:structural:'+n+':'+key;
const window={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-01T00:30:00Z'};
const labels=new Set();
function construct(n,items,unknownLast=false){
  const id=key=>uid(n,key),steps=[];
  function add(q,outcome='yes',from,resume){
    const step={q,outcome,from,resume,n:steps.length+1};
    steps.push(step);
    return step;
  }
  function root(q,outcome){
    const keys=pre(q);
    let resume;
    if(keys.length){
      const {m,v}=proofs(q);
      const match=add(m);
      const valid=keys.includes('validated-event')?add(v.targetQuestionId,'yes',v):null;
      resume=Object.fromEntries(keys.map(k=>[k,[id('a'+(k==='validated-event'?valid:match).n)]]));
    }
    return add(q,outcome,undefined,resume);
  }
  for(const item of items){
    if(item===H) { add(H); continue; }
    if(typeof item==='string') { root(item,'yes'); continue; }
    const path=[...paths.get(item.sourceQuestionId),item];
    root(path[0].sourceQuestionId,path[0].guardOutcome);
    for(const [j,t] of path.entries())add(t.targetQuestionId,path[j+1]?.guardOutcome??'yes',t);
  }
  if(unknownLast) steps.at(-2).outcome='unknown';
  const entries=[],answers=[],subjects=new Set();
  function put(type,key,fields){
    const recordedAt=new Date(Date.parse(window.end)+(entries.length+1)*1000).toISOString();
    entries.push({type,id:id(key),recordedAt,attribution:{actorId:id('actor')},...fields});
    return id(key);
  }
  put('Actor','actor',{kind:'system',label:'Structural test',identityStatus:'selfDeclared'});
  for(const {q,n:i,outcome,from,resume} of steps){
    const question=Q.get(q);
    const subjectBindings=Object.fromEntries(Object.keys(question.parameters).filter(k=>k!=='window').map(k=>[k,id(question.metadata.domain+'-'+k)]));
    subjects.add(subjectBindings.subject);
    const visit=put('QuestionInstance','q'+i,{definitionRef:pin,questionId:q,subjectBindings,timeContext:window,
      ...(resume?{metadata:{resume}}:{}),parameterBindings:{...subjectBindings,window},
      origin:{kind:from?'transition':'entry',rationale:'Synthetic structural test.',...(from?{originDecisionId:id('d'+(i-1))}:{})}});
    const statement='Synthetic structural assertion '+i+' about '+q+' with outcome '+outcome+'. No source supplied.';
    const ref=put('EvidenceReference','r'+i,{description:statement,source:{label:'Synthetic test',provenanceStatus:'Synthetic assertion only'},
      availability:'unavailable',locatorAbsentReason:'Synthetic test.'});
    const obs=put('Observation','o'+i,{statement,evidenceRefIds:[ref],method:'Simulated observation',independentlyVerified:false,eventTime:window,...(bound(q)?{metadata:{examinedFor:visit}}:{})});
    const input={entryId:obs,role:{yes:'supports',no:'contradicts',unknown:'context'}[outcome]};
    const answer=put('Assessment','a'+i,{targetInstanceId:visit,applicability:{status:'applicable',rationale:'Synthetic context.'},outcome,rationale:statement,
      method:'Synthetic structural test.',inputs:[input,...(q===H?answers:Object.values(resume??{}).flat()).map(entryId=>({entryId,role:'context'}))],
      ...(outcome==='unknown'?{unknownReasons:[{code:'insufficient',explanation:statement}]}:{})});
    answers.push(answer);
    const next=steps[i]?.from;
    put('Decision','d'+i,{targetInstanceId:visit,selectedAssessmentId:answer,selectedInputIds:q===H?[...answers]:[answer],
      disposition:next?'transition':q===H?'handoff':'retain',rationale:'Synthetic test.',
      ...(next?{selections:[{transitionId:next.id,targetInstanceId:id('q'+(i+1))}]}:{}),
      policyStatus:{status:'notApplicable'},authorityStatus:{status:'notApplicable'},limitations:['No empirical claims.']});
  }
  return {snapshotId:id('snapshot'),investigationId:id('investigation'),contractRef:graph.contractRef,
    producer:{label:'Synthetic structural test',version:pin.version},recordedAt:entries.at(-1).recordedAt,
    scope:{purpose:'Synthetic reachability assertions.',subjectBoundary:[...subjects]},definitionReferences:[pin],
    dependencies:[],entries,completeness:{exchangeScope:'full',meaning:'Synthetic assertions only.'},omissions:[],losses:[],view:{mode:'historical'}};
}
const audit={version:pin.version,sha256:pin.sha256,positive:{},negative:{}};
const positive=audit.positive,negative=audit.negative;
for(const t of routes){
  const test=construct('single-'+t.id,[t]);
  assert.deepEqual(checkRoutes(graph,test),{status:'pass',reasons:[]});
  assert.equal(test.entries.filter(e=>e.type==='QuestionInstance'&&e.origin.kind==='entry'&&!pre(e.questionId).length).length,1);
  const source=test.entries.filter(e=>e.type==='Assessment').at(-2);
  for(const answer of ['yes','no','unknown'].filter(a=>a!==t.guardOutcome)){
    source.outcome=answer;
    assert(checkRoutes(graph,test).reasons.some(s=>s.endsWith('mismatched source assessment, question or guard')));
    negative.guardMismatch=(negative.guardMismatch??0)+1;
  }
}
positive.singleFreshRouteChecks=routes.length;
{
  const variants={
    missingMatching:v=>delete v.metadata.resume['matching-record'],
    missingValidation:v=>delete v.metadata.resume['validated-event'],
    missingEvidence:(v,o)=>o.evidenceRefIds=[],
    wrongVisit:(v,o)=>o.metadata.examinedFor='urn:another:visit',
    wrongTime:(v,o)=>o.eventTime={...window,start:'2025-12-31T23:00:00Z'},
    missingMethod:(v,o)=>o.method='',
  };
  for(const q of first){
    const original=construct('model-'+q,[q]);
    assert.equal(checkRoutes(graph,original).status,'pass');
    for(const [answer,role] of [['yes','contradicts'],['no','supports']]){
      const damaged=structuredClone(original);
      const assessment=damaged.entries.findLast(e=>e.type==='Assessment');
      assessment.outcome=answer;
      assessment.inputs[0].role=role;
      assert(checkRoutes(graph,damaged).reasons.some(s=>s.endsWith('selected answer role')));
      negative.wrongRole=(negative.wrongRole??0)+1;
    }
    for(const [name,change] of Object.entries(variants)){
      const test=structuredClone(original);
      change(test.entries.findLast(e=>e.type==='QuestionInstance'),test.entries.findLast(e=>e.type==='Observation'));
      assert.equal(checkRoutes(graph,test).status,'review');
      negative[name]=(negative[name]??0)+1;
    }
  }
  positive.firstVisit=first.length;
}
for (const q of [...Q.keys()].filter(id=>bound(id)&&!seeds.includes(id))) {
  const test=construct('transition-'+q,[paths.get(q).at(-1)]);
  assert.equal(checkRoutes(graph,test).status,'pass');
  delete test.entries.findLast(e=>e.type==='Observation').metadata.examinedFor;
  assert.equal(checkRoutes(graph,test).status,'review');
  negative.unboundTransition=(negative.unboundTransition??0)+1;
}
assert.equal(negative.unboundTransition,72);
for(const q of seeds.filter(q=>pre(q).length)){
  const test=construct('bad-scope-'+q,[q]);
  const omitted=structuredClone(test);
  omitted.entries.findLast(e=>e.type==='Assessment').inputs.pop();
  assert(checkRoutes(graph,omitted).reasons.some(s=>s.endsWith('missing active resume dependency')));
  negative.omittedResumeInput=(negative.omittedResumeInput??0)+1;
  const last=test.entries.filter(e=>e.type==='QuestionInstance').at(-1);
  last.subjectBindings.subject=last.parameterBindings.subject='urn:other';
  const result=checkRoutes(graph,test);
  assert.equal(result.status,'review');
  const needed=pre(q);
  assert.equal(result.reasons.length,needed.length);
  for(const key of needed)assert(result.reasons.some(s=>s.endsWith('missing scoped resume proof for '+key)));
}
negative.wrongSubject=seeds.filter(q=>pre(q).length).length;

// A separate case review can follow every natural stopping point, even
// if the last finding remains unknown. Never insert a synthetic branch edge.
const sinks=[...Q.keys()].filter(q=>q!==H&&!T.some(t=>t.sourceQuestionId===q));
assert.equal(sinks.length,91);
for (const q of sinks) {
  const last=paths.get(q).at(-1)??q;
  const bare=construct('stop-'+q,[last]);
  assert.equal(checkRoutes(graph,bare).status,'pass');
  assert.equal(checkInvestigation(graph,bare).status,'review');
  const record=construct('review-'+q,[last,H],true);
  const finding=record.entries.filter(e=>e.type==='Assessment').at(-2);
  const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,record,definitions:[{path:pin.artifact,content}]};
  assert.equal((await validateBundle(bundle)).status,'pass');
  checkComposition(bundle);
  const review=checkInvestigation(graph,record);
  assert.equal(review.status,'pass',JSON.stringify(review.reasons));
  assert(review.open.includes(finding.targetInstanceId));
}
positive.stopsWithCaseReview=sinks.length;
negative.bareStops=sinks.length;
const empty=construct('empty',[H]);
assert.equal(checkInvestigation(graph,empty).status,'review');
negative.emptyCase=1;
const exercised=new Set(),visited=new Set(),entered=new Set();
const batches=Array.from({length:closing.length*2},()=>[]);
for(const [i,item] of [...seeds,...ordinary].entries())batches[i%batches.length].push(item);
for(const [i,batch] of batches.entries()){
  const record=construct(i,[...batch,closing[i%closing.length]]);
  const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,record,definitions:[{path:pin.artifact,content}]};
  const result=await validateBundle(bundle);
  assert.equal(result.status,'pass',JSON.stringify(result.checks.filter(c=>c.status!=='pass').slice(0,3)));
  checkComposition(bundle);
  assert.deepEqual(checkRoutes(graph,record),{status:'pass',reasons:[]});
  const review=checkInvestigation(graph,record);
  assert.equal(review.status,'pass',JSON.stringify(review.reasons));
  for(const e of record.entries){
    if(e.type==='QuestionInstance'){
      visited.add(e.questionId);
      if(e.origin.kind==='entry')entered.add(e.questionId);
    }
    for(const s of e.selections??[])exercised.add(s.transitionId);
  }
}
assert.deepEqual(visited,new Set(paths.keys()));
assert.deepEqual(entered,new Set(seeds));
assert.deepEqual(exercised,new Set(routes.map(t=>t.id)));
Object.assign(positive,{bundles:batches.length,distinctQuestions:visited.size,distinctEntries:entered.size,distinctTransitions:exercised.size});
console.log(JSON.stringify(audit,null,2));

// Structural fixtures only. A source name here is a synthetic test value.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {checkComposition} from '../v2/composition.mjs';
import {validateBundle} from '../../../core/v0.1.0-draft.1/index.mjs';
import {checkRoutes} from './routing.mjs';
export const {content,graph,pin,short,questions,edges,byName,pathTo,pre,build,check,exchange}=fixtureProfile(
  readFileSync(new URL('./shared/core.definition.json',import.meta.url),'utf8'),checkRoutes);

export function fixtureProfile(content, checkRoutes, prepare=()=>{}) {
const graph=JSON.parse(content);
const pin={id:graph.id,version:graph.version,artifact:'core.definition.json',sha256:createHash('sha256').update(content).digest('hex')};
const short=s=>s.split(':').at(-1);
const questions=new Map(graph.questions.map(q=>[q.id,q]));
const edges=graph.transitions;
const byName=new Map(edges.map(e=>[short(e.id),e]));
const starts=graph.entryQuestionIds;
const outgoing=new Map([...questions.keys()].map(k=>[k,edges.filter(t=>t.sourceQuestionId===k)]));
const paths=new Map(starts.map(id=>[id,[]]));
for(const [a,path] of paths)for(const t of outgoing.get(a))
  if(!paths.has(t.targetQuestionId))paths.set(t.targetQuestionId,[...path,t]);
assert.equal(paths.size,questions.size);
const pathTo=id=>paths.get(id);
const pre=k=>questions.get(k).metadata.resumePrerequisites??[];
const domain=k=>questions.get(k).metadata.domain;
const rule=k=>questions.get(k).metadata.source.references[0]?.rule;
const primary=k=>starts.find(s=>domain(s)===domain(k)&&rule(s)==='primary-match');
const valid=k=>outgoing.get(primary(k)).find(t=>t.guardOutcome==='yes'&&rule(t.targetQuestionId)==='primary-validation');
const interval={status:'bounded',start:'2026-01-01T00:00:00Z',end:'2026-01-01T00:30:00Z'};

function build(name,{path=[],root,fork=[],extra=[],end='unknown',joinParents=[]}={}){
  const steps=[],proof=new Map();
  const id=k=>'urn:orcira:trace:'+name+':'+k;
  function add(q,answer,origin,edge,resume={}){
    const n=steps.length+1;
    const step={q,answer,n,origin,edge,resume,children:[],prior:[],visit:id('v'+n),assessment:id('a'+n)};
    if(origin)origin.children.push(step);
    if(edge?.metadata.requiresIndependentMatch)step.prior.push(proof.get(edge.metadata.requiresIndependentMatch));
    steps.push(step);
    return step;
  }
  function begin(q,answer){
    const keys=pre(q);
    if(!keys.length)return add(q,answer);
    const m=add(primary(q),'yes'),e=valid(q);
    const v=keys.includes('validated-event')?add(e.targetQuestionId,'yes',m,e):null;
    const bindings=Object.fromEntries(keys.map(k=>[k,[(k==='matching-record'?m:v).assessment]]));
    const start=add(q,answer,null,null,bindings);
    start.prior.push(m);
    if(v)start.prior.push(v);
    return start;
  }
  for(const t of [...path,...fork,...extra]){
    const other=t.metadata.requiresIndependentMatch;
    if(!other||proof.has(other))continue;
    const edge=outgoing.get(t.sourceQuestionId).find(e=>e.guardOutcome==='yes'&&e.targetQuestionId===other);
    proof.set(other,add(other,'yes',add(t.sourceQuestionId,'yes'),edge));
  }
  const head=path[0]?.sourceQuestionId??fork[0]?.sourceQuestionId??root;
  let cursor=begin(head,path[0]?.guardOutcome??fork[0]?.guardOutcome??end);
  for(const [j,t] of path.entries()){
    assert.equal(cursor.q,t.sourceQuestionId);
    cursor=add(t.targetQuestionId,path[j+1]?.guardOutcome??fork[0]?.guardOutcome??end,cursor,t);
  }
  const leaves=[];
  for(const t of fork){
    assert.equal(t.sourceQuestionId,cursor.q);
    assert.equal(t.guardOutcome,cursor.answer);
    leaves.push(add(t.targetQuestionId,end,cursor,t));
  }
  if(joinParents.length){
    const leaf=leaves.at(-1);
    for(const idx of joinParents)leaf.prior.push(leaves[idx]);
  }
  const entries=[],boundary=new Set();
  const plan={version:graph.version,investigationId:id('investigation'),visits:{}};
  function put(type,key,fields){
    const recordedAt=new Date(Date.parse(interval.end)+(entries.length+1)*1000).toISOString();
    entries.push({type,id:id(key),recordedAt,attribution:{actorId:id('actor')},...fields});
    return id(key);
  }
  put('Actor','actor',{kind:'system',label:'Synthetic route challenge',identityStatus:'selfDeclared'});
  for(const s of steps){
    const prefix=domain(s.q)+'-';
    const meta=questions.get(s.q).metadata;
    s.subjects=Object.fromEntries(Object.keys(questions.get(s.q).parameters).filter(k=>k!=='window').map(k=>[k,id(prefix+k)]));
    s.context=Object.fromEntries((meta.requiredContext??[]).map(k=>[k,id(prefix+k)]));
    const secondary=['independent-match','independent-validation'].includes(rule(s.q));
    s.selected={recordId:id(prefix+(secondary?'secondary':'primary')),sourceFamily:id(prefix+(secondary?'family-b':'family-a')),eventId:id(prefix+'event')};
    if(s.q.endsWith(':inventory'))s.members=[id('member-a'),id('member-b')];
    boundary.add(s.subjects.subject);
  }
  prepare({steps,id,interval});
  for(const s of steps){
    const {q,n,subjects,answer,origin,edge,prior,resume,children,selected,context,members}=s;
    const requirement={questionId:q,subjects,window:interval,...selected,context,
      findings:prior.map(p=>({entryId:p.assessment,role:'context'})),...(members?{members}:{})};
    if(edge)requirement.lead={edge:edge.id,from:origin.assessment,basis:id('o'+origin.n+'-0'),
      reason:edge.metadata.leadBasis||'Synthetic link scoped to the selected event and visit.',
      ...(edge.metadata.requiresIndependentMatch?{independentMatch:prior[0].assessment}:{})};
    plan.visits[s.visit]=requirement;
    const visit=put('QuestionInstance','v'+n,{definitionRef:pin,questionId:q,subjectBindings:subjects,timeContext:interval,
      metadata:{resume,context,...selected,...(members?{members}:{})},parameterBindings:{...subjects,window:interval},
      origin:{kind:origin?'transition':'entry',rationale:'Structural example only.',...(origin?{originDecisionId:id('d'+origin.n)}:{})}});
    const inputs=[];
    const count=answer==='unknown'?1:(questions.get(q).metadata.independentOriginsForDeterminateAnswer??1);
    for(let j=0;j<count;j++){
      const materialId=id('material-'+n+'-'+j);
      const statement='Synthetic observation '+n+'.'+j+' for '+short(q)+' with answer '+answer+'.';
      const ref=put('EvidenceReference','r'+n+'-'+j,{description:statement,
        source:{label:'Synthetic fixture',provenanceStatus:'No real evidence supplied.'},
        availability:'unavailable',locatorAbsentReason:'Structural illustration only.',
        metadata:{materialId,validationRef:id('basis-'+n+'-'+j),sourceFamily:j?id('other-origin-'+n):selected.sourceFamily,
          recordId:j?id('other-record-'+n):selected.recordId}});
      const links=children.filter(c=>c.edge.metadata.scopeRule==='linked-scope').map(c=>({
        target:c.visit,transition:c.edge.id,eventId:c.selected.eventId,subjects:c.subjects,interval}));
      const entryId=put('Observation','o'+n+'-'+j,{statement,evidenceRefIds:[ref],method:'Synthetic check',independentlyVerified:false,eventTime:interval,
        metadata:{examinedFor:visit,eventId:selected.eventId,links,...(rule(q)==='bounded-exclusion'&&answer==='yes'?{completeCoverage:true}:{})}});
      inputs.push({entryId,role:{yes:'supports',no:'contradicts',unknown:'context'}[answer]});
    }
    put('Assessment','a'+n,{targetInstanceId:visit,applicability:{status:'applicable',rationale:'Simulated scoped question.'},
      outcome:answer,rationale:'Synthetic '+short(q)+' response only.',method:'Structural fixture',
      inputs:[...inputs,...requirement.findings],
      ...(members&&answer==='yes'?{metadata:{dispositions:members.map(member=>({member,result:'yes'}))}}:{}),
      ...(answer==='unknown'?{unknownReasons:[{code:'insufficient',explanation:'The synthetic test supplies no determination.'}]}:{})});
    const selectedInputIds=[s.assessment];
    if(children.some(c=>c.edge.metadata.scopeRule==='linked-scope'))selectedInputIds.push(inputs[0].entryId);
    for(const c of children)if(c.edge.metadata.requiresIndependentMatch)selectedInputIds.push(c.prior[0].assessment);
    put('Decision','d'+n,{targetInstanceId:visit,selectedAssessmentId:s.assessment,selectedInputIds,
      disposition:children.length?'transition':'retain',rationale:'Structural routing exercise.',
      ...(children.length?{selections:children.map(c=>({transitionId:c.edge.id,targetInstanceId:c.visit}))}:{}),
      policyStatus:{status:'notApplicable'},authorityStatus:{status:'notApplicable'},limitations:['No finding about a real incident.']});
  }
  const record={snapshotId:id('snapshot'),investigationId:plan.investigationId,contractRef:graph.contractRef,
    producer:{label:'Synthetic structural test',version:pin.version},recordedAt:entries.at(-1).recordedAt,
    scope:{purpose:'Structural tests only.',subjectBoundary:[...boundary]},definitionReferences:[pin],
    dependencies:[],entries,completeness:{exchangeScope:'full',meaning:'Synthetic assertions only.'},omissions:[],losses:[],view:{mode:'historical'}};
  return {record:JSON.parse(JSON.stringify(record)),plan:structuredClone(plan)};
}

function check({record,plan}){
  return checkRoutes(graph,record,plan);
}
async function exchange(test){
  const bundle={format:'tensor-investigation-bundle',bindingVersion:graph.contractRef.bindingVersion,
    record:test.record,definitions:[{path:pin.artifact,content}]};
  const result=await validateBundle(bundle);
  assert.equal(result.status,'pass',JSON.stringify(result.checks.filter(x=>x.status!=='pass').slice(0,3)));
  checkComposition(bundle);
  assert.deepEqual(check(test),{status:'pass',reasons:[]});
}
  return {content,graph,pin,short,questions,edges,byName,pathTo,pre,build,check,exchange};
}

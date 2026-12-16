// Exhaustive topology, display and routing checks against the unmodified draft.11.
// Does not attest the underlying factual accuracy of structural examples.
import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {graph,questions,edges,pathTo,pre,build,check,short,pin} from '../v11/fixtures.mjs';
import {eligibleResumes,screenLead,navigation} from '../v11/eligibility.mjs';
import {digest} from '../v11/validate.mjs';
assert.equal(pin.sha256,digest);
const out=process.argv[2];
const answers=['yes','no','unknown'];
const starts=new Set(graph.entryQuestionIds);
const routes=new Map([...starts].filter(q=>pre(q).length===0).map(q=>[q,[]]));
const rawStarts=routes.size;
for(const [id,path] of routes)for(const edge of edges){
  if(edge.sourceQuestionId===id&&!routes.has(edge.targetQuestionId))
    routes.set(edge.targetQuestionId,[...path,edge]);
}
const questionsLog=[],linkLog=[],misses=[],counts={};
function observe(name,passed,id){
  const c=counts[name]??={tested:0,passed:0};
  c.tested++;
  if(passed)c.passed++;
  else misses.push({id,name});
  return passed;
}
const visits=t=>t.record.entries.filter(e=>e.type==='QuestionInstance');
const anchor=t=>visits(t).at(-1);
const either=(item,key,value,fn)=>{
  const save=item[key];
  try {item[key]=value;return fn()}finally{item[key]=save}
};
const mask=(obj,key,fn)=>{
  const saved=obj[key];
  try{delete obj[key];return fn()}finally{obj[key]=saved}
};
function premiseChecks(t,q){
  const last=anchor(t);
  const prefix=t.record.entries.slice(0,t.record.entries.indexOf(last));
  const prior=prefix.filter(v=>v.type==='QuestionInstance');
  const origin=prior[0];
  const visible=()=>eligibleResumes(prefix,origin.id).find(x=>x.id===q);
  const option=visible();
  observe('resume selector positive',!!option,q);
  const rejected=()=>check(t).status==='review';
  const final=t.record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===last.id);
  for(const kind of pre(q)){
    const refs=last.metadata.resume;
    const id=refs[kind][0];
    const source=prefix.find(e=>e.id===id);
    const witness=prior.find(v=>v.id===source.targetInstanceId);
    assert(source.outcome==='yes'&&witness);
    observe('selector points to original proof',option?.candidates[kind]?.includes(id),q);
    observe('reject missing proof',mask(refs,kind,rejected),q);
    observe('reject absent proof ID',either(refs,kind,['urn:missing:proof'],rejected),q);
    observe('reject self as proof',either(refs,kind,[final.id],rejected),q);
    for(const a of ['no','unknown']){
      observe('selector excludes '+a+' prerequisite',either(source,'outcome',a,()=>!visible()),q);
      observe('route rejects '+a+' prerequisite',either(source,'outcome',a,rejected),q);
    }
  }
  for(const key of ['eventId','recordId','sourceFamily']){
    // Change the declared target in both copies to exercise the cross-visit check.
    const changed='urn:other:'+key;
    observe('reject changed '+key,either(last.metadata,key,changed,()=>
      either(t.plan.visits[last.id],key,changed,rejected)),q);
  }
}
for(const [q,node] of questions){
  const path=routes.get(q)??pathTo(q);
  const start=path[0]?.sourceQuestionId??q;
  const stats={id:short(q),entry:starts.has(q)?(pre(q).length?'conditional':'fresh'):'linked',
    route:routes.has(q)?'direct':'prerequisites',start:short(start),requires:pre(start),prompt:node.prompt,guards:{}};
  for(const answer of answers){
    const t=build('context-'+short(q),{path,root:q,end:answer});
    const last=anchor(t);
    assert.equal(last.questionId,q);
    const verdict=t.record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===last.id);
    const all=visits(t);
    assert.equal(verdict.outcome,answer);
    if(answer==='yes'){
      stats.witness=all.map(v=>({id:short(v.questionId),guard:t.record.entries.find(
        e=>e.type==='Assessment'&&e.targetInstanceId===v.id).outcome,proofs:Object.keys(v.metadata.resume??{})}));
      if(pre(q).length&&starts.has(q))premiseChecks(build('conditional-'+short(q),{root:q,end:answer}),q);
      observe('starts without a prerequisite',routes.has(all[0].questionId)&&!pre(all[0].questionId).length&&
        starts.has(all[0].questionId),q);
    }
    const route=observe('structural answer witness',check(t).status==='pass',q+' '+answer);
    const menu=navigation(t.record.entries,verdict.id);
    const options=menu.groups.flatMap(g=>g.options.flatMap(o=>o.routes));
    const actual=options.map(o=>o.edge).filter(Boolean).sort();
    const expected=edges.filter(e=>e.sourceQuestionId===q&&e.guardOutcome===answer).map(e=>e.id).sort();
    observe('menu exactly matches guard',JSON.stringify(actual)===JSON.stringify(expected),q+' '+answer);
    stats.guards[answer]={route,links:actual.length,resumes:options.length-actual.length,
      newResumes:options.filter(o=>!o.edge&&!o.priorVisit).length,displayGroups:menu.groups.length,
      distinctChoices:menu.groups.reduce((n,g)=>n+g.options.length,0)};
  }
  questionsLog.push(stats);
}
for(const e of edges){
  const id=short(e.id);
  const path=[...(routes.get(e.sourceQuestionId)??pathTo(e.sourceQuestionId)),e];
  const t=build('edge-'+id,{path,end:'unknown'});
  const valid=observe('structural edge witness',check(t).status==='pass',id);
  const [source,destination]=visits(t).slice(-2).map((v,i)=>({
    questionId:v.questionId,outcome:e.guardOutcome,eventId:v.metadata.eventId,bindings:structuredClone(v.subjectBindings),
    window:structuredClone(v.timeContext),discriminator:{namespace:'study',key:'fixed',resolved:true,exhibitId:'source-'+i},
    linkExhibitId:'relation',independentMatchId:'match'
  }));
  assert.equal(source.questionId,e.sourceQuestionId);
  assert.equal(destination.questionId,e.targetQuestionId);
  const test=()=>screenLead(e.id,source,destination);
  const reject=()=>{const s=test();return s.status==='unbound'&&!('answer' in s)};
  const candidate=observe('selector offers valid route',test().status==='candidate',id);
  const negative={};
  function drop(name,value){negative[name]=observe(name,value,id)}
  for(const a of answers.filter(a=>a!==e.guardOutcome))
    drop('reject alternate guard '+a,either(source,'outcome',a,reject));
  for(const k of ['namespace','key','resolved','exhibitId']){
    const other=k==='resolved'?false:k==='exhibitId'?'':'other';
    drop('reject changed discriminator '+k,either(destination.discriminator,k,other,reject));
  }
  for(const [name,v] of [['origin',source],['target',destination]])
    for(const k of Object.keys(v.bindings))
      drop('reject missing '+name+' '+k,mask(v.bindings,k,reject));
  const m=e.metadata;
  if(m.scopeRule==='same-event')drop('reject changed event',either(destination,'eventId','unrelated',reject));
  if(m.scopeRule==='same-event'||m.retainWindow)
    drop('reject changed interval',either(destination.window,'start','2026-01-01T00:02:00Z',reject));
  if(m.scopeRule==='linked-scope')drop('reject missing link exhibit',mask(destination,'linkExhibitId',reject));
  if(m.requiresIndependentMatch)drop('reject missing independent match',mask(destination,'independentMatchId',reject));
  for(const k of new Set([...(m.retainBindings??[]),...Object.values(m.bindingMap??{})]))
    drop('reject substitution '+k,either(destination.bindings,k,'urn:unrelated',reject));
  linkLog.push({id,from:short(e.sourceQuestionId),to:short(e.targetQuestionId),answer:e.guardOutcome,valid,candidate,
    negatives:Object.keys(negative).length,misses:Object.keys(negative).filter(k=>!negative[k])});
}
const scoped=questionsLog.filter(q=>q.route==='prerequisites');
const summary={pin:digest,scope:'Structural examples only',contexts:questions.size,edges:edges.length,rawStarts,
  reachedByLinks:routes.size,viaProof:scoped.length,conditionalStarts:scoped.filter(q=>q.entry==='conditional').length,
  downstream:scoped.filter(q=>q.entry==='linked').length,
  zeroOutgoing:questionsLog.flatMap(q=>Object.values(q.guards)).filter(g=>!g.links).length,
  noDirectButResume:questionsLog.flatMap(q=>Object.values(q.guards)).filter(g=>!g.links&&g.resumes).length,
  noDirectButNewResume:questionsLog.flatMap(q=>Object.values(q.guards)).filter(g=>!g.links&&g.newResumes).length,
  maximumDisplayedGroups:Math.max(...questionsLog.flatMap(q=>Object.values(q.guards).map(g=>g.displayGroups))),
  observedChecks:Object.values(counts).reduce((v,c)=>c.tested+v,0),misses:misses.length,counts};
for(const [name,data] of Object.entries({witnesses:questionsLog,links:linkLog,misses,structure:summary}))
  writeFileSync(join(out,name+'.json'),JSON.stringify(data,null,2)+'\n');
const {counts:_,...metrics}=summary;
console.log(metrics,misses.slice(0,4));

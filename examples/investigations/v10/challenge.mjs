// Structural route challenge, independent of case replays. --exchange additionally
// checks one history per edge, each return, resume, maximal fork and the join.
import assert from 'node:assert/strict';
import {writeFileSync,mkdirSync} from 'node:fs';
import {join as joinPath} from 'node:path';
import * as baseline from './fixtures.mjs';
if(import.meta.main)await challenge(baseline);

export async function challenge({edges,questions,byName,pathTo,graph,pin,short,pre,build,exchange,check}) {

assert.equal(pin.version,'4.0.0-draft.10');
const full=process.argv.includes('--exchange');
const output=process.argv.find(a=>a.startsWith('--out='))?.slice(6);
if(output)mkdirSync(output,{recursive:true});
const stats={...pin,questions:questions.size,edges:edges.length,exchange:0,controls:{}};
const names=['yes','no','unknown'];
const rows=['edge,positive_visits,target_answers,wrong_guards_rejected,unlinked_or_drifting_target_rejected,return_tests,retained_fields_rejected,mapped_fields_rejected'];
const select=(t,type)=>t.record.entries.filter(e=>e.type===type);
const visit=t=>select(t,'QuestionInstance').at(-1);
const assess=t=>select(t,'Assessment').at(-1);
const obs=(t,v)=>select(t,'Observation').find(o=>o.metadata.examinedFor===v.id);
const ref=(t,o)=>t.record.entries.find(e=>e.id===o.evidenceRefIds[0]);
function ok(t){
  const result=check(t);
  assert.equal(result.status,'pass',t.record.investigationId+' '+result.reasons.join(' / '));
}
// Edit only the chosen target field everywhere the same assertion is made.
// Otherwise a stale local copy could cause rejection even without a cross-visit check.
function replaceTarget(t,edge,left,right){
  const source=select(t,'QuestionInstance').at(-2),v=visit(t);
  const req=t.plan.visits[v.id];
  assert.equal(source.questionId,edge.sourceQuestionId);
  assert.equal(v.questionId,edge.targetQuestionId);
  assert.equal(req.lead.edge,edge.id);
  const links=select(t,'Observation').flatMap(o=>o.metadata.links)
    .filter(link=>link.target===v.id && link.transition===edge.id);
  assert(links.length>0,edge.id);
  const old=source.subjectBindings[left],value='urn:different:'+right;
  assert(old && old!==value,edge.id+' '+left);
  for(const fields of [v.subjectBindings,v.parameterBindings,req.subjects,...links.map(l=>l.subjects)]){
    assert.equal(fields[right],old,edge.id+' '+left+' -> '+right);
    fields[right]=value;
  }
  assert.equal(source.subjectBindings[left],old);
  return {req,links,old,value};
}
function reject(t,kind,change,contains){
  const bad=structuredClone(t);
  change(bad);
  const result=check(bad);
  assert.equal(result.status,'review','Accepted '+kind+' '+t.record.investigationId);
  if(contains)assert(result.reasons.some(reason=>reason.includes(contains)),
    t.record.investigationId+' expected '+contains+' in '+JSON.stringify(result));
  stats.controls[kind]=(stats.controls[kind]??0)+1;
}
async function verified(t){
  ok(t);
  if(full){await exchange(t);stats.exchange++}
}
const outs=new Map([...questions.keys()].map(k=>[k,edges.filter(e=>e.sourceQuestionId===k)]));
function returnPath(t){
  const paths=new Map([[t.targetQuestionId,[]]]);
  for(const [id,chain] of paths){
    if(id===t.sourceQuestionId)return chain;
    for(const next of outs.get(id))if(!paths.has(next.targetQuestionId))paths.set(next.targetQuestionId,[...chain,next]);
  }
}
let cyclic=0,returns=0,reroutes=0,stops=0,bindingEdges=0;
const testedEdges=new Set();
for(const e of edges){
  const name=short(e.id),path=[...pathTo(e.sourceQuestionId),e];
  const t=build(name,{path,end:'yes'});
  await verified(t);
  for(const end of ['no','unknown'])ok(build(name,{path,end}));
  assert(!testedEdges.has(e.id),e.id);
  testedEdges.add(e.id);
  for(const answer of names.filter(a=>a!==e.guardOutcome)){
    reject(t,'wrongGuard',b=>{select(b,'Assessment').at(-2).outcome=answer},'mismatched source');
  }
  reject(t,'wrongScope',b=>{
    const v=visit(b);
    v.subjectBindings.subject=v.parameterBindings.subject='urn:different:subject';
    b.plan.visits[v.id].subjects=v.subjectBindings;
  },e.metadata.scopeRule==='same-event'?'event drift':'missing documented scope link');
  reject(t,'undeclaredLead',b=>{delete b.plan.visits[visit(b).id].lead});
  reject(t,'outOfWindow',b=>{obs(b,visit(b)).eventTime.start='2020-01-01T00:00:00Z'},'visit-specific');
  reject(t,'unboundObservation',b=>{delete obs(b,visit(b)).metadata.examinedFor},'visit-specific');
  if(e.metadata.scopeRule==='linked-scope'){
    reject(t,'noLinkEvidence',b=>{select(b,'Decision').at(-2).selectedInputIds=[select(b,'Assessment').at(-2).id]},'scope link');
  }
  const retained=e.metadata.retainBindings??[],mapped=Object.entries(e.metadata.bindingMap??{});
  if(retained.length||mapped.length)bindingEdges++;
  for(const key of retained)
    reject(t,'changedRetainedBinding',b=>replaceTarget(b,e,key,key),
      e.metadata.introduced?'Changed retained binding '+key:'changed a required identifier');
  for(const [left,right] of mapped)
    reject(t,'changedMappedBinding',b=>replaceTarget(b,e,left,right),'changed a required identifier');
  if(e.metadata.resourcePath){
    reject(t,'unprovenChild',b=>replaceTarget(b,e,'resourceId','resourceId'),'directly evidenced parent and child');
    const child=structuredClone(t);
    const {req,links,old,value}=replaceTarget(child,e,'resourceId','resourceId');
    const basis=child.record.entries.find(o=>o.id===req.lead.basis);
    const exhibitId=ref(child,basis).metadata.exhibitId='urn:example:child-link';
    req.lead.resourcePath={relation:'contains',parentId:old,childId:value,exhibitId};
    for(const link of links)link.resourcePath={...req.lead.resourcePath};
    if(e.metadata.leadTest){
      // A newly documented child also changes the evidence binding at the target.
      reject(child,'staleChildPremise',()=>{},'Unverified lead premise');
      const v=visit(child);
      const row=ref(child,obs(child,v)).metadata.pivots.find(x=>x.to===v.id);
      row.bindings=structuredClone(v.subjectBindings);
    }
    ok(child);
    reject(child,'wrongChildExhibit',b=>{ref(b,obs(b,select(b,'QuestionInstance').at(-2))).metadata.exhibitId='urn:different:exhibit'},
      'directly evidenced parent and child');
  }
  if(e.metadata.requiresIndependentMatch){
    reject(t,'skippedIndependentSearch',b=>{delete b.plan.visits[visit(b).id].lead.independentMatch},'independent match');
    reject(t,'independentRecordSwap',b=>{
      const v=visit(b);
      v.metadata.recordId=b.plan.visits[v.id].recordId=ref(b,obs(b,v)).metadata.recordId='urn:other:record';
    },'independent match');
  }
  if(questions.get(e.targetQuestionId).metadata.source.references[0]?.rule==='primary-validation'){
    reject(t,'substitutedPrimaryRecord',b=>{
      const v=visit(b);
      v.metadata.recordId=b.plan.visits[v.id].recordId=ref(b,obs(b,v)).metadata.recordId='urn:other:primary';
    },'wrong primary record');
  }
  if(questions.get(e.targetQuestionId).metadata.source.references[0]?.rule==='independent-match'){
    const copy=b=>{
      const v=visit(b),p=select(b,'QuestionInstance').at(-2);
      ref(b,obs(b,v)).metadata.materialId=ref(b,obs(b,p)).metadata.materialId;
    };
    reject(t,'copiedIndependentMaterial',copy,'copy cannot');
    const unknown=build(name,{path,end:'unknown'});
    copy(unknown);ok(unknown);
  }
  if(questions.get(e.targetQuestionId).metadata.requiresCoverageForYes)
    reject(t,'exclusionWithoutCoverage',b=>{delete obs(b,visit(b)).metadata.completeCoverage},'coverage basis');
  const back=returnPath(e);
  if(back){
    cyclic++;
    for(const end of names.filter(a=>a!==e.guardOutcome)){
      const cycle=[...path,...back];
      const c=build('loop-'+name+'-'+end,{path:cycle,end});
      await verified(c);
      returns++;
      const i=select(c,'QuestionInstance').length-2-back.length;
      reject(c,'copiedReturn',b=>{
        const earlier=select(b,'QuestionInstance')[i];
        const old=select(b,'Observation').filter(o=>o.metadata.examinedFor===earlier.id);
        const recent=select(b,'Observation').filter(o=>o.metadata.examinedFor===visit(b).id);
        for(const [j,o] of recent.entries())ref(b,o).metadata.materialId=ref(b,old[j]??old[0]).metadata.materialId;
      });
      const follow=outs.get(e.sourceQuestionId).filter(t=>t.guardOutcome===end);
      if(!follow.length)stops++;
      for(const next of follow){
        ok(build('continue-'+name+'-'+end,{path:[...cycle,next]}));reroutes++;
      }
      const stale=build('stale-'+name+'-'+end,{path:[...cycle,e]});
      reject(stale,'staleGuard',b=>{select(b,'Assessment').at(-2).outcome=end},'mismatched source');
    }
  }
  rows.push([name,select(t,'QuestionInstance').length,3,2,1,back?2:0,retained.length,mapped.length].join(','));
}
Object.assign(stats,{cyclic,returns,reroutes,stops,bindingEdges});
let proofLinks=0,resumes=0,forks=0,stoppingAnswers=0,oneChoiceAnswers=0;
const branches={singlesExecuted:0,pairsExecuted:0,maximalExecuted:0,largerMaximalExecuted:0,
  nonemptyPossible:0,largerPossible:0};
for(const [k,q] of questions){
  const root=graph.entryQuestionIds.includes(k)?k:undefined;
  const base={root,path:pathTo(k)};
  const t=build('entry-'+short(k),{...base,end:'yes'});
  ok(t);
  if(root && pre(k).length){
    resumes++;
    await verified(t);
    for(const key of pre(k)){
      const look=b=>b.record.entries.find(r=>r.id===visit(b).metadata.resume[key][0]);
      const previous=b=>b.record.entries.find(r=>r.id===look(b).targetInstanceId);
      reject(t,'missingProof',b=>{delete visit(b).metadata.resume[key]});
      reject(t,'outsideProofTime',b=>{obs(b,previous(b)).eventTime.end='2026-02-01T00:00:00Z'},'visit-specific');
      reject(t,'staleObservation',b=>{
        const prior=obs(b,previous(b));
        assess(b).inputs=assess(b).inputs.filter(i=>i.role==='context');
        assess(b).inputs.push({entryId:prior.id,role:'supports'});
      },'visit-specific');
      reject(t,'undeclaredProof',b=>{const a=look(b);assess(b).inputs=assess(b).inputs.filter(i=>i.entryId!==a.id)},'required finding');
      reject(t,'duplicateProof',b=>visit(b).metadata.resume[key].push(look(b).id),'duplicate resume');
      for(const field of ['eventId','sourceFamily','recordId']){
        reject(t,'proof-'+field,b=>{
          const v=previous(b);v.metadata[field]=b.plan.visits[v.id][field]='urn:swapped:value';
        },'wrong resume');
      }
      proofLinks++;
    }
  }
  if(q.metadata.independentOriginsForDeterminateAnswer){
    reject(t,'singleOrigin',b=>assess(b).inputs.splice(1,1),'separately originating');
    const u=build('incomplete-'+short(k),{...base,end:'unknown'});ok(u);
  }
  if(q.metadata.validatedBasisForDeterminateAnswer)
    reject(t,'unverifiedBasis',b=>{delete ref(b,obs(b,visit(b))).metadata.validationRef},'validation basis');
  if(short(k)==='inventory'){
    reject(t,'unboundedPopulation',b=>{delete b.plan.visits[visit(b).id].members},'bounded inventory');
    reject(t,'missingMember',b=>assess(b).metadata.dispositions.pop(),'incomplete member');
  }
  for(const end of names){
    const options=outs.get(k).filter(e=>e.guardOutcome===end);
    if(!options.length){ok(build('stop-'+short(k),{...base,end}));stoppingAnswers++}
    const n=options.length;
    if(n===1)oneChoiceAnswers++;
    if(n<2)continue;
    forks++;
    // Count each nonempty set once per question and answer. A two-way fork
    // is both a pair and a maximum. Execute it only once.
    const possible=2**n-1;
    assert(Number.isSafeInteger(branches.nonemptyPossible+possible));
    branches.nonemptyPossible+=possible;
    branches.largerPossible+=possible-n-n*(n-1)/2;
    const tag=short(k)+'-'+end;
    await verified(build('fork-'+tag,{...base,fork:options}));
    branches.maximalExecuted++;
    if(n>2)branches.largerMaximalExecuted++;
    for(const [i,option] of options.entries()){
      ok(build('single-'+tag+'-'+i,{...base,fork:[option]}));
      branches.singlesExecuted++;
      for(let j=i+1;j<n;j++){
        if(n>2)ok(build('pair-'+tag+'-'+i+'-'+j,{...base,fork:[option,options[j]]}));
        branches.pairsExecuted++;
      }
    }
  }
}
const join=build('joined',{fork:['Q5-yes-part','Q5-yes-Q7','Q5-yes-relation'].map(k=>byName.get(k)),joinParents:[0,1],end:'yes'});
await verified(join);
for(const f of join.plan.visits[visit(join).id].findings){
  reject(join,'missingJoinInput',b=>{assess(b).inputs=assess(b).inputs.filter(i=>i.entryId!==f.entryId)},'required finding');
  reject(join,'changedJoinRole',b=>{assess(b).inputs.find(i=>i.entryId===f.entryId).role='supports'},'required finding');
}
// Historical aliases resolve to current IDs for migration. They must not
// silently become legal identifiers in a record pinned to this revision.
const {questionAliases,transitionAliases}=graph.metadata;
const prefix='urn:orcira:core:';
for(const [alias,current] of Object.entries(questionAliases)){
  const k=prefix+current;
  assert(!questions.has(prefix+alias)&&questions.has(k),alias);
  const t=build('alias-'+alias,{root:k,path:pathTo(k)});
  ok(t);
  reject(t,'unresolvedQuestionAlias',b=>{
    const v=visit(b);
    v.questionId=b.plan.visits[v.id].questionId=prefix+alias;
  },'unknown question');
}
for(const [alias,current] of Object.entries(transitionAliases)){
  assert(!byName.has(alias)&&byName.has(current),alias);
  const e=byName.get(current);
  const [,source,guard,target]=alias.match(/^(.+)-(yes|no|unknown)-(.+)$/);
  assert.deepEqual([questionAliases[source]??source,guard,questionAliases[target]??target],
    [short(e.sourceQuestionId),e.guardOutcome,short(e.targetQuestionId)],alias);
  const t=build('alias-'+alias,{path:[...pathTo(e.sourceQuestionId),e]});
  ok(t);
  reject(t,'unresolvedTransitionAlias',b=>{
    const v=visit(b);
    const decision=select(b,'Decision').at(-2);
    decision.selections.find(s=>s.targetInstanceId===v.id).transitionId=prefix+alias;
    b.plan.visits[v.id].lead.edge=prefix+alias;
    for(const o of select(b,'Observation'))for(const link of o.metadata.links)
      if(link.target===v.id)link.transition=prefix+alias;
  },'mismatched source');
}
assert.deepEqual([stats.controls.unresolvedQuestionAlias,stats.controls.unresolvedTransitionAlias],[50,54]);
assert.equal(proofLinks,443);
assert.equal(returns,2*cyclic);
assert.equal(forks+oneChoiceAnswers+stoppingAnswers,questions.size*names.length);
assert.equal(branches.singlesExecuted+oneChoiceAnswers,testedEdges.size);
assert.equal(branches.maximalExecuted,forks);
branches.nonemptyExecuted=branches.singlesExecuted+branches.pairsExecuted+branches.largerMaximalExecuted;
branches.largerNotExecuted=branches.largerPossible-branches.largerMaximalExecuted;
assert.equal(branches.nonemptyExecuted+branches.largerNotExecuted,branches.nonemptyPossible);
Object.assign(stats,{proofLinks,resumes,forks,branches,oneChoiceAnswers,stoppingAnswers});
if(output){
  writeFileSync(joinPath(output,'routes.csv'),rows.join('\n')+'\n');
  writeFileSync(joinPath(output,'challenge.json'),JSON.stringify(stats,null,2)+'\n');
  writeFileSync(joinPath(output,'joined.json'),JSON.stringify(join,null,2)+'\n');
}
console.log(JSON.stringify(stats,null,2));
}

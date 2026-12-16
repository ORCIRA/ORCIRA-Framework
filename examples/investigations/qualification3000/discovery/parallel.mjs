// Controlled development study. No exhibits, incident records or qualifying trials.
import {content,digest} from '../../v12/validate.mjs';
import {questionsDue,commitment} from '../../v12/findings.mjs';
import {isDeepStrictEqual as same} from 'node:util';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const g=JSON.parse(content), groups=g.metadata.investigationRequirements.signals;
const ids=g.questions.map(q=>q.id);
assert.equal(new Set(ids).size,532);
assert.equal(groups.length,24);
const scope=new Map(g.questions.map(q=>[q.id,{
  eventId:'urn:test:event',window:{start:'2026-01-08T00:00:00Z',end:'2026-01-08T00:30:00Z',status:'bounded'},
  bindings:Object.fromEntries(Object.keys(q.parameters).filter(k=>k!=='window').map(k=>[k,'urn:test:'+k]))}]));
const key=new Map(ids.map(questionId=>[questionId,commitment({questionId,...scope.get(questionId)})]));
assert.equal(new Set(key.values()).size,ids.length);
const pair=(a,b)=>[a,b].sort().join('|');
const adjacent=new Set(g.transitions.map(e=>pair(e.sourceQuestionId,e.targetQuestionId)));
const source=(id,withdraws=[])=>({kind:'source',id,withdraws,sha256:commitment(['controlled',id])});
const [a,b,c,d]=[source('A'),source('B'),source('C',['A']),source('D',['B'])];
function claim(id,origin,item){
  const single=typeof item==='string';
  const items=single?[item]:item.targets;
  return {kind:single?'question':'signal',id,reason:'Independent line '+id,sources:[origin.id],
    ...(single?{questionId:item}:{signal:item.id}),scopes:Object.fromEntries(items.map(i=>[i,scope.get(i)]))};
}
const result={digest,pairs:0,groupPairs:0,shared:0,overlapping:0,counts:{},misses:[],total:0};
function check(label,events,refs,active=true){
  const counts=result.counts[label]??={tested:0,passed:0};
  counts.tested++;result.total++;
  try{
    const found=questionsDue({pin:digest,investigationId:'urn:test:order',events:[a,b,...events]});
    const expected=new Map();
    for(const [questions,trigger] of refs)for(const id of questions){
      if(!expected.has(id))expected.set(id,[]);
      expected.get(id).push(trigger);
    }
    if(expected.size!==found.length)throw Error('obligation count');
    for(const item of found){
      const id=item.scope.questionId,inputs=expected.get(id);
      if(!inputs||item.key!==key.get(id)||item.triggerActive!==active||
        !same(item.scope,{questionId:id,...scope.get(id)})||item.origins.length!==inputs.length||
        !inputs.every(t=>item.origins.some(o=>o.id===t.id&&o.kind===t.kind&&o.reason===t.reason&&
          o.signal===(t.signal??null)&&same(o.sources,t.sources))))throw Error('identity, activity or provenance');
      expected.delete(id);
    }
    counts.passed++;
  }catch(e){if(result.misses.length<10)result.misses.push({label,items:refs.map(r=>r[0]),message:e.message});}
}
const first=ids.map(id=>claim('one',a,id)),second=ids.map(id=>claim('two',b,id));
for(const [i,id] of ids.entries()){
  const x=first[i],y=second[i],z=claim('three',c,id),refs=[[[id],x],[[id],y]];
  check('repeat',[x,y],refs);
  check('repeat reversed',[y,x],refs);
  check('one source withdrawn',[x,y,c],refs);
  check('both withdrawn',[x,y,c,d],refs,false);
  check('reopened',[x,y,c,d,z],[...refs,[[id],z]]);
  for(let j=i+1;j<ids.length;j++){
    const t=second[j],other=ids[j],r=[[[id],x],[[other],t]];
    const label=adjacent.has(pair(id,other))?'adjacent':'nonadjacent';
    check(label,[x,t],r);
    check(label+' reversed',[t,x],r);
    result.pairs++;
  }
}
for(const [i,s] of groups.entries())for(const t of groups.slice(i+1)){
  const x=claim('one',a,s),y=claim('two',b,t),r=[[s.targets,x],[t.targets,y]];
  check('groups',[x,y],r);check('groups reversed',[y,x],r);
  const shared=s.targets.filter(q=>t.targets.includes(q)).length;
  result.groupPairs++;result.shared+=shared;result.overlapping+=Number(shared>0);
}
assert.equal(result.pairs,532*531/2);
assert.equal(result.groupPairs,24*23/2);
assert.equal(result.total,2*(result.pairs+result.groupPairs)+5*532);
if(process.argv[2]==='check'){
  assert.deepEqual(JSON.parse(readFileSync(new URL('./data/parallel.json',import.meta.url))),result);
  console.log('verified',result.total,'ordered checks');
}else console.log(JSON.stringify(result,null,2));
if(result.misses.length)process.exitCode=1;

// Exercise changes to every structural witness and every listed connection.
// A witnessed route demonstrates reachability. It cannot certify a conclusion.
import {build,questions,edges,pathTo,short,check,pin} from './fixtures.mjs';
import {withdrawalImpact} from '../v11/impact.mjs';
import {writeFileSync,readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const totals={},misses=[];
function mark(kind,key,pass){
  const row=totals[kind]??={tests:0,passed:0};row.tests++;
  if(pass)row.passed++;else misses.push([kind,key]);
}
function mutate(obj,key,value,fn){
  const before=obj[key];
  try{if(value===undefined)delete obj[key];else obj[key]=value;
    return fn();
  }finally{obj[key]=before}
}
function throws(fn){try{fn();return false}catch{return true}}
function probe(name,t){
  const visits=t.record.entries.filter(e=>e.type==='QuestionInstance');
  const q=visits.at(-1);
  const get=id=>t.record.entries.find(e=>e.id===id);
  const a=t.record.entries.find(e=>e.type==='Assessment'&&e.targetInstanceId===q.id);
  const obs=get(a.inputs[0].entryId),ref=obs.evidenceRefIds[0];
  const reject=()=>check(t).status==='review';
  mark('intact route',name,!reject());
  mark('subject substitution',name,mutate(q.subjectBindings,'subject','urn:replacement:subject',reject));
  mark('changed interval',name,mutate(q.timeContext,'start','2025-01-01T00:00:00Z',reject));
  for(const k of Object.keys(q.subjectBindings)){
    mark('removed binding',name+' '+k,mutate(q.subjectBindings,k,undefined,reject));
    if(/unit/i.test(k))mark('changed units',name,mutate(q.subjectBindings,k,'urn:alternate:unit',reject));
  }
  const impacts=()=>withdrawalImpact(t.record,[ref]);
  mark('withdrawal reaches direct finding',name,impacts().assessments.includes(a.id));
  mark('self-dependent proof rejected',name,mutate(a,'inputs',[...a.inputs,{entryId:a.id,role:'supports'}],()=>throws(impacts)));
  mark('missing evidence rejected',name,mutate(obs,'evidenceRefIds',[],()=>throws(impacts)));
  mark('unknown evidence rejected',name,mutate(obs,'evidenceRefIds',['urn:missing:source'],()=>throws(impacts)));
}
for(const id of questions.keys())for(const end of ['yes','no','unknown']){
  const name=short(id)+'-'+end;
  probe(name,build(name,{path:pathTo(id),root:id,end}));
}
for(const e of edges){
  const name=short(e.id);
  probe(name,build(name,{path:[...pathTo(e.sourceQuestionId),e],end:'unknown'}));
}
const summary={pin:pin.sha256,assessments:questions.size*3,connections:edges.length,totals,misses:misses.length};
console.log(summary,misses.slice(0,3));
assert.equal(misses.length,0);
const path=new URL('scope.json',import.meta.url);
if(process.argv.includes('--write'))writeFileSync(path,JSON.stringify(summary,null,2)+'\n');
assert.deepEqual(JSON.parse(readFileSync(path,'utf8')),summary);

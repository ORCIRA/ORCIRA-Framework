import {exchange,check,pin,graph,short} from '../fixtures.mjs';
import {readFileSync,readdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const base=process.argv[2],load=(k,f)=>JSON.parse(readFileSync(join(base,k,f)));
const counts={records:0,visits:0,checks:{}};
const reject=(ex,k,action)=>{
 const x=structuredClone(ex);action(x);assert.equal(check(x).status,'review',k);
 counts.checks[k]=(counts.checks[k]||0)+1;
};
for(const f of readdirSync(join(base,'records')).filter(f=>f.endsWith('.json')).sort()){
 const record=load('records',f),plan=load('plans',f),example={record,plan};
 assert.equal(record.definitionReferences[0].sha256,pin.sha256);
 try{await exchange(example)}catch(e){console.log(f,e.message.slice(0,530));process.exitCode=1;continue}
 counts.records++;
 const find=(x,id)=>x.record.entries.find(e=>e.id===id);
 for(const r of record.entries){
  if(r.type!=='QuestionInstance')continue;
  counts.visits++;
  const a=record.entries.find(z=>z.type==='Assessment'&&z.targetInstanceId===r.id);
  for(const k of Object.keys(r.metadata.scopeSources))
   reject(example,'lostScope',x=>{const v=find(x,r.id);delete v.subjectBindings[k];delete v.parameterBindings[k]});
  if(r.id.includes('visit-match-')){
   reject(example,'sameOrigin',x=>{
    const parent=find(x,r.origin.originDecisionId).targetInstanceId;
    const family=find(x,parent).metadata.sourceFamily;
    find(x,r.id).metadata.sourceFamily=x.plan.visits[r.id].sourceFamily=family;
    find(x,find(x,a.inputs[0].entryId).evidenceRefIds[0]).metadata.sourceFamily=family;
   });
   reject(example,'wrongMatch',x=>{find(x,a.id).outcome='unknown'});
  }
  for(const i of plan.visits[r.id].findings)
   reject(example,'droppedFinding',x=>{const b=find(x,a.id);b.inputs=b.inputs.filter(p=>p.entryId!==i.entryId)});
 }
}
console.log(counts);
if(!process.exitCode){
 assert.deepEqual([counts.records,counts.visits,counts.checks.lostScope,counts.checks.sameOrigin],[47,341,74,13]);
 writeFileSync(join(base,'validation.json'),JSON.stringify(counts,null,2)+'\n');
}

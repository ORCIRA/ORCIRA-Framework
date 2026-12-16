// Check the unchanged histories against a different pin in memory. No policy migration.
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const load=p=>import(pathToFileURL(resolve(p)));
const {validateBundle}=await load('core/v0.1.0-draft.1/index.mjs');
const {checkComposition}=await load('examples/investigations/v2/composition.mjs');
const root=process.argv[2];
const get=path=>readFileSync(path,'utf8');
const content=get(root+'/candidate/core.definition.json');
const d=JSON.parse(content);
const pin={id:d.id,version:d.version,artifact:'core.definition.json',sha256:createHash('sha256').update(content).digest('hex')};
const results=[];
const ids=['soc-signin','workload-cloud-egress','cloud-review','attachment-host-tool','parallel-followup'];
const baseline=id=>JSON.parse(get(root+'/baseline/'+id+'.record.json'));
function rebind(record) {
  record.definitionReferences=[pin];
  if(record.metadata.layers) record.metadata.layers=d.metadata.layers;
  for(const e of record.entries) if(e.type==='QuestionInstance') e.definitionRef=pin;
  return {format:'tensor-investigation-bundle',bindingVersion:d.contractRef.bindingVersion,
    record,definitions:[{path:pin.artifact,content}]};
}
for(const id of [...ids,...Array.from({length:20},(_,i)=>String(i+1).padStart(2,'0'))]){
  const record=ids.includes(id)?JSON.parse(get('examples/investigations/v3/'+id+'.record.json')):baseline(id);
  const b=rebind(record);
  checkComposition(b);
  const h=await validateBundle(b);
  assert.equal(h.status,'pass',JSON.stringify(h.checks.filter(t=>t.status==='fail').slice(0,2)));
  const decision=record.entries.findLast(e=>e.disposition==='handoff')||record.entries.at(-1);
  const v=await validateBundle({...b,record:{...record,view:{mode:'current',selectionDecisionIds:[decision.id]}}});
  assert.equal(v.status,id==='attachment-host-tool'?'indeterminate':'pass');
  results.push({id,historical:h.status,current:v.status});
}
const controls=[];
for(const [label,code,mutate] of [
  ['wrong outcome','TC-23',b=>{
    b.record.entries.find(e=>e.selections).selections[0].transitionId='urn:orcira:core:Q1-no-Q8';
  }],
  ['wrong pinned bytes','TC-','bytes'],
  ['missing destination','TC-',b=>{
    const e=b.record.entries.find(e=>e.questionId?.endsWith(':received'));
    delete e.subjectBindings.destinationId;
    delete e.parameterBindings.destinationId;
  }],
]){
  const b=rebind(JSON.parse(get(root+'/candidate/04.record.json')));
  if(mutate==='bytes') b.definitions[0].content+=' ';
  else mutate(b);
  const h=await validateBundle(b);
  assert.equal(h.status,'fail',label);
  const failures=[...new Set(h.checks.filter(x=>x.status==='fail').map(x=>x.requirement))];
  assert(failures.some(k=>k.startsWith(code)), JSON.stringify(failures));
  controls.push({label,status:'rejected',failures});
}
console.log(JSON.stringify({results,controls},null,2));

// Two separate worked examples exercise deep resumes outside the fixed 20 + 100.
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { readFileSync,writeFileSync,mkdirSync } from 'node:fs';
import { join,resolve } from 'node:path';
import { checkInvestigation } from './routing.mjs';

const root=resolve(import.meta.dirname,'../../..');
const file=join(import.meta.dirname,'shared/core.definition.json');
const graph=JSON.parse(readFileSync(file));
const out=process.argv[2];
mkdirSync(out,{recursive:true});
const resume={'matching-record':[1],'validated-event':[2]};
function history(id,title,bindings,rows) {
  const steps=rows.map(([q,from,answer,evidence,refs],i)=>({
    q,from,answer,evidence,bindings,
    ...(refs?{resume:refs}:{}),inputs:refs?Object.values(refs).flat():i?[from]:[]
  }));
  const conclusion='The handoff indexes each assessment and its evidence, with no revisions. Unknowns remain open.';
  steps.push({q:'handoff',from:0,answer:'yes',evidence:conclusion,bindings:{subject:id},inputs:steps.map((_,i)=>i+1)});
  return {id,title,steps,conclusion,trigger:title,scope:'2026-01-12 08:00–10:00 UTC'};
}
const cases=[
  history('resume-A','Scope and timing of a folder policy change',
    {subject:'folder D4',tenantId:'Elm',resourceId:'folder D4',operationId:'change P9'},[
    ['Q4',0,'yes','Control log L4 records change P9 on Elm folder D4 at 08:34:10 UTC.'],
    ['Q153',1,'yes','The verified signature, custody receipt and policy schema for L4 confirm the resource and operation fields. No conflicting P9 record was found in the declared sources.'],
    ['Q235',0,'yes','The review covers 08:00 to 10:00 UTC only. Register E4 includes Elm/D4/P9 by L4, excludes Elm/D8/P9 by distinct folder ID, and leaves a folderless Elm/P9 row unresolved. The register is a sample.',resume],
    ['Q315',3,'yes','Separately verified clocks and signed originals place the Elm/D4/P9 request at 08:34:09 ±1 second and policy event at 08:34:10 ±1 second. Both ranges fall inside their declared 08:34 to 08:35 windows. Maximum separation is 3 seconds against a 4 second tolerance. Cause remains open.'],
    ['Q483',0,'unknown','Elm D4 service sheet M4 lists 18 reads from 08:35 to 08:45. Its 08:15 to 08:25 baseline counts sessions instead of reads. The units prevent a comparison for P9.',resume],
  ]),
  history('resume-B','Source and measured effect of a process run',
    {subject:'run R8',hostId:'desk H2',processId:'run R8'},[
    ['Q2',0,'yes','Host journal HJ8 records process run R8 executing on desk H2 at 09:05 UTC.'],
    ['Q102',1,'yes','The host journal and an independently collected access ledger each bind execution to H2/R8 and the same 09:05:12 start. Signed originals and their field definitions were checked separately. A copied export was excluded.'],
    ['Q384',0,'yes','The source test requires the parent run ID and signed launch receipt to match. H2 ancestry row A8 and task receipt T8 both name scheduler run P8 as the direct parent of R8. A concurrent interactive run had a different parent. This leaves operator identity open.',resume],
    ['Q505',0,'yes','Signed H2 process counters K8 record 12 completed reads for R8 from 09:06 to 09:07 and 18 from 09:07 to 09:08. Both one-minute intervals used the same counter without resets. Cause and impact remain open.',resume],
    ['Q525',0,'yes','Index I8 preserves H2/R8, the 08:00 to 10:00 window, the distinct answers, supporting observations HJ8, ledger, A8, T8 and K8 and the open questions of operator and cause. It makes no closure claim.',{'retained-assessment-record':[1,2,3,4]}],
  ])
];
const traces=join(out,'traces.json');
writeFileSync(traces,JSON.stringify(cases,null,2)+'\n');
const exchange=JSON.parse(execFileSync(process.execPath,[join(root,'review/core-investigations/exchange.mjs'),
  root,out,file,traces,'--traces']));
assert.equal(exchange.validated,2);
for(const c of cases){
  const record=JSON.parse(readFileSync(join(out,c.id+'.record.json')));
  const result=checkInvestigation(graph,record);
  assert.equal(result.status,'pass',JSON.stringify(result.reasons));
  assert.equal(result.open.length,c.id==='resume-A'?1:0);
  const visits=r=>r.entries.filter(e=>e.type==='QuestionInstance');
  const damage=change=>{
    const copy=structuredClone(record);
    change(copy);
    assert.equal(checkInvestigation(graph,copy).status,'review');
  };
  damage(r=>{visits(r)[2].metadata.resume['validated-event']=visits(r)[2].metadata.resume['matching-record']});
  damage(r=>{const q=visits(r)[2];q.subjectBindings.subject=q.parameterBindings.subject='urn:other'});
  damage(r=>{const v=visits(r)[2];delete r.entries.find(e=>e.metadata?.examinedFor===v.id).metadata.examinedFor});
  damage(r=>{const v=visits(r)[2];r.entries.find(e=>e.targetInstanceId===v.id&&e.type==='Assessment').inputs[0].role='context'});
  const revised=structuredClone(record);
  const validation=revised.entries.filter(e=>e.type==='EvidenceReference')[1];
  revised.recordedAt=new Date(Date.parse(record.recordedAt)+1000).toISOString();
  revised.entries.push({...validation,id:validation.id+'-revision',recordedAt:revised.recordedAt,
    supersedes:{entryId:validation.id,reason:'Correction to the validation evidence.'},
    description:'A clock correction calls the declared interval into question.'});
  const pending=checkInvestigation(graph,revised);
  assert.equal(pending.status,'review');
  // The first finding is independent. Every other finding, including the
  // downstream timing assessment and the inventory, depends on validation.
  assert.deepEqual(pending.stale,revised.entries.filter(e=>['Decision','Assessment'].includes(e.type))
    .slice(2).map(e=>e.id));
  if(c.id==='resume-B') damage(r=>{visits(r)[4].metadata.resume={'retained-assessment-record':[]}});
}
console.log(JSON.stringify(exchange,null,2));

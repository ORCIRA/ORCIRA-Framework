// Compact rehearsal format. A valid partial map may still have work to do.
import {readFileSync} from 'node:fs';
import {auditCase,leadOptions,entryOptions,inventoryCounts,rowFinding} from './analyst.mjs';
import {createHash} from 'node:crypto';
const here=p=>new URL(p,import.meta.url);
const raw=readFileSync(here('shared/core.definition.json'));
if(createHash('sha256').update(raw).digest('hex')!=='bee18e1a2a1590d43b25398ca52758b4f48e45a7c62606376b721a13010caf49')throw Error('Wrong Core');
const graph=JSON.parse(raw);
const packets=JSON.parse(readFileSync(here('trial/inputs/evidence.json')));
const review=readFileSync(here('review.txt'),'utf8').trim().split('\n').filter(Boolean);
try{
  if(!process.argv[2])throw Error('Expected a single case JSON path and optional step number');
  const run=JSON.parse(readFileSync(process.argv[2])),packet=packets.find(x=>x.id===run.id);
  if(!packet||run.version!==graph.version)throw Error('Case or version mismatch');
  const audit=auditCase(graph,packet,run);
  const n=process.argv[3]===undefined?audit.steps:Number(process.argv[3]);
  if(audit.issues.length)process.exitCode=1;
  const next=!audit.issues.length&&n?leadOptions(graph,run,n):null;
  const inventory=audit.issues.length?[]:run.steps.flatMap((s,i)=>s.q==='inventory'?[{step:i+1,...inventoryCounts(s.rows),suggestedFinding:rowFinding(s,i+1)}]:[]);
  const entries=audit.issues.length?[]:entryOptions(graph,run).map(id=>id.split(':').at(-1));
  console.log(JSON.stringify({version:graph.version,id:run.id,...audit,next,inventory,entries,
    unlinked:audit.findings.flatMap((f,i)=>f.linked?[]:[i+1]),review},(k,v)=>k==='chain'?undefined:v,2));
}catch(e){
  console.error(e.message);
  process.exitCode=1;
}

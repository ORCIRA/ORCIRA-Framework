// Adapter for the new packets. Use the original checker, version and digest.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join,resolve} from 'node:path';
import {auditCase} from '../v8/analyst.mjs';
import {handoffReview,handoffDigest} from '../v8r1/handoff.mjs';

const get=p=>readFileSync(new URL(p,import.meta.url));
const raw=get('../v8r1/shared/core.definition.json');
const digest=createHash('sha256').update(raw).digest('hex');
if(digest!=='6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b')throw Error('Unrecognized Core');
const graph=JSON.parse(raw),cases=JSON.parse(get('inputs/evidence.json'));
async function evaluate(run){
  const packet=cases.find(e=>e.id===run.id);
  if(!packet)throw Error('Unrecognized case');
  const audit=auditCase(graph,packet,run),review=handoffReview(graph,run,audit);
  const sealed='reviewDigest' in run;
  const record={version:graph.version,...run};
  const expected=await handoffDigest(digest,packet,record);
  const altered=sealed&&run.reviewDigest!==expected;
  const ready=review.ready&&!altered;
  const rows=run.steps.flatMap(s=>s.rows??[]);
  const refs=items=>items.reduce((n,s)=>n+s.refs.length,0);
  return {version:record.version,id:run.id,ready,sealed,altered,issues:review.issues,
    validVisits:audit.visits.filter(v=>v.valid).length,loops:audit.visits.filter(v=>v.loop).length,
    routes:audit.visits.map(v=>({step:v.i,valid:v.valid,edge:v.edge,loop:v.loop,faults:v.faults})),
    steps:run.steps.length,rows:rows.length,claims:run.findings.length,linked:audit.linked,
    refs:refs(rows)+refs(run.steps)+refs(run.findings),pauses:run.steps.filter(s=>s.a==='unknown').length,
    handoffLinks:review.checks.reduce((n,c)=>n+c.ids.length,0),stuck:run.stuck.length,
    ...(ready?{record:{...record,reviewDigest:expected}}:{})};
}
if(process.argv[2]==='--check'){
  const r=JSON.parse(readFileSync(process.argv[3]));
  if(r.version!==graph.version)throw Error('Version mismatch');
  const {record,...result}=await evaluate(r);
  if(!result.ready||!result.sealed)process.exitCode=1;
  console.log(JSON.stringify(result,null,2));
}else{
  const out=resolve(process.argv[2]),results=[];
  mkdirSync(join(out,'records'),{recursive:true});
  for(const author of ['J1','J2','S1','S2','A1','A2']){
    const runs=JSON.parse(get('observations/'+author+'.json'));
    for(const run of runs){
      const {record,...row}=await evaluate(run);
      results.push({author,...row});
      // Keep originals intact. Only make a portable reviewed copy of valid maps.
      if(record)writeFileSync(join(out,'records',author+'-'+run.id+'.json'),JSON.stringify(record,null,2)+'\n');
    }
  }
  writeFileSync(join(out,'audit.json'),JSON.stringify(results,null,2)+'\n');
  console.log('Records',results.length,'ready',results.filter(r=>r.ready).length);
}

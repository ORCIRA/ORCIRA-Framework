import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {auditCase,entryOptions,leadOptions,inventoryCounts,rowFinding} from '../v8/analyst.mjs';
import {handoffReview,handoffDigest} from './handoff.mjs';

const get=file=>readFileSync(new URL(file,import.meta.url));
const def=get('shared/core.definition.json');
const digest=createHash('sha256').update(def).digest('hex');
if(digest!=='6c45301d40c8e19998b8bb4a45b6012e9aa5f17fed4ad63b48dcd328c7ebc89b')throw Error('Unexpected graph');
const graph=JSON.parse(def),packets=JSON.parse(get('../v8/trial/inputs/evidence.json'));
try{
  const [file,mode,...args]=process.argv.slice(2);
  if(!file||args.length)throw Error('Expected case.json [step number | --finalize | --check]');
  const run=JSON.parse(readFileSync(file)),packet=packets.find(p=>p.id===run.id);
  if(!packet||run.version!==graph.version)throw Error('Wrong case or graph version.');
  const audit=auditCase(graph,packet,run);
  const review=handoffReview(graph,run,audit);
  const expected=await handoffDigest(digest,packet,run);
  if('reviewDigest' in run && (run.reviewDigest!==expected||!review.ready))
    throw Error('Handoff changed. Review the current record before exporting again.');
  if(mode==='--finalize'){
    if(!review.ready)throw Error(review.issues.join('\n'));
    console.log(JSON.stringify({...run,reviewDigest:expected},null,2));
  }else{
    if(mode==='--check'&&!run.reviewDigest)throw Error('Unfinalized review.');
    if(audit.issues.length)process.exitCode=1;
    const n=mode&&mode!=='--check'?Number(mode):audit.steps;
    if(mode&&mode!=='--check'&&(!Number.isInteger(n)||n<1||n>audit.steps))throw Error('Invalid step number.');
    const next=!audit.issues.length&&n?leadOptions(graph,run,n):null;
    const inventory=audit.issues.length?[]:run.steps.flatMap((s,i)=>s.q==='inventory'?
      [{step:i+1,...inventoryCounts(s.rows),suggestedFinding:rowFinding(s,i+1)}]:[]);
    const entries=audit.issues.length?[]:entryOptions(graph,run).map(id=>id.split(':').at(-1));
    console.log(JSON.stringify({version:run.version,id:run.id,finalized:!!run.reviewDigest,
      ...audit,next,inventory,entries,review},(k,v)=>k==='chain'?undefined:v,2));
  }
}catch(e){console.error(e.message);process.exitCode=1}

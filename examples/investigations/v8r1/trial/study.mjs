/** Regenerate the masked batches, audit unchanged originals and score fresh runs. */
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {resolve,join} from 'node:path';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {aggregate,csv,rosterChecks,verify} from '../../v8/trial/study.mjs';
import {auditCase} from '../../v8/analyst.mjs';
import {handoffReview} from '../handoff.mjs';
const root=fileURLToPath(new URL('.',import.meta.url));
const out=resolve(process.argv[2]),dir=join(out,'study'),masked=join(out,'masked');
const load=f=>JSON.parse(readFileSync(f)),read=f=>load(join(root,f));
const graphs={7:read('../../v7/shared/core.definition.json'),8:read('../shared/core.definition.json')};
const packets=read('../../v8/trial/inputs/evidence.json'),key=read('../../v8/trial/inputs/key.json');
mkdirSync(dir,{recursive:true});
verify(join(root,'inputs'),'frozen.sha256');
execFileSync('python3',['-B',join(root,'mask.py'),masked]);
execFileSync('python3',['-B',join(root,'recovery.py'),masked,dir]);
const ratings=load(join(dir,'ratings.json')),claims=load(join(dir,'claims.json')),recovery=load(join(dir,'recovery.json'));
const prompts=Object.fromEntries([7,8].map(v=>[v,Object.fromEntries(graphs[v].questions.map(q=>[q.id.split(':').at(-1),q.prompt]))]));
const byAgent=[],byPacket=[],runs=[],steps=[],obstacles=[],checks=[],errors=[],totals={},historic=[];
function metrics(group){
  const counts=aggregate(group,graphs[8].version);
  return {...counts,reviewed:group.filter(r=>r.review?.ready).length,direct:counts.newMoves,
    linksReviewed:group.reduce((s,r)=>s+(r.review?.checks??[]).reduce((n,c)=>n+c.ids.length,0),0)};
}
for(const [draft,agents] of [[7,'ABCD'],[8,'EFGH']]){
  const graph=graphs[draft];
  for(const agent of agents){
    const raw=read('observations/'+agent+'.json');
    for(const packet of packets){
      const id=packet.id,r=raw.find(x=>x.id===id);
      const rating=ratings.find(x=>x.cohort==='new'&&x.id===id&&x.agent===agent);
      assert(rating&&r);
      const audit=auditCase(graph,packet,r);
      const review=draft===8?handoffReview(graph,r,audit):null;
      const row={id,draft,agent};
      runs.push({...r,...rating,...row,audit,review});
      for(const issue of audit.issues)errors.push({...row,issue});
      if(review)for(const c of review.checks)checks.push({...row,check:c.id,required:c.mandatory,findings:c.ids.join(' '),issue:c.error});
      for(const [j,s] of r.steps.entries()){
        const a=audit.visits[j];
        steps.push({...row,step:j+1,question:s.q,answer:s.a,from:s.from,edge:a.edge,
          valid:a.valid,deps:s.deps.join(' '),refs:s.refs.join(' '),claim:s.claim,why:s.why,gap:s.gap,reopen:s.reopen});
      }
      for(const b of r.stuck)obstacles.push({...row,...b});
    }
    byAgent.push({draft,agent,...metrics(runs.filter(r=>r.agent===agent))});
  }
  const group=runs.filter(r=>r.draft===draft);
  totals[draft]=metrics(group);
  assert.equal(totals[draft].supported,recovery.grades[draft===8?'revised8':'fresh7'].supported);
  for(const {id} of packets)byPacket.push({draft,id,...metrics(group.filter(r=>r.id===id))});
}
// Old compact submissions predate the checklist. Recheck their routes, not attestations.
for(const [src,names] of [['trial','ABCDEFGH'],['holdout','JKLMNP']]){
  for(const agent of names){
    const cases=read('../../v8/'+src+'/inputs/evidence.json');
    for(const r of read('../../v8/'+src+'/observations/'+agent+'.json')){
      const a=auditCase(graphs[8],cases.find(p=>p.id===r.id),r);
      assert.deepEqual(a.issues,[]);
      historic.push({src,agent,id:r.id,visits:a.steps,moves:a.visits.filter(v=>v.edge).length});
    }
  }
}
assert.equal(historic.length,132);
assert.equal(runs.length,96);
const rosters=rosterChecks(runs);
for(const [name,table] of Object.entries({'by-agent':byAgent,'by-packet':byPacket,'by-run':runs.map(r=>({id:r.id,draft:r.draft,agent:r.agent,...metrics([r])})),
  steps,obstacles,checks,rosters,errors,historic})){
  csv(join(dir,name+'.csv'),table);
}
verify(join(root,'audit'),'reviews.sha256');
const flags=['ab','cd','ef','gh'].flatMap(pair=>read('audit/flags_'+pair+'.json'));
const sourceChecks=flags.map(f=>{
  const r=runs.find(r=>r.agent===f.agent&&r.id===f.packet);
  const s=r.steps[f.step-1];
  return {...f,draft:r.draft,question:s.q,claim:s.claim,why:s.why,refs:s.refs.join(' ')};
});
csv(join(dir,'source-review.csv'),sourceChecks);
const summary={flags,totals,byAgent,byPacket,errors,missingRosters:rosters.filter(r=>!r.matches),history:historic.length};
writeFileSync(join(dir,'summary.json'),JSON.stringify(summary,null,2)+'\n');
const data=JSON.stringify({totals,packets,key,runs,prompts,recovery,claims,flags}).replaceAll('<','\\u003c');
const html=readFileSync(join(root,'viewer.html'),'utf8').replace('__DATA__',()=>data);
writeFileSync(join(out,'ORCIRA-rerun.html'),html);
console.log(totals);

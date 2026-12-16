/** Recompute both comparisons from the sealed submissions and masked reviews. */
import {auditCase} from '../analyst.mjs';
import {createHash} from 'node:crypto';
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join,resolve} from 'node:path';
import assert from 'node:assert/strict';

const home=fileURLToPath(new URL('../',import.meta.url));
const sha=x=>createHash('sha256').update(x).digest('hex');
const json=x=>JSON.parse(readFileSync(x));
const read=p=>json(join(home,p));
const graphs={7:read('../v7/shared/core.definition.json'),8:read('shared/core.definition.json')};
const prompts=Object.fromEntries([7,8].map(v=>[v,Object.fromEntries(graphs[v].questions.map(q=>[q.id.split(':').at(-1),q.prompt]))]));
const types=['supported','partial','abstain','omitted','wrong'];
const count=(arr,test)=>arr.filter(test).length;
const sum=(arr,f)=>arr.reduce((n,x)=>n+Number(f(x)),0);
const flat=(arr,f)=>arr.flatMap(f);
const unique=xs=>new Set(xs).size;
function verify(root,manifest){
  for(const line of readFileSync(join(root,manifest),'utf8').trim().split('\n')){
    const [hash,file]=line.split(/  /);
    assert.equal(sha(readFileSync(join(root,file))),hash,file);
  }
}
function csv(file,rows){
  if(!rows.length)return writeFileSync(file,'');
  const cols=Object.keys(rows[0]);
  const quote=s=>'"'+String(s??'').replaceAll('"','""')+'"';
  writeFileSync(file,[cols,...rows.map(r=>cols.map(k=>r[k]))].map(row=>row.map(quote).join(',')).join('\n')+'\n');
}
function linked(run,i){
  const loc=run.loc[i];
  if(loc==='-')return false;
  assert.match(loc,/^[FS][1-9]\d*$/);
  const k=Number(loc.slice(1))-1;
  if(loc.startsWith('F'))return run.audit.findings[k].linked;
  return run.audit.visits[k].valid;
}
function aggregate(runs,version=graphs[8].version){
  const steps=flat(runs,r=>r.steps), visits=flat(runs,r=>r.audit.visits), findings=flat(runs,r=>r.findings);
  const rows=flat(steps,s=>s.rows??[]),unknown=steps.filter(s=>s.a==='unknown'),grades=flat(runs,r=>r.grades);
  return {
    runs:runs.length,visits:steps.length,rows:rows.length,work:steps.length+rows.length,
    entries:count(steps,s=>!s.from),moves:count(steps,s=>s.from),legal:count(visits,v=>v.routeOK),
    valid:count(visits,v=>v.valid),deps:sum(steps,s=>s.deps.length),newMoves:count(visits,v=>v.introduced===version),
    questions:unique(steps.map(s=>s.q)),arrows:unique(visits.map(v=>v.edge).filter(Boolean)),
    repeated:sum(runs,r=>r.steps.length-unique(r.steps.map(s=>s.q))),
    forks:sum(runs,r=>count(r.steps,(_,j)=>count(r.steps,s=>s.from===j+1)>1)),returns:count(visits,v=>v.loop),
    stepRefs:sum(steps,s=>s.refs.length),rowRefs:sum(rows,s=>s.refs.length),findingRefs:sum(findings,f=>f.refs.length),
    findings:findings.length,linked:sum(runs,r=>r.audit.linked),unknown:unknown.length,
    paused:count(unknown,s=>s.gap?.trim()&&s.reopen?.trim()&&s.gap.trim()!==s.reopen.trim()),
    inventories:count(steps,s=>s.q==='inventory'),unknownRows:count(rows,r=>r.a==='unknown'),
    obstacles:sum(runs,r=>r.stuck.length),affected:count(runs,r=>r.stuck.length),
    facts:grades.length,...Object.fromEntries(types.map(t=>[t,count(grades,g=>g===t)])),
    traceable:sum(runs,r=>count(r.grades,(g,i)=>g==='supported'&&linked(r,i))),
    viaFinding:sum(runs,r=>count(r.grades,(g,i)=>g==='supported'&&r.loc[i].startsWith('F')&&linked(r,i))),
    complete:count(runs,r=>r.grades.every(g=>g==='supported'))
  };
}
// Compare known IDs to the external manifests for the four group exercises.
// The row presence check is separate from the meaning of any answer.
const rosters={
  T01:[['C1','C2','C3','C4']],T05:[['P11','P12','P13','P14'],['P11','P13','P14','P18']],
  P01:[['P11','P12','P13','P14','P15']],P04:[['Ena Moss','Kai Bell','Teo Lake','Dot Wynn']],
  P08:[['V-21','V-22','V-23','V-24'],['V-21','V-23','V-24','V-25']],
  P11:[['R-101','R-102','R-103','R-104','R-105']]};
function rosterChecks(runs){
  return flat(runs,r=>(rosters[r.id]??[]).map((ids,j)=>{
    const matches=r.steps.filter(s=>s.q==='inventory'&&s.rows?.length===ids.length&&ids.every(id=>s.rows.some(x=>x.member===id)));
    return {agent:r.agent,id:r.id,roster:j+1,expected:ids.join(' '),matches:matches.length,
      steps:matches.map(s=>r.steps.indexOf(s)+1).join(' ')};
  }));
}
function study(out,extra){
  const name=extra?'holdout':'trial',src=join(home,name),dir=join(out,extra?'follow-up':'study');
  mkdirSync(dir,{recursive:true});
  for(const path of ['inputs/frozen.sha256','observations/submissions.sha256','reviews/ratings.sha256'])
    verify(join(src,path.split('/')[0]),path.split('/')[1]);
  const packets=json(join(src,'inputs/evidence.json')),key=json(join(src,'inputs/key.json'));
  const arms=extra?{'7':'JK','8':'LM','8+':'NP'}:{'7':'ABCD','8':'EFGH'};
  const ratings=new Map();
  for(let n=1;n<=(extra?2:6);n++)for(const row of json(join(src,'reviews/g'+n+'.json'))){
    assert(!ratings.has(row.token));ratings.set(row.token,row);
  }
  const runs=[],totals={},byPacket=[],byAgent=[],details=[],auditRows=[],flags=[],errors=[],obstacles=[];
  assert.deepEqual(packets.map(p=>p.id),key.map(k=>k.id));
  for(const [arm,agents] of Object.entries(arms)){
    const draft=Number(arm[0]);
    for(const agent of agents){
      const raw=json(join(src,'observations/'+agent+'.json'));
      assert.deepEqual(raw.map(x=>x.id).sort(),packets.map(p=>p.id).sort());
      for(const packet of packets){
        const id=packet.id,run=raw.find(r=>r.id===id);
        const token=sha('orcira82-mask-'+id+agent).slice(0,8),review=ratings.get(token);
        assert(review,token);ratings.delete(token);
        const {grades,loc,note}=review;
        assert(grades.length===3&&loc.length===3&&grades.every(g=>types.includes(g)));
        const audit=auditCase(graphs[draft],packet,run);
        const record={...run,agent,draft,arm,audit,grades,loc,note};
        runs.push(record);
        const row={arm,agent,id};
        for(const [j,f] of key.find(k=>k.id===id).facts.entries()){
          assert(grades[j]!=='supported'||loc[j]!=='-');
          details.push({...row,token,number:j+1,claim:f.claim,expected:f.outcome,grade:grades[j],location:loc[j],linked:linked(record,j),note});
        }
        for(const [j,s] of run.steps.entries()){
          const a=audit.visits[j];
          auditRows.push({...row,step:j+1,q:s.q,answer:s.a,from:s.from,deps:s.deps.join(' '),edge:a.edge,valid:a.valid,refs:s.refs.join(' '),
            members:a.rowCount,claim:s.claim,why:s.why,gap:s.gap,reopen:s.reopen});
        }
        for(const message of audit.issues)errors.push({...row,message});
        for(const b of run.stuck)obstacles.push({...row,...b});
      }
      byAgent.push({arm,agent,...aggregate(runs.filter(r=>r.agent===agent))});
    }
    const group=runs.filter(r=>r.arm===arm);
    totals[arm]=aggregate(group);
    for(const {id} of packets)byPacket.push({arm,id,...aggregate(group.filter(r=>r.id===id))});
  }
  assert.equal(ratings.size,0);
  const checks=rosterChecks(runs);
  csv(join(dir,'rosters.csv'),checks);
  assert.equal(checks.length,extra?18:40);
  if(!extra){
    const repeated=json(join(src,'reviews/sensitivity.json')).map(row=>{
      const ref=details.find(d=>d.token===row.token&&d.number===1);
      assert(ref&&['P01','P08'].includes(ref.id));
      return {id:ref.id,agent:ref.agent,original:ref.grade,second:row.grade,loc:row.loc,note:row.note};
    });
    assert.equal(unique(repeated.map(r=>r.id+r.agent)),16);
    csv(join(dir,'coverage-review.csv'),repeated);
    for(const ab of ['ab','cd','ef','gh'])for(const f of json(join(src,'reviews/usage_'+ab+'.json'))){
      const r=runs.find(r=>r.agent===f.agent&&r.id===f.packet);
      flags.push({...f,claim:r.steps[f.step-1].claim,basis:r.steps[f.step-1].why});
    }
    csv(join(dir,'source-review.csv'),flags);
    const html=readFileSync(join(src,'viewer.html'),'utf8');
    const data=JSON.stringify({totals,packets,key,runs,prompts,flags}).replaceAll('<','\\u003c');
    writeFileSync(join(out,'ORCIRA-draft8.html'),html.replace('__DATA__',()=>data));
  }
  for(const [filename,rows] of Object.entries({'by-packet':byPacket,'by-agent':byAgent,
    'by-run':runs.map(r=>({arm:r.arm,agent:r.agent,id:r.id,...aggregate([r])})),
    'facts':details,'steps':auditRows,'obstacles':obstacles,'format-issues':errors})){
    csv(join(dir,filename+'.csv'),rows);
  }
  writeFileSync(join(dir,'summary.json'),JSON.stringify({totals,byPacket,byAgent,flags,errors},null,2)+'\n');
  console.log(name,JSON.stringify(totals));
}
export {aggregate,csv,rosterChecks,verify};
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  const out=resolve(process.argv[2]);
  study(out,false);
  if(!process.argv.includes('--main-only'))study(out,true);
}
